const $=id=>document.getElementById(id), spec=JSON.parse($("spec").textContent);
const app=siteDesk(spec), codes=Object.keys(spec.forms);
function today(){
  const d=new Date();
  return [d.getFullYear(),String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-");
}
let file=app.blank(today()),active=codes[0],previous=null,editing=-1;
const form=()=>spec.forms[active];
const el=(tag,value="",cls="")=>{const x=document.createElement(tag);x.textContent=value;x.className=cls;return x};
function say(message){$("status").textContent=message;$("bottom").textContent=message}
function guard(fn){
  return async ev=>{try{await fn(ev)}catch(err){
    if($("editor").hidden)say(err.message);else $("error").textContent=err.message;
  }};
}
const on=(id,fn)=>{$(id).onclick=guard(fn)};
function idle(allowSettings=false){
  if(!$("editor").hidden)throw Error("Keep or cancel the open entry first.");
  if(!allowSettings&&($("ref").value!==file.ref||$("review").value!==file.review))
    throw Error("Apply the pending file settings first.");
}
function commit(next,message){
  app.verify(next);previous=file;file=next;render();say(message);
}
function replace(next,message){
  app.verify(next);idle();
  if((previous||file.hires.length||file.sample||codes.some(k=>file.sheets[k].length))&&
    !confirm("Replace this file? Save a JSON copy first if you need it."))return;
  file=next;previous=null;$("filter").value="all";render();say(message);
}
function edit(index,draft={}){
  idle();editing=index;
  const data=file.sheets[active][index]||draft;
  $("fields").replaceChildren();$("error").textContent="";say("");
  $("editTitle").textContent=index===-1?"Add entry":"Edit "+data.id;
  for(const [k,title,kind] of form().fields){
    const list=Array.isArray(kind),type=list?"select":kind.replace("?","");
    const optional=!list&&kind.endsWith("?");
    const label=el("label",title+(optional?" (optional)":""));
    const field=el(list?"select":type==="memo"?"textarea":"input");
    field.id="f-"+k;field.required=!optional;field.autocomplete="off";
    if(list)kind.forEach(s=>field.add(new Option(s,s)));
    else if(type==="date"){
      field.type="date";field.min="1900-01-01";field.max="2199-12-31";
    }else if(type==="count"||type==="units"){field.inputMode="numeric";field.maxLength=6}
    else if(type==="id")field.maxLength=20;
    else if(type==="memo")label.className="wide";
    if(data[k]!==undefined)field.value=data[k];
    label.append(field);$("fields").append(label);
  }
  $("editor").hidden=false;$("f-id").focus();
}
function pair(label,value,cls=""){
  const box=el("div","",cls);box.append(el("dt",label),el("dd",value===""?"—":String(value)));return box;
}
function card(x){
  const a=el("article"),top=el("div","","bar"),dl=el("dl");
  top.append(el("h3",x.r.id),el("span",x.state,x.soon?"tag due":"tag"));a.append(top);
  for(const [key,label,kind] of form().fields.slice(1)){
    dl.append(pair(label,x.r[key],String(kind).startsWith("memo")?"wide":""));
  }
  form().expected.slice(1).forEach((out,i)=>dl.append(pair(out,x.values[i+1],"out")));
  const actions=el("div","","buttons"),editRow=el("button","Edit","edit"),remove=el("button","Remove","remove");
  editRow.setAttribute("aria-label","Edit "+x.r.id);remove.setAttribute("aria-label","Remove "+x.r.id);
  editRow.onclick=guard(()=>edit(x.index));
  remove.onclick=guard(()=>{
    idle();
    if(confirm("Remove "+x.r.id+"? Related entries keep their references."))commit(app.change(file,active,x.index,null),"Entry removed.");
  });
  actions.append(editRow,remove);a.append(dl,actions);return a;
}
function render(){
  $("editor").hidden=true;
  $("ref").value=file.ref;$("review").value=file.review;
  $("undo").disabled=previous===null;
  $("diaryBtn").hidden=active!=="OP-196";$("hireBtn").hidden=active!=="OP-201";
  $("clearHire").hidden=active!=="OP-201"||!file.hires.length;
  const data=app.report(file,active),due=$("filter").value==="due",lines=data.lines.filter(x=>!due||x.soon);
  const titles={stamp:(file.sample?"Example   /   ":"")+file.ref+"   /   "+file.review+"   /   "+active,
    title:form().title,intro:form().intro,hint:form().hint,bounds:form().boundary,
    check:"Practice check for 15 February 2027. "+form().check,
    count:(due?"Due list":"All records")+" · "+lines.length+" of "+data.lines.length};
  for(const [key,value] of Object.entries(titles))$(key).textContent=value;
  for(const tab of $("tabs").children)tab.setAttribute("aria-pressed",String(tab.dataset.code===active));
  $("metrics").replaceChildren(...data.metrics.map(([a,b])=>pair(a,b)));
  $("links").replaceChildren(...data.notices.map(s=>el("p",s)));
  $("records").replaceChildren(...lines.map(card));
  if(!lines.length)$("records").append(el("p",due?"No entries match the filter.":"Choose Add entry or Try example.","small"));
  $("export").disabled=!lines.length;
}
for(const code of codes){
  const b=el("button",spec.forms[code].short);
  b.id="tab-"+code;b.dataset.code=code;
  b.onclick=guard(()=>{idle();active=code;$("filter").value="all";render();say("")});$("tabs").append(b);
}
$("tabs").hidden=codes.length===1;
on("demo",()=>replace(spec.example,"Fictional data. Choose New file before entering your own records."));
on("new",()=>replace(app.blank(today()),"New blank file."));
on("add",()=>edit(-1));
on("cancel",()=>{$("editor").hidden=true;$("add").focus()});
on("undo",()=>{idle();if(previous){file=previous;previous=null;render();say("Change undone.")}});
on("clearHire",()=>{idle();commit({...file,hires:[]},"Hire snapshot cleared.")});
on("set",()=>{
  idle(true);commit({...file,ref:$("ref").value.trim(),review:$("review").value},"File settings applied.");
});
$("filter").onchange=guard(()=>{
  try{idle()}catch(err){$("filter").value=$("filter").value==="due"?"all":"due";throw err}
  render();say("");
});
$("editor").onsubmit=guard(ev=>{
  ev.preventDefault();
  if($("ref").value!==file.ref||$("review").value!==file.review)throw Error("Restore the file settings below before keeping this entry.");
  const r=Object.fromEntries(form().fields.map(([k])=>[k,$("f-"+k).value.trim()]));
  const next=app.change(file,active,editing,r);
  $("filter").value="all";commit(next,"Entry kept. Save JSON before closing.");$("add").focus();
});
function download(name,data,mime){
  const url=URL.createObjectURL(new Blob([data],{type:mime})),link=el("a");
  link.href=url;link.download=name;document.body.append(link);link.click();link.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);say("Prepared "+name+". Check your downloads.");
}
on("save",()=>{idle();download("SiteDesk-"+file.ref+".json",JSON.stringify(file,null,2),"application/json")});
on("export",()=>{idle();download(active+"-"+file.ref+".csv","\uFEFF"+app.csv(file,active,$("filter").value==="due"),"text/csv;charset=utf-8")});
on("print",()=>{idle();window.print()});
for(const key of ["open","diary","hire"]){
  $(key).onchange=guard(async e=>{
    const f=e.target.files[0];e.target.value="";if(!f)return;
    idle();const before=file,tab=active;
    if(f.size>({open:2097152,diary:100000,hire:524288})[key])throw Error("File exceeds the import limit.");
    const text=await f.text();idle();
    if(file!==before||tab!==active)throw Error("The view changed. Try loading the file again.");
    if(key==="open"){
      let doc;try{doc=JSON.parse(text)}catch{throw Error("Choose a Site Desk JSON file.")}
      replace(doc,"File opened.");
    }else if(key==="diary"){
      edit(-1,app.diary(text));say("Check the diary draft and add a report reference, owner and due date.");
    }else{
      const next=app.hire(file,text);
      if(!file.hires.length||confirm("Replace the entire existing hire snapshot with "+next.hires.length+" issued or returned records?"))
        commit(next,next.hires.length+" issued or returned hire records imported. Reload after changes to the hire board.");
    }
  });
}
async function api(suffix="",body=null){
  const res=await fetch("/api/snapshots"+suffix,body?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}:{});
  if(!res.ok)throw Error("Archive error "+res.status+". Save JSON to keep a local copy.");
  return res.json();
}
async function versions(){
  const rows=await api();
  $("versions").replaceChildren(...rows.map(x=>new Option("#"+x.id+" · "+x.ref+" · "+x.date+(x.sample?" · Example":""),x.id)));
  $("restore").disabled=!rows.length;$("archive").hidden=false;
}
if(location.protocol==="http:"&&location.hostname==="127.0.0.1"){
  versions().catch(()=>say("No local archive. You can still save JSON."));
  on("store",async()=>{idle();const result=await api("",file);await versions();say("Snapshot #"+result.id+" saved.")});
  on("restore",async()=>{idle();replace(await api("/"+$("versions").value),"Snapshot opened.")});
}
render();
