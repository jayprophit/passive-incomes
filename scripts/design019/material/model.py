"""Exact integer area and pack rounding for rectangular surface estimates."""
KEYS=("name","waste_pct","pack_coverage_mm2","areas")
def integer(x,name,lo,hi):
    if type(x) is not int or not lo<=x<=hi:raise ValueError(f"{name} must be a whole number from {lo} to {hi}")
    return x
def label(x):
    if not isinstance(x,str) or not 1<=len(x.strip())<=80:raise ValueError("Enter a 1–80 character label")
    return x.strip()
def calculate(data):
    if not isinstance(data,dict) or set(data)!=set(KEYS):raise ValueError("Expected estimate fields")
    name=label(data["name"]);waste=integer(data["waste_pct"],"Waste %",0,50);pack=integer(data["pack_coverage_mm2"],"Pack coverage (mm²)",1,10_000_000_000)
    if not isinstance(data["areas"],list) or not 1<=len(data["areas"])<=50:raise ValueError("Use 1–50 area groups")
    rows=[]
    for r in data["areas"]:
        if not isinstance(r,dict) or set(r)!={"label","length_mm","width_mm","quantity","deduction_mm2"}:raise ValueError("Expected area fields")
        length=integer(r["length_mm"],"Length (mm)",1,100_000);width=integer(r["width_mm"],"Width (mm)",1,100_000)
        quantity=integer(r["quantity"],"Quantity",1,50);deduct=integer(r["deduction_mm2"],"Deduction (mm²)",0,length*width)
        rows.append({**r,"label":label(r["label"]),"net_mm2":(length*width-deduct)*quantity})
    net=sum(r["net_mm2"] for r in rows);scaled=net*(100+waste);denom=100*pack
    packs=(scaled+denom-1)//denom
    return {"name":name,"waste_pct":waste,"pack_coverage_mm2":pack,"areas":rows,"net_mm2":net,"required_mm2":(scaled+99)//100,"packs":packs,"ordered_mm2":packs*pack}
