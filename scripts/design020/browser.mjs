// Run both modes of the downloaded Cue Desk app, with real file transfers and loopback storage.
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import {spawn,execFileSync} from 'node:child_process';
import {startChrome,invariant} from '../chrome_driver.mjs';

const output=process.argv[2];
invariant(output,'Supply a report path');
const root=path.resolve(import.meta.dirname,'../..');
const temp=await fs.mkdtemp(path.join(os.tmpdir(),'cue-desk-'));
const report={scope:'Desktop Chrome viewport and interaction tests. Physical device testing remains open.',modes:[]};
let browser,server;

try {
  const source=path.join(root,'products/OP-456/OP-456_Cue_Desk.zip');
  report.sha256=createHash('sha256').update(await fs.readFile(source)).digest('hex');
  const folder=path.join(temp,'app');
  execFileSync('python3',['-m','zipfile','-e',source,folder]);
  browser=await startChrome(temp,true);
  report.chrome=browser.version;
  const {client,cmd,evalJs,click,viewport,waitFor,downloads}=browser;
  server=spawn('python3',['server.py','--port','0','--db',path.join(temp,'trial.db')],{cwd:folder,stdio:['ignore','pipe','inherit']});
  let address='';
  server.stdout.on('data',chunk=>{address+=chunk});
  await waitFor(()=>/^http:\/\/127\.0\.0\.1:\d+$/.test(address.trim()),'local server');
  async function download(kind){
    const start=client.events.length;
    await click('#'+kind);
    const event=await client.waitEvent('Browser.downloadWillBegin',start,e=>e.params.suggestedFilename==='shot-list.'+kind);
    const file=path.join(downloads,event.guid);
    await waitFor(async()=>(await fs.stat(file)).size>0,'download '+kind);
    return file;
  }
  const until=(expression,label)=>waitFor(()=>evalJs(expression),label);
  for(const [mode,url] of [['Browser storage',pathToFileURL(path.join(folder,'standalone.html')).href],
                          ['Local SQLite',address.trim()+'/']]){
    const row={mode,widths:[],checks:[]};
    report.modes.push(row);
    const nav=await cmd('Page.navigate',{url});
    invariant(!nav.errorText,nav.errorText);
    await until('location.href==='+JSON.stringify(url)+' && document.readyState==="complete" && document.getElementById("mode")?.textContent==='+JSON.stringify(mode),'load '+mode);
    await until('document.getElementById("runtime").textContent==="00:00:19:00" && document.querySelectorAll("article").length===6','six shots');
    for(const width of [360,768,1366]){
      await viewport(width);
      invariant(await evalJs('document.documentElement.scrollWidth<=document.documentElement.clientWidth+1'),'Overflow at '+width);
      invariant(await evalJs('document.querySelector("#track i").getBoundingClientRect().width>0'),'Missing duration bar');
      row.widths.push(width);
    }
    await viewport(360);
    await click('#add');
    await click('article:last-child .order button:first-of-type');
    await click('article:nth-child(6) [name=done]');
    await until('document.getElementById("progress").textContent==="1 / 7" && document.getElementById("runtime").textContent==="00:00:21:00"','edit and reorder');
    row.checks.push('add, move, mark filmed and recalculate');
    await click('#save');
    await until('document.querySelectorAll("#archive li").length===1 && document.getElementById("status").textContent==="Version saved locally."','version save');
    const json=await download('json');
    const project=JSON.parse(await fs.readFile(json,'utf8'));
    invariant(project.shots.length===7&&project.shots[5].title==='New shot'&&project.shots[5].done,'Wrong exported project');
    const csv=await fs.readFile(await download('csv'),'utf8');
    invariant(csv.includes('"New shot"')&&csv.includes('"Yes"')&&csv.includes('"00:00:16:12"'),'Wrong CSV timecode');
    row.checks.push('download and read JSON and CSV');
    await click('#new');
    const doc=await cmd('DOM.getDocument');
    const {nodeId}=await cmd('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'#file'});
    await cmd('DOM.setFileInputFiles',{nodeId,files:[json]});
    await until('document.getElementById("progress").textContent==="1 / 7"','JSON import');
    row.checks.push('import downloaded project');
    await click('#sample');
    await click('#archive button:first-of-type');
    await until('document.getElementById("progress").textContent==="1 / 7"','load archived version');
    const start=client.events.length;
    const pending=click('#archive button:last-of-type');
    await client.waitEvent('Page.javascriptDialogOpening',start);
    await cmd('Page.handleJavaScriptDialog',{accept:true});
    await pending;
    await until('document.querySelectorAll("#archive li").length===0','delete saved version');
    row.checks.push('save, restore and delete version');
  }
  invariant(!client.events.some(e=>e.method==='Runtime.exceptionThrown'),'Uncaught browser exception');
  invariant(!client.events.some(e=>e.method==='Network.requestWillBeSent'&&/^https?:/.test(e.params.request.url)&&!e.params.request.url.startsWith(address.trim()+'/')),'Unexpected external request');
  report.result='PASS';
} catch(error) {
  report.result='FAIL';
  report.error=error.message;
  process.exitCode=1;
} finally {
  if(server)server.kill();
  if(browser)await browser.close();
  await fs.rm(temp,{recursive:true,force:true});
  await fs.writeFile(output,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify(report));
}
