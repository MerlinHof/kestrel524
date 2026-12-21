"""Independently compare native-E387 NeuralFoil predictions to UIUC/NREL tunnel data."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import neuralfoil as nf

from airfoil_catalog import read_uiuc

ARCHIVE = 'https://m-selig.ae.illinois.edu/pd/pub/lsat/volume04.zip'
SHA = '4b9db14ba466ef96d80c90cfa77ab97f9d0ea48ecd7c449b2772e92076a54a94'


def first_reynolds_case(raw):
    rows = []
    lines = raw.decode('ascii').splitlines()
    i = lines.index('Average Reynolds #:')
    re_value = int(lines[i+1])
    for line in lines[i+5:]:
        if not re.match(r'^\s*[+-]?\d',line):
            break
        a, cl, cd = map(float,line.split()[:3])
        if .25 <= cl <= .75:
            rows.append((a,cl,cd))
    if not rows:
        raise ValueError('UIUC drag table invalid')
    return re_value,np.array(rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,default=Path('.airfoil-cache'))
    parser.add_argument('--download',action='store_true')
    parser.add_argument('--out',type=Path,default=Path('evidence/polar-benchmark.csv'))
    a=parser.parse_args()
    archive=a.cache/'volume04.zip'
    if not archive.exists() and a.download:
        with urlopen(ARCHIVE,timeout=30) as r:
            raw = r.read(1_000_000)
        if sha256(raw).hexdigest()!=SHA:
            raise ValueError('UIUC/NREL archive checksum mismatch')
        archive.parent.mkdir(parents=True,exist_ok=True)
        archive.write_bytes(raw)
    if sha256(archive.read_bytes()).hexdigest()!=SHA:
        raise ValueError('UIUC/NREL archive checksum mismatch')
    xy=read_uiuc('e387',a.cache,a.download)
    with ZipFile(archive) as zipf, a.out.open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['UIUC_LSAT_vol4_case','Re','measured_cl','predicted_cl_same_alpha',
                      'alpha_deg','measured_cd','predicted_cd_matched_cl','cd_error'])
        for label,suffix,ncrit,xtr in (('clean','c',9,(1.,1.)),('trips','tf',9,(.02,.05))):
            re_value,rows=first_reynolds_case(zipf.read(f'volume04/e387_{suffix}_drg.txt'))
            alpha=np.linspace(-6,13,191)
            p=nf.get_aero_from_coordinates(xy,alpha=alpha,Re=re_value,n_crit=ncrit,
                xtr_upper=xtr[0],xtr_lower=xtr[1],model_size='large')
            # First rising crossing over measured pre-stall cruise CL, no fit.
            errors=[]
            for aa,cl,cd in rows:
                hits=np.flatnonzero((p['CL'][:-1]<=cl)&(cl<p['CL'][1:]))
                if not hits.size:
                    raise ValueError('Measured CL outside model branch')
                i=hits[0]
                pred=np.interp(cl,p['CL'][i:i+2],p['CD'][i:i+2])
                err=pred-cd
                out.writerow([label,re_value,cl,round(np.interp(aa,alpha,p['CL']),6),
                    aa,cd,round(pred,6),round(err,6)])
                errors.append(err)
            print(f'{label}: {len(errors)} points, mean abs CD error {np.mean(np.abs(errors)):.5f},'
                  f' max {max(map(abs,errors)):.5f}')


if __name__=='__main__':
    main()
