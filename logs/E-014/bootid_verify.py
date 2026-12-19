import os, struct, hashlib, importlib.util
spec = importlib.util.spec_from_file_location('bi', 'C:/Users/drq-b/dsh/qin2pro-kernel/scripts/bootimg_inspect.py')
bi = importlib.util.module_from_spec(spec); spec.loader.exec_module(bi)
imgs = [('dom_boot','C:/Users/drq-b/dsh/qin2pro-local/extracted/boot.img'),('dom_recovery','C:/Users/drq-b/dsh/qin2pro-local/extracted/recovery.img'),('intl_boot','C:/Users/drq-b/dsh/qin2pro-local/intl-boot.img'),('dev_current','C:/Users/drq-b/dsh/qin2pro-local/device-backup/boot-current-readonly.img'),('dev_active','C:/Users/drq-b/dsh/qin2pro-local/device-backup/boot-active.img'),('e012','C:/Users/drq-b/dsh/qin2pro-local/E-012/boot/boot-qin2pro-e012-e010kernel-unsigned.img')]
def calc(info,d):
    h=hashlib.sha1()
    def add(off,size):
        b=d[off:off+size] if size else b''
        h.update(b); h.update(struct.pack('<I',size))
    add(info['kernel_off'],info['kernel_size'])
    add(info['ramdisk_off'],info['ramdisk_size'])
    add(info['second_off'],info['second_size'])
    if info['header_version']>0: add(info['recovery_dtbo_off'],info.get('recovery_dtbo_size',0))
    return (h.hexdigest()+'0'*24)
for name,path in imgs:
    info,d=bi.parse(path)
    c=calc(info,d)
    print(name,'stored',info['id'],'calc',c,'MATCH',c==info['id'])