import argparse, json, statistics
from pathlib import Path

def evaluate(rows):
    if not rows or any(r['audio_ms'] <= 0 or r['processing_ms'] < 0 or r['latency_ms'] < 0 for r in rows):
        raise ValueError('Valid measured samples required')
    rtf = sum(r['processing_ms'] for r in rows)/sum(r['audio_ms'] for r in rows)
    maximum = max(r['latency_ms'] for r in rows)
    return {'samples':len(rows),'rtf':rtf,'mean_latency_ms':statistics.mean(r['latency_ms'] for r in rows),'max_latency_ms':maximum,'target_met':maximum <= 40 and rtf < 1}
if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('measurements'); a=p.parse_args()
    print(json.dumps(evaluate(json.loads(Path(a.measurements).read_text())),indent=2))
