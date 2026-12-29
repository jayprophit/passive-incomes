const shapes=["Flat","30 mm","60 mm"], cells=[];
let sample=false;
function validate(d){
  ensure(d && [120,150,180].includes(d.span) && typeof d.sample==="boolean" &&
    Array.isArray(d.drops) && d.drops.length===9 &&
    d.drops.every(n=>n===null || (Number.isInteger(n)&&n>=0&&n<=100)));
}
function collect(){
  const drops=cells.map(el=>{
    if(!el.validity.valid)throw Error("Use whole millimetres from 0 to 100.");
    return el.value===""?null:Number(el.value);
  });
  const data={span:Number($("span").value),drops,sample};
  validate(data);return data;
}
function stats(values){
  if(values.includes(null))return null;
  const sum=values.reduce((a,b)=>a+b,0);
  return {sum,mean:(sum/3).toFixed(1),range:Math.max(...values)-Math.min(...values)};
}
function report(){
  $("span").dataset.previous=$("span").value;
  $("sample").textContent=sample?"Sample data · clear trials for a new test":"";
  $("bars").replaceChildren();$("export").disabled=true;
  let data;
  try{data=collect()}catch(e){$("summary").textContent=e.message;return}
  const results=shapes.map((s,i)=>stats(data.drops.slice(3*i,3*i+3)));
  const max=Math.max(1,...results.map(r=>r?r.sum:0));
  results.forEach((r,i)=>{
    const title=document.createElement("div"), bar=document.createElement("div"), ink=document.createElement("i");
    title.textContent=shapes[i]+(r?" · mean "+r.mean+" mm · range "+r.range+" mm":" · awaiting three drops");
    bar.className="meter";ink.style.width=(r?100*r.sum/max:0)+"%";bar.append(ink);$("bars").append(title,bar);
  });
  $("export").disabled=false;
  if(results.some(r=>!r)){$("summary").textContent=data.drops.filter(n=>n!==null).length+" of 9 drops recorded.";return}
  const min=Math.min(...results.map(r=>r.sum));
  const best=shapes.filter((s,i)=>results[i].sum===min);
  $("summary").textContent=(best.length>1?"Equal lowest mean drop for ":"Lowest mean drop for ")+best.join(" and ")+" at "+data.span+" mm.";
}
function fill(d){
  sample=d.sample;$("span").value=d.span;
  d.drops.forEach((n,i)=>cells[i].value=n===null?"":n);report();
}
function clearTrials(){fill({span:Number($("span").value),sample:false,drops:Array(9).fill(null)});message("")}
$("span").onchange=()=>{
  if(cells.some(el=>el.value!=="" || !el.validity.valid)){
    $("span").value=$("span").dataset.previous;
    message("Save and clear the trials before changing the gap.");return;
  }
  message("");report();
};
shapes.forEach(name=>{
  const tr=document.createElement("tr"), th=document.createElement("th");
  th.scope="row";th.textContent=name;tr.append(th);
  for(let j=1;j<=3;j++){
    const td=document.createElement("td"), el=document.createElement("input");
    el.type="number";el.min=0;el.max=100;el.step=1;el.inputMode="numeric";el.id="drop"+cells.length;
    el.setAttribute("aria-label",name+", trial "+j+", drop in millimetres");
    el.oninput=()=>{message("");report()};td.append(el);tr.append(td);cells.push(el);
  }
  $("trials").append(tr);
});
guarded("empty",clearTrials);
guarded("example",()=>{fill({span:180,sample:true,drops:[24,27,24,9,11,10,6,5,7]});message("These are invented practice readings.")});
guarded("export",()=>{
  const d=collect(), rows=[["source","span_mm","fold_mm","trial_1_mm","trial_2_mm","trial_3_mm","mean_mm","range_mm"]];
  shapes.forEach((s,i)=>{
    const v=d.drops.slice(3*i,3*i+3), r=stats(v);
    rows.push([sample?"practice":"entered",d.span,30*i,...v,r?r.mean:"",r?r.range:""]);
  });
  download("Bridge-"+d.span+".csv",rows.map(r=>r.join(",")).join("\r\n")+"\r\n","text/csv");message("Results prepared.");
});
clearTrials();
