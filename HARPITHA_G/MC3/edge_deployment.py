import argparse, importlib, time, csv
import numpy as np
import sounddevice as sd

def run(adapter, seconds, rate=48000, frame=512):
    process=importlib.import_module(adapter).process
    times=[]; flags=0
    with sd.Stream(samplerate=rate, blocksize=frame, channels=1, dtype='float32') as stream:
        for _ in range(int(seconds*rate/frame)):
            x, overflow=stream.read(frame)
            t=time.perf_counter(); y=np.asarray(process(x[:,0]),dtype=np.float32); times.append(time.perf_counter()-t)
            if y.shape != (frame,) or not np.isfinite(y).all(): raise ValueError('Invalid model output')
            underflow=stream.write(np.clip(y,-1,1).reshape(-1,1)); flags+=int(overflow)+int(underflow)
    if not times: raise ValueError('No frames')
    rtf=sum(times)/(len(times)*frame/rate)
    with open('rtf_results.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['frames','processing_rtf','mean_ms','audio_flags']); w.writerow([len(times),rtf,1000*np.mean(times),flags])
    print('Processing RTF:',rtf,'audio flags:',flags)
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--adapter',default='model_inference'); p.add_argument('--seconds',type=int,default=10); a=p.parse_args(); run(a.adapter,a.seconds)
