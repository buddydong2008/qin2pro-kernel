#!/usr/bin/env python3
"""Compare top-level AVB chain descriptor keys with chained vbmeta keys.

This complements `avbtool verify_image --follow_chain_partitions`: avbtool
checks each chained image's own signature with its embedded key, but does not
prove that the embedded key equals the chain descriptor key in the top-level
vbmeta. This script does that byte-for-byte comparison. Cryptographic
verification of signatures/hashes remains avbtool's job.
"""
import argparse, hashlib, json, os, struct, sys
from avb_inspect import parse_vbmeta

def read_vbmeta_at(path, offset=0):
    with open(path, 'rb') as f:
        f.seek(offset)
        head = f.read(256)
        if head[:4] != b'AVB0':
            raise ValueError('AVB0 missing at %d in %s' % (offset, path))
        _, _, _, auth_size, aux_size = struct.unpack_from('!4s2L2Q', head, 0)
        f.seek(offset)
        blob = f.read(256 + auth_size + aux_size)
    return parse_vbmeta(blob, 0)

def load_vbmeta(path):
    """Return vbmeta dict from a bare vbmeta image or an image+footer."""
    with open(path, 'rb') as f:
        head = f.read(4)
    if head == b'AVB0':
        return read_vbmeta_at(path, 0), 'bare'
    with open(path, 'rb') as f:
        f.seek(0, os.SEEK_END)
        size = f.tell()
        f.seek(size - 64)
        tail = f.read(64)
    if tail[:4] != b'AVBf':
        raise ValueError('neither AVB0 nor AVBf footer: %s' % path)
    magic, vmaj, vmin, orig, voff, vsz, reserved = struct.unpack('!4s2L3Q28s', tail)
    return read_vbmeta_at(path, voff), 'footer'

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def check(vbmeta_path, chain_dir, overrides, include_sha=True):
    top, top_kind = load_vbmeta(vbmeta_path)
    records = []
    for d in top['descriptors']:
        if d.get('type') != 'chain':
            continue
        name = d['partition_name']
        path = overrides.get(name) or os.path.join(chain_dir, name + '.img')
        rec = {
            'partition': name,
            'rollback_index_location_descriptor': d['rollback_index_location'],
            'descriptor_public_key_sha256': d['public_key_sha256'],
            'descriptor_public_key_len': d['public_key_len'],
            'image': path,
        }
        try:
            child, kind = load_vbmeta(path)
            child_key = bytes.fromhex(child['public_key'])
            desc_key = bytes.fromhex(d['public_key'])
            rec.update({
                'image_vbmeta_kind': kind,
                'image_public_key_sha256': child['public_key_sha256'],
                'rollback_index_location_image': child['rollback_index_location'],
                'rollback_index_image': child['rollback_index'],
                'key_match': child_key == desc_key,
            })
            if include_sha:
                rec['image_sha256'] = sha256_file(path)
        except Exception as e:
            rec.update({'error': str(e), 'key_match': False})
        records.append(rec)
    return {'vbmeta': vbmeta_path, 'vbmeta_kind': top_kind,
            'top_public_key_sha256': top['public_key_sha256'],
            'top_rollback_index': top['rollback_index'],
            'top_rollback_index_location': top['rollback_index_location'],
            'chains': records,
            'all_key_match': bool(records) and all(r.get('key_match') for r in records)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vbmeta', required=True)
    ap.add_argument('--chain-dir', required=True)
    ap.add_argument('--map', action='append', default=[], help='PARTITION=PATH override')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--skip-image-sha', action='store_true', help='skip hashing each chained image (key comparison only)')
    args = ap.parse_args()
    overrides = {}
    for item in args.map:
        k, sep, v = item.partition('=')
        if not sep:
            ap.error('bad --map: ' + item)
        overrides[k] = v
    res = check(args.vbmeta, args.chain_dir, overrides, include_sha=not args.skip_image_sha)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print('top vbmeta:', res['vbmeta'], 'kind', res['vbmeta_kind'], 'sha256', res['top_public_key_sha256'])
        for r in res['chains']:
            if 'error' in r:
                print('  %-8s ERROR %s' % (r['partition'], r['error']))
            else:
                print('  %-8s key_match=%s desc_rb_loc=%s image_rb_loc=%s desc_sha=%s image_sha=%s' % (
                    r['partition'], r['key_match'], r['rollback_index_location_descriptor'],
                    r['rollback_index_location_image'], r['descriptor_public_key_sha256'][:16],
                    r['image_public_key_sha256'][:16]))
        print('ALL_KEY_MATCH:', res['all_key_match'])
    return 0 if res['all_key_match'] else 1

if __name__ == '__main__':
    sys.exit(main())
