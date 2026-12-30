"use strict";
const $=id=>document.getElementById(id);
function number(v,n,l,h){if(typeof v!=="number"||!Number.isFinite(v)||v<l||v>h)throw Error(n+" must be "+l+"–"+h);return v}
function calculate(x){
 const days=number(x.days,"Days",1,31),kwp=number(x.solar_kwp,"Solar kWp",0,10000),sun=number(x.sun_hours,"Sun hours",0,24),f=number(x.performance_factor,"Performance factor",0,1);
 if(!Number.isInteger(days)||typeof x.name!=="string"||!x.name.trim()||x.name.trim().length>80||!Array.isArray(x.loads)||x.loads.length<1||x.loads.length>30)throw Error("Check name, whole days and load count");
 const loads=x.loads.map(r=>{const watts=number(r.watts,"Watts",0,1000000),hours=number(r.hours,"Hours/day",0,24),quantity=number(r.quantity,"Quantity",1,10000);if(!Number.isInteger(quantity)||typeof r.label!=="string"||!r.label.trim()||r.label.trim().length>80)throw Error("Check load label and quantity");return {...r,label:r.label.trim(),daily_kwh:watts*hours*quantity/1000}});
 const daily=loads.reduce((s,r)=>s+r.daily_kwh,0),demand=daily*days,generation=kwp*sun*f*days;
 return {name:x.name.trim(),days,solar_kwp:kwp,sun_hours:sun,performance_factor:f,loads,daily_kwh:daily,demand_kwh:demand,generation_kwh:generation,potential_overlap_upper_bound_kwh:Math.min(demand,generation),generation_demand_ratio:demand?generation/demand:null};
}
if(typeof module!=="undefined")module.exports={calculate};
if(typeof document!=="undefined"){
 const fileMode=location.protocol==="file:",key="fieldenergy-scenarios-v1";let latest=null;
 function input(label,value,type,min,max,step){const l=document.createElement("label");l.textContent=label;const i=document.createElement("input");i.type=type;i.value=value;i.required=true;if(type==="number"){i.min=min;i.max=max;i.step=step}else i.maxLength=80;l.append(i);return l}
 function add(row={label:"",watts:100,hours:1,quantity:1}){
  if($("loads").children.length>=30)return;const d=document.createElement("div");d.className="load";
  d.append(input("Label",row.label,"text"),input("Watts",row.watts,"number",0,1000000,"any"),input("Hours/day",row.hours,"number",0,24,"any"),input("Quantity",row.quantity,"number",1,10000,1));
  const b=document.createElement("button");b.type="button";b.textContent="Remove";b.onclick=()=>{if($("loads").children.length>1){d.remove();invalidate()}};d.append(b);$("loads").append(d)
 }
 function current(){return {name:$("name").value,days:$("days").valueAsNumber,solar_kwp:$("solar").valueAsNumber,sun_hours:$("sun").valueAsNumber,performance_factor:$("factor").valueAsNumber,loads:[...$("loads").children].map(d=>{const i=d.querySelectorAll("input");return {label:i[0].value,watts:i[1].valueAsNumber,hours:i[2].valueAsNumber,quantity:i[3].valueAsNumber}})}}
 function show(x){latest=x;for(const [id,v] of [["daily",x.daily_kwh],["demand",x.demand_kwh],["gen",x.generation_kwh],["overlap",x.potential_overlap_upper_bound_kwh]])$(id).textContent=v.toFixed(2)+" kWh";$("ratio").textContent=x.generation_demand_ratio===null?"Generation/demand ratio is undefined for zero demand.":"Generation/demand ratio: "+(x.generation_demand_ratio*100).toFixed(1)+"% (energy totals, not actual self-consumption).";$("export").disabled=false}
 function status(s){$("status").textContent=s}
 function invalidate(){latest=null;$("export").disabled=true;for(const id of ["daily","demand","gen","overlap"])$(id).textContent="—";$("ratio").textContent="";status("Inputs changed. Calculate again.")}
 async function api(url,method="GET",data){const r=await fetch(url,{method,headers:data?{"Content-Type":"application/json"}:{},body:data?JSON.stringify(data):undefined});if(!r.ok)throw Error("Local archive request failed ("+r.status+")");return r.json()}
 function local(){const a=JSON.parse(localStorage.getItem(key)||"[]");return Array.isArray(a)?a:[]}
 async function list(){const a=fileMode?local():await api("/api/scenarios");$("saved").replaceChildren();for(const p of a){const li=document.createElement("li"),s=document.createElement("span"),open=document.createElement("button"),del=document.createElement("button");s.textContent=p.input.name;open.textContent="Load";del.textContent="Delete";open.onclick=()=>{const x=p.input;$("name").value=x.name;$("days").value=x.days;$("solar").value=x.solar_kwp;$("sun").value=x.sun_hours;$("factor").value=x.performance_factor;$("loads").replaceChildren();x.loads.forEach(add);show(calculate(x));status("Loaded saved scenario")};del.onclick=async()=>{try{if(fileMode)localStorage.setItem(key,JSON.stringify(local().filter(x=>x.id!==p.id)));else await api("/api/scenarios/"+p.id,"DELETE");await list();status("Deleted scenario")}catch(e){status(e.message)}};li.append(s,open,del);$("saved").append(li)}}
 $("add").onclick=()=>{add();invalidate()};$("scenario").onsubmit=e=>{e.preventDefault();try{show(calculate(current()));status("Calculated from the entered assumptions")}catch(e){latest=null;$("export").disabled=true;status(e.message)}};
 $("scenario").addEventListener("input",invalidate);
 $("save").onclick=async()=>{try{const x=current(),result=calculate(x);if(fileMode){const a=local();if(a.length>=100)throw Error("Delete an old scenario first");a.unshift({id:Date.now()+"-"+Math.random(),input:x});localStorage.setItem(key,JSON.stringify(a));show(result)}else{const r=await api("/api/scenarios","POST",x);show(r.result)}await list();status("Saved locally")}catch(e){status(e.message)}};
 function csvCell(x){let s=String(x);if(/^[=+@-]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'}
 $("export").onclick=()=>{if(!latest)return;const r=latest,rows=[["Scenario",r.name],["Days",r.days],["Solar kWp",r.solar_kwp],["Equivalent sun hours/day",r.sun_hours],["Performance factor",r.performance_factor],["Monthly demand kWh",r.demand_kwh],["Monthly generation kWh",r.generation_kwh],["Maximum theoretical overlap kWh",r.potential_overlap_upper_bound_kwh],[],["Load","Watts","Hours/day","Quantity","Daily kWh"],...r.loads.map(x=>[x.label,x.watts,x.hours,x.quantity,x.daily_kwh])];const url=URL.createObjectURL(new Blob([rows.map(a=>a.map(csvCell).join(",")).join("\r\n")+"\r\n"],{type:"text/csv;charset=utf-8"}));const a=document.createElement("a");a.href=url;a.download="fieldenergy-scenario.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),500)};
 $("mode").textContent=fileMode?"Browser storage":"SQLite local archive";add({label:"Lighting",watts:120,hours:5,quantity:4});add({label:"Equipment",watts:450,hours:4,quantity:2});show(calculate(current()));list().catch(e=>status("Storage unavailable: "+e.message))
}
