# Created and owned by Shoukhin.
"""Audit normalized cumulative disk health counters."""
import argparse,json

def ident(x):
    if not isinstance(x,str) or not x.strip() or len(x)>128:raise ValueError("invalid identifier")
    return x

def snap(x):
    if not isinstance(x,dict):raise ValueError("invalid snapshot")
    at=x.get("at");rows=x.get("disks")
    if type(at) is not int or not 0<=at<=2**63-1 or not isinstance(rows,list) or len(rows)>10000:raise ValueError("invalid snapshot")
    table={};size=0
    for r in rows:
        if not isinstance(r,dict):raise ValueError("invalid disk")
        i=ident(r.get("id"));c=r.get("counters")
        if i in table or not isinstance(c,dict) or len(c)>1000:raise ValueError("invalid counters")
        size+=len(c)
        if size>200000:raise ValueError("inventory too large")
        for k,v in c.items():
            ident(k)
            if type(v) is not int or not 0<=v<=2**64-1:raise ValueError("invalid counter")
        table[i]=c
    return at,table

def audit(d):
    if not isinstance(d,dict):raise ValueError("object required")
    a,old=snap(d.get("before"));b,new=snap(d.get("after"))
    if b<=a:raise ValueError("snapshots must increase in time")
    rows=[]
    for i in sorted(set(old)&set(new)):
        x,y=old[i],new[i];counters=[]
        for k in sorted(set(x)|set(y)):
            delta=None
            if k not in x:status="new"
            elif k not in y:status="missing"
            elif y[k]<x[k]:status="decreased"
            else:delta=y[k]-x[k];status="increased" if delta else "unchanged"
            counters.append({"counter":k,"status":status,"delta":delta})
        rows.append({"id":i,"counters":counters})
    return {"elapsed_seconds":b-a,"added_disks":sorted(set(new)-set(old)),"removed_disks":sorted(set(old)-set(new)),"disks":rows,
            "increased_count":sum(c["status"]=="increased" for r in rows for c in r["counters"]),"decreased_count":sum(c["status"]=="decreased" for r in rows for c in r["counters"])}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as stream:r=audit(json.load(stream))
        print(json.dumps(r,indent=2,allow_nan=False))
    except (OSError,ValueError,OverflowError,RecursionError):p.error("invalid input inventory")
if __name__=="__main__":main()
