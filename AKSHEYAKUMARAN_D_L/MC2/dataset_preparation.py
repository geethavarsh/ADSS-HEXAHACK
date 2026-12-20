"""Prepare disjoint source-file splits and reproducible 48 kHz mixtures."""
import argparse, csv, random
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from math import gcd
CATEGORIES = ('gunfire','artillery','rotor','vehicle','wind')
RATE = 48000

def load(path):
    x, sr = sf.read(path, always_2d=True)
    x = x.mean(axis=1)
    g = gcd(sr, RATE)
    return resample_poly(x, RATE//g, sr//g) if sr != RATE else x

def mix(s,n,snr):
    if not len(s) or not len(n): raise ValueError('Empty audio')
    n = np.resize(n,len(s))
    ps,pn = np.mean(s*s),np.mean(n*n)
    if min(ps,pn) < 1e-12: raise ValueError('Silent audio')
    n = n*np.sqrt(ps/pn/10**(snr/10))
    y = s+n
    scale = min(1., .99/max(np.max(np.abs(y)),np.max(np.abs(s)),np.max(np.abs(n))))
    return s*scale,n*scale,y*scale

def split(paths,rng):
    paths=sorted(paths); rng.shuffle(paths)
    if len(paths)<3: raise ValueError('Need at least 3 independent source files per group')
    a=max(1,int(.8*len(paths))); a=min(a,len(paths)-2)
    b=min(len(paths)-1,a+max(1,int(.1*len(paths))))
    return dict(zip(('train','validation','test'),(paths[:a],paths[a:b],paths[b:])))

def main():
    p=argparse.ArgumentParser(); p.add_argument('--source',type=Path,required=True); p.add_argument('--out',type=Path,required=True); args=p.parse_args()
    rng=random.Random(42)
    speech=split(list((args.source/'clean').rglob('*.wav')),rng)
    noise={c:split(list((args.source/'noise'/c).rglob('*.wav')),rng) for c in CATEGORIES}
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/'manifest.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['split','id','category','snr_db','clean_source','noise_source'])
        for part,files in speech.items():
            for i,path in enumerate(files):
                for c in CATEGORIES:
                    for snr in (-5,0,5,10):
                        npth=rng.choice(noise[c][part]); s,n,y=mix(load(path),load(npth),snr)
                        name=f'{i:05d}_{c}_{snr:+d}.wav'
                        for kind,data in [('clean',s),('noise',n),('noisy',y)]:
                            dest=args.out/part/kind/name; dest.parent.mkdir(parents=True,exist_ok=True); sf.write(dest,data,RATE,subtype='FLOAT')
                        w.writerow([part,name,c,snr,path,npth])
if __name__=='__main__': main()
