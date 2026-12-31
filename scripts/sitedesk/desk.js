"use strict";
function siteDesk(spec) {
  const J="OP-201",R="OP-196",P="OP-202",A="OP-203", codes=Object.keys(spec.forms);
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const exact=(obj,keys)=>obj!=null&&Object.getPrototypeOf(obj)===Object.prototype&&
    Object.keys(obj).length===keys.length&&keys.every(k=>Object.hasOwn(obj,k));
  const upper=s=>s.toUpperCase(), token=s=>typeof s==="string"&&/^[a-zA-Z0-9][a-zA-Z0-9._-]{0,19}$/.test(s);
  const clean=(s,n)=>typeof s==="string"&&s===s.trim()&&[...s].length<=n&&!/[\p{Cc}\p{Cf}\p{Cs}\p{Zl}\p{Zp}]/u.test(s);
  const size=obj=>new TextEncoder().encode(JSON.stringify(obj,null,2)).length;
  const days=(a,b)=>(Date.parse(b+"T00:00:00Z")-Date.parse(a+"T00:00:00Z"))/86400000;
  const group=(k,r)=>k===P?upper(r.person+"|"+r.course):upper(r.asset+"|"+r.task);
  const pairs=k=>k===P||k===A;
  function validDate(s){
    if(!/^(19|20|21)\d\d-\d\d-\d\d$/.test(s)||typeof s!=="string")return false;
    const d=new Date(s+"T00:00:00Z");
    return Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===s;
  }
  function validateRow(code,r){
    const fields=spec.forms[code].fields;
    check(exact(r,fields.map(x=>x[0])),"Unexpected or missing entry fields.");
    for(const [key,label,kind] of fields){
      const s=r[key], error="Check "+label.toLowerCase()+".";
      check(clean(s,kind==="memo"||kind==="memo?"?500:80),error);
      if(Array.isArray(kind)){check(kind.includes(s),error);continue}
      if(kind.endsWith("?")&&!s)continue;
      check(s.length>0,label+" is required.");
      if(kind==="id")check(token(s),label+" needs a code up to 20 characters, starting with a letter or digit.");
      if(kind.startsWith("date"))check(validDate(s),error);
      if(kind==="units"||kind==="count")check(/^(0|[1-9][0-9]{0,5})$/.test(s)&&
        (kind==="count"||s!=="0"),"Enter whole units up to 999999. Plan at least one unit.");
    }
    check(r.due>=r.day,"The target or review date precedes the entry date.");
    if(r.closed)check(r.closed>=r.day,"Closure precedes the start date.");
    if(code===J){
      check(+r.done<=+r.total,"Completed units exceed the plan.");
      check(!r.closed||r.done===r.total,"Record all planned units before adding a finish date.");
    }
    if(code===R)check(Boolean(r.closed)===Boolean(r.result),"Add the outcome and closure date together.");
  }
  function verify(d){
    check(exact(d,["format","ref","review","sample","sheets","hires"])&&d.format==="site-desk/1"&&
      typeof d.sample==="boolean"&&exact(d.sheets,codes),"Choose a Site Desk backup made by this edition.");
    check(token(d.ref)&&validDate(d.review),"Check the file code and review date.");
    for(const code of codes){
      const rows=d.sheets[code], seen=new Set(), visits=new Set();
      check(Array.isArray(rows)&&rows.length<=150,"Limit each register to 150 entries.");
      for(const r of rows){
        validateRow(code,r);
        check(!seen.has(upper(r.id)),"Duplicate reference "+r.id+".");seen.add(upper(r.id));
        if(pairs(code)){
          const pair=group(code,r)+"|"+r.day;
          check(!visits.has(pair),"This pair already has a record on that date.");visits.add(pair);
        }
      }
    }
    check(Array.isArray(d.hires)&&d.hires.length<=200&&(codes.includes(J)||!d.hires.length),"Invalid hire list.");
    const refs=new Set();
    for(const h of d.hires){
      check(exact(h,["ref","site","item","quantity","due","issued","returned"])&&clean(h.ref,40)&&
        /^[A-Za-z0-9][A-Za-z0-9_.-]*$/.test(h.ref)&&clean(h.site,80)&&h.site&&clean(h.item,120)&&h.item&&
        Number.isInteger(h.quantity)&&h.quantity>0&&h.quantity<=9999&&validDate(h.due)&&validDate(h.issued)&&
        (h.returned===""||(validDate(h.returned)&&h.returned>=h.issued)),"Invalid issued hire. Use short single-line labels.");
      check(!refs.has(upper(h.ref)),"Duplicate hire reference.");refs.add(upper(h.ref));
    }
    check(size(d)<=2097152,"Project exceeds 2 MiB. Split it into smaller files.");
    return d;
  }
  function change(d,code,index,row){
    const copy=JSON.parse(JSON.stringify(d)),rows=copy.sheets[code];
    check(Number.isInteger(index)&&index>=-1&&index<rows.length,"Choose an existing entry.");
    if(index===-1)rows.push(row);
    else if(row===null)rows.splice(index,1);
    else rows[index]=row;
    return verify(copy);
  }
  function blank(review){
    return verify({format:"site-desk/1",ref:"Site-1",review,sample:false,
      sheets:Object.fromEntries(codes.map(c=>[c,[]])),hires:[]});
  }
  function diary(text){
    check(codes.includes(R),"Use the site reports edition or supervisor bundle.");
    const v=SiteDiary.restore(text);
    const detail=(v.handover||v.work).replace(/[\r\n\t]+/g," ");
    check([...detail].length<=500&&clean(detail,500),"Use a handover note up to 500 characters. No text was imported.");
    check(token(v.site),"Use a job code of up to 20 letters or digits in the diary, with optional dots, underscores or hyphens.");
    return {day:v.date,job:v.site,kind:v.handover?"Handover":"Progress",detail};
  }
  function hire(d,text){
    check(codes.includes(J),"Use the job dashboard or supervisor bundle.");
    const list=HireBoard.restore(text);
    const hires=list.filter(h=>["out","returned"].includes(h.state))
      .map(({ref,site,item,quantity,due,issued,returned})=>({ref,site,item,quantity,due,issued,returned}));
    return verify({...d,hires});
  }
  const ended=(r,day)=>r.closed&&r.closed<=day;
  function report(d,code){
    const at=d.review, rows=d.sheets[code], last=new Map(), jobs=new Set((d.sheets[J]||[]).map(r=>upper(r.id)));
    const hired=d.hires.filter(h=>h.issued<=at&&(!h.returned||h.returned>at));
    const linked=(k,ref)=>k.has(upper(ref));
    const outstanding=(d.sheets[R]||[]).filter(r=>r.day<=at&&!ended(r,at));
    if(pairs(code))for(const r of rows){
      const key=group(code,r);
      if(r.day<=at&&(!last.has(key)||r.day>last.get(key)))last.set(key,r.day);
    }
    const lines=rows.map((r,index)=>{
      const gap=days(at,r.due), old=pairs(code)&&r.day<=at&&last.get(group(code,r))!==r.day;
      const state=r.day>at?"Later entry":old?"History":ended(r,at)?"Closed":gap<0?"Overdue":
                  gap===0?"Due today":gap<=7?"Within 7 days":"Later";
      const live=!["Later entry","History","Closed"].includes(state);
      const values=[state];
      if(code===J){
        const items=hired.filter(h=>upper(h.site)===upper(r.id));
        const sum=list=>list.reduce((a,b)=>a+b.quantity,0);
        const open=outstanding.filter(x=>upper(x.job)===upper(r.id)).length;
        const percent=Math.floor(Number(r.done)*100/Number(r.total));
        values.push(percent+"%",String(+r.total-Number(r.done)),d.sheets[R]?String(open):"—",
                    String(sum(items)),String(sum(items.filter(h=>h.due<at))));
      }else if(code===R)values.push(!d.sheets[J]?"—":linked(jobs,r.job)?"Linked":"Unmatched");
      else values.push(live?String(gap):"—");
      return {r,index,state,values,live,soon:live&&gap<=7};
    });
    const cmp=(a,b)=>a<b?-1:a>b?1:0;
    lines.sort((a,b)=>Number(b.live)-Number(a.live)||cmp(a.r.due,b.r.due)||cmp(upper(a.r.id),upper(b.r.id)));
    const count=name=>lines.filter(x=>x.state===name).length;
    const metrics=[[pairs(code)?"Current pairs":code===J?"Active jobs":"Open reports",lines.filter(x=>x.live).length],
      ["Overdue",count("Overdue")],["Due today",count("Due today")],["Within 7 days",count("Within 7 days")]];
    const notices=[];
    if(code===J){
      for(const h of hired)notices.push((linked(jobs,h.site)?"":"Unmatched · ")+h.ref+" · "+h.site+" · "+h.quantity+
        " × "+h.item+" · "+(h.due<at?"overdue since ":h.due===at?"due today · ":"due ")+h.due);
      for(const r of outstanding)if(!linked(jobs,r.job))notices.push("Unmatched report "+r.id+" · "+r.job);
    }
    return {metrics,lines,notices};
  }
  function csv(d,k,onlyDue=false){
    const s=spec.forms[k],keys=s.fields.map(x=>x[0]);
    const table=[["Source","File","Review date",...s.fields.map(x=>x[1]),...s.expected]];
    for(const x of report(d,k).lines)if(!onlyDue||x.soon)table.push(
      [d.sample?"Example":"Entered",d.ref,d.review,...keys.map(key=>x.r[key]),...x.values]);
    function escape(value){
      if(/^[=+\-@]/.test(value)&&!/^-\d+$/.test(value))value="'"+value;
      return '"'+value.replaceAll('"','""')+'"';
    }
    return table.map(row=>row.map(escape).join(",")).join("\r\n")+"\r\n";
  }
  return {verify,blank,change,report,diary,hire,csv};
}
