import argparse,csv,time,psutil
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('pid',type=int); p.add_argument('--seconds',type=int,default=30); a=p.parse_args(); proc=psutil.Process(a.pid); proc.cpu_percent(None)
    with open('performance.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['unix_time','process_cpu_percent','rss_mb'])
        for _ in range(a.seconds):
            cpu=proc.cpu_percent(interval=1); w.writerow([time.time(),cpu,proc.memory_info().rss/1e6]); f.flush()
