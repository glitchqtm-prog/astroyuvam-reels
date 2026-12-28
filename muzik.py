#!/usr/bin/env python3
"""Instagram'in ses kutuphanesinde arar (yalnizca okur). Sonuc: muzik.json. SORGU bos ise one cikanlar.
Her parcanin ilk 60 saniyesinin saniye saniye ses gucu (dB) da yazilir; onizleme adresleri depoya YAZILMAZ."""
import json, os, subprocess, paylas

def guc(url):
    if not url: return None
    try:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-t', '60', '-i', url, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True, timeout=60).stdout
        import array, math
        a = array.array('h', r[:len(r) // 2 * 2]); o = []
        for i in range(0, len(a) - 7999, 8000):
            q = a[i:i + 8000]; o.append(round(20 * math.log10(math.sqrt(sum(v * v for v in q) / 8000) / 32768 + 1e-6)))
        return o
    except Exception: return None

sonuc = {}
for q in [a.strip() for a in os.environ.get('SORGU', '').split('|')] or ['']:
    g = {'audio_type': 'music', 'user_id': paylas.fb_uid()}
    if q: g['search_query'] = q
    sonuc[q or 'one cikanlar'] = [{'id': str(a.get('audio_id') or a.get('id')), 'ad': a.get('title'), 'sanatci': a.get('display_artist'), 'ms': a.get('duration_in_ms'), 'guc': guc(a.get('download_url'))}
        for a in paylas.istek('ig_audio', get=g, fb=True).get('audio', [])[:15]]
paylas.yaz('muzik.json', sonuc)
for q, l in sonuc.items(): print(q, len(l), [(a['ad'], a['sanatci']) for a in l[:8]])
