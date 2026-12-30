// Chrome driver shared by the local storefront and production-tool checks. Node 22+.
import fs from 'node:fs/promises';
import path from 'node:path';
import {spawn,spawnSync} from 'node:child_process';

export const sleep = ms => new Promise(r => setTimeout(r, ms));
export const invariant = (good, message) => { if (!good) throw Error(message); };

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


export async function startChrome(temp,allowLoopback=false) {
  let child, client;
  async function close() {
    if(client)client.close();
    if(child&&child.exitCode===null){
      child.kill();
      await Promise.race([new Promise(r=>child.once('exit',r)),sleep(2000)]);
      if(child.exitCode===null)child.kill('SIGKILL');
    }
  }
  try {
    const {exe,version} = chromeExecutable();
    const profile=path.join(temp,'profile'), downloads=path.join(temp,'downloads');
    await fs.mkdir(profile); await fs.mkdir(downloads);
    child=spawn(exe,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-background-networking',
      '--disable-sync','--no-first-run','--no-default-browser-check','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',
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
    if(!allowLoopback) await cmd('Network.setBlockedURLs',{urls:['http://*','https://*']});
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
    async function viewport(width){
      await cmd('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
      await waitFor(async()=>await evalJs('innerWidth')===width,'viewport '+width);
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
      invariant(await evalJs('document.elementFromPoint('+pos.x+','+pos.y+')?.closest('+JSON.stringify(selector)+')!==null'),'Control is not hit-testable');
      await cmd('Input.dispatchMouseEvent',{type:'mousePressed',...pos,button:'left',buttons:1,clickCount:1});
      await cmd('Input.dispatchMouseEvent',{type:'mouseReleased',...pos,button:'left',buttons:0,clickCount:1});
    }
    return {version,client,cmd,downloads,evalJs,waitFor,viewport,click,key,focus,close};
  } catch(error) {
    await close();
    throw error;
  }
}
