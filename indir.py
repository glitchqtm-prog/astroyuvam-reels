#!/usr/bin/env python3
"""Kendi videolarimizi ve yorumlarini inceleme icin indirir. Yalnizca OKUR."""
import json, os, sys, urllib.request
from paylas import istek
os.makedirs('inceleme', exist_ok=True)
for i in os.environ['IDLER'].split():
    m = istek(i, get={'fields': 'id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count,children{media_type,media_url}'})
    try: m['yorumlar'] = [{'m': c.get('text'), 'b': c.get('like_count')} for c in istek(f'{i}/comments', get={'fields': 'text,like_count', 'limit': 50}).get('data', [])]
    except Exception as e: m['yorumlar'] = str(e)[:200]
    for n, c in enumerate((m.pop('children', None) or {}).get('data', [])):
        if c.get('media_url'): urllib.request.urlretrieve(c['media_url'], f"inceleme/{i}_{n:02d}.{'mp4' if c['media_type'] == 'VIDEO' else 'jpg'}")
    if m.get('media_type') == 'VIDEO' and m.get('media_url'): urllib.request.urlretrieve(m.pop('media_url'), f'inceleme/{i}.mp4')
    json.dump(m, open(f'inceleme/{i}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(i, os.path.getsize(f'inceleme/{i}.mp4') if os.path.exists(f'inceleme/{i}.mp4') else 'kaydirmali', len(m['yorumlar']))
