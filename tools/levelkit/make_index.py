#!/usr/bin/env python3
"""Writes assets/data/levels/index.json (the city picker) from the levels."""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LV = os.path.join(ROOT, 'assets', 'data', 'levels')
ORDER = ['tokyo', 'sao_paulo', 'new_york', 'london', 'berlin', 'rome', 'paris', 'istanbul', 'cairo',
         'hong_kong', 'singapore', 'sydney', 'venice', 'reykjavik', 'dubai', 'mumbai', 'bangkok', 'seoul',
         'san_francisco', 'mexico_city', 'rio', 'cape_town']
tokyo = json.load(open(os.path.join(ROOT, 'assets', 'data', 'shibuya_level.json')))
cards = [{'id': 'tokyo', 'name': 'Tokyo', 'country': 'Japan', 'subtitle': 'Shibuya → Shinjuku → Google Tokyo',
          'blurb': 'Scramble Crossing to Shinjuku and back on the Yamanote.', 'accent': '#FF4F00',
          'lengthM': round(tokyo['route']['length'])}]
for f in glob.glob(os.path.join(LV, '*.json')):
    if not f.endswith('index.json'):
        c = json.load(open(f))['meta']['card']
        cards.append({k: c[k] for k in ('id', 'name', 'country', 'subtitle', 'blurb', 'accent', 'lengthM')})
cards.sort(key=lambda c: ORDER.index(c['id']) if c['id'] in ORDER else 99)
json.dump(cards, open(os.path.join(LV, 'index.json'), 'w'), ensure_ascii=False, indent=1)
print('cities:', ', '.join(c['id'] for c in cards))
