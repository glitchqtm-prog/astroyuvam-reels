#!/usr/bin/env python3
"""Kendi videolarimizi ve yorumlarini inceleme icin indirir. Yalnizca OKUR."""
import json, os, sys, urllib.request
from paylas import istek
os.makedirs('inceleme', exist_ok=True)
for i in os.environ['IDLER'].split():
    m = istek(i, get={'fields': 'id,caption,media_url,permalink,timestamp,like_count,comments_count'})
    try: m['yorumlar'] = [{'m': c.get('text'), 'b': c.get('like_count')} for c in istek(f'{i}/comments', get={'fields': 'text,like_count', 'limit': 50}).get('data', [])]
    except Exception as e: m['yorumlar'] = str(e)[:200]
    if m.get('media_url'): urllib.request.urlretrieve(m.pop('media_url'), f'inceleme/{i}.mp4')
    json.dump(m, open(f'inceleme/{i}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(i, os.path.getsize(f'inceleme/{i}.mp4') if os.path.exists(f'inceleme/{i}.mp4') else 'video yok', len(m['yorumlar']))
