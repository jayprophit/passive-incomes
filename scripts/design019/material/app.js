"use strict";
function integer(x,name,lo,hi){if(!Number.isInteger(x)||x<lo||x>hi)throw Error(name+" must be "+lo+"–"+hi);return x}
function label(x){if(typeof x!=="string"||x.trim().length<1||x.trim().length>80)throw Error("Enter a label (1–80 characters)");return x.trim()}
function keys(x,k){return x&&typeof x==="object"&&!Array.isArray(x)&&Object.keys(x).sort().join(",")===k.split(",").sort().join(",")}
function calculate(data){
 if(!keys(data,"name,waste_pct,pack_coverage_mm2,areas"))throw Error("Expected estimate fields");
 const name=label(data.name),waste=integer(data.waste_pct,"Waste %",0,50),pack=integer(data.pack_coverage_mm2,"Pack coverage (mm²)",1,10000000000);
 if(!Array.isArray(data.areas)||data.areas.length<1||data.areas.length>50)throw Error("Use 1–50 area groups");
 const areas=data.areas.map(r=>{if(!keys(r,"label,length_mm,width_mm,quantity,deduction_mm2"))throw Error("Expected area fields");
 const l=integer(r.length_mm,"Length",1,100000),w=integer(r.width_mm,"Width",1,100000),q=integer(r.quantity,"Quantity",1,50),d=integer(r.deduction_mm2,"Deduction",0,l*w);
 return {...r,label:label(r.label),net_mm2:(l*w-d)*q}});
 const net=areas.reduce((a,r)=>a+r.net_mm2,0),scaled=net*(100+waste),denom=100*pack,packs=Math.floor((scaled+denom-1)/denom);
 return {name,waste_pct:waste,pack_coverage_mm2:pack,areas,net_mm2:net,required_mm2:Math.floor((scaled+99)/100),packs,ordered_mm2:packs*pack};
}
if(typeof module!=="undefined")module.exports={calculate};
if(typeof document!=="undefined"){
 const $=id=>document.getElementById(id),file=location.protocol==="file:",key="fieldmeasure-v1";let latest=null;
 const status=x=>{$("status").textContent=x};
 function invalidate(){latest=null;$("export").disabled=true;for(const n of ["net","required","packs","ordered"])$(n).textContent="—";status("Inputs changed. Calculate again.")}
 function field(text,val,type,min,max,step){const l=document.createElement("label"),i=document.createElement("input");l.textContent=text;i.type=type;i.value=val;i.required=true;if(type==="number"){i.min=min;i.max=max;i.step=step}else i.maxLength=80;l.append(i);return l}
 function add(r={label:"",length_mm:2000,width_mm:1000,quantity:1,deduction_mm2:0}){
 if($("areas").children.length>=50)return;const d=document.createElement("div");d.className="load";d.append(field("Label",r.label,"text"),field("Length (mm)",r.length_mm,"number",1,100000,1),field("Width (mm)",r.width_mm,"number",1,100000,1),field("Quantity",r.quantity,"number",1,50,1),field("Deduction (m²)",r.deduction_mm2/1e6,"number",0,10000,.000001));
 const b=document.createElement("button");b.type="button";b.textContent="Remove";b.onclick=()=>{if($("areas").children.length>1){d.remove();invalidate()}};d.append(b);$("areas").append(d)}
 function mm2(x){if(!Number.isFinite(x)||Math.abs(x*1e6-Math.round(x*1e6))>1e-5)throw Error("Enter up to six decimal places in m²");return Math.round(x*1e6)}
 function current(){return {name:$("name").value,waste_pct:$("waste").valueAsNumber,pack_coverage_mm2:mm2($("pack").valueAsNumber),areas:[...$("areas").children].map(d=>{const i=d.querySelectorAll("input");return {label:i[0].value,length_mm:i[1].valueAsNumber,width_mm:i[2].valueAsNumber,quantity:i[3].valueAsNumber,deduction_mm2:mm2(i[4].valueAsNumber)}})}}
 function show(x){latest=x;for(const [k,v] of [["net",x.net_mm2],["required",x.required_mm2],["ordered",x.ordered_mm2]])$(k).textContent=(v/1e6).toLocaleString(undefined,{maximumFractionDigits:6})+" m²";$("packs").textContent=x.packs.toLocaleString();$("export").disabled=false}
 async function api(path,method="GET",data){const r=await fetch(path,{method,headers:data?{"Content-Type":"application/json"}:{},body:data?JSON.stringify(data):undefined});if(!r.ok)throw Error("Local archive request failed ("+r.status+")");return r.json()}
 function local(){const a=JSON.parse(localStorage.getItem(key)||"[]");return Array.isArray(a)?a:[]}
 async function list(){const a=file?local():await api("/api/estimates");$("saved").replaceChildren();for(const row of a){const li=document.createElement("li"),s=document.createElement("span"),load=document.createElement("button"),del=document.createElement("button");s.textContent=row.input.name;load.textContent="Load";del.textContent="Delete";load.onclick=()=>{const r=row.input;$("name").value=r.name;$("waste").value=r.waste_pct;$("pack").value=r.pack_coverage_mm2/1e6;$("areas").replaceChildren();r.areas.forEach(add);show(calculate(r));status("Loaded estimate")};del.onclick=async()=>{try{if(file)localStorage.setItem(key,JSON.stringify(local().filter(x=>x.id!==row.id)));else await api("/api/estimates/"+row.id,"DELETE");await list();status("Deleted estimate")}catch(e){status(e.message)}};li.append(s,load,del);$("saved").append(li)}}
 $("add").onclick=()=>{add();invalidate()};$("estimate").addEventListener("input",invalidate);
 $("estimate").onsubmit=e=>{e.preventDefault();try{show(calculate(current()));status("Calculated")}catch(err){invalidate();status(err.message)}};
 $("save").onclick=async()=>{try{const x=current(),r=calculate(x);if(file){const a=local();if(a.length>=100)throw Error("Delete an old estimate first");a.unshift({id:Date.now()+"-"+Math.random(),input:x});localStorage.setItem(key,JSON.stringify(a));show(r)}else show((await api("/api/estimates","POST",x)).result);await list();status("Saved locally")}catch(e){status(e.message)}};
 function cell(x){let s=String(x);if(/^[=+@\-\t\r\n]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'}
 $("export").onclick=()=>{if(!latest)return;const r=latest,a=[["Project",r.name],["Waste %",r.waste_pct],["Pack coverage m²",r.pack_coverage_mm2/1e6],["Net area m²",r.net_mm2/1e6],["Required m²",r.required_mm2/1e6],["Packs",r.packs],["Ordered coverage m²",r.ordered_mm2/1e6],[],["Area","Length mm","Width mm","Quantity","Deduction m²","Net m²"],...r.areas.map(x=>[x.label,x.length_mm,x.width_mm,x.quantity,x.deduction_mm2/1e6,x.net_mm2/1e6])];const url=URL.createObjectURL(new Blob([a.map(x=>x.map(cell).join(",")).join("\r\n")+"\r\n"],{type:"text/csv;charset=utf-8"}));const link=document.createElement("a");link.href=url;link.download="fieldmeasure.csv";link.click();setTimeout(()=>URL.revokeObjectURL(url),500)};
 $("mode").textContent=file?"Browser storage":"Local SQLite";add({label:"Floor",length_mm:4000,width_mm:3000,quantity:1,deduction_mm2:0});show(calculate(current()));list().catch(e=>status("Storage unavailable: "+e.message))
}
