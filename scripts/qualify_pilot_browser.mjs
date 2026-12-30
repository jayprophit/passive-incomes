// Actual local-pilot interactions through Chrome DevTools Protocol; Node 22+.
// No third-party packages, no page injection/modification, no customer data or external requests.
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import {startChrome, sleep, invariant} from './chrome_driver.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const outputIndex = process.argv.indexOf('--output');
if (outputIndex < 0 || !process.argv[outputIndex + 1]) throw Error('Use --output <report>');
const output = path.resolve(process.argv[outputIndex + 1]);
const sha = b => createHash('sha256').update(b).digest('hex');
const check = (rows, name, good, detail = null) => rows.push({check:name, result:good ? 'PASS' : 'FAIL', detail});
async function main() {
  const rows = [], errors = [];
  const rawOffers = await fs.readFile(path.join(ROOT,'commercial/offer-previews/offers.json'));
  const rawPreview = await fs.readFile(path.join(ROOT,'commercial/offer-previews/index.html'));
  const offers = JSON.parse(rawOffers);
  invariant(Array.isArray(offers)&&offers.length===new Set(offers.map(o=>o.id)).size,'Duplicate offer IDs');
  const report = {scope:'Actual native Chromium DevTools browser navigation, responsiveness, input, filters, exact downloads. No commercial release, real payment, complete accessibility, full visual, mobile OS or independent acceptance.',
    engine:null, offers_sha256:sha(rawOffers),preview_sha256:sha(rawPreview),artifact_hashes:{},results:rows};
  const temp = await fs.mkdtemp(path.join(os.tmpdir(),'pilot-browser-'));
  let browser;
  try {
    browser=await startChrome(temp);
    const {client,cmd,downloads,evalJs,waitFor,viewport,click,key,focus}=browser;
    report.engine=browser.version;
    async function navigate(p){
      const url=pathToFileURL(p).href;
      const r=await cmd('Page.navigate',{url});
      if(r.errorText)throw Error('Navigation error '+r.errorText);
      await waitFor(async()=>await evalJs('location.href')===url&&await evalJs('document.readyState')==='complete','navigation');
      await cmd('Page.bringToFront');
      await waitFor(async()=>await evalJs('document.hasFocus()'),'page focus');
    }
    async function layouts(p,name){
      for(const width of [320,390,768,1280]){
        await viewport(width); await navigate(p);
        const dims=await evalJs('({viewport:document.documentElement.clientWidth,width:document.documentElement.scrollWidth,innerWidth})');
        check(rows,name+' no horizontal overflow '+width+'px',dims.innerWidth===width&&dims.width<=dims.viewport+1,dims);
      }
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
    if(browser)await browser.close();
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
