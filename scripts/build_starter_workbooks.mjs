// Reproducible starter workbooks. Requires the @oai/artifact-tool JS runtime.
// This script writes only public, blank-input templates and local QA previews.
import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const OUT=process.argv[2]||"outputs";
await fs.mkdir(OUT,{recursive:true});
const palette={dark:"#233B50",rule:"#336B87",input:"#FFF2CC",text:"#233B50",blue:"#2459A0",result:"#E8F2F6",warning:"#FCE8E6"};
const money='"£"#,##0.00;("£"#,##0.00)';
const number='0.00';
const date='dd/mm/yyyy';
const N=129, START=10;
let tests=[];
const set=(s,a,v)=>s.getRange(a).values=[[v]];
const f=(s,a,x)=>s.getRange(a).formulas=[[x]];
const val=(s,a)=>s.getRange(a).values[0][0];
const eq=(a,b)=>typeof b==="number"?typeof a==="number"&&Math.abs(a-b)<1e-6:a===b;
function verify(w,s,a,expected,name){
 w.recalculate();
 const got=val(s,a);
 if(!eq(got,expected))throw new Error(name+': '+a+' expected '+expected+' got '+JSON.stringify(got));
 tests.push({name,sheet:s.name,cell:a,expected,actual:got,result:"PASS"});
}
function make(name,last,rows,widths,title,notes){
 const w=Workbook.create({defaultFont:"Helvetica Neue"});
 w.calculationSettings={mode:"autoNoTable",iterate:true,iterateCount:100,iterateDelta:0.001};
 const s=w.worksheets.add(name);
 layout(s,last,rows,widths,title,notes);
 return [w,s];
}
function layout(s,last,rows,widths,title,notes){
 s.showGridLines=false;
 const body=s.getRange("B2:"+last+rows);
 body.format.font={name:"Helvetica Neue",size:10,color:palette.text};
 body.format.verticalAlignment="center";
 body.format.rowHeight=14;
 s.getRange("A:A").format.columnWidth=2.83203125;
 for(let i=0;i<widths.length;i++)s.getRangeByIndexes(1,i+1,rows-1,1).format.columnWidth=widths[i];
 set(s,"B2",title);
 s.getRange("B2").format.font={name:"Helvetica Neue",size:14,bold:true,color:palette.dark};
 s.getRange("B2:"+last+"2").format.borders={bottom:{style:"thin",color:palette.rule}};
 s.getRange("B2:"+last+"2").format.rowHeight=23;
 set(s,"B3",s.name);
 s.getRange("B3").format.font.color=palette.rule;
 for(let i=0;i<notes.length;i++){set(s,"B"+(7+i),notes[i]);s.getRange("B"+(7+i)).format.font.italic=true;}
 s.printLayout={orientation:"landscape",fitToPage:true,fitToWidth:1,fitToHeight:0,margins:{left:.25,right:.25,top:.25,bottom:.25,header:.1,footer:.1}};
}
function header(s,range,labels){
 s.getRange(range).values=[labels];
 s.getRange(range).format={fill:palette.dark,font:{name:"Helvetica Neue",size:10,bold:true,color:"#FFFFFF"},horizontalAlignment:"center",verticalAlignment:"center",wrapText:true,rowHeight:28};
}
function inp(s,range,fmt){
 const a=s.getRange(range);a.format.fill=palette.input;a.format.font.color=palette.blue;
 if(fmt)a.setNumberFormat(fmt);
}
function calc(s,range,fmt){
 const r=s.getRange(range);r.format.fill=palette.result;r.format.font.color="#000000";
 if(fmt)r.setNumberFormat(fmt);
}
function summary(s,labelCell,resultCell,label,formula,fmt){
 set(s,labelCell,label);s.getRange(labelCell).format.font.bold=true;
 f(s,resultCell,formula);calc(s,resultCell,fmt);s.getRange(resultCell).format.font.bold=true;
}
function warning(s,range,startCell,ok="OK"){
 s.getRange(range).conditionalFormats.addCustom(`=AND(${startCell}<>"",${startCell}<>"${ok}")`,{fill:palette.warning,font:{color:"#972A26",bold:true}});
}
function validation(s,range,type,lo,hi){
 s.dataValidations.add({range,rule:{type,operator:"between",formula1:lo,formula2:hi}});
}
function fill(s,r,col,formula){f(s,col+r,formula);s.getRange(col+r+":"+col+N).fillDown();}
async function finish(w,id,filename,sheets){
 w.recalculate();
 const errors=await w.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",options:{useRegex:true,maxResults:25},summary:"errors"});
 if(!errors.ndjson.includes("matched 0 entries"))throw new Error(errors.ndjson);
 for(const [sheet,range] of sheets){
   const blob=await w.render({sheetName:sheet,range,scale:1});
   await fs.writeFile(path.join(OUT,id+"-"+sheet.replaceAll(" ","_")+".png"),new Uint8Array(await blob.arrayBuffer()));
 }
 const out=await SpreadsheetFile.exportXlsx(w);
 await out.save(path.join(OUT,filename));
 console.log(id,filename,"exported; formula scan clear");
}

