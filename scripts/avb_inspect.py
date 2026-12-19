#!/usr/bin/env python3
import argparse, hashlib, json, os, struct, sys
ALGOS = {0:'NONE',1:'SHA256_RSA2048',2:'SHA256_RSA4096',3:'SHA256_RSA8192',4:'SHA512_RSA2048',5:'SHA512_RSA4096',6:'SHA512_RSA8192'}
HASH_ALGOS = {b'sha256':hashlib.sha256, b'sha512':hashlib.sha512}
def align8(n): return (n + 7) & ~7
def parse_descriptors(blob):
    out=[]; off=0
    while off + 16 <= len(blob):
        tag, n = struct.unpack_from('!QQ', blob, off)
        if tag == 0 and n == 0: break
        payload = blob[off+16:off+16+n]
        d = {'tag': tag, 'payload_len': n}
        if tag == 0:
            kl, vl = struct.unpack_from('!QQ', payload, 0)
            d.update(type='property', key=payload[16:16+kl].decode('utf-8','replace'), value=payload[16+kl:16+kl+vl].decode('utf-8','replace'))
        elif tag == 1:
            (dmv, img_size, tree_off, tree_size, dbs, hbs, fec_roots, fec_off, fec_size) = struct.unpack_from('!LQQQIIIQQ', payload, 0)
            halg = payload[56:88].rstrip(b'\x00')
            pnl, sl, rdl, flags = struct.unpack_from('!IIII', payload, 88)
            p = 164
            part = payload[p:p+pnl].decode('utf-8','replace'); p += pnl
            salt = payload[p:p+sl]; p += sl
            root = payload[p:p+rdl]
            d.update(type='hashtree', dm_verity_version=dmv, image_size=img_size, tree_offset=tree_off, tree_size=tree_size, data_block_size=dbs, hash_block_size=hbs, fec_num_roots=fec_roots, fec_offset=fec_off, fec_size=fec_size, hash_algorithm=halg.decode('latin1'), partition_name=part, salt=salt.hex(), root_digest=root.hex(), flags=flags)
        elif tag == 2:
            img_size = struct.unpack_from('!Q', payload, 0)[0]
            halg = payload[8:40].rstrip(b'\x00')
            pnl, sl, dl, flags = struct.unpack_from('!IIII', payload, 40)
            p=116
            part=payload[p:p+pnl].decode('utf-8','replace'); p+=pnl
            salt=payload[p:p+sl]; p+=sl
            digest=payload[p:p+dl]
            d.update(type='hash', image_size=img_size, hash_algorithm=halg.decode('latin1'), partition_name=part, salt=salt.hex(), digest=digest.hex(), flags=flags)
        elif tag == 4:
            ril, pnl, pkl = struct.unpack_from('!III', payload, 0)
            p=76
            part=payload[p:p+pnl].decode('utf-8','replace'); p+=pnl
            pk=payload[p:p+pkl]
            d.update(type='chain', rollback_index_location=ril, partition_name=part, public_key_len=pkl, public_key=pk.hex(), public_key_sha256=hashlib.sha256(pk).hexdigest() if pk else '')
        else:
            d.update(type='unknown', raw=payload.hex())
        out.append(d)
        off += align8(16 + n)
    return out
def parse_vbmeta(data, base=0):
    if data[base:base+4] != b'AVB0': raise ValueError('AVB0 magic missing')
    vals = struct.unpack_from('!4s2L2QL10QQ2L48s80s', data, base)
    keys = ['magic','required_major','required_minor','auth_size','aux_size','algorithm_type','hash_offset','hash_size','signature_offset','signature_size','public_key_offset','public_key_size','public_key_metadata_offset','public_key_metadata_size','descriptors_offset','descriptors_size','rollback_index','flags','rollback_index_location','release_string','reserved']
    h = dict(zip(keys, vals))
    h['magic'] = h['magic'].decode('latin1')
    h['algorithm'] = ALGOS.get(h['algorithm_type'], str(h['algorithm_type']))
    h['release_string'] = h['release_string'].rstrip(b'\x00').decode('utf-8','replace')
    h['reserved'] = None
    vb_size = 256 + h['auth_size'] + h['aux_size']
    auth = data[base+256:base+256+h['auth_size']]
    aux_base = base+256+h['auth_size']
    aux = data[aux_base:aux_base+h['aux_size']]
    h['vbmeta_size'] = vb_size
    h['public_key'] = data[aux_base+h['public_key_offset']:aux_base+h['public_key_offset']+h['public_key_size']].hex()
    h['public_key_sha256'] = hashlib.sha256(bytes.fromhex(h['public_key'])).hexdigest()
    h['public_key_metadata_sha256'] = hashlib.sha256(data[aux_base+h['public_key_metadata_offset']:aux_base+h['public_key_metadata_offset']+h['public_key_metadata_size']]).hexdigest() if h['public_key_metadata_size'] else None
    h['hash_hex'] = auth[h['hash_offset']:h['hash_offset']+h['hash_size']].hex()
    h['signature_hex_prefix'] = auth[h['signature_offset']:h['signature_offset']+min(h['signature_size'],16)].hex()
    desc_blob = aux[h['descriptors_offset']:h['descriptors_offset']+h['descriptors_size']]
    h['descriptors'] = parse_descriptors(desc_blob)
    return h
