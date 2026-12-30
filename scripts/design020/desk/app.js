"use strict";
const rates = [24, 25, 30, 50, 60];

function checkedText(value, length, required=true) {
  if (typeof value !== "string" || (required && !value.trim()) || [...value.trim()].length > length ||
      /[\x00-\x09\x0b-\x1f\uD800-\uDFFF]/u.test(value.trim())) throw Error("Check the text fields and their lengths.");
  return value.trim();
}
function hasKeys(obj, names) {
  const required=names.split("|");
  return !!obj && typeof obj === "object" && !Array.isArray(obj) &&
    Object.keys(obj).length===required.length && required.every(key=>Object.hasOwn(obj,key));
}
function timecode(n, fps) {
  const secs = Math.floor(n / fps);
  return [Math.floor(secs/3600), Math.floor(secs/60)%60, secs%60, n%fps]
    .map(x=>String(x).padStart(2,"0")).join(":");
}
function plan(data) {
  if (!hasKeys(data,"fps|shots|title") || !rates.includes(data.fps) ||
      !Array.isArray(data.shots) || !data.shots.length || data.shots.length > 120)
    throw Error("Choose a valid project with 1 to 120 shots.");
  let frames=0, done=0;
  const starts=[];
  const shots=data.shots.map((shot,index)=>{
    if (!hasKeys(shot,"camera|cue|done|frames|note|title") || typeof shot.done !== "boolean" ||
        !Number.isInteger(shot.frames) || shot.frames < 1 || shot.frames > 216000)
      throw Error("Shot "+(index+1)+" needs 1 to 216000 whole frames.");
    starts.push(timecode(frames,data.fps));
    frames+=shot.frames;
    if (shot.done) done++;
    return {title:checkedText(shot.title,80), camera:checkedText(shot.camera,40), frames:shot.frames,
            cue:checkedText(shot.cue,80,false), note:checkedText(shot.note,360,false), done:shot.done};
  });
  return {project:{title:checkedText(data.title,80),fps:data.fps,shots},
          frames,starts,done,runtime:timecode(frames,data.fps)};
}
function csv(result) {
  const cell=x=>{
    let s=String(x);
    if (/^[\s\uFEFF]*[=+@-]/.test(s)) s="'"+s;
    return '"'+s.replaceAll('"','""')+'"';
  };
  const rows=[["Project","FPS","Shot","Start","Frames","Title","Camera","Cue","Direction","Filmed"]];
  result.project.shots.forEach((s,i)=>rows.push([result.project.title,result.project.fps,i+1,
    result.starts[i],s.frames,s.title,s.camera,s.cue,s.note,s.done?"Yes":"No"]));
  return rows.map(row=>row.map(cell).join(",")).join("\r\n")+"\r\n";
}
if (typeof module!=="undefined") module.exports={plan,csv,timecode};

