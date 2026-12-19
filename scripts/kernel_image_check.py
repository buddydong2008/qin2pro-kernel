#!/usr/bin/env python3
"""Static inspection of an uncompressed arm64 Linux kernel Image.

Checks the arm64 Image magic, Linux version banner, and embedded IKCONFIG
gzip payload. No external tools are required.
"""
import argparse
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path


def describe(data: bytes) -> dict:
    out = {
        'bytes': len(data),
        'sha256': hashlib.sha256(data).hexdigest(),
        'arm64_magic_hex': data[0x38:0x3c].hex() if len(data) >= 0x3c else None,
        'arm64_magic_ok': len(data) >= 0x3c and data[0x38:0x3c] == b'ARMd',
        'text_offset': int.from_bytes(data[0x08:0x10], 'little') if len(data) >= 0x18 else None,
        'header_image_size': int.from_bytes(data[0x10:0x18], 'little') if len(data) >= 0x18 else None,
        'flags': int.from_bytes(data[0x18:0x20], 'little') if len(data) >= 0x20 else None,
    }
    m = re.search(rb'Linux version [^\x00\n]{1,300}', data)
    out['linux_version'] = m.group(0).decode('ascii', 'replace') if m else None
    istart = data.find(b'IKCFG_ST')
    iend = data.find(b'IKCFG_ED', istart + 8 if istart >= 0 else 0)
    out['ikcfg_start'] = istart if istart >= 0 else None
    out['ikcfg_end'] = iend if iend >= 0 else None
    out['ikcfg_text_sha256'] = None
    out['ikcfg_gzip_sha256'] = None
    out['ikcfg_text_bytes'] = None
    out['_config'] = None
    if istart >= 0 and iend > istart:
        gz = data[istart + 8:iend]
        out['ikcfg_gzip_sha256'] = hashlib.sha256(gz).hexdigest()
        try:
            text = gzip.decompress(gz)
            out['ikcfg_text_sha256'] = hashlib.sha256(text).hexdigest()
            out['ikcfg_text_bytes'] = len(text)
            out['_config'] = text
        except Exception as exc:  # noqa: BLE001 - report parse failure as data
            out['ikcfg_error'] = repr(exc)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--image', required=True, help='uncompressed arm64 Image')
    ap.add_argument('--out-config', help='write extracted IKCONFIG text here')
    ap.add_argument('--json', action='store_true', help='emit JSON')
    args = ap.parse_args()
    data = Path(args.image).read_bytes()
    res = describe(data)
    text = res.pop('_config')
    if args.out_config:
        if text is None:
            print('no IKCONFIG payload found', file=sys.stderr)
            return 1
        Path(args.out_config).write_bytes(text)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        for key, value in res.items():
            print(f'{key}: {value}')
    if not res['arm64_magic_ok']:
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
