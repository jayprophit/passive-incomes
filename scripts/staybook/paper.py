"""Vector A4 originals. All layout coordinates are in points from the top edge."""
from io import BytesIO
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

INK, TEAL, SAND = "#142E40","#156760","#F5CB88"
MIST, FAINT, WARM, RULE = "#E5F0ED","#516472","#FAF4E8","#B6C6C9"
REG, BOLD, SERIF = "Helvetica","Helvetica-Bold","Times-Roman"
HEAD = {
    "OP-212":[("Stay ref.","S01"),("Arrival","27 Feb 2028"),("Departure","03 Mar 2028"),
              ("Basis","Monthly"),("Rate","GBP 870")],
    "OP-213":[("Unit ref.","Quay-4"),("Arrival","27 Feb 2028"),("Departure","03 Mar 2028"),("Checked by","T1")],
    "OP-214":[("Unit ref.","Quay-4"),("From","27 Feb 2028"),("To","03 Mar 2028"),("Reviewed by","T1")],
    "OP-215":[("Unit ref.","Quay-4"),("Entry references","I01 / I02"),("Review lead","T1"),("Reviewed","03 Mar 2028")],
    "OP-216":[("Account ref.","Quay-4"),("As of","03 Mar 2028"),("Currency","GBP"),("Checked by","T1")],
}
PROMPTS = {
    "OP-212":["Total nights","Total charge / currency","Calculation checked by"],
    "OP-213":["Pending checks","Review needed","Evidence references"],
    "OP-214":["Total issued","Total returned","Items still out"],
    "OP-215":["Still open","Next review","Responsible reference"],
    "OP-216":["Total charges","Payments and credits","Balance / credit"],
}
NOTES = {
    "OP-212":["Count arrival through the night before departure. For a calendar rate, use a separate row",
              "for each month and round each subtotal to two decimals. Use 7 for a week or 1 for a night.",
              "Write the agreed rate basis above. Record any rounding difference and its reason below."],
    "OP-213":["Describe the same feature twice. Put the item reference next to the area. Mark each item",
              "pending, unchanged, for review or resolved. Record any evidence file reference below.",
              "Keep photographs separately. Record observations without deciding who is responsible."],
    "OP-214":["Use one row per issue or return. Check the outstanding quantity by item and holder before",
              "accepting a return. Record only neutral references. Omit access codes and lock details.",
              "At handover, list outstanding items and the person’s reference below."],
    "OP-215":["Use one row per observation. Include its reference and local time. Give any open item",
              "a review date. Record the closure date and the outcome together in the notes below.",
              "For longer observations, use a continuation sheet with the same entry reference."],
    "OP-216":["Use one currency. Enter amounts as positive values. Add charges and subtract payments",
              "and credits. Carry the running balance to each row. Label a negative balance as credit.",
              "Use the space below to record any entry you still need to reconcile."],
}
TASKS = {
    "OP-212":("What happens if departure moves to 4 March?", "March includes a third night. The new total is GBP 174.19."),
    "OP-213":("What would you check next?", "Compare the shelf with its arrival record. Inspect the handle before closing the review."),
    "OP-214":("H1 returns one more fob. What should the new count be?", "Zero. Do not enter another return without a matching issue."),
    "OP-215":("Does a scheduled review close the entry?", "No. Record an outcome and a closure date after checking what happened."),
    "OP-216":("What happens if a further GBP 45 payment is recorded?", "The balance becomes a GBP 5.00 credit. Keep the original entries in the statement."),
}
WIDTHS = {
    "OP-212":[149,78,78,98,112], "OP-213":[111,103,111,82,108],
    "OP-214":[126,108,95,100,86], "OP-215":[131,113,69,88,114],
    "OP-216":[98,93,134,86,104]
}


