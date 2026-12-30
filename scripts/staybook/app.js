const $=id=>document.getElementById(id);
const config=JSON.parse($("spec").textContent);
const codes=Object.keys(config.forms), model=stayModel(config);
let active=codes[0], book=model.fresh(), previous=null, editing=-1, touched=false;
const form=()=>config.forms[active];
function put(target,text){$(target).textContent=text}
function inform(text){
  put("notice",text); put("feedback",text);
}
function guard(fn){
  return async event=>{try{await fn(event)}catch(err){
    if(!$("editor").hidden)put("error",err.message);
    else inform(err.message);
  }};
}
function on(id,fn){$(id).onclick=guard(fn)}
function el(tag,text,cls){
  const n=document.createElement(tag); if(text!==undefined)n.textContent=text;
  if(cls)n.className=cls; return n;
}
function btn(text,fn,cls){
  const n=el("button",text,cls);n.type="button";n.onclick=guard(fn);return n;
}
function pair(title,value,cls){
  const div=el("div",undefined,cls);
  div.append(el("dt",title),el("dd",value===""?"—":value));return div;
}
function idle(settings=false){
  if(!$("editor").hidden)throw Error("Keep or cancel the open entry first.");
  if(!settings&&($("unit").value!==book.ref||$("currency").value!==book.currency))
    throw Error("Apply the file settings first, or restore the values shown at the top.");
}
function download(name,raw,type){
  const url=URL.createObjectURL(new Blob([raw],{type})), a=el("a");
  a.href=url;a.download=name;document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);
}
function replaceBook(doc,why){
  model.verify(doc);
  idle();
  if((touched||Object.values(book.sheets).some(a=>a.length))&&
    !window.confirm("Replace all sheets in this tab? Save a JSON file first if you need a copy."))return;
  book=doc;previous=null;touched=false;paint();inform(why);
}
function update(doc,why){
  model.verify(doc);
  previous=book;book=doc;touched=true;paint();inform(why);
}
function edit(index){
  idle();editing=index;
  const fields=$("fields"), row=book.sheets[active][index];
  fields.replaceChildren();put("error","");inform("");
  put("edit-title",index===-1?"Add entry":"Edit "+row.id);
  for(const [k,title,kind] of form().fields){
    const label=el("label",title+(typeof kind==="string"&&kind.endsWith("?")?" (optional)":""));
    const choices=Array.isArray(kind),type=choices?"select":kind.replace("?","");
    const input=el(choices?"select":type==="text"?"textarea":"input");
    input.id="f-"+k;input.name=k;input.autocomplete="off";
    input.required=choices||!kind.endsWith("?");
    if(choices)kind.forEach(v=>input.add(new Option(v,v)));
    else if(type==="date"||type==="time"){
      input.type=type;
      if(type==="date"){input.min="1900-01-01";input.max="2199-12-31";}
    }else if(type==="amount"||type==="rate"){
      input.inputMode="decimal";input.placeholder="0.00";input.maxLength=type==="rate"?9:13;
      label.firstChild.data+=" ("+book.currency+")";
    }else if(type==="count"){input.inputMode="numeric";input.maxLength=3}
    else input.maxLength=type==="id"?20:type==="short"?48:160;
    if(row)input.value=row[k];
    label.append(input);fields.append(label);
  }
  $("editor").hidden=false;$("f-id").focus();
}
function card(line){
  const index=book.sheets[active].indexOf(line.row), box=el("article"), dl=el("dl");
  for(const [key,label,type] of form().fields){
    const wide=typeof type==="string"&&type.startsWith("text");
    dl.append(pair(label,line.row[key],wide?"wide":""));
  }
  form().outputs.forEach((title,i)=>dl.append(pair(title,line.out[i],title==="Calculation"?"out wide":"out")));
  const actions=el("div",undefined,"row");
  actions.append(btn("Edit",()=>edit(index),"edit"),
    btn("Remove",()=>{
      idle();
      const doc=model.change(book,active,index,null);
      if(confirm("Remove "+line.row.id+" from this sheet?"))update(doc,"Entry removed. Undo is available.");
    },"danger remove"));
  if(active==="OP-212"&&codes.includes("OP-216")){
    const exists=book.sheets["OP-216"].some(r=>r.id.toUpperCase()===line.row.id.toUpperCase());
    actions.append(btn(exists?"Check statement":"Copy to statement",()=>{
      idle();
      if(exists){active="OP-216";paint();inform("Compare entry "+line.row.id+" with the stay. Changes do not synchronise automatically.");return}
      const doc=model.transfer(book,index);active="OP-216";
      update(doc,"One charge copied. This is a snapshot. Review the statement if the stay changes.");
    },"transfer"));
  }
  for(const button of actions.children)button.setAttribute("aria-label",button.textContent+" · "+line.row.id);
  box.append(dl,actions);return box;
}
function paint(){
  const sheet=form(),r=model.report(book,active);
  $("editor").hidden=true;$("unit").value=book.ref;$("currency").value=book.currency;
  $("currency").disabled=Boolean(book.sheets["OP-212"]?.length||book.sheets["OP-216"]?.length);
  const billing=codes.includes("OP-212")||codes.includes("OP-216");
  $("currency").parentElement.hidden=!billing;$("moneyHelp").hidden=!billing;
  $("undo").disabled=previous===null;$("export").disabled=!r.lines.length;
  $("badge").hidden=!book.sample;put("kicker",active+"   /   "+book.ref+(billing?"   /   "+book.currency:""));
  put("title",sheet.name);put("lead",sheet.lead);
  put("count",r.lines.length+" "+(r.lines.length===1?"entry":"entries"));
  $("metrics").replaceChildren(...r.metrics.map(([k,v])=>pair(k,String(v))));
  const info=["OP-212","OP-216"].includes(active)?model.differences(book):r.details;
  put("detail",info.join("   /   "));
  put("stamp",touched?"Changes are in this tab. Save a new JSON copy before closing.":book.sample?"Practice data stays labelled on export. Use New file for your own records.":"");
  put("guide",sheet.guide);put("exampleHint","Practice check. "+sheet.check);
  put("boundary",sheet.boundary+(codes.length>1&&["OP-212","OP-216"].includes(active)?
    " A copied charge is a separate entry. Reconcile it if the source changes.":""));
  put("scope",codes.length>1?"Save JSON includes all five sheets. CSV and print include only the selected sheet.":
    "Save JSON to resume in this edition. The CSV is for viewing or analysis.");
  for(const tab of $("tabs").children)tab.setAttribute("aria-pressed",String(tab.dataset.code===active));
  $("records").replaceChildren(...r.lines.map(card));
  if(!r.lines.length)$("records").append(el("section","Start with Add entry or use the practice file to see a worked example."));
}
for(const code of codes){
  const tab=btn(config.forms[code].short,()=>{idle();active=code;paint();inform("")});
  tab.id="tab-"+code;tab.dataset.code=code;$("tabs").append(tab);
}
$("tabs").hidden=codes.length===1;
config.currencies.forEach(c=>$("currency").add(new Option(c,c)));
on("add",()=>edit(-1));
on("cancel",()=>{$("editor").hidden=true;$("add").focus()});
$("editor").onsubmit=guard(event=>{
  event.preventDefault();
  const row=Object.fromEntries(form().fields.map(([k])=>[k,$("f-"+k).value.trim()]));
  const doc=model.change(book,active,editing,row);
  update(doc,"Entry kept. Save JSON to keep a portable copy.");$("add").focus();
});
on("demo",()=>replaceBook(model.fresh(true),"Invented example loaded. "+form().check));
on("new",()=>replaceBook(model.fresh(),"New blank file."));
on("settings",()=>{
  idle(true);
  if($("currency").disabled&&$("currency").value!==book.currency)throw Error("Currency is locked.");
  update({...book,ref:$("unit").value.trim(),currency:$("currency").value},"File settings updated.");
});
on("undo",()=>{idle();if(previous){book=previous;previous=null;touched=true;paint();inform("Last change undone.")}});
on("save",()=>{
  idle();download("Staybook-"+book.ref+".json",JSON.stringify(book,null,2),"application/json");
  inform("Project file prepared. Check your downloads before leaving.");
});
$("open").onchange=guard(async ev=>{
  const f=ev.target.files[0];ev.target.value="";if(!f)return;
  idle();
  if(f.size>2097152)throw Error("Choose a project no larger than 2 MB.");
  let doc;
  try{doc=JSON.parse(await f.text())}catch{throw Error("Choose a valid Staybook JSON file.")}
  replaceBook(doc,"Project loaded.");
});
on("export",()=>{idle();download(active+"-"+book.ref+".csv","\uFEFF"+model.csv(book,active),"text/csv;charset=utf-8");inform("Sheet prepared for download.")});
on("print",()=>{idle();window.print()});
async function api(suffix="",doc=null){
  const options=doc?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(doc)}:{};
  const res=await fetch("/api/snapshots"+suffix,options);
  if(!res.ok)throw Error("Archive request failed ("+res.status+"). Save JSON to keep a copy.");
  return res.json();
}
async function versions(){
  const result=await api();
  $("versions").replaceChildren(...result.map(r=>new Option("#"+r.id+" · "+r.ref+" · "+r.date+(r.sample?" · Practice":""),r.id)));
  $("restore").disabled=!result.length;$("local").hidden=false;
}
if(location.protocol==="http:"&&location.hostname==="127.0.0.1"){
  versions().catch(()=>inform("Archive unavailable. Save a JSON file instead."));
  on("store",async()=>{idle();const result=await api("",book);await versions();inform("Snapshot #"+result.id+" saved.")});
  on("restore",async()=>{idle();replaceBook(await api("/"+$("versions").value),"Snapshot opened.")});
}
paint();
