"""A4 AcroForm originals for manual use. Application calculations run in HTML only."""
from io import BytesIO
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import stringWidth
from sheets import JOBS, REPORTS, PEOPLE, ASSETS

NAVY,TEAL,SOFT,PALE,RULE,GOLD="#183844","#08665f","#405865","#eff5f3","#92b0ac","#ffcb78"
REG,BOLD,SERIF="Helvetica","Helvetica-Bold","Times-Roman"
ROWS={
    JOBS:[[("Job",105),("Work package",208),("Lead",91),("Unit",111)],
          [("Planned start",108),("Target finish",107),("Planned units",94),("Done",74),("Finished on",132)],
          [("Open reports and outstanding hires",515)]],
    REPORTS:[[("Report",98),("Job",95),("Report type",125),("Observed on",105),("Owner",92)],
             [("Observation and action",515)],
             [("Follow up by",110),("Closed on",110),("Outcome",295)]],
    PEOPLE:[[("Entry",115),("Staff code",109),("Course code",146),("Evidence reference",145)],
            [("Completed on",166),("Review on",166),("Reviewer code",183)],
            [("Evidence check and next action",515)]],
    ASSETS:[[("Entry",100),("Equipment code",136),("Task code",124),("Record reference",155)],
            [("Service date",160),("Next review",155),("Reviewer code",200)],
            [("Work recorded",515)]],
}


def draw(forms):
    buf=BytesIO()
    c=Canvas(buf,pagesize=A4,invariant=1,pageCompression=1)
    c.setTitle("Site Desk | Supervisor forms")
    c.setAuthor("Passive Incomes / Site Desk")
    height=A4[1]

    def text(x,y,s,size=10,font=REG,color=NAVY,w=515):
        if stringWidth(s,font,size)>w or x+stringWidth(s,font,size)>557:
            raise ValueError(s)
        c.setFillColor(HexColor(color))
        c.setFont(font,size)
        c.drawString(x,height-y,s)

    def box(x,y,w,h,color,r=5):
        c.setFillColor(HexColor(color))
        c.roundRect(x,height-y-h,w,h,r,fill=1,stroke=0)

    def line(y,x=40,w=515):
        c.setStrokeColor(HexColor(RULE))
        c.setLineWidth(.65)
        c.line(x,height-y,x+w,height-y)

    def field(x,y,w,name,label):
        c.acroForm.textfield(name=oid+"-"+name,tooltip=label,x=x,y=height-y-24,width=w,height=24,
                             fontName=REG,fontSize=9,textColor=HexColor(NAVY),fillColor=HexColor(PALE),
                             borderWidth=0,forceBorder=False,annotationFlags="print",maxlen=int((w-8)//5.4))
        line(y+24,x,w)

    for page,(oid,spec) in enumerate(forms.items(),1):
        box(40,30,31,31,NAVY)
        for j,width in enumerate([17,17,10]):
            box(47,38+j*6,width,3,GOLD,0)
        text(81,52,"Site Desk",20,BOLD)
        text(373,50,oid+"     /     MANUAL RECORD     "+str(page).zfill(2),9.6,BOLD,TEAL)
        line(75)
        text(40,114,spec["title"],31,SERIF)
        text(40,138,spec["write"],10.4,REG,SOFT)
        for j,label in enumerate(["FILE REFERENCE","REVIEW DATE","PREPARED BY / CODE"]):
            x=40+175*j
            text(x,166,label,9,BOLD,TEAL)
            field(x,173,165,"top"+str(j),label)
        for i in range(2):
            top=218+i*205
            box(40,top,515,26,NAVY)
            text(51,top+17,f"ENTRY   /   0{i+1}",9.4,BOLD,"#ffffff")
            for j,row in enumerate(ROWS[oid]):
                x=40
                for k,(label,w) in enumerate(row):
                    width=w-(8 if k<len(row)-1 else 0)
                    text(x,top+46+52*j,label,9.8,BOLD,SOFT,width)
                    field(x,top+52+52*j,width,f"record{i}-{j}-{k}",f"Entry {i+1}, {label}")
                    x+=w
        text(40,642,"HANDOVER",10,BOLD,TEAL)
        text(40,662,spec["prompt"],10.7,REG,NAVY)
        for j in range(2):
            field(40,673+j*31,515,"hand"+str(j),f"Follow-up line {j+1}")
        line(749)
        text(40,766,"Keep a private copy. Use the browser edition for reminders and totals. This page is a manual record.",9.4,REG,TEAL)
        words=spec["boundary"].split()
        line_text=""
        y=786
        for word in words:
            if stringWidth(line_text+" "+word,REG,9.5)>510:
                text(40,y,line_text,9.5,REG,SOFT)
                y+=13
                line_text=""
            line_text=(line_text+" "+word).strip()
        text(40,y,line_text,9.5,REG,SOFT)
        c.showPage()
    c.save()
    return buf.getvalue()