class Paper:
    def __init__(self):
        self.buf=BytesIO()
        self.c=Canvas(self.buf,pagesize=A4,invariant=1,pageCompression=1)
        self.c.setAuthor("Passive Incomes / Staybook")
        self.c.setTitle("Staybook | Worksheets and practice cases")
        self.height=A4[1]

    def text(self,x,y,s,size=11,font=REG,colour=INK,limit=519):
        width=stringWidth(s,font,size)
        if width>limit+.2 or x+width>558:
            raise ValueError((s,round(width),limit))
        self.c.setFillColor(HexColor(colour))
        self.c.setFont(font,size)
        self.c.drawString(x,self.height-y,s)

    def line(self,x,y,X,Y,colour=RULE,weight=.65):
        self.c.setStrokeColor(HexColor(colour));self.c.setLineWidth(weight)
        self.c.line(x,self.height-y,X,self.height-Y)

    def box(self,x,y,w,h,colour,radius=7):
        self.c.setFillColor(HexColor(colour))
        self.c.roundRect(x,self.height-y-h,w,h,radius,stroke=0,fill=1)

    def entry(self,x,y,w,h,name,title,bg="#FFFFFF",chars=20):
        self.c.acroForm.textfield(
            name=name, tooltip=title, x=x, y=self.height-y-h, width=w, height=h,
            fontName="Helvetica", fontSize=9, textColor=HexColor(INK),
            fillColor=HexColor(bg), borderWidth=0, forceBorder=False, maxlen=chars,
            annotationFlags="print")

    def grid(self,code,form,practice):
        top=289
        step=35 if practice else 36
        self.box(40,top,515,31,INK,4)
        n=4 if practice else 7
        if not practice:
            for i in range(1,n,2):
                self.box(40,top+31+i*step,515,step,"#F4F7F6",0)
        x=40
        cols=WIDTHS[code]
        assert sum(cols)==515
        for i,(name,w) in enumerate(zip(form["notes"],cols)):
            self.text(x+7,top+20,name,9.4,BOLD,"#FFFFFF",w-13)
            if i:self.line(x,top+31,x,top+31+n*step)
            if practice:
                for r,row in enumerate(form["example"]):
                    self.text(x+7,top+53+r*step,row[i],10.1,REG,INK,w-12)
            else:
                for r in range(n):
                    self.entry(x+3,top+35+r*step,w-6,step-8,code+"-r%d-c%d"%(r,i),
                               f"{name}, row {r+1}","#F4F7F6" if r%2 else "#FFFFFF",min(26,(w-9)//5))
            x+=w
        for r in range(n):
            yy=top+31+(r+1)*step
            self.line(40,yy,555,yy)

    def page(self,code,form,practice):
        self.box(40,29,27,30,INK,5)
        self.box(46,35,15,20,SAND,7)
        self.box(46,43,15,12,SAND,0)
        self.box(50,40,7,15,TEAL,3)
        self.box(50,48,7,7,TEAL,0)
        self.text(76,51,"Staybook",21,SERIF)
        self.text(337,48,code+"     /     "+("PRACTICE   •   FICTIONAL" if practice else "BLANK WORKSHEET"),9.4,BOLD,TEAL)
        self.line(40,72,555,72,INK,1.25)
        self.text(40,114,form["name"],33,SERIF)
        for i,line in enumerate(NOTES[code]):
            self.text(40,139+15*i,line,10.7,REG,FAINT)
        self.box(40,190,515,70,WARM if practice else MIST)
        fields=HEAD[code]
        delta=515/len(fields)
        for i,(name,value) in enumerate(fields):
            x=50+i*delta
            self.text(x,211,name.upper(),8.6,BOLD,TEAL,delta-15)
            if practice:self.text(x,240,value,11.1,BOLD,INK,delta-16)
            else:
                self.entry(x,218,delta-21,25,f"{code}-top{i}",name,MIST,int((delta-21)/5))
                self.line(x,245,x+delta-21,245,FAINT)
        self.text(40,280,"WORKED EXAMPLE" if practice else "ENTRIES",9,BOLD,TEAL)
        self.grid(code,form,practice)
        if practice:
            self.box(40,482,515,110,MIST)
            self.text(54,516,form["outcome"],20,SERIF,INK,479)
            for i,v in enumerate(form["explainer"]):self.text(54,545+i*17,v,10.4,REG,INK,485)
            q,answer=TASKS[code]
            self.text(40,632,"TRY A CHANGE",9.5,BOLD,TEAL)
            self.text(40,660,q,13,BOLD)
            self.line(40,696,555,696)
            self.text(40,724,answer,10.4)
        else:
            for i,name in enumerate(PROMPTS[code]):
                x=40+i*175
                self.text(x,601,name,10.4,BOLD,TEAL,163)
                self.entry(x,606,161,25,f"{code}-total{i}",name,chars=30)
                self.line(x,633,x+161,633,FAINT)
            self.text(40,663,"NOTES AND FOLLOW-UP",9,BOLD,TEAL)
            for j,y in enumerate((690,716,742),1):
                self.entry(40,y-22,515,21,f"{code}-note{j}",f"Follow-up note {j}",chars=98)
                self.line(40,y,555,y)
            self.text(40,757,"Manual form. Use the browser tool for automatic checks and totals.",9,REG,TEAL)
        self.line(40,765,555,765)
        words=form["boundary"].split()
        line="";y=784
        for w in words:
            if stringWidth(line+" "+w,REG,9.5)>507:
                self.text(40,y,line,9.5,REG,FAINT);y+=13;line=""
            line=(line+" "+w).strip()
        self.text(40,y,line,9.5,REG,FAINT)
        self.c.showPage()


def draw(forms):
    book=Paper()
    for practice in [False,True]:
        for code,form in forms.items():
            book.page(code,form,practice)
    book.c.save()
    return book.buf.getvalue()
