
import re, math
lines = open(r"C:/Users/drq-b/dsh/qin2pro-local/E-153/ev0.log", encoding="utf-8", errors="replace").read().splitlines()
pat = re.compile(r"\[\s*(\d+\.\d+)\]\s+(\S+)\s+(\S+)\s+(\S+)")
x=y=None; down=False; strokes=[]; cur=None; tid=None
for ln in lines:
    m = pat.match(ln)
    if not m: continue
    t, typ, code, val = m.group(1), m.group(2), m.group(3), m.group(4)
    if typ=="EV_ABS":
        if code=="ABS_MT_POSITION_X": x=int(val,16)
        elif code=="ABS_MT_POSITION_Y": y=int(val,16)
        elif code=="ABS_MT_TRACKING_ID": tid=val
    elif typ=="EV_KEY" and code=="BTN_TOUCH":
        if val=="DOWN":
            down=True; cur={"t0":float(t),"pts":[]}
        else:
            down=False
            if cur: cur["t1"]=float(t); strokes.append(cur); cur=None
    elif typ=="EV_SYN" and code=="SYN_REPORT" and down and cur is not None and x is not None and y is not None:
        cur["pts"].append((x,y))
dots = {1:(151,945),2:(287,945),3:(423,945),4:(151,1081),5:(287,1081),6:(423,1081),7:(151,1217),8:(287,1217),9:(423,1217)}
def nearest(p):
    best=None;bd=1e9
    for k,(dx,dy) in dots.items():
        d=math.hypot(p[0]-dx,p[1]-dy)
        if d<bd: bd=d;best=k
    return best,bd
print("strokes:", len(strokes))
for i,s in enumerate(strokes):
    pts=s["pts"]
    dur=(s["t1"]-s["t0"]) if "t1" in s else -1
    seq=[]
    for p in pts:
        k,d=nearest(p)
        if d<=45 and (not seq or seq[-1]!=k): seq.append(k)
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    print(f"#{i} t={s['t0']:.2f} dur={dur:.2f}s pts={len(pts)} x[{min(xs) if xs else '-'},{max(xs) if xs else '-'}] y[{min(ys) if ys else '-'},{max(ys) if ys else '-'}] seq={seq}")