// OP-001. Hourly work log: a shift may pass midnight, never exceed 24 hours.
{
 const [w,s]=make("Timesheet","M",N,[15,25,13,13,14,16,15,16,14,15,17,23],"Timesheet and gross pay tracker (OP-001)",[
 "Enter dates, start/end times, breaks in minutes, standard rate, overtime hours and overtime rate. Yellow cells are inputs.",
 "Gross pay only. Overnight shifts supported; equal start/end = zero hours. Review flagged rows; no tax or payroll deductions."
 ]);
 summary(s,"B5","C5","Gross pay",`=SUM(L${START}:L${N})`,money);
 summary(s,"E5","F5","Paid hours",`=SUM(J${START}:J${N})`,number);
 summary(s,"H5","I5","Rows needing review",`=COUNTIFS(M${START}:M${N},"Missing input")+COUNTIFS(M${START}:M${N},"Invalid input")`,"0");
 header(s,"B9:M9",["Date","Client / job","Start","End","Break (min)","Hourly rate (£)","Overtime hrs","Overtime rate (£)","Paid hours","Standard hrs","Gross pay (£)","Check"]);
 inp(s,`B${START}:I${N}`);inp(s,`B${START}:B${N}`,date);inp(s,`D${START}:E${N}`,"hh:mm");inp(s,`F${START}:F${N}`,"0");inp(s,`G${START}:G${N}`,money);inp(s,`H${START}:H${N}`,number);inp(s,`I${START}:I${N}`,money);
 calc(s,`J${START}:K${N}`,number);calc(s,`L${START}:L${N}`,money);calc(s,`M${START}:M${N}`);
 fill(s,10,"M",'=IF(COUNTA(B10:I10)=0,"",IF(COUNT(B10,D10:I10)<>7,"Missing input",IF(OR(B10<=0,D10<0,D10>=1,E10<0,E10>=1,F10<0,F10>MOD(E10-D10,1)*1440+0.000001,G10<0,H10<0,H10>MOD(E10-D10,1)*24-F10/60+0.000001,I10<0),"Invalid input","OK")))');
 fill(s,10,"J",'=IF(M10="OK",ROUND(MOD(E10-D10,1)*24-F10/60,6),"")');
 fill(s,10,"K",'=IF(M10="OK",MAX(0,J10-H10),"")');
 fill(s,10,"L",'=IF(M10="OK",ROUND(K10*G10+H10*I10,2),"")');
 for(const [r,lo,hi] of [[`D10:E${N}`,0,0.999999999],[`F10:F${N}`,0,1440],[`G10:G${N}`,0,100000],[`H10:H${N}`,0,24],[`I10:I${N}`,0,100000]])validation(s,r,"decimal",lo,hi);
 warning(s,`M10:M${N}`,"M10");s.freezePanes.freezeRows(9);s.freezePanes.freezeColumns(3);
 s.getRange("B10:I10").values=[[46384,"Example",8/24,20/24,60,16,2,24]];
 verify(w,s,"J10",11,"OP-001 day shift paid hours");verify(w,s,"L10",192,"OP-001 day shift and overtime");verify(w,s,"C5",192,"OP-001 summary");
 s.getRange("B11:I11").values=[[46385,"Example",20/24,8/24,30,20,0,0]];
 verify(w,s,"L11",230,"OP-001 overnight shift");verify(w,s,"C5",422,"OP-001 combined pay");
 set(s,"F11",800);verify(w,s,"M11","Invalid input","OP-001 invalid break");verify(w,s,"C5",192,"OP-001 invalid row excluded");
 set(s,"G11",null);verify(w,s,"M11","Missing input","OP-001 missing rate");
 s.getRange("B10:I11").clear({applyTo:"contents"});verify(w,s,"C5",0,"OP-001 restored blank template");
 await finish(w,"OP-001","OP-001_Timesheet_and_Gross_Pay.xlsx",[[s.name,"A1:M15"]]);
}

