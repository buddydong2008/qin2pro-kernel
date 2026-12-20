import subprocess, re, sys, os
OD=os.environ['OD']
STOCK='/home/drq-b/projects/qin2pro/out/stock12117.kernel'
STOCK_NM='/home/drq-b/projects/qin2pro/out/stock12117.vmlinux.nm'
VMLINUX='/home/drq-b/projects/qin2pro/out/e024-lic/vmlinux'
VMLINUX_NM='/home/drq-b/projects/qin2pro/out/E-024/vmlinux.nm'
E='/home/drq-b/projects/qin2pro/out/E-024'
def load_nm(p):
    d=[]
    for l in open(p, errors='ignore'):
        q=l.split()
        if len(q)>=3:
            try: d.append((int(q[0],16),q[1],q[2]))
            except: pass
    d.sort(); return d
def range_for(d, name):
    for i,(a,t,n) in enumerate(d):
        if n==name:
            for b,_,_ in d[i+1:]:
                if b>a: return a,b
    return None
def dis(binpath, start, end, raw=False):
    cmd=[OD]
    if raw: cmd+=['-D','-b','binary','-m','aarch64','--adjust-vma=0xffffff8008080000']
    else: cmd+=['-d']
    cmd+=['--start-address=0x%x'%start,'--stop-address=0x%x'%end, binpath]
    out=subprocess.check_output(cmd,text=True,errors='ignore')
    lines=[]
    for l in out.splitlines():
        m=re.match(r'\s*([0-9a-f]+):\s+([0-9a-f ]+?)\s*\t(.*)$', l)
        if m: lines.append((m.group(1),m.group(2).strip(),m.group(3).strip()))
    return lines
def norm(ins):
    op=ins[2]
    op=re.sub(r'0x[0-9a-f]+ <[^>]*>', 'TGT', op)
    op=re.sub(r'\b[0-9a-f]{6,}\b', 'ADDR', op)
    op=re.sub(r'<[^>]*>', '', op)
    return op.strip()
sn=load_nm(STOCK_NM); vn=load_nm(VMLINUX_NM)
for name in sys.argv[1:]:
    rs=range_for(sn,name); rv=range_for(vn,name)
    print('==',name,'stock_range',rs,'v24_range',rv)
    if not rs or not rv: continue
    ds=dis(STOCK,rs[0],rs[1],raw=True)
    dv=dis(VMLINUX,rv[0],rv[1])
    ns=[norm(x) for x in ds]; nv=[norm(x) for x in dv]
    same=sum(1 for a,b in zip(ns,nv) if a==b)
    print('insns stock=%d v24=%d normalized_pos_equal=%d'%(len(ds),len(dv),same))
    ms=[x.split()[0] if x else '' for x in ns]; mv=[x.split()[0] if x else '' for x in nv]
    print('mnemonic_equal=%d'%sum(1 for a,b in zip(ms,mv) if a==b))
    open(os.path.join(E,'dis_'+name+'_stock.txt'),'w').write('\n'.join(x[2] for x in ds)+'\n')
    open(os.path.join(E,'dis_'+name+'_v24.txt'),'w').write('\n'.join(x[2] for x in dv)+'\n')
