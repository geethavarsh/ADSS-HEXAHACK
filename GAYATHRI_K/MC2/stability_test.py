"""Manual observation logger for an already running audio pipeline."""
import time
import threading
import queue
from datetime import datetime
from pathlib import Path

DURATION = 600

def main():
    events = queue.Queue()
    def reader():
        while True:
            try:
                events.put(input())
            except EOFError:
                events.put('stop')
                return
    input('Start the actual pipeline and press Enter when ready: ')
    start = time.monotonic()
    counts = dict.fromkeys(['dropout', 'distortion', 'crash', 'interruption'], 0)
    path = Path(__file__).with_name('stability_log.txt')
    print('Listen continuously. Type dropout, distortion, crash, interruption, note, or stop, then Enter.')
    threading.Thread(target=reader, daemon=True).start()
    with path.open('a', encoding='utf-8') as log:
        def record(message):
            line = f'{time.monotonic()-start:.2f}s | {message}'
            print(line, flush=True)
            log.write(line+'\n')
            log.flush()
        record('Session started: '+datetime.now().isoformat())
        while time.monotonic()-start < DURATION:
            try:
                event = events.get(timeout=min(1, max(0, DURATION-(time.monotonic()-start)))).strip()
            except queue.Empty:
                continue
            if event.lower() == 'stop':
                break
            if not event:
                continue
            kind = event.split()[0].lower()
            if kind in counts:
                counts[kind] += 1
            record(event)
        elapsed = time.monotonic()-start
        record(f'Duration: {elapsed:.2f} seconds; target reached: {elapsed >= DURATION}')
        record('Manually reported events: '+str(counts))
        print('Was the actual pipeline running and monitored continuously? Type yes or no and press Enter.')
        try:
            confirmed = events.get(timeout=60).strip().lower() == 'yes'
        except queue.Empty:
            confirmed = False
        record('Continuous monitoring confirmed: '+str(confirmed))
        passed = elapsed >= DURATION and confirmed and not any(counts[k] for k in ('dropout','crash','interruption'))
        record('Manual stability assessment: '+('PASS' if passed else 'NOT VERIFIED / FAIL'))
        record('Manual observation only; not automatic dropout detection.')

if __name__ == '__main__':
    main()
