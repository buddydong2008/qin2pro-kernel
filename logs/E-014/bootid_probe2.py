import os, struct, hashlib, importlib.util, itertools
spec = importlib.util.spec_from_file_location('bi', 'C:/Users/drq-b/dsh/qin2pro-kernel/scripts/bootimg_inspect.py')
bi = importlib.util.module_from_spec(spec); spec.loader.exec_module(bi)
imgs = [('dom_boot','C:/Users/drq-b/dsh/qin2pro-local/extracted/boot.img'),('intl_boot','C:/Users/drq-b/dsh/qin2pro-local/intl-boot.img'),('dom_rec','C:/Users/drq-b/dsh/qin2pro-local/extracted/recovery.img')]
for name,path in imgs:
    info,d=bi.parse(path); print('===',name,{k:info.get(k) for k in ('kernel_size','ramdisk_size','second_size','recovery_dtbo_size','dtb_size','page_size','header_version','kernel_off','ramdisk_off','second_off','recovery_dtbo_off','dtb_off','end_off','size')})
    k=d[info['kernel_off']:info['kernel_off']+info['kernel_size']]
    print('kernel sig first16', k[:16].hex())
    target=info['id']
    comps={'k':k,'r':d[info['ramdisk_off']:info['ramdisk_off']+info['ramdisk_size']],'s':d[info['second_off']:info['second_off']+info['second_size']] if info['second_size'] else b'', 'rd':d[info['recovery_dtbo_off']:info['recovery_dtbo_off']+info.get('recovery_dtbo_size',0)] if info.get('recovery_dtbo_size') else b'', 'dt':d[info['dtb_off']:info['dtb_off']+info.get('dtb_size',0)] if info.get('dtb_size') else b''}
    # test subsets permutations and padding variants
    found=[]
    names=list(comps)
    for rlen in range(1,len(names)+1):
      for comb in itertools.permutations(names,rlen):
       data=b''.join(comps[c] for c in comb)
       for variant,data2 in [('raw',data),('pad',b''.join(comps[c].ljust(bi.align(len(comps[c]),2048),b'\0') for c in comb))]:
        if hashlib.sha1(data2).hexdigest().startswith(target[:32]): found.append((comb,variant,'sha1'))
        if hashlib.sha256(data2).hexdigest().startswith(target[:32]): found.append((comb,variant,'sha256'))
    print('subset matches',found[:10])
    for label,data in [('whole_from_page',d[2048:]),('whole',d),('payload_to_end',d[2048:info['end_off']]),('page0',d[:2048]),('hdr1632',d[:1632]),('hdr1660',d[:1660]),('id_region',d[576:608]),('cmdline',d[64:576]+d[608:1632]),('kernel_with_pad',k.ljust(bi.align(len(k),2048),b'\0'))]:
      for hn,hh in [('sha1',hashlib.sha1(data).hexdigest()),('sha256',hashlib.sha256(data).hexdigest())]:
       if hh.startswith(target[:32]): print('MATCH',label,hn,hh)
    # print sha1 of all img file variants and padding
    print('target',target[:40])