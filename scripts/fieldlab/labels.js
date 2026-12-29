const positions=@@POSITIONS@@, demo=@@NAMES@@;
const svg=$("sheet").firstElementChild, ns="http://www.w3.org/2000/svg";
const lettering=document.createElementNS(ns,"g");
lettering.id="LETTERING";lettering.setAttribute("fill","#aa3e19");svg.append(lettering);
function acceptable(s){return typeof s==="string"&&Array.from(s).length<=18&&!/[\u0000-\u001F\u007F-\u009F\uD800-\uDFFF\uFFFE\uFFFF]/u.test(s)}
function validate(arr){ensure(Array.isArray(arr)&&arr.length===6&&arr.every(acceptable))}
function collect(){return positions.map((p,i)=>$("name"+i).value)}
function redraw(){
  const names=collect();
  lettering.replaceChildren();
  positions.forEach(([x,y,rotation,max,size],i)=>{
    const name=names[i].trim();if(!name||!acceptable(name))return;
    const text=document.createElementNS(ns,"text");
    text.setAttribute("transform","translate("+x+" "+y+") rotate("+rotation+")");
    text.setAttribute("text-anchor","middle");text.setAttribute("font-family","sans-serif");
    text.setAttribute("y",String(size*.34));text.setAttribute("font-size",String(size));
    text.textContent=name;lettering.append(text);
    if(text.getComputedTextLength()>max){
      text.setAttribute("lengthAdjust","spacingAndGlyphs");text.setAttribute("textLength",String(max));
    }
  });
}
function fill(values){values.forEach((v,i)=>$("name"+i).value=v);redraw()}
["Stake A","Stake B","Stake C","Paddle A","Paddle B","Tag"].forEach((s,i)=>{
  const label=document.createElement("label"), input=document.createElement("input");
  label.textContent=s;input.id="name"+i;input.maxLength=18;input.autocomplete="off";
  input.oninput=()=>{redraw();message("")};label.append(input);$("fields").append(label);
});
guarded("example",()=>fill(demo));
guarded("empty",()=>fill(Array(6).fill("")));
guarded("export",()=>{
  snapshot();
  download("Plotmarks.svg",new XMLSerializer().serializeToString(svg),"image/svg+xml");
  message("SVG prepared. Check the three layers in your editor.");
});
fill(Array(6).fill(""));