// OP-002. Cash transactions, not an accrual profit or tax return.
{
 const [w,s]=make("Cash ledger","J",N,[16,21,33,17,15,16,16,17,24],"Income and expenditure tracker (OP-002)",[
 "Record each actual cash transaction once. Enter a positive amount and choose Income or Expense.",
 "The totals reflect valid recorded cash movements, not taxable profit. Flagged rows are excluded until corrected."
 ]);
 summary(s,"B5","C5","Cash income",`=SUM(G10:G${N})`,money);
 summary(s,"D5","E5","Cash expenditure",`=SUM(H10:H${N})`,money);
 summary(s,"F5","G5","Net cash",`=SUM(I10:I${N})`,money);
 summary(s,"H5","I5","Rows needing review",`=COUNTIFS(J10:J${N},"Missing input")+COUNTIFS(J10:J${N},"Invalid input")`,"0");
 header(s,"B9:J9",["Date","Category","Description / reference","Type","Amount (£)","Cash in (£)","Cash out (£)","Net cash (£)","Check"]);
 inp(s,`B10:F${N}`);inp(s,`B10:B${N}`,date);inp(s,`F10:F${N}`,money);
 calc(s,`G10:I${N}`,money);calc(s,`J10:J${N}`);
 s.getRange(`E10:E${N}`).dataValidation={rule:{type:"list",values:["Income","Expense"]}};
 validation(s,`F10:F${N}`,"decimal",0,1000000000);
 fill(s,10,"J",'=IF(COUNTA(B10:F10)=0,"",IF(OR(COUNT(B10,F10)<>2,E10=""),"Missing input",IF(OR(B10<=0,F10<0,AND(E10<>"Income",E10<>"Expense")),"Invalid input","OK")))');
 fill(s,10,"G",'=IF(J10="OK",IF(E10="Income",F10,0),"")');
 fill(s,10,"H",'=IF(J10="OK",IF(E10="Expense",F10,0),"")');
 fill(s,10,"I",'=IF(J10="OK",G10-H10,"")');
 warning(s,`J10:J${N}`,"J10");s.freezePanes.freezeRows(9);s.freezePanes.freezeColumns(2);
 s.getRange("B10:F12").values=[[46384,"Sales","Example","Income",500],[46385,"Fuel","Example","Expense",125],[46386,"Fees","Example","Expense",0]];
 verify(w,s,"C5",500,"OP-002 income");verify(w,s,"E5",125,"OP-002 expenditure and genuine zero");verify(w,s,"G5",375,"OP-002 net cash");
 set(s,"F11",-20);verify(w,s,"J11","Invalid input","OP-002 negative amount");verify(w,s,"G5",500,"OP-002 invalid row excluded");
 set(s,"F11",null);verify(w,s,"J11","Missing input","OP-002 missing amount");
 s.getRange("B10:F12").clear({applyTo:"contents"});verify(w,s,"G5",0,"OP-002 restored blank template");
 await finish(w,"OP-002","OP-002_Income_and_Expenditure.xlsx",[[s.name,"A1:J15"]]);
}

