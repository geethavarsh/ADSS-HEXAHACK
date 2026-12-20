"""Offline ASR evaluation prototype; live integration is ongoing."""
import argparse, csv, time, re
from pathlib import Path

def normalize(text):
    return ' '.join(re.sub(r'[^\w\s]', ' ', text.lower()).split())

def reduction(noisy, enhanced):
    return 100 * (noisy-enhanced)/noisy if noisy else None

def main():
    import whisper
    import jiwer
    p = argparse.ArgumentParser()
    p.add_argument('manifest', type=Path)
    p.add_argument('--model', default='base')
    p.add_argument('--output', type=Path, default=Path('wer_results.csv'))
    args = p.parse_args()
    with args.manifest.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    if not rows: raise ValueError('Add real audio pairs to manifest first')
    model = whisper.load_model(args.model)
    totals = {'noisy': 0, 'enhanced': 0}; words = 0; results = []
    for row in rows:
        ref = normalize(row['reference'])
        if not ref: raise ValueError('Reference must contain words')
        n = len(ref.split()); words += n
        for kind in totals:
            audio = whisper.load_audio(str(args.manifest.parent / row[kind]))
            duration = len(audio)/16000
            if not duration: raise ValueError('Empty audio')
            start = time.perf_counter()
            text = model.transcribe(audio, language='en', temperature=0, fp16=False)['text']
            elapsed = time.perf_counter()-start
            m = jiwer.process_words(ref, normalize(text))
            errors = m.substitutions + m.deletions + m.insertions
            totals[kind] += errors
            results.append([row['id'], kind, args.model, ref, text, n, m.substitutions, m.deletions, m.insertions, 100*errors/n, duration, elapsed, elapsed/duration])
    with args.output.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['id','condition','model','reference','transcript','reference_words','substitutions','deletions','insertions','wer_percent','audio_seconds','processing_seconds','rtf']); w.writerows(results)
    noisy, enhanced = (100*totals[k]/words for k in ('noisy','enhanced'))
    print('Corpus WER noisy:', noisy, 'enhanced:', enhanced)
    print('Relative reduction (%):', reduction(noisy, enhanced))

if __name__ == '__main__': main()
