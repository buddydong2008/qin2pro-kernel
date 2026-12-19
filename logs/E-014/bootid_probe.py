import sys, os, struct, hashlib, importlib.util
base = 'C:/Users/drq-b/dsh/qin2pro-kernel/scripts/bootimg_inspect.py'
spec = importlib.util.spec_from_file_location('bi', base)
bi = importlib.util.module_from_spec(spec); spec.loader.exec_module(bi)
imgs = [
 ('dom_boot', 'C:/Users/drq-b/dsh/qin2pro-local/extracted/boot.img'),
 ('dom_recovery', 'C:/Users/drq-b/dsh/qin2pro-local/extracted/recovery.img'),
 ('intl_boot', 'C:/Users/drq-b/dsh/qin2pro-local/intl-boot.img'),
 ('dev_current', 'C:/Users/drq-b/dsh/qin2pro-local/device-backup/boot-current-readonly.img'),
 ('dev_active', 'C:/Users/drq-b/dsh/qin2pro-local/device-backup/boot-active.img'),
 ('e012_candidate', 'C:/Users/drq-b/dsh/qin2pro-local/E-012/boot/boot-qin2pro-e012-e010kernel-unsigned.img'),
]
for name, path in imgs:
    if not os.path.exists(path):
        print(name, 'MISSING'); continue
    parsed = bi.parse(path)
    if isinstance(parsed, dict): print(name, parsed); continue
    info, d = parsed
    k = d[info['kernel_off']:info['kernel_off']+info['kernel_size']]
    r = d[info['ramdisk_off']:info['ramdisk_off']+info['ramdisk_size']]
    s = d[info['second_off']:info['second_off']+info['second_size']] if info['second_size'] else b''
    rd = d[info['recovery_dtbo_off']:info['recovery_dtbo_off']+info.get('recovery_dtbo_size',0)] if info.get('recovery_dtbo_size') else b''
    dt = d[info['dtb_off']:info['dtb_off']+info.get('dtb_size',0)] if info.get('dtb_size') else b''
    idhex = info['id']
    print('===', name, 'size', info['size'], 'hv', info['header_version'], 'page', info['page_size'])
    print('id:', idhex, 'tailzero:', idhex.endswith('0'*16))
    comps = {'k':k,'kr':k+r,'kr_dt':k+r+dt,'krs':k+r+s,'krs_dt':k+r+s+dt,'krsrd_dt':k+r+s+rd+dt,'all_hdr_end_to':d[info['page_size']:info['end_off']], 'k_only_padded':k.ljust(bi.align(len(k),info['page_size']),b'\0')}
    for cname, data in comps.items():
        for hname, h in [('sha1', hashlib.sha1(data).hexdigest()), ('sha256', hashlib.sha256(data).hexdigest())]:
            if h.startswith(idhex) or idhex.startswith(h):
                print('MATCH', cname, hname, h)
    # print candidate first bytes for inspection
    print('sha1(k):', hashlib.sha1(k).hexdigest(), 'sha256(k):', hashlib.sha256(k).hexdigest()[:64])
    print('sha1(k+r):', hashlib.sha1(k+r).hexdigest(), 'sha256(k+r+dt):', hashlib.sha256(k+r+dt).hexdigest())
    if dt: print('dt sz',len(dt),'sha1(k+r+dt)=',hashlib.sha1(k+r+dt).hexdigest())
    if rd: print('rd sz',len(rd),'sha1(k+r+s+rd+dt)=',hashlib.sha1(k+r+s+rd+dt).hexdigest())
    print('kernel_sha256:', hashlib.sha256(k).hexdigest())
    print('ramdisk_sha256:', hashlib.sha256(r).hexdigest())
    print('header_sha256:', hashlib.sha256(d[:info['header_end']]).hexdigest())
    print('first32_nonzero?', d[576:608].hex())