// Actual local-pilot interactions through Chrome DevTools Protocol; Node 22+.
// No third-party packages, no page injection/modification, no customer data or external requests.
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { spawn, spawnSync } from 'node:child_process';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const outputIndex = process.argv.indexOf('--output');
if (outputIndex < 0 || !process.argv[outputIndex + 1]) throw Error('Use --output <report>');
const output = path.resolve(process.argv[outputIndex + 1]);
const sha = b => createHash('sha256').update(b).digest('hex');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const check = (rows, name, good, detail = null) => rows.push({check:name, result:good ? 'PASS' : 'FAIL', detail});
const invariant = (good, message) => { if (!good) throw Error(message); };

function chromeExecutable() {
  for (const exe of [process.env.CHROME_BIN, 'google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'].filter(Boolean)) {
    const p = spawnSync(exe, ['--version'], {encoding:'utf8', timeout:10000});
    if (p.status === 0 && /Chrom|Chrome/i.test(p.stdout)) return {exe, version:p.stdout.trim()};
  }
  throw Error('No functioning Chrome/Chromium binary; native check cannot run');
}

class CDP {
  constructor(url) {
    this.ws = new WebSocket(url); this.id = 0; this.pending = new Map(); this.events = [];
    this.ready = new Promise((resolve,reject) => {
      this.ws.addEventListener('open',resolve,{once:true});
      this.ws.addEventListener('error',reject,{once:true});
    });
    this.ws.addEventListener('message', ev => {
      const m = JSON.parse(ev.data);
      if (m.id) {
        const p = this.pending.get(m.id); if (!p) return;
        this.pending.delete(m.id); clearTimeout(p.timer);
        if (m.error) p.reject(Error(m.error.message)); else p.resolve(m.result);
      } else this.events.push(m);
    });
    this.ws.addEventListener('close', () => {
      for (const p of this.pending.values()) { clearTimeout(p.timer); p.reject(Error('CDP closed')); }
      this.pending.clear();
    });
  }
  async send(method, params = {}, sessionId = undefined) {
    await this.ready;
    if (this.ws.readyState !== WebSocket.OPEN) throw Error('CDP not connected');
    const id = ++this.id;
    return new Promise((resolve,reject) => {
      const timer = setTimeout(() => { this.pending.delete(id); reject(Error('CDP timeout '+method)); },12000);
      this.pending.set(id,{resolve,reject,timer});
      this.ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));
    });
  }
  async waitEvent(method, from, predicate = () => true) {
    for (let i=0;i<120;i++) {
      const m = this.events.slice(from).find(e => e.method === method && predicate(e));
      if (m) return m.params;
      await sleep(100);
    }
    throw Error('Missing browser event '+method);
  }
  close(){this.ws.close();}
}

