#!/usr/bin/env python3
'''Verify the Android boot v0/v1 header id against AOSP mkbootimg SHA1 formula.

Formula (Android 9 mkbootimg.py update_sha):
  sha1(file_bytes || le32(file_size)) for kernel, ramdisk, second, and
  recovery_dtbo (the last only when header_version > 0); the 20-byte digest is
  written zero-padded to the 32-byte id field.
'''
import hashlib
import importlib.util
import struct
import sys
from pathlib import Path


def _inspect_module():
    p = Path(__file__).with_name('bootimg_inspect.py')
    spec = importlib.util.spec_from_file_location('bootimg_inspect', p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def compute_id(info, data):
    h = hashlib.sha1()

    def add(off, size):
        h.update(data[off:off + size] if size else b'')
        h.update(struct.pack('<I', size))

    add(info['kernel_off'], info['kernel_size'])
    add(info['ramdisk_off'], info['ramdisk_size'])
    add(info['second_off'], info['second_size'])
    if info['header_version'] > 0:
        add(info.get('recovery_dtbo_off', 0), info.get('recovery_dtbo_size', 0))
    return h.hexdigest().ljust(64, '0')


def main(paths):
    bi = _inspect_module()
    bad = 0
    for path in paths:
        parsed = bi.parse(path)
        if isinstance(parsed, dict):
            print(path, 'ERROR', parsed)
            bad += 1
            continue
        info, data = parsed
        stored = info['id']
        calc = compute_id(info, data)
        match = stored == calc
        print('%s: header_version=%d stored=%s calculated=%s match=%s' %
              (path, info['header_version'], stored, calc, match))
        if not match:
            bad += 1
    return 1 if bad else 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit('usage: bootimg_id_check.py IMAGE [...]')
    raise SystemExit(main(sys.argv[1:]))
