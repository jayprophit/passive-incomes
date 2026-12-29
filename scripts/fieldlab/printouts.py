"""Vector print originals. No third-party image, font or download dependency."""
from io import BytesIO
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from plot import geometry

INK, TEAL, RUST, MIST, MILK, HAIR = "#143630","#236D5A","#A84423","#E7F0EA","#F7F4E9","#AEC4B8"


class Book:
    def __init__(self, title, wide=False):
        self.out = BytesIO()
        self.w,self.h = landscape(A4) if wide else A4
        self.c = Canvas(self.out, pagesize=(self.w,self.h), invariant=1, pageCompression=1)
        self.c.setAuthor("Passive Incomes / Field series")
        self.c.setTitle(title)

    def text(self,x,y,s,size=11,color=INK,font="Helvetica",align="left"):
        c = self.c
        c.setFont(font,size)
        c.setFillColor(HexColor(color))
        method = {"left":c.drawString,"centre":c.drawCentredString,"right":c.drawRightString}[align]
        method(x,self.h-y,s)

    def line(self, x,y,X,Y, colour=HAIR, weight=.7):
        self.c.setStrokeColor(HexColor(colour))
        self.c.setLineWidth(weight)
        self.c.line(x,self.h-y,X,self.h-Y)

    def box(self,x,y,w,h,fill=MIST):
        self.c.setFillColor(HexColor(fill))
        self.c.roundRect(x,self.h-y-h,w,h,6,stroke=0,fill=1)

    def group(self,x,y,lines,size=11,leading=16):
        for i,s in enumerate(lines):
            self.text(x,y+i*leading,s,size)

    def bold(self,x,y,text,size=12,color=INK):
        self.text(x,y,text,size,color,"Helvetica-Bold")

    def head(self,label,right,title,lead):
        self.line(40,31,self.w-40,31,INK,2)
        self.bold(40,49,label,9,TEAL)
        self.text(self.w-40,49,right,9,RUST,"Helvetica-Bold","right")
        self.text(40,88,title,34,INK,"Times-Roman")
        self.text(40,110,lead,11)

    def finish(self,left,right):
        self.line(40,self.h-44,self.w-40,self.h-44)
        self.text(40,self.h-27,left,9,TEAL,"Helvetica-Bold")
        self.text(self.w-40,self.h-27,right,9,INK,"Helvetica","right")
        self.c.showPage()

    def bytes(self):
        self.c.save()
        return self.out.getvalue()


def markers():
    b=Book("Plotmarks / drawing set",True)
    b.head("PLOTMARKS     /     OP-096","DRAWING  01    /    02","Which marker fits?",
           "Compare the three profiles at actual size. Measure the scale bar before using this paper copy as a reference.")
    for i,(key,x,title,lines) in enumerate([
        ("stake",48,"A   Slim stake",["26 × 130 mm","A long label for seed trays.","Set the name along the stem."]),
        ("paddle",300,"B   Paddle",["44 × 86 mm","A broad head for short names.","Use a single line of lettering."]),
        ("tag",541,"C   Hanging tag",["90 × 34 mm","A 6 mm hole sits 11 mm from","the left edge, centred vertically."]),
    ]):
        w,h,paths,holes,_=geometry(key)
        top=145
        origin=(x if i==0 else (x+38 if i==1 else x))
        for pts in paths:
            for (u,v),(U,V) in zip(pts,pts[1:]+pts[:1]):
                b.line(origin+mm*u,top+mm*v,origin+mm*U,top+mm*V,INK,1.1)
        for u,v,r in holes:
            b.c.circle(origin+mm*u,b.h-top-mm*v,mm*r,stroke=1,fill=0)
        cx=origin+mm*w/2
        b.line(origin,top-9,origin+w*mm,top-9,RUST)
        for X in [origin,origin+w*mm]:
            b.line(X,top-12,X,top-6,RUST)
        b.text(cx,top-13,str(w)+" mm",8.7,RUST,"Helvetica-Bold","centre")
        if i==0:
            b.c.saveState()
            b.c.translate(cx,b.h-top-52*mm)
            b.c.rotate(90)
            b.text(0,b.h+6,"Rocket",23,TEAL,"Times-Italic","centre")
            b.c.restoreState()
        else:
            b.text(cx+(19 if i==2 else 0),top+55,["","Peas","Tomatoes"][i],22,TEAL,"Times-Italic","centre")
        tx,ty=[(137,173),(301,427),(542,280)][i]
        b.bold(tx,ty,title,13)
        b.group(tx,ty+22,lines,10.5)
    b.box(540,358,260,144,MILK)
    b.bold(554,382,"Check the scale",12,RUST)
    b.group(554,404,["Choose A4 landscape and print at 100%.","The line between the ticks should be 50 mm."],10.4)
    b.line(555,466,555+50*mm,466,INK,1.1)
    for i in range(6):
        x=555+10*i*mm
        b.line(x,461,x,471,INK,1)
        b.text(x,485,str(i*10),8.5,INK,"Helvetica","centre")
    b.finish("PLOTMARKS    /    PROFILE REFERENCE","Nominal geometry in mm   ·   Lettering is illustrative")
    b.line(40,29,b.w-40,29,INK,2)
    b.bold(40,48,"PLOTMARKS     /     SIX-PIECE LAYOUT",9,TEAL)
    b.text(b.w-40,48,"DRAWING  02    /    02",9,RUST,"Helvetica-Bold","right")
    b.text(40,77,"Paper fit check",25,INK,"Times-Roman")
    x,y=41,95
    w,h,paths,holes,_=geometry("sheet")
    b.c.setStrokeColor(HexColor(HAIR))
    b.c.rect(x,b.h-y-h*mm,w*mm,h*mm,stroke=1,fill=0)
    for pts in paths:
        for (u,v),(U,V) in zip(pts,pts[1:]+pts[:1]):
            b.line(x+mm*u,y+mm*v,x+mm*U,y+mm*V,INK,.8)
    for u,v,r in holes:
        b.c.circle(x+mm*u,b.h-y-mm*v,mm*r,stroke=1,fill=0)
    b.bold(654,112,"A5 outline",12,TEAL)
    b.group(654,133,["210 × 148 mm","3 slim stakes","2 paddles","1 tag with hole"])
    b.bold(654,232,"Check the fit",12,TEAL)
    b.group(654,254,["Print this page at 100%.","Measure the outer box.","Write your longest name","on each shape. Check","it at reading distance."],10.7)
    b.bold(654,369,"Editable files",12,TEAL)
    b.group(654,390,["Open index.html for","lettering. The SVG and","DXF profiles contain the","blank geometry only.","The light border is a","paper reference."],10.7)
    b.finish("PLOTMARKS    /    LAYOUT REFERENCE","No machine instructions or material allowances   ·   Physical testing pending")
    return b.bytes()