// OP-003. A blank draft and invoice ledger. No VAT or statutory-compliance claims.
{
 const [w,s]=make("Invoice register","K",N,[18,22,15,15,17,17,17,23,17,21],"Invoice draft and payment tracker (OP-003)",[
 "Record one invoice per row. Enter the as-of date in C6 to classify unpaid balances. Update amount received.",
 "Prepare the separate Invoice draft sheet before sending. This is a general recordkeeping template; verify invoice requirements."
 ]);
 set(s,"B6","As of date");inp(s,"C6",date);
 summary(s,"B5","C5","Invoiced",`=SUMIFS(F10:F${N},I10:I${N},"OK")`,money);
 summary(s,"D5","E5","Received",`=SUMIFS(G10:G${N},I10:I${N},"OK")`,money);
 summary(s,"F5","G5","Outstanding",`=SUM(H10:H${N})`,money);
 summary(s,"H5","I5","Rows needing review",`=COUNTIFS(I10:I${N},"Missing input")+COUNTIFS(I10:I${N},"Invalid input")`,"0");
 header(s,"B9:K9",["Invoice ID","Customer","Issue date","Due date","Invoice total (£)","Received (£)","Balance (£)","Check","Payment status","Notes"]);
 inp(s,`B10:G${N}`);inp(s,`D10:E${N}`,date);inp(s,`F10:G${N}`,money);inp(s,`K10:K${N}`);
 calc(s,`H10:H${N}`,money);calc(s,`I10:J${N}`);
 fill(s,10,"I",'=IF(COUNTA(B10:G10)=0,"",IF(OR(B10="",C10="",COUNT(D10:G10)<>4),"Missing input",IF(OR(D10<=0,E10<D10,F10<0,G10<0,G10>F10,COUNTIFS($B$10:$B$129,B10)>1),"Invalid input","OK")))');
 fill(s,10,"H",'=IF(I10="OK",ROUND(F10-G10,2),"")');
 fill(s,10,"J",'=IF(I10<>"OK","",IF(H10=0,"Paid",IF($C$6<=0,"Set as-of date",IF(E10<$C$6,"Overdue","Open"))))');
 warning(s,`I10:I${N}`,"I10");s.freezePanes.freezeRows(9);s.freezePanes.freezeColumns(3);
 validation(s,`F10:G${N}`,"decimal",0,1000000000);
 const d=w.worksheets.add("Invoice draft");
 layout(d,"F",29,[26,33,18,18,18],"Invoice draft (verify before issuing)",["Enter seller/customer details and invoice dates, then complete the line items.",
 "Non-tax invoice example. If taxes or statutory invoice fields apply, update the document appropriately before sending."]);
 set(d,"B5","Seller / contact");inp(d,"C5");set(d,"D5","Customer / contact");inp(d,"E5");
 set(d,"B6","Invoice number");inp(d,"C6");set(d,"D6","Issue date");inp(d,"E6",date);
 header(d,"B9:F9",["Description","Quantity","Unit price (£)","Line total (£)","Check"]);
 inp(d,"B10:D24");inp(d,"C10:C24",number);inp(d,"D10:D24",money);calc(d,"E10:E24",money);calc(d,"F10:F24");
 const ff=[],ee=[];for(let r=10;r<=24;r++){ff.push([`=IF(COUNTA(B${r}:D${r})=0,"",IF(OR(B${r}="",COUNT(C${r}:D${r})<>2),"Missing input",IF(OR(C${r}<0,D${r}<0),"Invalid input","OK")))`]);ee.push([`=IF(F${r}="OK",ROUND(C${r}*D${r},2),"")`]);}
 d.getRange("F10:F24").formulas=ff;d.getRange("E10:E24").formulas=ee;warning(d,"F10:F24","F10");
 set(d,"D26","Draft total");f(d,"E26","=SUM(E10:E24)");calc(d,"E26",money);
 set(d,"D27","Draft check");f(d,"E27",'=IF(OR(C5="",E5="",C6="",COUNT(E6)=0,COUNTIFS(F10:F24,"OK")=0,COUNTIFS(F10:F24,"Missing input")+COUNTIFS(F10:F24,"Invalid input")>0),"Review","Complete fields")');calc(d,"E27");
 set(s,"C6",46390);s.getRange("B10:G10").values=[["DEMO-1","Example",46380,46389,250,100]];
 verify(w,s,"H10",150,"OP-003 unpaid balance");verify(w,s,"J10","Overdue","OP-003 overdue");verify(w,s,"G5",150,"OP-003 outstanding summary");
 set(s,"G10",250);verify(w,s,"J10","Paid","OP-003 paid");set(s,"G10",260);verify(w,s,"I10","Invalid input","OP-003 overpayment review");
 set(s,"G10",0);s.getRange("B11:G11").values=[["DEMO-1","Example",46380,46389,250,0]];
 verify(w,s,"I10","Invalid input","OP-003 rejects duplicate invoice");s.getRange("B10:G11").clear({applyTo:"contents"});set(s,"C6",null);verify(w,s,"G5",0,"OP-003 restored ledger");
 set(d,"C5","Example seller");set(d,"E5","Example buyer");set(d,"C6","DEMO-1");set(d,"E6",46384);
 d.getRange("B10:D11").values=[["Example work",3,25],["Example item",2,10]];
 verify(w,d,"E26",95,"OP-003 draft total");verify(w,d,"E27","Complete fields","OP-003 draft field check");set(d,"D11",null);verify(w,d,"E27","Review","OP-003 draft missing line price");
 d.getRange("B10:D11").clear({applyTo:"contents"});for(const a of ["C5","E5","C6","E6"])set(d,a,null);verify(w,d,"E26",0,"OP-003 restored draft");
 await finish(w,"OP-003","OP-003_Invoice_Draft_and_Tracker.xlsx",[[s.name,"A1:K15"],[d.name,"A1:F28"]]);
}

