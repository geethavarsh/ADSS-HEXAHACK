import sys,time,numpy as np
from model_inference import process
if __name__=='__main__':
    x=np.load(sys.argv[1]).astype(np.float32).reshape(-1)
    times=[]
    for i in range(0,len(x)-511,512):
        t=time.perf_counter(); process(x[i:i+512]); times.append(time.perf_counter()-t)
    if not times: raise ValueError('No complete frames')
    print('Mean ms',1000*np.mean(times),'P95 ms',1000*np.percentile(times,95),'RTF',sum(times)/(len(times)*512/48000))
