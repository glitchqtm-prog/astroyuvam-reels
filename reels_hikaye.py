#!/usr/bin/env python3
"""Denemeden NORMALE alinan (herkesle paylasilan) Reels'i hikayeye koyar (Umit 31.12.2026 21:17).
bak: yalniz okur, denemelerin durumunu yazar | hazirla: h2/<id>.mp4 cizer | yayinla [--deneme]
Hikaye: videonun ilk 15 sn'si (plan'da hikaye_sn varsa o kadar) kart icinde, ustte 'yeni video', altta 'devami profilimizde'."""
import json, os, subprocess, sys, urllib.request, datetime as dt
from paylas import istek, oku, yaz, uid, bekle_hazir, TR, REPO, BRANCH
DOSYA = 'reels_hikaye.json'
def reels():
    p = {x['id']: x for x in json.load(open('plan.json', encoding='utf-8'))}; d = json.load(open('durum.json', encoding='utf-8'))
    return [(k, p[k], v['media']) for k, v in d.items() if v.get('durum') == 'yayinda' and v.get('media') and k in p and p[k].get('tur') is None]
def durum(m):
    try: return istek(m, get={'fields': 'id,media_product_type,is_shared_to_feed,permalink'})
    except Exception as e: return {'hata': str(e)[:160]}
def ciz(x, cikti, sn, kaynak='/tmp/reel.mp4'):
    from PIL import Image, ImageDraw, ImageFont
    W, H, en, boy = 1080, 1920, 770, 1368; X, Y = (W - en) // 2, 286
    yt = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yazitipi/Inter-SemiBold.otf')
    m = Image.new('L', (en * 2, boy * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, en * 2 - 1, boy * 2 - 1), 76, fill=255); m.resize((en, boy), Image.LANCZOS).save('/tmp/maske.png')
    s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    for t, y, b in (('yeni video', Y - 74, 42), ('devamı profilimizde', Y + boy + 32, 42)):
        f = ImageFont.truetype(yt, b); d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=(255, 246, 232, 255))
    s.save('/tmp/yazi.png')
    f = (f"[0:v]split[a][b];[a]scale=270:480,boxblur=14:2,scale={W}:{H}:flags=bicubic,eq=brightness=-0.10:saturation=1.1[z];[b]scale={en}:{boy}:flags=lanczos,format=rgba[k];[1:v]format=gray[g];[k][g]alphamerge[c];"
         f"[z][c]overlay={X}:{Y}[o];[o][2:v]overlay=0:0,format=yuv420p[v];[0:a]afade=t=out:st={sn - .35}:d=0.35[s]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', str(sn), '-i', kaynak, '-loop', '1', '-t', str(sn), '-i', '/tmp/maske.png', '-loop', '1', '-t', str(sn), '-i', '/tmp/yazi.png', '-filter_complex', f, '-map', '[v]', '-map', '[s]', '-t', str(sn), '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', cikti], check=True)
def main():
    is_ = sys.argv[1]; sec = [a for a in os.environ.get('SEC', '').split(',') if a]; d = oku(DOSYA, {})
    if is_ == 'bak':
        for k, x, m in reels(): print('BAK', k, 'deneme', x.get('deneme'), json.dumps(durum(m), ensure_ascii=False))
        return
    if is_ == 'hazirla':
        os.makedirs('h2', exist_ok=True)
        for e in os.listdir('h2'): os.remove('h2/' + e)
        for k, x, m in reels():
            if sec and k not in sec or not sec and (k in d or not x.get('normale_alindi')): continue
            u = istek(m, get={'fields': 'media_url'}).get('media_url')   # yayindaki kopya (dosya yayindan sonra depodan kalkiyor)
            urllib.request.urlretrieve(u, '/tmp/reel.mp4')
            ciz(x, f'h2/{k}.mp4', float(x.get('hikaye_sn', 15))); print('cizildi', k)
        return
    den = '--deneme' in sys.argv; hata = False
    for a in sorted(os.listdir('h2')) if os.path.isdir('h2') else []:
        k = a[:-4]
        if not a.endswith('.mp4') or (k in d and not den): continue
        try:
            kap = istek(f'{uid()}/media', {'media_type': 'STORIES', 'video_url': f'https://raw.githubusercontent.com/{REPO}/{BRANCH}/h2/{a}'})['id']; bekle_hazir(kap, 40, 6)
            if den: print('DENEME: hikaye hazirlandi, yayinlanmadi', kap); continue
            d[k] = {'zaman': dt.datetime.now(TR).isoformat(timespec='seconds'), 'hikaye': 'gonderildi'}; yaz(DOSYA, d)
            d[k]['hikaye'] = istek(f'{uid()}/media_publish', {'creation_id': kap})['id']; print('HIKAYEDE', k, d[k]['hikaye'])
        except Exception as e:
            hata = True; print('HATA', k, e)
            if k in d: d[k]['hata'] = str(e)[:300]
    yaz(DOSYA, d)
    if hata: sys.exit(1)
if __name__ == '__main__': main()