// OP-004. Cash flows and simple accrued operating result are independent measures.
{
 const [w,s]=make("Forecast","J",21,[16,18,18,18,19,19,19,19,21],"12-month cash flow and profit calculator (OP-004)",[
 "Enter cash receipts/payments and recognised income/expenses separately; use 0 for a genuine nil amount.",
 "Opening cash is required for cash balances. Operating result excludes non-operating items, tax and accounting adjustments."
 ]);
 set(s,"B5","Opening cash (£)");inp(s,"C5",money);
 set(s,"B6","Month 1");inp(s,"C6","mmm yyyy");
 set(s,"E5","Year end cash");f(s,"F5",'=IF(H21="","",H21)');calc(s,"F5",money);
 set(s,"H5","12-month operating result");f(s,"I5",'=IF(COUNT(J10:J21)=12,SUM(J10:J21),"")');calc(s,"I5",money);
 header(s,"B9:J9",["Month","Cash receipts (£)","Cash payments (£)","Recognised income (£)","Recognised expenses (£)","Net cash flow (£)","Closing cash (£)","Cash input check","Operating result (£)"]);
 inp(s,"C10:F21",money);calc(s,"B10:B21","mmm yyyy");calc(s,"G10:H21",money);calc(s,"I10:I21");calc(s,"J10:J21",money);
 const month=[],net=[],ending=[],checks=[],profit=[];
 for(let r=10;r<=21;r++){
  month.push([r===10?'=IF($C$6="","",$C$6)':`=IF(B${r-1}="","",EDATE(B${r-1},1))`]);
  checks.push([`=IF(COUNTA(C${r}:D${r})=0,"",IF(COUNT(C${r}:D${r})<>2,"Missing input",IF(OR(C${r}<0,D${r}<0),"Invalid input","OK")))`]);
  net.push([`=IF(I${r}="OK",C${r}-D${r},"")`]);
  ending.push([r===10?'=IF(OR(COUNT($C$5)<>1,G10=""),"",$C$5+G10)':`=IF(OR(H${r-1}="",G${r}=""),"",H${r-1}+G${r})`]);
  profit.push([`=IF(OR(COUNT(E${r}:F${r})<>2,E${r}<0,F${r}<0),"",E${r}-F${r})`]);
 }
 for(const [col,v] of [["B",month],["G",net],["H",ending],["I",checks],["J",profit]])s.getRange(col+"10:"+col+"21").formulas=v;
 validation(s,"C10:F21","decimal",0,1000000000);warning(s,"I10:I21","I10");
 set(s,"C5",1000);set(s,"C6",46388);
 s.getRange("C10:F11").values=[[300,100,250,80],[0,50,0,50]];
 verify(w,s,"G10",200,"OP-004 cash flow");verify(w,s,"H10",1200,"OP-004 cash roll-forward");verify(w,s,"J10",170,"OP-004 operating result distinct from cash");
 verify(w,s,"H11",1150,"OP-004 zero receipts");set(s,"C10",null);verify(w,s,"I10","Missing input","OP-004 missing flow");verify(w,s,"H11","","OP-004 missing preceding balance");verify(w,s,"J10",170,"OP-004 independent result");
 set(s,"C10",300);const zero=Array.from({length:10},()=>[0,0,0,0]);s.getRange("C12:F21").values=zero;
 verify(w,s,"F5",1150,"OP-004 annual cash");verify(w,s,"I5",120,"OP-004 annual operating result");
 s.getRange("C10:F21").clear({applyTo:"contents"});set(s,"C5",null);set(s,"C6",null);verify(w,s,"F5","","OP-004 restored blank year-end");
 await finish(w,"OP-004","OP-004_Cash_Flow_and_Profit.xlsx",[[s.name,"A1:J21"]]);
}
await fs.writeFile(path.join(OUT,"workbook-test-results.json"),JSON.stringify({test_engine:"artifact-tool calculation and export",qualification:"local prototype only",tests},null,2)+"\n");
console.log("PASS",tests.length,"formula and edge-case checks");