def bridges():
    b=Book("Paper Bridge Lab / investigation and revision")
    b.head("PAPER BRIDGE LAB     /     OP-105","01    /    SET UP","Does a fold change the drop?",
           "Test three paper shapes under the same load. Use a fresh sheet for each trial.")
    b.box(40,128,515,83,MILK)
    b.bold(54,149,"Gather",11,RUST)
    b.group(54,169,["9 matching A4 sheets, a pencil, a millimetre ruler and five identical 85 × 55 mm cards.",
                      "Use two stable, level stacks of books of equal height. Each stack needs a flat edge",
                      "at least 210 mm wide. Leave space underneath to measure the bridge."],10.7,15)
    b.bold(40,240,"1   Make the three shapes",14)
    b.group(40,261,["The long edges run from one book stack to the other. For the two folded designs,",
                      "measure in from both long edges. Fold upwards along each line to make a right angle."])
    for i,(shape,width,fold) in enumerate([("A   Flat",210,0),("B   Shallow",150,30),("C   Deep",90,60)]):
        x=40+175*i
        b.box(x,295,165,115)
        b.bold(x+12,316,shape,11)
        cx=x+82
        b.line(cx-width*.31,365,cx+width*.31,365,TEAL,2.4)
        for X in [cx-width*.31,cx+width*.31]:
            if fold:
                b.line(X,365,X,365-fold*.62,TEAL,2.4)
        b.text(cx,389,("No fold" if not fold else str(fold)+" mm sides")+"  /  "+str(width)+" mm base",
               9.1,INK,"Helvetica","centre")
    b.bold(40,437,"2   Keep the gap at 180 mm",14)
    b.group(40,458,["Centre the 297 mm length across the gap. Mark the midpoint on one long side of the base.",
                      "Measure from the table to the underside of that mark. Record the unloaded height."])
    for x in [60,416]:
        b.box(x,510,118,68,MIST)
        for h in [532,554]:
            b.line(x,h,x+118,h)
    b.line(99,509,495,509,INK,1.7)
    b.c.setStrokeColor(HexColor(RUST));b.c.setLineWidth(1.8)
    b.c.bezier(178,b.h-510,246,b.h-536,348,b.h-536,416,b.h-510)
    b.line(57,579,538,579,INK,1)
    b.line(178,590,416,590,TEAL,1)
    for x in [178,416]:
        b.line(x,585,x,595,TEAL)
    b.text(297,604,"180 mm between inside edges",9.4,TEAL,"Helvetica-Bold","centre")
    b.text(298,499,"Centre five cards here",9,RUST,"Helvetica-Bold","centre")
    b.line(297,533,297,578,INK)
    b.line(292,535,302,535,INK)
    b.text(304,558,"loaded height",9)
    b.bold(40,637,"3   Load, measure, repeat",14)
    b.group(40,659,["Place all five cards flat in one stack at the centre. Their long edges run along the span.",
                      "After five seconds, measure the same mark again. The drop is the first height minus the",
                      "second height. Use whole millimetres and transfer the result to page 2 or index.html.",
                      "Repeat in the order A, B, C three times. Keep the gap, paper, load and timing the same."],11,17)
    b.box(40,735,515,46,MILK)
    b.group(51,753,["If the paper slips or touches the table, record what happened. Leave that drop blank.",
                      "Try again with a fresh sheet. If the setup changes, start a new comparison."],10.4,15)
    b.finish("PAPER BRIDGE LAB    /    INVESTIGATION","End and side views are schematic   ·   Use a ruler for dimensions")
    b.head("PAPER BRIDGE LAB     /     OBSERVATIONS","02    /    RECORD","Measure each trial",
           "My prediction is that the smallest mean drop will come from shape ____ because")
    for y in [137,160]:
        b.line(40,y,555,y)
    b.bold(40,191,"Gap __________ mm       Paper __________________       Cards __________________",10.8)
    b.box(40,208,515,29)
    for x,s in zip([50,145,236,321,402],["Trial","Before (mm)","After (mm)","Drop (mm)","What did you notice?"]):
        b.bold(x,227,s,9.5)
    for i in range(9):
        y=237+i*28
        b.text(50,y+18,["A   Flat","B   30 mm","C   60 mm"][i%3]+"   /   "+str(i//3+1),10)
        b.line(40,y+28,555,y+28)
    b.bold(40,522,"Compare three valid drops for each shape",13)
    b.group(40,544,["Mean = add the three drops and divide by 3. Round to one decimal place.",
                      "Range = largest drop minus smallest drop. A smaller range means less spread here."],10.7)
    b.box(40,575,515,28)
    for x,s in zip([50,153,325,439],["Shape","Three drops (mm)","Mean (mm)","Range (mm)"]):
        b.bold(x,593,s,10)
    for i,s in enumerate(["A   Flat","B   30 mm","C   60 mm"]):
        y=603+28*i
        b.text(50,y+18,s,10.3)
        b.line(40,y+28,555,y+28)
    b.bold(40,718,"Which shape moved least on average? Quote two means as evidence.",11)
    for y in [747,773]:
        b.line(40,y,555,y)
    b.finish("PAPER BRIDGE LAB    /    WORKSHEET","For extra trials, print another copy of this page")
    b.head("PAPER BRIDGE LAB     /     REVISION","03    /    REVIEW","What can the results tell us?",
           "Use these invented readings for practice. Your own measurements may differ.")
    b.box(40,133,515,141)
    b.bold(55,157,"Practice drops in millimetres",11,TEAL)
    for i,(name,v) in enumerate([("A   Flat",[24,27,24]),("B   30 mm",[9,11,10]),("C   60 mm",[6,5,7])]):
        y=188+i*30
        b.bold(55,y,name,11)
        for x,n in zip([166,217,268],v):
            b.text(x,y,str(n))
        b.line(323,y-4,323+sum(v)*2,y-4,[RUST,TEAL,INK][i],9)
        b.text(485,y,f"{sum(v)/3:.1f} mm",10)
    b.text(323,158,"Mean drop",10,TEAL,"Helvetica-Bold")
    b.bold(40,308,"Try these before checking the answers",14)
    for i,q in enumerate(["The bridge was 95 mm above the table. It dropped to 71 mm. How far did it move?",
                          "What are the mean and range for A? Which shape has the smallest mean?",
                          "How much smaller is the mean for C than for A? Express it in centimetres too.",
                          "If the paper slips off a book, why would entering zero change the conclusion?",
                          "Can this test tell you how much weight a bridge will hold before it fails?"]):
        y=336+i*37
        b.bold(40,y,str(i+1),11,RUST)
        b.text(62,y,q,10.8)
        b.line(62,y+18,554,y+18)
    b.box(40,525,515,156,MILK)
    b.bold(54,547,"Answer key",11,RUST)
    b.group(54,571,["1    95 - 71 = 24 mm.",
                      "2    A averages (24 + 27 + 24) ÷ 3 = 25.0 mm. Its range is 27 - 24 = 3 mm.",
                      "      C has the smallest mean at 6.0 mm. B averages 10.0 mm.",
                      "3    25 - 6 = 19 mm, or 1.9 cm.",
                      "4    Zero reports no movement. A slipped sheet gives no valid drop for that test.",
                      "5    No. We measured movement under one load. We did not measure failure load."],10.7,17)
    b.bold(40,712,"Next investigation",13)
    b.group(40,735,["Repeat all three shapes with a 150 mm or 120 mm gap. Keep everything else the same.",
                      "Use a fresh worksheet. Compare each shape with its own 180 mm result and describe",
                      "the change. Which measurements would you repeat to check your conclusion?"],10.6,16)
    b.finish("PAPER BRIDGE LAB    /    ANSWER KEY","A classroom model only   ·   No structural load rating")
    return b.bytes()
