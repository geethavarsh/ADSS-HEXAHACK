import time, statistics

def benchmark(process_frame, frames, sample_rate=48000):
    """process_frame must be the existing initialized CPU inference callable."""
    if sample_rate <= 0: raise ValueError('Invalid sample rate')
    times=[]; duration=0
    for frame in frames:
        if len(frame)==0: raise ValueError('Empty frame')
        start=time.perf_counter(); process_frame(frame); times.append(time.perf_counter()-start)
        duration+=len(frame)/sample_rate
    if not times: raise ValueError('No frames')
    return {'frames':len(times),'rtf':sum(times)/duration,'mean_inference_ms':statistics.mean(times)*1000,'max_inference_ms':max(times)*1000}
