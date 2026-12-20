import argparse, csv
from pathlib import Path
import numpy as np


def snr(clean, estimate):
    signal = np.sum(np.asarray(clean, dtype=float)**2)
    error = np.sum((np.asarray(clean)-np.asarray(estimate))**2)
    if signal == 0:
        raise ValueError('Silent reference')
    return 10*np.log10(signal/max(error, 1e-12))


def load(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    from math import gcd
    x, rate = sf.read(path, always_2d=True)
    g = gcd(rate, 16000)
    return resample_poly(x.mean(axis=1), 16000//g, rate//g)


def main():
    from pesq import pesq
    from pystoi import stoi
    p = argparse.ArgumentParser()
    p.add_argument('dataset', type=Path)
    p.add_argument('--output', default='metrics_results.csv')
    args = p.parse_args()
    names = ['noisy', 'rnnoise', 'dfn3']
    rows = []
    files = sorted((args.dataset/'clean').rglob('*.wav'))
    if not files:
        raise SystemExit('No held-out clean WAV files found')
    for f in files:
        rel = f.relative_to(args.dataset/'clean')
        clean = load(f)
        signals = {n: load(args.dataset/n/rel) for n in names}
        if any(len(x)!=len(clean) for x in signals.values()):
            raise ValueError(f'Length mismatch: {rel}; align audio before evaluation')
        baseline = snr(clean, signals['noisy'])
        for n,x in signals.items():
            rows.append(dict(sample=str(rel), model=n, pesq=pesq(16000,clean,x,'wb'), stoi=stoi(clean,x,16000,extended=False), snr_improvement_db=snr(clean,x)-baseline))
    with open(args.output,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    means={n:np.mean([r['pesq'] for r in rows if r['model']==n]) for n in names}
    for n in names:
        print(n, {k:float(np.mean([r[k] for r in rows if r['model']==n])) for k in ['pesq','stoi','snr_improvement_db']})
    gain=means['dfn3']-means['rnnoise']
    print(f'PESQ gain: {gain:.3f}; target met: {gain>=0.3}')

if __name__=='__main__': main()
