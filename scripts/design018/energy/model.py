"""Transparent energy and solar scenario arithmetic, not installation sizing."""
import math

def number(value,name,low,high):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not low<=value<=high:
        raise ValueError(f"{name} must be a finite number between {low} and {high}")
    return float(value)

def calculate(data):
    if not isinstance(data,dict) or set(data)!={"name","days","solar_kwp","sun_hours","performance_factor","loads"}:raise ValueError("Invalid scenario fields")
    name=data["name"]
    if not isinstance(name,str) or not 1<=len(name.strip())<=80:raise ValueError("Scenario name must be 1–80 characters")
    days=number(data["days"],"Days",1,31)
    if int(days)!=days:raise ValueError("Days must be whole")
    kwp=number(data["solar_kwp"],"Solar kWp",0,10000);sun=number(data["sun_hours"],"Equivalent sun hours/day",0,24);factor=number(data["performance_factor"],"Performance factor",0,1)
    rows=data["loads"]
    if not isinstance(rows,list) or not 1<=len(rows)<=30:raise ValueError("Supply 1–30 appliance groups")
    loads=[]
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"label","watts","hours","quantity"}:raise ValueError("Invalid load row")
        label=row["label"]
        if not isinstance(label,str) or not 1<=len(label.strip())<=80:raise ValueError("Labels must be 1–80 characters")
        watts=number(row["watts"],"Watts",0,1000000);hours=number(row["hours"],"Hours/day",0,24);qty=number(row["quantity"],"Quantity",1,10000)
        if int(qty)!=qty:raise ValueError("Quantity must be whole")
        loads.append({"label":label.strip(),"watts":watts,"hours":hours,"quantity":int(qty),"daily_kwh":watts*hours*qty/1000})
    consumption=sum(r["daily_kwh"] for r in loads)*days
    generation=kwp*sun*factor*days
    return {"name":name.strip(),"days":int(days),"solar_kwp":kwp,"sun_hours":sun,"performance_factor":factor,"loads":loads,
            "daily_kwh":sum(r["daily_kwh"] for r in loads),"demand_kwh":consumption,"generation_kwh":generation,
            "potential_overlap_upper_bound_kwh":min(consumption,generation),
            "generation_demand_ratio":generation/consumption if consumption>0 else None}
