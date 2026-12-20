import re, pathlib, difflib, hashlib
def parse(path, func):
    lines=path.read_text(encoding='utf-8',errors='replace').splitlines()
    out=[]; inside=False
    for line in lines:
        m=re.match(r'^([0-9a-f]+) <([^>]+)>:$', line.strip())
        if m:
            inside=(m.group(2)==func); continue
        if not inside: continue
        m=re.match(r'^\s*([0-9a-f]+):\s+([0-9a-f ]+?)\s{2,}([a-z][a-z0-9_.]*)\s*(.*)$', line)
        if not m: continue
        addr, raw, mnem, ops=m.groups()
        ops=ops.split('//')[0].strip()
        ops=re.sub(r'[0-9a-f]+\s*<'+re.escape(func)+r'\+0x[0-9a-f]+>', 'L', ops)
        ops=re.sub(r'[0-9a-f]+\s*<([^>]+)>', r'<\1>', ops)
        ops=re.sub(r'\s+', '', ops)
        ops=re.sub(r'0x[0-9a-f]+', '0xX', ops)
        ops=re.sub(r'#[0-9]+', '#N', ops)
        ops=re.sub(r'#-?[0-9]+', '#N', ops)
        # normalize adrp targets (symbol layout differs)
        if mnem=='adrp': ops='PAGE'
        out.append((addr,mnem,ops))
    return out
stock=parse(pathlib.Path('C:/Users/drq-b/dsh/qin2pro-local/E-026-stock-resume.txt'),'fts_resume_work')
cand=parse(pathlib.Path('C:/Users/drq-b/dsh/qin2pro-local/work/e026_vm/E-026/candidate_resume.dis'),'fts_resume_work')
print('input_stock_sha256',hashlib.sha256(pathlib.Path('C:/Users/drq-b/dsh/qin2pro-local/E-026-stock-resume.txt').read_bytes()).hexdigest())
print('input_candidate_sha256',hashlib.sha256(pathlib.Path('C:/Users/drq-b/dsh/qin2pro-local/work/e026_vm/E-026/candidate_resume.dis').read_bytes()).hexdigest())
print('stock_ins',len(stock),'candidate_ins',len(cand))
print('same_mnemonic_seq',sum(1 for a,b in zip(stock,cand) if a[1]==b[1]))
print('same_norm_mnemonic+operands',sum(1 for a,b in zip(stock,cand) if a[1:]==b[1:]))
s=[' '.join(x[1:]) for x in stock]; c=[' '.join(x[1:]) for x in cand]
sm=difflib.SequenceMatcher(a=s,b=c,autojunk=False)
print('sequence_ratio',round(sm.ratio(),4))
print('opcodes:')
for tag,i1,i2,j1,j2 in sm.get_opcodes():
    if tag!='equal':
        print(' DIFF',tag,'stock',i1,i2,'cand',j1,j2)
        for i in range(i1,i2): print('  S',i+1,stock[i][1],stock[i][2])
        for j in range(j1,j2): print('  C',j+1,cand[j][1],cand[j][2])
print('stock_key_calls:', [x[2] for x in stock if x[1] in ('bl','b') and '<' in x[2]])
print('cand_key_calls:', [x[2] for x in cand if x[1] in ('bl','b') and '<' in x[2]])