if (typeof document!=="undefined") {
  const byId=id=>document.getElementById(id);
  const status=message=>{byId("status").textContent=message};
  const archiveKey="cue-desk-v1";
  const fileMode=location.protocol==="file:";
  const clone=x=>JSON.parse(JSON.stringify(x));
  const emptyShot=()=>({title:"New shot",camera:"Wide",frames:48,note:"",cue:"",done:false});
  let project, dirty=false, generation=0;
  function update() {
    const track=byId("track");
    track.replaceChildren();
    let valid=true;
    try {
      const r=plan(project);
      byId("runtime").textContent=r.runtime;
      byId("progress").textContent=r.done+" / "+r.project.shots.length;
      [...byId("shots").children].forEach((card,i)=>{
        const shot=r.project.shots[i];
        card.querySelector("b").textContent="Shot "+(i+1)+"  ·  "+r.starts[i];
        card.classList.toggle("finished",shot.done);
        const bar=document.createElement("i");
        bar.className=shot.done?"ok":"";
        bar.style.flexGrow=String(shot.frames);
        track.append(bar);
      });
      status(dirty?"Unsaved changes":"");
    } catch(error) {
      valid=false;
      byId("runtime").textContent=byId("progress").textContent="—";
      [...byId("shots").children].forEach((card,i)=>card.querySelector("b").textContent="Shot "+(i+1));
      status(error.message);
    }
    for (const id of ["save","csv","json","print"]) byId(id).disabled=!valid;
    byId("add").disabled=project.shots.length>=120;
  }
  function edited(){dirty=true; generation++; update()}
  function button(label, action, disabled=false) {
    const b=document.createElement("button");
    b.textContent=label; b.type="button"; b.disabled=disabled; b.onclick=action;
    return b;
  }
  function field(shot,key,name,max,type="text") {
    const label=document.createElement("label");
    const el=document.createElement(type==="multiline"?"textarea":"input");
    if (type!=="multiline") el.type=type;
    el.name=key;
    if (type==="checkbox") el.checked=shot[key];
    else {
      el.value=shot[key];
      if (type==="number") {el.min=1; el.max=max; el.step=1}
      else el.maxLength=max;
      el.required=key!=="cue" && key!=="note";
    }
    el.addEventListener("input",()=>{
      shot[key]=type==="checkbox"?el.checked:type==="number"?el.valueAsNumber:el.value;
      edited();
    });
    if (type==="checkbox") label.append(el,name);
    else label.append(name,el);
    return label;
  }
  function rows(focusIndex) {
    const list=byId("shots");
    list.replaceChildren();
    project.shots.forEach((s,i)=>{
      const card=document.createElement("article");
      const order=document.createElement("div"), details=document.createElement("div");
      order.className="order"; details.className="details";
      function move(to) {
        project.shots.splice(to,0,...project.shots.splice(i,1));
        rows(to); edited();
      }
      order.append(document.createElement("b"),field(s,"done","Filmed",0,"checkbox"),
        button("Up",()=>move(i-1),i===0),button("Down",()=>move(i+1),i===project.shots.length-1),
        button("Remove",()=>{
          if (!confirm("Remove shot "+(i+1)+"?")) return;
          project.shots.splice(i,1); rows(Math.max(0,i-1)); edited();
        },project.shots.length===1));
      details.append(field(s,"title","Shot title",80),field(s,"camera","Camera",40),
        field(s,"frames","Frames",216000,"number"),field(s,"cue","Sound cue",80),
        field(s,"note","Action and direction",360,"multiline"));
      card.append(order,details); list.append(card);
    });
    if (focusIndex!==undefined) list.children[focusIndex].querySelector('[name=title]').focus();
  }
  function open(value) {
    const next=plan(value).project;
    if (dirty && !confirm("Replace unsaved changes in this tab?")) return;
    project=next; dirty=false; generation++;
    byId("title").value=project.title; byId("fps").value=project.fps;
    rows(); update();
  }
  function download(filename,type,data) {
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob([data],{type})); a.download=filename;
    a.click(); setTimeout(()=>URL.revokeObjectURL(a.href),2000);
  }
  function versions(){return JSON.parse(localStorage.getItem(archiveKey)||"[]")}
  async function request(url,method="GET",data) {
    const response=await fetch(url,{method,headers:data?{"Content-Type":"application/json"}:{},
      body:data?JSON.stringify(data):undefined});
    const body=await response.json();
    if (!response.ok) throw Error(body.error || "Archive request failed.");
    return body;
  }
  async function list() {
    const saved=fileMode?versions():await request("/api/versions");
    const archive=byId("archive");
    archive.replaceChildren();
    saved.forEach(row=>{
      const li=document.createElement("li"), label=document.createElement("span");
      label.textContent=row.title+" · "+row.id.slice(0,6);
      li.append(label,button("Load",async()=>{
        try {open(fileMode?row.project:(await request("/api/versions/"+row.id)).project)}
        catch(e){status(e.message)}
      }),button("Delete",async()=>{
        if (!confirm("Delete this saved version?")) return;
        try {
          if (fileMode) localStorage.setItem(archiveKey,JSON.stringify(versions().filter(x=>x.id!==row.id)));
          else await request("/api/versions/"+row.id,"DELETE");
          await list(); status("Deleted version.");
        } catch(e){status(e.message)}
      }));
      archive.append(li);
    });
  }
  byId("save").onclick=async()=>{
    const version=generation;
    try {
      const p=plan(project).project;
      if (fileMode) {
        const saved=versions();
        if (saved.length>=100) throw Error("Archive full. Delete a version first.");
        const id=Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,"0")).join("");
        saved.unshift({id,title:p.title,project:p});
        localStorage.setItem(archiveKey,JSON.stringify(saved));
      } else await request("/api/versions","POST",p);
      await list();
      if (generation===version) {dirty=false; status("Version saved locally.")}
    } catch(e){status(e.message+" Export JSON for a portable copy.")}
  };
  byId("title").oninput=e=>{project.title=e.target.value; edited()};
  byId("fps").onchange=e=>{project.fps=Number(e.target.value); edited()};
  byId("new").onclick=()=>open({title:"Untitled",fps:24,shots:[emptyShot()]});
  byId("sample").onclick=()=>open(clone(SAMPLE));
  byId("add").onclick=()=>{project.shots.push(emptyShot()); rows(project.shots.length-1); edited()};
  byId("json").onclick=()=>download("shot-list.json","application/json",JSON.stringify(plan(project).project,null,2));
  byId("csv").onclick=()=>download("shot-list.csv","text/csv;charset=utf-8",csv(plan(project)));
  byId("import").onclick=()=>byId("file").click();
  byId("file").onchange=async e=>{
    const selected=e.target.files[0];
    if (!selected) return;
    try {
      if (selected.size>512*1024) throw Error("Choose a project under 512 KiB.");
      open(JSON.parse(await selected.text()));
    } catch(error){status("Import failed. "+error.message)}
    finally {e.target.value=""}
  };
  byId("print").onclick=()=>window.print();
  window.addEventListener("beforeprint",()=>{
    for (const el of document.querySelectorAll('input:not([type=checkbox]):not([type=file]), textarea, select')){
      const text=document.createElement("span");
      text.className="print-value";text.textContent=el.value;
      el.after(text);
    }
  });
  window.addEventListener("afterprint",()=>document.querySelectorAll(".print-value").forEach(x=>x.remove()));
  byId("mode").textContent=fileMode?"Browser storage":"Local SQLite";
  open(SAMPLE);
  list().catch(()=>status("Archive unavailable. Export JSON to keep a copy."));
}
