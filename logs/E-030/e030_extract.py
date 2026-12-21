#!/usr/bin/env python3
import subprocess, os, sys, json, re
ROOT='/home/drq-b/projects/qin2pro'
TOOL=ROOT+'/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-'
OBJ=TOOL+'objdump'; NM=TOOL+'nm'
STOCK=ROOT+'/work/e030/stock_12117_vmlinux.elf'
CAND=ROOT+'/out/e029-pramboot/vmlinux'
OUT=ROOT+'/work/e030/out'
os.makedirs(OUT,exist_ok=True)

def nm_parse(path):
    out=subprocess.check_output([NM,'-S','-n',path],text=True,errors='replace')
    d={}
    order=[]
    for line in out.splitlines():
        parts=line.split()
        if len(parts)<3: continue
        try:
            addr=int(parts[0],16)
        except Exception:
            continue
        size=0
        if len(parts)>=4:
            try: size=int(parts[1],16)
            except Exception: size=0
            typ=parts[-2]; name=parts[-1]
        else:
            typ=parts[-2]; name=parts[-1]
        order.append((addr,size,typ,name))
        d[name]=(addr,size,typ)
    return d,order

funcs=['fts_ft8006p_upgrade_mode','fts_ft8006p_upgrade','fts_ft8006p_param_upgrade','fts_ft8006p_lic_upgrade','fts_ft8006p_get_hlic_ver','fts_pram_write_init','fts_fwupg_enter_into_boot']
summary={}
for label,path in [('stock',STOCK),('cand',CAND)]:
    d,order=nm_parse(path)
    summary[label]={}
    for f in funcs:
        if f not in d:
            summary[label][f]=None; continue
        addr,size,typ=d[f]
        if size==0:
            nxt=[a for a,s,t,n in order if a>addr and t.lower() in ('t','w')]
            if nxt: size=nxt[0]-addr
        end=addr+size
        out=os.path.join(OUT,f'{label}_{f}.dis')
        with open(out,'w',encoding='utf-8',errors='replace') as fp:
            subprocess.run([OBJ,'-d',f'--start-address=0x{addr:x}',f'--stop-address=0x{end:x}',path],stdout=fp,stderr=subprocess.STDOUT)
        nins=sum(1 for ln in open(out,encoding='utf-8',errors='replace') if re.match(r'^\s*[0-9a-f]+:',ln))
        summary[label][f]={'addr':hex(addr),'size':hex(size),'ins':nins,'typ':typ}
    # selected data symbols
    for s in ['upgrade_func_ft8006p','pb_file_ft8006p']:
        summary[label][s]=None
        if s in d:
            addr,size,typ=d[s]
            summary[label][s]={'addr':hex(addr),'size':hex(size),'typ':typ}
            out=os.path.join(OUT,f'{label}_{s}.hex')
            with open(out,'w',encoding='utf-8',errors='replace') as fp:
                subprocess.run([OBJ,'-s',f'--start-address=0x{addr:x}',f'--stop-address=0x{addr+max(size,1):x}',path],stdout=fp,stderr=subprocess.STDOUT)
    # save selected nm lines
    with open(os.path.join(OUT,f'{label}_sel.nm'),'w') as fp:
        for ln in open(os.path.join(OUT,f'{label}.nm'),'w') if False else []:
            pass
print(json.dumps(summary,indent=2))
