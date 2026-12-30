/* Pure calculations shared by the standalone browser edition and the Node tests. */
"use strict";
function stayModel(spec) {
  const codes=Object.keys(spec.forms);
  const DAY=86400000, limit=150;
  function check(test,message){ if(!test) throw new Error(message); }
  const exact=(o,names)=>o!==null && typeof o==="object" && !Array.isArray(o) &&
    Object.keys(o).length===names.length && names.every(n=>Object.prototype.hasOwnProperty.call(o,n));
  const token=s=>typeof s==="string" && /^[a-zA-Z0-9][a-zA-Z0-9._-]{0,19}$/.test(s);
  const stamp=s=>Date.parse(s+"T00:00:00Z");
  const validDay=s=>/^(19|20|21)[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(s) &&
    Number.isFinite(stamp(s)) && new Date(stamp(s)).toISOString().slice(0,10)===s;
  function cents(s){
    const [units,tail=""]=s.split(".");
    return Number(units)*100+Number(tail.padEnd(2,"0"));
  }
  const money=n=>(n<0?"-":"")+Math.floor(Math.abs(n)/100)+"."+String(Math.abs(n)%100).padStart(2,"0");
  const nearest=(n,d)=>Math.floor((n*2+d)/(2*d));
  function fields(row,form){
    const keys=form.fields.map(f=>f[0]);
    check(exact(row,keys),"Unexpected or missing fields.");
    for(const [key,label,type] of form.fields){
      const value=row[key], fail="Check "+label.toLowerCase()+".";
      check(typeof value==="string" && !/[\p{Cc}\p{Cf}\p{Cs}\p{Zl}\p{Zp}]/u.test(value) && value.trim()===value,fail);
      if(Array.isArray(type)){ check(type.includes(value),fail); continue; }
      if(value==="" && type.endsWith("?"))continue;
      check(value!=="",label+" is required.");
      const kind=type.replace("?","");
      if(kind==="date") check(validDay(value),fail);
      else if(kind==="time") check(/^([01]\d|2[0-3]):[0-5]\d$/.test(value),fail);
      else if(kind==="id") check(token(value),label+" needs 1–20 letters or digits. Dots, hyphens and underscores can follow the first character.");
      else if(kind==="count") check(/^[1-9]\d{0,2}$/.test(value),"Use a whole quantity from 1 to 999.");
      else if(kind==="rate"||kind==="amount"){
        const digits=kind==="rate"?6:10;
        check(new RegExp("^(0|[1-9][0-9]{0,"+(digits-1)+"})(\\.[0-9]{1,2})?$").test(value) && cents(value)>0,
              label+" needs a positive value with up to "+digits+" digits before the point and two after.");
      } else check([...value].length<=(kind==="short"?48:160),label+" is too long.");
    }
  }
  function charge(r){
    let start=stamp(r.day), stop=stamp(r.until);
    const nights=(stop-start)/DAY, rate=cents(r.rate);
    check(nights>=1 && nights<=3660,"Choose a departure 1 to 3,660 nights after arrival.");
    let amount=0, lines=[];
    if(r.basis==="Calendar month"){
      while(start<stop){
        const d=new Date(start), y=d.getUTCFullYear(), m=d.getUTCMonth();
        const next=Date.UTC(y,m+1,1), divisor=(next-Date.UTC(y,m,1))/DAY;
        const end=Math.min(next,stop), days=(end-start)/DAY;
        const part=nearest(days*rate,divisor);
        amount+=part;
        lines.push(d.toISOString().slice(0,7)+" · "+days+"/"+divisor+" = "+money(part));
        start=end;
      }
    }else{
      const divisor=r.basis==="Night"?1:7;
      amount=nearest(nights*rate,divisor);
      lines.push(money(rate)+" × "+nights+" ÷ "+divisor);
    }
    return {amount,nights,lines};
  }
  const cmp=(a,b)=>a<b?-1:a>b?1:0;
  const order=(a,b)=>cmp(a.day,b.day)||cmp(a.time||"",b.time||"")||cmp(a.id.toUpperCase(),b.id.toUpperCase());
  function report(doc,code){
    const form=spec.forms[code], input=doc.sheets[code], ids=new Set();
    check(Array.isArray(input) && input.length<=limit,"Use at most 150 entries per sheet.");
    input.forEach(r=>{
      fields(r,form);
      const key=r.id.toUpperCase();
      check(!ids.has(key),"Reference "+r.id+" already exists on this sheet."); ids.add(key);
    });
    const rows=[...input].sort(order), lines=[], details=[], cur=doc.currency+" ", held=new Map();
    let a=0,b=0,c=0,next="";
    for (const row of rows){
      let out;
      if(code==="OP-212"){
        const x=charge(row);a+=x.amount;b+=x.nights;
        out=[String(x.nights),x.lines.join("  /  "),money(x.amount)];
      }else if(code==="OP-213"){
        check(!row.end||row.end>=row.day,"Departure check cannot precede arrival.");
        check(Boolean(row.end)===Boolean(row.after) && (row.review==="Pending")===!row.end,
              "For a departure check, enter both date and observation and choose a review outcome. Otherwise leave both blank and choose Pending.");
        a+=Number(row.review==="Review needed");b+=Number(row.review==="Pending");
        out=[row.review==="Review needed"?"Review observation":row.review==="Pending"?"Check at departure":"Recorded"];
      }else if(code==="OP-214"){
        const k=(row.item+"|"+row.holder).toUpperCase(), t=row.day+" "+row.time;
        const old=held.get(k)||{qty:0};
        check(t!==old.t,"Separate movements for the same item and holder by at least one minute.");
        const amount=Number(row.qty)*(row.action==="Issue"?1:-1), qty=old.qty+amount;
        check(qty>=0,"Entry "+row.id+" returns more than the holder had at that time.");
        held.set(k,{item:row.item,holder:row.holder,qty,t});
        if(amount>0)a+=amount;else b-=amount;
        out=[String(qty)];
      }else if(code==="OP-215"){
        check(row.review>=row.day,"Review date cannot precede the observation.");
        check(Boolean(row.closed)===Boolean(row.outcome) && (!row.closed||row.closed>=row.day),
              "Close with both an outcome and a date on or after the observation.");
        if(row.closed)b++;
        else{a++; if(!next||row.review<next) next=row.review;}
        out=[row.closed?"Closed":"Open"];
      }else{
        const value=cents(row.amount);
        if(row.kind==="Charge")a+=value;
        else if(row.kind==="Payment")b+=value;
        else c+=value;
        out=[money(row.kind==="Charge"?value:-value),money(a-b-c)];
      }
      lines.push({row,out});
    }
    for(const h of held.values())if(h.qty)details.push(h.item+" · "+h.holder+" · "+h.qty+" out");
    const metrics={
      "OP-212":[["Total charges",cur+money(a)],["Nights",b],["Stays",rows.length]],
      "OP-213":[["Need review",a],["Pending",b],["Items",rows.length]],
      "OP-214":[["Still out",a-b],["Issued",a],["Returned",b]],
      "OP-215":[["Open",a],["Closed",b],["Next review",next||"—"]],
      "OP-216":[[a-b-c<0?"Credit":a-b-c===0?"Settled":"Balance",cur+money(Math.abs(a-b-c))],
                ["Charges",money(a)],["Payments",money(b)],["Credits",money(c)]]
    }[code];
    return {lines,metrics,details};
  }
  function verify(doc){
    check(exact(doc,["format","ref","currency","sample","sheets"]) && doc.format==="staybook/1" &&
      typeof doc.sample==="boolean" && spec.currencies.includes(doc.currency) && exact(doc.sheets,codes),
      "Choose a project saved by this edition of Staybook.");
    check(token(doc.ref),"Use a short unit reference such as Room-4, without spaces.");
    codes.forEach(code=>report(doc,code));
    return doc;
  }
  function fresh(sample=false){
    const sheets={};
    for(const [code,form] of Object.entries(spec.forms)){
      sheets[code]=sample?form.sample.map(values=>Object.fromEntries(form.fields.map(([key],i)=>[key,values[i]]))):[];
    }
    return verify({format:"staybook/1",ref:sample?"Quay-4":"Unit-1",currency:"GBP",sample,sheets});
  }
  function change(doc,code,index,row){
    const data=JSON.parse(JSON.stringify(doc)), rows=data.sheets[code];
    check(Number.isInteger(index)&&index>=-1&&index<rows.length,"Unknown entry.");
    if(index===-1)rows.push(row);
    else if(row===null)rows.splice(index,1);
    else rows[index]=row;
    return verify(data);
  }
  function transfer(doc,index){
    check(codes.includes("OP-216")&&codes.includes("OP-212"),"Use the combined edition.");
    const r=doc.sheets["OP-212"][index];
    check(Boolean(r),"Choose a stay.");
    const x=charge(r);check(x.amount>0,"Rounded charge is zero.");
    return change(doc,"OP-216",-1,{id:r.id,day:r.day,kind:"Charge",note:"Stay "+r.day+" to "+r.until,amount:money(x.amount)});
  }
  function differences(doc){
    if(!codes.includes("OP-212")||!codes.includes("OP-216"))return [];
    const entries=new Map(doc.sheets["OP-216"].map(r=>[r.id.toUpperCase(),r]));
    const out=[];
    for(const stay of doc.sheets["OP-212"]){
      const entry=entries.get(stay.id.toUpperCase());
      if(!entry)continue;
      const amount=charge(stay).amount;
      if(entry.kind!=="Charge"||entry.day!==stay.day||cents(entry.amount)!==amount)
        out.push("Check "+stay.id+". Stay "+stay.day+" "+money(amount)+
          " · statement "+entry.day+" "+entry.kind.toLowerCase()+" "+money(cents(entry.amount))+".");
    }
    return out;
  }
  function csv(doc,code){
    const form=spec.forms[code], result=report(doc,code);
    function quote(s,num=false){
      if(!num&&/^[\s]*[=+@-]/.test(s))s="'"+s;
      return '"'+s.replaceAll('"','""')+'"';
    }
    let rows=[["Source","Unit","Currency",...form.fields.map(f=>f[1]),...form.outputs].map(s=>quote(s))];
    for(const {row,out} of result.lines){
      const original=[doc.sample?"Practice":"Entered",doc.ref,doc.currency,...form.fields.map(([k])=>row[k])];
      rows.push([...original.map(s=>quote(s)),...out.map(s=>quote(s,/^-\d+\.\d{2}$/.test(s)))]);
    }
    return rows.map(r=>r.join(",")).join("\r\n")+"\r\n";
  }
  return {verify,report,fresh,change,transfer,csv,charge,differences};
}
if(typeof module!=="undefined")module.exports=stayModel;
