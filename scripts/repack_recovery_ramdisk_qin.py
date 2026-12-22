#!/usr/bin/env python3
"""Repack a Qin 2 Pro boot/recovery image ramdisk with cpio newc edits.

Usage:
  repack_recovery_ramdisk_qin.py --template IMG --out-gz ramdisk-new.gz \
      --replace init.recovery.usb.rc=host/init.recovery.usb.rc \
      --add sbin/qin2pro_sensorhub.sh=host/qin2pro_sensorhub.sh:0755
"""
import argparse, gzip, struct
from pathlib import Path

def parse_cpio(raw):
    entries = []
    p = 0
    while p + 110 <= len(raw):
        if raw[p:p+6] != b'070701':
            raise SystemExit('bad cpio magic at %d' % p)
        hdr = raw[p:p+110]
        vals = [int(hdr[6+i*8:6+(i+1)*8], 16) for i in range(13)]
        namesize = vals[11]
        name = raw[p+110:p+110+namesize-1].decode('utf-8', 'replace')
        data_off = (p + 110 + namesize + 3) & ~3
        filesize = vals[6]
        data = raw[data_off:data_off+filesize]
        p = (data_off + filesize + 3) & ~3
        if name == 'TRAILER!!!':
            break
        entries.append((vals, name, data))
    return entries

def emit_cpio(entries):
    out = bytearray()
    for vals, name, data in entries:
        ino, mode, uid, gid, nlink, mtime, filesize, devmaj, devmin, rdevmaj, rdevmin, namesize, chk = vals
        nb = name.encode('utf-8') + b'\0'
        vals2 = (ino, mode, uid, gid, nlink, mtime, len(data), devmaj, devmin, rdevmaj, rdevmin, len(nb), 0)
        hdr = b'070701' + b''.join(b'%08x' % v for v in vals2)
        out += hdr + nb
        while len(out) % 4:
            out += b'\0'
        out += data
        while len(out) % 4:
            out += b'\0'
    nb = b'TRAILER!!!\0'
    hdr = b'070701' + b''.join(b'%08x' % v for v in (0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, len(nb), 0))
    out += hdr + nb
    while len(out) % 4:
        out += b'\0'
    return bytes(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--template', required=True)
    ap.add_argument('--out-gz', required=True)
    ap.add_argument('--replace', action='append', default=[], metavar='NAME=HOSTPATH')
    ap.add_argument('--add', action='append', default=[], metavar='NAME=HOSTPATH:MODE')
    args = ap.parse_args()
    d = Path(args.template).read_bytes()
    ks = struct.unpack_from('<I', d, 8)[0]
    rs = struct.unpack_from('<I', d, 16)[0]
    ps = 2048
    off = ps + ((ks + ps - 1) // ps) * ps
    raw = gzip.decompress(d[off:off+rs])
    entries = parse_cpio(raw)
    names = {n for _, n, _ in entries}
    for spec in args.replace:
        name, host = spec.split('=', 1)
        if name not in names:
            raise SystemExit('replace target missing: %s' % name)
        data = Path(host).read_bytes()
        for i, (vals, n, _) in enumerate(entries):
            if n == name:
                vals = vals[:]
                vals[6] = len(data)
                entries[i] = (vals, n, data)
                break
    max_ino = max(v[0] for v, _, _ in entries)
    for spec in args.add:
        name, rest = spec.split('=', 1)
        host, mode_s = rest.rsplit(':', 1)
        mode = int(mode_s, 8)
        if name in names:
            raise SystemExit('add target already exists: %s' % name)
        data = Path(host).read_bytes()
        max_ino += 1
        entries.append(([max_ino, 0o100000 | mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, 0, 0], name, data))
        names.add(name)
    cpio = emit_cpio(entries)
    gz = gzip.compress(cpio, compresslevel=9, mtime=0)
    Path(args.out_gz).write_bytes(gz)
    print('entries=%d cpio=%d gz=%d out=%s' % (len(entries), len(cpio), len(gz), args.out_gz))

if __name__ == '__main__':
    main()