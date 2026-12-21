import struct,sys,hashlib
elf=sys.argv[1]; sym=sys.argv[2]; out=sys.argv[3]
d=open(elf,'rb').read()
e_phoff=struct.unpack_from('<Q',d,0x20)[0]; es=struct.unpack_from('<H',d,0x36)[0]; n=struct.unpack_from('<H',d,0x38)[0]
segs=[]
for i in range(n):
    off=e_phoff+i*es; p_type,p_flags,p_offset,p_vaddr,p_paddr,p_filesz,p_memsz,p_align=struct.unpack_from('<IIQQQQQQ',d,off)
    if p_type==1: segs.append((p_vaddr,p_vaddr+p_filesz,p_offset,p_filesz))
line=open(sym).read().strip().split()
addr=int(line[0],16); size=int(line[1],16)
for a,b,o,s in segs:
    if a<=addr and addr+size<=b:
        data=d[o+addr-a:o+addr-a+size]; open(out,'wb').write(data)
        print('pramboot_addr=%#x pramboot_size=%d sha256=%s first16=%s last16=%s'%(addr,size,hashlib.sha256(data).hexdigest(),data[:16].hex(),data[-16:].hex())); break
else: raise SystemExit('not mapped')
