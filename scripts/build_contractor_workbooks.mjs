// Public, blank-input contractor administration prototypes (Batch 002).
// Run with the provided @oai/artifact-tool runtime and an output directory.
import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";
const OUT=process.argv[2]||"outputs";
await fs.mkdir(OUT,{recursive:true});
const end=129, start=10, tests=[];
const money='"£"#,##0.00;("£"#,##0.00)', num='#,##0.00', integer='0', date='dd/mm/yyyy';
const colors={dark:"#233B50",rule:"#336B87",input:"#FFF2CC",output:"#E8F2F6",warn:"#FCE8E6",blue:"#2459A0"};
const cell=(s,a,v)=>s.getRange(a).values=[[v]];
const formula=(s,a,v)=>s.getRange(a).formulas=[[v]];
const value=(s,a)=>s.getRange(a).values[0][0];
const clear=(s,a)=>s.getRange(a).clear({applyTo:"contents"});
function assert(w,s,a,want,name){
 w.recalculate(); const got=value(s,a);
 if(typeof want==="number"?typeof got!=="number"||Math.abs(got-want)>1e-7:got!==want)throw Error(name+" "+a+" expected "+JSON.stringify(want)+" actual "+JSON.stringify(got));
 tests.push({name,sheet:s.name,cell:a,expected:want,actual:got,result:"PASS"});
}
function book(){const w=Workbook.create({defaultFont:"Helvetica Neue"});w.calculationSettings={mode:"autoNoTable",iterate:true,iterateCount:100,iterateDelta:0.001};return w;}
function sheet(w,name,last,widths,title,headers,notes){
 const s=w.worksheets.add(name);
 const body=s.getRange("B2:"+last+end);
 body.format.font={name:"Helvetica Neue",size:10,color:colors.dark};body.format.verticalAlignment="center";body.format.rowHeight=14;
 s.showGridLines=false;s.getRange("A:A").format.columnWidth=2.83203125;
 for(let i=0;i<widths.length;i++)s.getRangeByIndexes(1,i+1,end-1,1).format.columnWidth=widths[i];
 cell(s,"B2",title);cell(s,"B3",name);s.getRange("B2").format.font={name:"Helvetica Neue",size:14,bold:true,color:colors.dark};
 s.getRange("B2:"+last+"2").format.borders={bottom:{style:"thin",color:colors.rule}};s.getRange("B2:"+last+"2").format.rowHeight=23;
 s.getRange("B3").format.font.color=colors.rule;
 for(let i=0;i<notes.length;i++){cell(s,"B"+(7+i),notes[i]);s.getRange("B"+(7+i)).format.font.italic=true;}
 const h=s.getRange("B9:"+last+"9");h.values=[headers];h.format={fill:colors.dark,font:{name:"Helvetica Neue",size:10,bold:true,color:"#FFFFFF"},horizontalAlignment:"center",verticalAlignment:"center",wrapText:true,rowHeight:28};
 s.freezePanes.freezeRows(9);
 s.printLayout={orientation:"landscape",fitToPage:true,fitToWidth:1,fitToHeight:0,margins:{left:.25,right:.25,top:.25,bottom:.25,header:.1,footer:.1}};
 return s;
}
function input(s,a,fmt){const r=s.getRange(a);r.format.fill=colors.input;r.format.font.color=colors.blue;if(fmt)r.setNumberFormat(fmt);}
function result(s,a,fmt){const r=s.getRange(a);r.format.fill=colors.output;r.format.font.color="#000000";if(fmt)r.setNumberFormat(fmt);}
function metric(s,label,a,b,fx,fmt){cell(s,a,label);s.getRange(a).format.font.bold=true;formula(s,b,fx);result(s,b,fmt);s.getRange(b).format.font.bold=true;}
function control(s,label,a,b,fmt){cell(s,a,label);input(s,b,fmt);}
function list(s,range,values){s.getRange(range).dataValidation={rule:{type:"list",values}};}
function fill(s,col,fx,fmt){formula(s,col+start,fx);s.getRange(col+start+":"+col+end).fillDown();result(s,col+start+":"+col+end,fmt);}
function warn(s,col,cond){s.getRange(col+start+":"+col+end).conditionalFormats.addCustom(cond,{fill:colors.warn,font:{bold:true,color:"#972A26"}});}
const rows=(col)=>col+start+":"+col+end;
const activeDate=(ref)=>'AND(COUNT('+ref+')=1,'+ref+'>0,'+ref+'=INT('+ref+'))';
const dateWindow='AND(COUNT($C$5,$F$5)=2,$C$5>0,$C$5=INT($C$5),$F$5>=0,$F$5=INT($F$5))';
const due=(check,dt,stop)=>'=IF('+check+'="","",IF('+check+'<>"OK","Review row",IF('+stop+',"Closed",IF('+dt+'="","No date",IF(NOT('+dateWindow+'),"Set review date/window",IF('+dt+'<$C$5,"Overdue",IF('+dt+'=$C$5,"Due today",IF('+dt+'<=$C$5+$F$5,"Due soon","Later"))))))))';
async function finish(w,id,file,sheets){
 w.recalculate();
 const err=await w.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",options:{useRegex:true,maxResults:25},summary:"final formula scan"});
 if(!err.ndjson.includes("matched 0 entries"))throw Error(err.ndjson);
 for(const [name,range] of sheets){
   const b=await w.render({sheetName:name,range,scale:1});
   await fs.writeFile(path.join(OUT,id+"-"+name.replaceAll(" ","_")+".png"),new Uint8Array(await b.arrayBuffer()));
 }
 const x=await SpreadsheetFile.exportXlsx(w);await x.save(path.join(OUT,file));console.log(id+" exported");
}
// OP-101: journeys and actual vehicle costs remain separate bases.
{
 const w=book();
 const s=sheet(w,"Mileage","L",[16,16,19,27,15,15,16,15,15,19,22],"Mileage and vehicle expense calculator (OP-101)",["Trip ID","Date","Vehicle ID","Purpose / route","Type","Start miles","End miles","Journey miles","Business miles","Estimate (£)","Check"],["Enter a unique trip ID and odometer readings. Enter a nonnegative rate in C5 to calculate a business mileage estimate.","Actual fuel and other costs are on Vehicle costs. Do not add the mileage estimate to actual costs or treat it as a tax claim."]);
 const v=sheet(w,"Vehicle costs","K",[16,16,19,16,27,17,18,18,16,24],"Actual vehicle expenditure (OP-101)",["Expense ID","Date","Vehicle ID","Type","Supplier / note","Fuel litres","Amount paid (£)","£ per litre","Fuel spend (£)","Check"],["Record each actual expense once. Fuel requires litres and amount; other expenses require amount only.","Fuel spend is included in total spend. Do not add it to the total or combine actual costs with mileage estimates."]);
 control(s,"Rate (£/mi)","B5","C5",money);
 metric(s,"Business miles","E5","F5","=SUM(J10:J129)",num);
 metric(s,"Mileage estimate","H5","I5",'=IF(AND(COUNT(C5)=1,C5>=0),SUM(K10:K129),"")',money);
 metric(s,"Review rows","K5","L5",'=COUNTIF(L10:L129,"Missing input")+COUNTIF(L10:L129,"Invalid input")+COUNTIF(L10:L129,"Duplicate ID")',integer);
 input(s,"B10:H129");input(s,rows("C"),date);input(s,"G10:H129",num);list(s,rows("F"),["Business","Personal"]);
 fill(s,"L",'=IF(COUNTA(B10:H10)=0,"",IF(OR(B10="",D10="",E10="",F10="",COUNT(C10,G10:H10)<>3),"Missing input",IF(COUNTIF($B$10:$B$129,B10)>1,"Duplicate ID",IF(OR(C10<=0,C10<>INT(C10),G10<0,H10<G10,AND(F10<>"Business",F10<>"Personal")),"Invalid input","OK"))))');
 fill(s,"I",'=IF(L10="OK",H10-G10,"")',num);fill(s,"J",'=IF(L10="OK",IF(F10="Business",I10,0),"")',num);
 fill(s,"K",'=IF(AND(L10="OK",COUNT($C$5)=1,$C$5>=0),ROUND(J10*$C$5,2),"")',money);
 warn(s,"L",'=AND(L10<>"",L10<>"OK")');
 metric(v,"Total spend","B5","C5",'=SUMIF(K10:K129,"OK",H10:H129)',money);
 metric(v,"Fuel spend","E5","F5","=SUM(J10:J129)",money);
 metric(v,"Review rows","H5","I5",'=COUNTIF(K10:K129,"Missing input")+COUNTIF(K10:K129,"Invalid input")+COUNTIF(K10:K129,"Duplicate ID")',integer);
 input(v,"B10:H129");input(v,rows("C"),date);input(v,rows("G"),num);input(v,rows("H"),money);list(v,rows("E"),["Fuel","Maintenance","Insurance","Parking","Other"]);
 fill(v,"K",'=IF(COUNTA(B10:H10)=0,"",IF(OR(B10="",D10="",E10="",COUNT(C10,H10)<>2,AND(E10="Fuel",COUNT(G10)<>1)),"Missing input",IF(COUNTIF($B$10:$B$129,B10)>1,"Duplicate ID",IF(OR(C10<=0,C10<>INT(C10),H10<0,AND(E10="Fuel",G10<=0),AND(E10<>"Fuel",G10<>""),AND(E10<>"Fuel",E10<>"Maintenance",E10<>"Insurance",E10<>"Parking",E10<>"Other")),"Invalid input","OK"))))');
 fill(v,"I",'=IF(AND(K10="OK",E10="Fuel"),H10/G10,"")',money);
 fill(v,"J",'=IF(K10="OK",IF(E10="Fuel",H10,0),"")',money);warn(v,"K",'=AND(K10<>"",K10<>"OK")');
 s.getRange("B10:H10").values=[["T1",46385,"V1","Client","Business",100,140]];
 assert(w,s,"J10",40,"OP-101 business miles without rate");assert(w,s,"I5","","OP-101 rate not assumed");cell(s,"C5",0);assert(w,s,"I5",0,"OP-101 explicit zero rate");
 cell(s,"C5",0.25);assert(w,s,"I5",10,"OP-101 editable mileage rate");
 s.getRange("B69:H69").values=[["T2",46386,"V1","Personal","Personal",140,150]];assert(w,s,"J69",0,"OP-101 personal miles excluded");
 s.getRange("B129:H129").values=[["T3",46386,"V1","Err","Business",200,190]];assert(w,s,"L129","Invalid input","OP-101 reversed miles");assert(w,s,"F5",40,"OP-101 invalid row excluded");
 cell(s,"B69","T1");assert(w,s,"L10","Duplicate ID","OP-101 duplicate trip");assert(w,s,"F5",0,"OP-101 duplicates excluded");
 v.getRange("B10:H10").values=[["E1",46385,"V1","Fuel","Station",30,45]];assert(w,v,"I10",1.5,"OP-101 cost per litre");assert(w,v,"C5",45,"OP-101 total actual spend");
 v.getRange("B129:H129").values=[["E2",46386,"V1","Parking","Client",null,10]];assert(w,v,"C5",55,"OP-101 other expenses");assert(w,v,"F5",45,"OP-101 fuel subtotal");
 cell(v,"G10",0);assert(w,v,"K10","Invalid input","OP-101 zero litres invalid");assert(w,v,"C5",10,"OP-101 excludes invalid expense");
 clear(s,"C5");clear(s,"B10:H10");clear(s,"B69:H69");clear(s,"B129:H129");clear(v,"B10:H10");clear(v,"B129:H129");
 assert(w,s,"F5",0,"OP-101 reset miles");assert(w,v,"C5",0,"OP-101 reset costs");
 await finish(w,"OP-101","OP-101_Mileage_and_Vehicle_Expenses.xlsx",[["Mileage","A1:L15"],["Vehicle costs","A1:K15"]]);
}
// OP-103: expiry tracking is recordkeeping, not a credential or competence decision.
{
 const w=book(),s=sheet(w,"Training register","M",[17,18,27,20,18,18,17,18,23,24,25,24],"Training and certification register (OP-103)",["Record ID","Person ID","Qualification / course","Evidence ref","Issue date","Expiry basis","Expiry date","Evidence checked","Owner / action","Input check","Expiry status","Evidence status"],["Use a unique record ID. Choose Dated or No expiry stated; only mark evidence checked after reviewing it.","Enter review date and reminder days. Expiry tracking does not establish competence, authenticity or authorisation to work."]);
 control(s,"Review date","B5","C5",date);control(s,"Reminder days","E5","F5",integer);
 metric(s,"Overdue","H5","I5",'=COUNTIF(L10:L129,"Overdue")',integer);metric(s,"Evidence to check","K5","L5",'=COUNTIF(M10:M129,"Evidence to check")',integer);
 input(s,"B10:J129");input(s,rows("F"),date);input(s,rows("H"),date);list(s,rows("G"),["Dated","No expiry stated"]);list(s,rows("I"),["Not checked","Checked"]);
 fill(s,"K",'=IF(COUNTA(B10:J10)=0,"",IF(OR(B10="",C10="",D10="",COUNT(F10)<>1,G10="",I10="",AND(G10="Dated",COUNT(H10)<>1)),"Missing input",IF(COUNTIF($B$10:$B$129,B10)>1,"Duplicate ID",IF(OR(F10<=0,F10<>INT(F10),AND(G10="Dated",OR(H10<F10,H10<>INT(H10))),AND(G10="No expiry stated",H10<>""),AND(G10<>"Dated",G10<>"No expiry stated"),AND(I10<>"Checked",I10<>"Not checked"),AND(I10="Checked",E10="")),"Invalid input","OK"))))');
 fill(s,"L",'=IF(K10="","",IF(K10<>"OK","Review row",IF(G10="No expiry stated","No expiry stated",IF(NOT('+dateWindow+'),"Set review date/window",IF(H10<$C$5,"Overdue",IF(H10=$C$5,"Due today",IF(H10<=$C$5+$F$5,"Due soon","Later")))))))');
 fill(s,"M",'=IF(K10="","",IF(K10<>"OK","Review row",IF(I10="Checked","Evidence checked","Evidence to check")))');
 warn(s,"K",'=AND(K10<>"",K10<>"OK")');warn(s,"L",'=OR(L10="Overdue",L10="Due today",L10="Review row",L10="Set review date/window")');warn(s,"M",'=M10="Evidence to check"');
 s.getRange("B10:J10").values=[["R1","P1","Example","Ref",46300,"Dated",46384,"Not checked","Review"]];
 assert(w,s,"L10","Set review date/window","OP-103 blank controls");
 cell(s,"C5",46385);cell(s,"F5",7);assert(w,s,"L10","Overdue","OP-103 expired");assert(w,s,"I5",1,"OP-103 overdue count");assert(w,s,"M10","Evidence to check","OP-103 evidence distinct");
 cell(s,"H10",46385);assert(w,s,"L10","Due today","OP-103 exact boundary");cell(s,"H10",46392);assert(w,s,"L10","Due soon","OP-103 reminder inclusive");cell(s,"H10",46393);assert(w,s,"L10","Later","OP-103 past reminder");
 cell(s,"I10","Checked");assert(w,s,"M10","Evidence checked","OP-103 checked evidence");
 s.getRange("B129:J129").values=[["R2","P2","Example 2",null,46300,"No expiry stated",null,"Not checked","Review"]];assert(w,s,"L129","No expiry stated","OP-103 explicit no expiry");
 cell(s,"B129","R1");assert(w,s,"K129","Duplicate ID","OP-103 duplicate record");cell(s,"B129","R2");cell(s,"H129",46390);assert(w,s,"K129","Invalid input","OP-103 conflicting expiry basis");
 clear(s,"B10:J10");clear(s,"B129:J129");clear(s,"C5");clear(s,"F5");assert(w,s,"I5",0,"OP-103 reset");
 await finish(w,"OP-103","OP-103_Training_and_Certification_Register.xlsx",[["Training register","A1:M15"]]);
}
// OP-104: inventory and administrative service reminders.
{
 const w=book(),s=sheet(w,"Asset register","M",[17,27,19,20,22,17,17,17,17,23,23,25],"Equipment and asset register (OP-104)",["Asset ID","Equipment / item","Category","Custodian","Location","Purchase date","Purchase cost (£)","Service due","Status","Reference / notes","Input check","Service reminder"],["Enter one asset per ID and the original purchase cost (zero is valid). Enter an optional service reminder date.","Review date and reminder days are editable. Retired items are excluded from active purchase cost; reminders do not certify safety."]);
 control(s,"Review date","B5","C5",date);control(s,"Reminder days","E5","F5",integer);
 metric(s,"Active/ stored cost","H5","I5",'=SUMIFS(H10:H129,L10:L129,"OK",J10:J129,"Active")+SUMIFS(H10:H129,L10:L129,"OK",J10:J129,"Stored")',money);
 metric(s,"Overdue","K5","L5",'=COUNTIF(M10:M129,"Overdue")',integer);
 input(s,"B10:K129");input(s,rows("G"),date);input(s,rows("H"),money);input(s,rows("I"),date);list(s,rows("J"),["Active","Stored","Retired"]);
 fill(s,"L",'=IF(COUNTA(B10:K10)=0,"",IF(OR(B10="",C10="",J10="",COUNT(G10:H10)<>2),"Missing input",IF(COUNTIF($B$10:$B$129,B10)>1,"Duplicate ID",IF(OR(G10<=0,G10<>INT(G10),H10<0,AND(I10<>"",OR(COUNT(I10)<>1,I10<=0,I10<>INT(I10))),AND(J10<>"Active",J10<>"Stored",J10<>"Retired")),"Invalid input","OK"))))');
 fill(s,"M",due("L10","I10",'J10="Retired"'));
 warn(s,"L",'=AND(L10<>"",L10<>"OK")');warn(s,"M",'=OR(M10="Overdue",M10="Due today",M10="Review row",M10="Set review date/window")');
 s.getRange("B10:K10").values=[["A1","Drill","Tools","P1","Store",46300,250,46380,"Active","Ref"]];
 assert(w,s,"I5",250,"OP-104 asset purchase cost");assert(w,s,"M10","Set review date/window","OP-104 missing date controls");cell(s,"C5",46385);cell(s,"F5",5);assert(w,s,"M10","Overdue","OP-104 overdue");assert(w,s,"L5",1,"OP-104 count");
 cell(s,"I10",46390);assert(w,s,"M10","Due soon","OP-104 inclusive window");cell(s,"I10",46391);assert(w,s,"M10","Later","OP-104 outside window");
 s.getRange("B69:K69").values=[["A2","Tool","Tools","P1","Store",46301,0,null,"Stored",""]];assert(w,s,"L69","OK","OP-104 zero purchase cost");assert(w,s,"M69","No date","OP-104 no date");
 cell(s,"J10","Retired");assert(w,s,"M10","Closed","OP-104 retired reminder closed");assert(w,s,"I5",0,"OP-104 retired excluded");
 cell(s,"B69","A1");assert(w,s,"L10","Duplicate ID","OP-104 duplicate ID");
 clear(s,"B10:K10");clear(s,"B69:K69");clear(s,"C5");clear(s,"F5");assert(w,s,"I5",0,"OP-104 reset");
 await finish(w,"OP-104","OP-104_Equipment_and_Asset_Register.xlsx",[["Asset register","A1:M15"]]);
}
// OP-008: job and action registers; cross-sheet job linkage is checked by ID.
{
 const w=book();
 const s=sheet(w,"Job register","M",[16,23,25,27,20,18,18,18,18,23,21,25],"Construction administration job register (OP-008)",["Job ID","Customer","Site","Scope / description","Owner","Start date","Due date","Job status","Quoted value (£)","Reference / notes","Input check","Due status"],["Enter unique job IDs, owner, dates and status. Quoted values are optional and are not recognised revenue.","Use the Action register to track follow-ups. This is an administrative record, not a safety plan or compliance certificate."]);
 const a=sheet(w,"Action register","K",[18,18,31,21,18,18,23,26,23,25],"Construction administration action register (OP-008)",["Action ID","Job ID","Action","Owner","Due date","Status","Evidence / reference","Input check","Job link","Due status"],["Each action needs a unique action ID and a matching valid job ID. Record owner and due date.","Enter an independent review date and reminder window; no safety-critical sign-off is implied."]);
 control(s,"Review date","B5","C5",date);control(s,"Reminder days","E5","F5",integer);
 metric(s,"Quoted open jobs","H5","I5",'=SUMIFS(J10:J129,L10:L129,"OK",I10:I129,"Planned")+SUMIFS(J10:J129,L10:L129,"OK",I10:I129,"In progress")',money);
 metric(s,"Overdue jobs","K5","L5",'=COUNTIF(M10:M129,"Overdue")',integer);
 input(s,"B10:K129");input(s,"G10:H129",date);input(s,rows("J"),money);list(s,rows("I"),["Planned","In progress","Complete","Cancelled"]);
 fill(s,"L",'=IF(COUNTA(B10:K10)=0,"",IF(OR(B10="",C10="",D10="",E10="",F10="",I10="",COUNT(G10:H10)<>2),"Missing input",IF(COUNTIF($B$10:$B$129,B10)>1,"Duplicate ID",IF(OR(G10<=0,G10<>INT(G10),H10<G10,H10<>INT(H10),AND(J10<>"",OR(COUNT(J10)<>1,J10<0)),AND(I10<>"Planned",I10<>"In progress",I10<>"Complete",I10<>"Cancelled")),"Invalid input","OK"))))');
 fill(s,"M",due("L10","H10",'OR(I10="Complete",I10="Cancelled")'));
 warn(s,"L",'=AND(L10<>"",L10<>"OK")');warn(s,"M",'=OR(M10="Overdue",M10="Due today",M10="Review row",M10="Set review date/window")');
 control(a,"Review date","B5","C5",date);control(a,"Reminder days","E5","F5",integer);
 metric(a,"Overdue actions","H5","I5",'=COUNTIF(K10:K129,"Overdue")',integer);
 input(a,"B10:H129");input(a,rows("F"),date);list(a,rows("G"),["Open","In progress","Complete","Cancelled"]);
 fill(a,"I",'=IF(COUNTA(B10:H10)=0,"",IF(OR(B10="",C10="",D10="",E10="",G10="",COUNT(F10)<>1),"Missing input",IF(COUNTIF($B$10:$B$129,B10)>1,"Duplicate ID",IF(OR(F10<=0,F10<>INT(F10),AND(G10<>"Open",G10<>"In progress",G10<>"Complete",G10<>"Cancelled")),"Invalid input","OK"))))');
 fill(a,"J",'=IF(I10="","",IF(I10<>"OK","Review row",IF(COUNTIFS(\'Job register\'!$B$10:$B$129,C10,\'Job register\'!$L$10:$L$129,"OK")=1,"Linked","Job not valid")))');
 fill(a,"K",'=IF(I10="","",IF(OR(I10<>"OK",J10<>"Linked"),"Review row",IF(OR(G10="Complete",G10="Cancelled"),"Closed",IF(NOT('+dateWindow+'),"Set review date/window",IF(F10<$C$5,"Overdue",IF(F10=$C$5,"Due today",IF(F10<=$C$5+$F$5,"Due soon","Later")))))))');
 warn(a,"I",'=AND(I10<>"",I10<>"OK")');warn(a,"J",'=AND(J10<>"",J10<>"Linked")');warn(a,"K",'=OR(K10="Overdue",K10="Due today",K10="Review row",K10="Set review date/window")');
 cell(s,"C5",46385);cell(s,"F5",10);cell(a,"C5",46385);cell(a,"F5",10);
 s.getRange("B10:K10").values=[["J1","Client","Site","Admin job","P1",46300,46384,"In progress",500,"Ref"]];
 assert(w,s,"I5",500,"OP-008 open quoted value");assert(w,s,"M10","Overdue","OP-008 overdue job");
 a.getRange("B10:H10").values=[["X1","J1","Follow up","P1",46384,"Open","Ref"]];assert(w,a,"J10","Linked","OP-008 job linkage");assert(w,a,"I5",1,"OP-008 overdue action");
 cell(a,"C10","missing");assert(w,a,"J10","Job not valid","OP-008 missing job link");assert(w,a,"I5",0,"OP-008 invalid link excluded");cell(a,"C10","J1");cell(a,"G10","Complete");assert(w,a,"K10","Closed","OP-008 completed action");
 cell(s,"I10","Complete");assert(w,s,"I5",0,"OP-008 completed quote excluded");assert(w,s,"M10","Closed","OP-008 completed job");
 s.getRange("B129:K129").values=[["J2","Client","Site","Other job","P2",46390,46389,"Planned",0,"Ref"]];assert(w,s,"L129","Invalid input","OP-008 reversed dates");
 clear(s,"B10:K10");clear(s,"B129:K129");clear(a,"B10:H10");clear(s,"C5");clear(s,"F5");clear(a,"C5");clear(a,"F5");assert(w,a,"I5",0,"OP-008 reset");
 await finish(w,"OP-008","OP-008_Construction_Administration.xlsx",[["Job register","A1:M15"],["Action register","A1:K15"]]);
}
await fs.writeFile(path.join(OUT,"workbook-test-results.json"),JSON.stringify({test_engine:"artifact-tool calculation and export",qualification:"local prototype only",tests},null,2)+"\n");
console.log("PASS",tests.length,"formula and edge-case checks");
