from collections import defaultdict,deque
from threading import Lock
from time import monotonic
from fastapi import HTTPException
class Limiter:
    def __init__(self,limit=5,window=60):
        self.limit=limit; self.window=window; self.events=defaultdict(deque); self.lock=Lock()
    def check(self,key):
        with self.lock:
            q=self.events[key]; now=monotonic()
            while q and now-q[0]>=self.window: q.popleft()
            if len(q)>=self.limit: raise HTTPException(429,'Too many requests')
            q.append(now)