def inspect(path):
    size = os.path.getsize(path)
    with open(path,'rb') as f:
        head = f.read(4096)
        f.seek(max(0,size-64)); tail = f.read(64)
    res = {'path': path, 'size': size}
    if head[:4] == b'AVB0':
        with open(path,'rb') as f: data=f.read(256)
        # read enough full vbmeta via header
        _,_,_,auth,aux = struct.unpack_from('!4s2L2Q', data, 0)
        with open(path,'rb') as f: blob=f.read(256+auth+aux)
        res['vbmeta'] = parse_vbmeta(blob, 0)
        res['kind']='vbmeta'
    if tail[:4] == b'AVBf':
        magic, vmaj, vmin, orig, voff, vsz, reserved = struct.unpack('!4s2L3Q28s', tail)
        res['footer'] = {'version_major':vmaj,'version_minor':vmin,'original_image_size':orig,'vbmeta_offset':voff,'vbmeta_size':vsz}
        with open(path,'rb') as f:
            f.seek(voff); vb = f.read(vsz)
        res['vbmeta'] = parse_vbmeta(vb, 0)
        res['kind']='image+footer'
        # verify hash descriptors against this image
        for d in res['vbmeta']['descriptors']:
            if d.get('type') == 'hash' and d.get('image_size', 0) <= size:
                hfun = HASH_ALGOS.get(d['hash_algorithm'].encode())
                if hfun:
                    hh=hfun(); hh.update(bytes.fromhex(d['salt']))
                    with open(path,'rb') as f:
                        remain=d['image_size']; off=0
                        while remain>0:
                            chunk=f.read(min(1<<20, remain)); hh.update(chunk); remain-=len(chunk)
                    d['local_hash_matches'] = (hh.hexdigest() == d['digest'])
            if d.get('type') == 'hashtree':
                d['local_image_size_matches'] = (d['image_size'] == orig)
    return res
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('images', nargs='+'); ap.add_argument('--json', action='store_true'); args=ap.parse_args()
    for p in args.images:
        try: r=inspect(p)
        except Exception as e:
            print('ERROR', p, e); continue
        if args.json: print(json.dumps(r, ensure_ascii=False))
        else:
            print('===', r['path'], 'size', r['size'], 'kind', r.get('kind'))
            if 'footer' in r: print('  footer:', json.dumps(r['footer'], ensure_ascii=False))
            v=r.get('vbmeta')
            if v:
                print('  vbmeta: req=%d.%d algo=%s flags=%d rollback=%d rip_loc=%d size=%d' % (v['required_major'],v['required_minor'],v['algorithm'],v['flags'],v['rollback_index'],v['rollback_index_location'],v['vbmeta_size']))
                print('  release:', v['release_string'], '| pubkey_sha256:', v['public_key_sha256'], '| pubkey_meta_sha256:', v['public_key_metadata_sha256'])
                print('  hash:', v['hash_hex'])
                print('  signature_prefix:', v['signature_hex_prefix'])
                for d in v['descriptors']:
                    if d.get('type') == 'hashtree':
                        print('  [hashtree] part=%s img=%d tree_off=%d tree=%d dbs=%d hbs=%d salt=%s root=%s flags=%d local_img_size=%s' % (d['partition_name'],d['image_size'],d['tree_offset'],d['tree_size'],d['data_block_size'],d['hash_block_size'],d['salt'],d['root_digest'],d['flags'],d.get('local_image_size_matches')))
                    elif d.get('type') == 'hash':
                        print('  [hash] part=%s img=%d alg=%s flags=%d digest=%s salt=%s local_hash=%s' % (d['partition_name'],d['image_size'],d['hash_algorithm'],d['flags'],d['digest'],d['salt'],d.get('local_hash_matches')))
                    elif d.get('type') == 'chain':
                        print('  [chain] part=%s rollback_loc=%d pubkey_len=%d pubkey_sha256=%s' % (d['partition_name'],d['rollback_index_location'],d['public_key_len'],d['public_key_sha256']))
                    else:
                        print('  [%s] %s' % (d.get('type'), {k:v for k,v in d.items() if k not in ('tag','payload_len')}))
if __name__=='__main__': main()
