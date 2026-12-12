
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
REL = _root("oasis_release")
# --- end shim ---

import numpy as np, os, struct, glob, hashlib, json

HDR_DT = {2:'uint8',4:'int16',8:'int32',16:'float32',64:'float64',256:'int8',512:'uint16',768:'uint32'}

def read_analyze(path_img):
    """Parse an Analyze 7.5 .img/.hdr pair by hand. Returns (data, hdr dict)."""
    hdr_path = path_img[:-4] + '.hdr' if path_img.endswith('.img') else path_img
    raw = open(hdr_path,'rb').read(348)
    # endian detect on sizeof_hdr
    for endian in ('<','>'):
        if struct.unpack(endian+'i', raw[:4])[0] == 348:
            break
    else:
        raise ValueError('not analyze header: '+hdr_path)
    dim = struct.unpack(endian+'8h', raw[40:56])
    datatype, bitpix = struct.unpack(endian+'2h', raw[70:74])
    pixdim = struct.unpack(endian+'8f', raw[76:108])
    vox_offset, = struct.unpack(endian+'f', raw[108:112])
    cal_max, cal_min = struct.unpack(endian+'2f', raw[124:132])
    glmax, glmin = struct.unpack(endian+'2i', raw[140:148])
    descrip = raw[148:228].split(b'\x00')[0].decode('latin1')
    aux_file = raw[228:252].split(b'\x00')[0].decode('latin1')
    orient, = struct.unpack(endian+'B', raw[252:253])
    originator = struct.unpack(endian+'5h', raw[253:263])
    generated = raw[263:273].split(b'\x00')[0].decode('latin1')
    scannum = raw[273:283].split(b'\x00')[0].decode('latin1')
    patient_id = raw[283:293].split(b'\x00')[0].decode('latin1')
    exp_date = raw[293:303].split(b'\x00')[0].decode('latin1')
    exp_time = raw[303:313].split(b'\x00')[0].decode('latin1')
    views, vols_added, start_field, field_skip = struct.unpack(endian+'4i', raw[316:332])
    omax, omin, smax, smin = struct.unpack(endian+'4i', raw[332:348])
    ndim = dim[0]
    shape = tuple(dim[1:1+ndim])
    dt = np.dtype(HDR_DT[datatype]).newbyteorder(endian)
    off = int(vox_offset)
    n = int(np.prod(shape))
    data = np.fromfile(path_img, dtype=dt, count=n, offset=off).reshape(shape, order='F')
    hdr = dict(dim=list(dim), shape=shape, datatype=datatype, bitpix=bitpix,
               pixdim=[float(x) for x in pixdim], vox_offset=vox_offset,
               cal_max=cal_max, cal_min=cal_min, glmax=glmax, glmin=glmin,
               descrip=descrip, aux_file=aux_file, orient=orient,
               originator=list(originator), generated=generated, scannum=scannum,
               patient_id=patient_id, exp_date=exp_date, exp_time=exp_time,
               views=views, vols_added=vols_added, start_field=start_field,
               field_skip=field_skip, omax=omax, omin=omin, smax=smax, smin=smin,
               endian=endian, hdr_md5=hashlib.md5(raw).hexdigest())
    return data, hdr

def subject_index(root=REL+''):
    idx = {}
    for d in sorted(glob.glob(os.path.join(root,'disc*','OAS1_*_MR*'))):
        idx[os.path.basename(d)] = d
    return idx

def raw_files(sdir):
    out = {}
    for f in glob.glob(os.path.join(sdir,'RAW','*_mpr-*_anon.img')):
        z = os.path.basename(f).split('_mpr-')[1].split('_')[0]
        out[z] = f
    return out

def corr(a, b):
    a = a.astype(np.float64).ravel(); b = b.astype(np.float64).ravel()
    a -= a.mean(); b -= b.mean()
    return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()))