async function main() {
  const rows = [], errors = [];
  const rawOffers = await fs.readFile(path.join(ROOT,'commercial/offer-previews/offers.json'));
  const rawPreview = await fs.readFile(path.join(ROOT,'commercial/offer-previews/index.html'));
  const offers = JSON.parse(rawOffers);
  invariant(Array.isArray(offers)&&offers.length===new Set(offers.map(o=>o.id)).size,'Duplicate offer IDs');
  const report = {scope:'Actual native Chromium DevTools browser navigation, responsiveness, input, filters, exact downloads. No commercial release, real payment, complete accessibility, full visual, mobile OS or independent acceptance.',
    engine:null, offers_sha256:sha(rawOffers),preview_sha256:sha(rawPreview),artifact_hashes:{},results:rows};
  const temp = await fs.mkdtemp(path.join(os.tmpdir(),'pilot-browser-'));
  let child, client;
  try {
    const {exe,version} = chromeExecutable(); report.engine=version;
    const profile=path.join(temp,'profile'), downloads=path.join(temp,'downloads');
    await fs.mkdir(profile); await fs.mkdir(downloads);
    child=spawn(exe,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-background-networking',
      '--disable-sync','--no-first-run','--no-default-browser-check','--host-resolver-rules=MAP * ~NOTFOUND',
      '--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
    let active;
    for(let i=0;i<120;i++){try{active=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).trim().split('\n');break;}catch{if(child.exitCode!==null)throw Error('Chrome exited before debugging endpoint');await sleep(100);}}
    invariant(active?.length===2,'Chrome did not expose local DevTools endpoint');
    client=new CDP('ws://127.0.0.1:'+active[0]+active[1]);
    const targets=(await client.send('Target.getTargets')).targetInfos;
    const target=targets.find(t=>t.type==='page');
    invariant(target,'No browser page');
    const {sessionId}=await client.send('Target.attachToTarget',{targetId:target.targetId,flatten:true});
    const cmd=(method,params={})=>client.send(method,params,sessionId);
    await cmd('Page.enable');await cmd('Runtime.enable');await cmd('Network.enable');
    await cmd('Page.bringToFront');
    await cmd('Emulation.setFocusEmulationEnabled',{enabled:true});
    await cmd('Network.setBlockedURLs',{urls:['http://*','https://*']});
    // Downloads are real Chrome file-download events, not manual byte copies.
    await client.send('Browser.setDownloadBehavior',{behavior:'allowAndName',downloadPath:downloads,eventsEnabled:true});
    async function evalJs(expression){
      const r=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
      if(r.exceptionDetails)throw Error('Page evaluation error: '+r.exceptionDetails.text);
      return r.result.value;
    }
    async function waitFor(predicate,label){
      for(let i=0;i<100;i++){try{if(await predicate())return;}catch{}await sleep(100);}
      throw Error('Timed out: '+label);
    }
    async function navigate(p){
      const url=pathToFileURL(p).href;
      const r=await cmd('Page.navigate',{url});
      if(r.errorText)throw Error('Navigation error '+r.errorText);
      await waitFor(async()=>await evalJs('location.href')===url&&await evalJs('document.readyState')==='complete','navigation');
      await cmd('Page.bringToFront');
      await waitFor(async()=>await evalJs('document.hasFocus()'),'page focus');
    }
    async function viewport(width){
      await cmd('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
      await waitFor(async()=>await evalJs('innerWidth')===width,'viewport '+width);
    }
    async function layouts(p,name){
      for(const width of [320,390,768,1280]){
        await viewport(width); await navigate(p);
        const dims=await evalJs('({viewport:document.documentElement.clientWidth,width:document.documentElement.scrollWidth,innerWidth})');
        check(rows,name+' no horizontal overflow '+width+'px',dims.innerWidth===width&&dims.width<=dims.viewport+1,dims);
      }
    }
    async function key(name,code,virtualKey){
      const base={key:name,code,windowsVirtualKeyCode:virtualKey,nativeVirtualKeyCode:virtualKey};
      await cmd('Input.dispatchKeyEvent',{...base,type:'keyDown',...(name==='Enter'?{text:'\r',unmodifiedText:'\r'}:{})});
      await cmd('Input.dispatchKeyEvent',{...base,type:'keyUp'});
    }
    async function focus(selector){invariant(await evalJs('(()=>{const e=document.querySelector('+JSON.stringify(selector)+');if(!e)return false;e.focus();return document.activeElement===e})()'),'Cannot focus '+selector);}
    async function click(selector){
      const pos=await evalJs('(()=>{const e=document.querySelector('+JSON.stringify(selector)+');if(!e)return null;e.scrollIntoView({block:"center"});const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()');
      invariant(pos,'Missing clickable element '+selector);
      await cmd('Input.dispatchMouseEvent',{type:'mouseMoved',...pos});
      invariant(await evalJs('document.elementFromPoint('+pos.x+','+pos.y+')?.closest('+JSON.stringify(selector)+')!==null'),'Download link is not hit-testable');
      await cmd('Input.dispatchMouseEvent',{type:'mousePressed',...pos,button:'left',buttons:1,clickCount:1});
      await cmd('Input.dispatchMouseEvent',{type:'mouseReleased',...pos,button:'left',buttons:0,clickCount:1});
    }
    const preview=path.join(ROOT,'commercial/offer-previews/index.html');
    await layouts(preview,'preview');await viewport(390);await navigate(preview);
    for(const category of ['Creator','Business','Developer','all']){
      const selector='[data-filter="'+category+'"]';await focus(selector);await key('Enter','Enter',13);
      await sleep(150);
      const expected=category==='all'?offers.length:offers.filter(o=>o.category===category).length;
      const data=await evalJs('({count:document.querySelectorAll("article:not([hidden])").length,status:document.querySelector("#count").textContent,pressed:document.querySelector('+JSON.stringify(selector)+').getAttribute("aria-pressed")})');
      check(rows,'preview keyboard filter '+category,data.count===expected&&data.status===expected+' previews'&&data.pressed==='true',data);
    }
    // The DOM order is generated from the exact offers JSON; locate the link by its path, not an assumed card index.
    for(const offer of offers){
      const targetPath=offer.delivery_path??offer.artifact_path;
      const expected=offer.delivery_sha256??offer.sha256, size=offer.delivery_bytes??offer.bytes;
      const local=path.resolve(ROOT,targetPath);invariant(local.startsWith(ROOT+path.sep),'Unsafe artifact path');
      const raw=await fs.readFile(local);invariant(sha(raw)===expected&&raw.length===size,'Pinned artifact mismatch '+offer.id);
      const uri=pathToFileURL(local).href;
      const linkIndex=await evalJs('Array.from(document.querySelectorAll("article a.download")).findIndex(a=>a.href==='+JSON.stringify(uri)+')');
      invariant(linkIndex>=0,'Absent download link '+offer.id);
      // Select exact href via the actual link attribute, normalized from the page.
      const href=await evalJs('document.querySelectorAll("article a.download")['+linkIndex+'].getAttribute("href")');
      const selector='article a.download[href='+JSON.stringify(href)+']';
      const from=client.events.length;const before=new Set(await fs.readdir(downloads));await click(selector);
      let began;
      for(let i=0;i<120;i++){
        const event=client.events.slice(from).find(e=>['Browser.downloadWillBegin','Page.downloadWillBegin'].includes(e.method)&&e.params.url===uri);
        if(event){began=event.params;break}await sleep(100);
      }
      invariant(began,'Missing actual Chrome download start event for '+offer.id);
      // Different Chrome releases route progress via Page or Browser events.
      // Accept only a newly created, complete file in the isolated download directory
      // with the exact expected bytes, after a real browser download-start event.
      let downloaded, progressEvent=false;
      for(let i=0;i<200;i++){
        const progress=client.events.slice(from).find(e=>['Browser.downloadProgress','Page.downloadProgress'].includes(e.method)&&e.params.guid===began.guid&&e.params.state==='completed');
        if(progress)progressEvent=true;
        for(const name of await fs.readdir(downloads)){
          if(before.has(name)||name.endsWith('.crdownload')||name.endsWith('.tmp'))continue;
          const bytes=await fs.readFile(path.join(downloads,name)).catch(()=>null);
          if(bytes&&bytes.length===size&&sha(bytes)===expected){downloaded=bytes;break;}
        }
        if(downloaded)break;await sleep(100);
      }
      invariant(downloaded,'No completed exact-byte browser download for '+offer.id);
      check(rows,'preview actual download '+offer.id,true,{sha256:sha(downloaded),bytes:downloaded.length,expected_sha256:expected,progress_event_observed:progressEvent});
    }
    check(rows,'preview no payment capture form',await evalJs('document.querySelectorAll("form,input[type=password],iframe").length')===0);
    // Export only the exact HTML member from each pinned ZIP via stdlib Python.
    const extractor='import hashlib,sys,zipfile; from pathlib import Path; p=Path(sys.argv[1]); assert hashlib.sha256(p.read_bytes()).hexdigest()==sys.argv[2]; z=zipfile.ZipFile(p); Path(sys.argv[3]).write_bytes(z.read("index.html"))';
    for(const oid of ['OP-092','OP-794']){
      const offer=offers.find(o=>o.id===oid);invariant(offer,'Absent pilot '+oid);
      const artifact=path.resolve(ROOT,offer.artifact_path);invariant(artifact.startsWith(ROOT+path.sep),'Unsafe product path');
      const p=path.join(temp,oid+'.html');
      const x=spawnSync('python3',['-c',extractor,artifact,offer.sha256,p],{encoding:'utf8',timeout:10000});
      invariant(x.status===0,'HTML extraction/hash failed '+oid);report.artifact_hashes[oid]=offer.sha256;
      await layouts(p,oid);await viewport(320);await navigate(p);
      if(oid==='OP-092'){
        for(const [link,fragment] of [['nav a[href="#features"]','#features'],['nav a[href="#preview"]','#preview'],['a.button','#preview']]){
          await focus(link);await key('Enter','Enter',13);await sleep(150);
          check(rows,oid+' keyboard navigation '+link,await evalJs('location.hash')===fragment);
        }
        check(rows,oid+' main heading and no payment form',await evalJs('document.querySelectorAll("h1").length===1 && !document.querySelector("form,iframe")'));
      } else{
        for(const [q,n,title] of [['',4,'Install'],['VERSION',1,'Troubleshoot'],[' input format ',1,'Troubleshoot'],['record actual',1,'Validate'],['nonexistent topic',0,null],['<img src=x onerror=alert(1)>',0,null],['',4,'Support']]){
          await focus('#query');await cmd('Input.dispatchKeyEvent',{type:'keyDown',key:'a',code:'KeyA',modifiers:2,windowsVirtualKeyCode:65});await cmd('Input.dispatchKeyEvent',{type:'keyUp',key:'a',code:'KeyA',modifiers:2,windowsVirtualKeyCode:65});await key('Backspace','Backspace',8);if(q)await cmd('Input.insertText',{text:q});
          const a=await evalJs('({query:document.querySelector("#query").value,count:document.querySelectorAll("#results article").length,status:document.querySelector("#count").textContent,heads:[...document.querySelectorAll("#results h2")].map(x=>x.textContent),injected:document.querySelectorAll("#results img,#results script").length})');
          check(rows,oid+' search '+JSON.stringify(q),a.query===q&&a.count===n&&a.status===n+' matching articles'&&(!title||a.heads.includes(title))&&a.injected===0,{expected:n,actual:a.count,query:a.query});
        }
        check(rows,oid+' labeled search and live status',await evalJs('document.querySelector("label[for=query]")!==null && document.querySelector("#count").getAttribute("aria-live")==="polite"'));
      }
    }
    const external=client.events.filter(e=>e.method==='Network.requestWillBeSent'&&/^https?:/.test(e.params.request.url));
    const exceptions=client.events.filter(e=>e.method==='Runtime.exceptionThrown');
    check(rows,'no page-originated external HTTP(S) requests',external.length===0,external.length);
    check(rows,'no uncaught JavaScript errors',exceptions.length===0,exceptions.length);
  } catch(e) {
    errors.push(e.message);
    check(rows,'native execution completed',false,e.message);
  } finally {
    if(client)client.close();
    if(child&&child.exitCode===null){child.kill();await Promise.race([new Promise(r=>child.once('exit',r)),sleep(2000)]);if(child.exitCode===null)child.kill('SIGKILL');}
    await fs.rm(temp,{recursive:true,force:true}).catch(()=>{});
  }
  report.summary={checks:rows.length,passed:rows.filter(r=>r.result==='PASS').length,failed:rows.filter(r=>r.result==='FAIL').length};
  report.execution_errors=errors;
  await fs.mkdir(path.dirname(output),{recursive:true});
  await fs.writeFile(output,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify(report.summary));
  for(const row of rows.filter(r=>r.result==='FAIL'))console.error(JSON.stringify(row));
  process.exitCode=report.summary.failed?1:0;
}
await main();
