#!/usr/bin/env python3
"""Segons que ocupa cada capítol a la ràdio → radio/durations.json {clau: segons}.
Els feeds donen la durada, però molts fitxers porten anuncis de més o de menys segons el dia i el país:
a cada font s'hi suma la diferència mediana mesurada (OFFSET, 8 capítols per font, des d'Espanya, 2026-12-14).
Les fonts de MESURA (feed sense durada o poc fiable) es mesuren una a una amb ffprobe; només les que falten."""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = 'radio/durations.json'
OFFSET = {'in-our-time': 73, 'revolutions': 0, 'rest-is-history': -165, 'empire': -104, 'the-ancients': 198, 'gone-medieval': 254,
          'tides-of-history': 305, 'youre-dead-to-me': 109, 'past-present-future': -149, 'history-of-byzantium': 65, 'history-of-egypt': -14,
          'history-of-persia': 389, 'china-history': 38, 'stuff-you-missed': 205, 'history-that-doesnt-suck': 184}
MESURA = {'ottoman-history', 'gresham-college'}
def mesura(u):
    r = subprocess.run(['nice', 'ffprobe', '-v', 'error', '-user_agent', 'Mozilla/5.0 (Macintosh) AppleWebKit/605 Safari/605', '-show_entries', 'format=duration', '-of', 'csv=p=0', u], capture_output=True, text=True, timeout=90)
    return round(float(r.stdout.strip()))
d = json.load(open(OUT)) if os.path.exists(OUT) else {}
falten = {}
for e in json.load(open('episodes.json')):
    if not e.get('audio'): continue
    k = f"{e['podcast']}:{e['id']}"
    if e['podcast'] in MESURA:
        if not d.get(k): falten[k] = e['audio']
    elif e.get('durada'): d[k] = max(0, round(e['durada'] + OFFSET.get(e['podcast'], 0)))
print(len(falten), 'per mesurar', flush=True)
with ThreadPoolExecutor(3) as ex:
    fut = {ex.submit(mesura, u): k for k, u in falten.items()}
    for n, f in enumerate(as_completed(fut), 1):
        try: d[fut[f]] = f.result()
        except Exception as err: d[fut[f]] = 0; print('ERROR', fut[f], type(err).__name__, flush=True)
        if n % 100 == 0: json.dump(d, open(OUT, 'w'), indent=0, sort_keys=True)
json.dump(d, open(OUT, 'w'), indent=0, sort_keys=True); print(len(d), 'durades')
