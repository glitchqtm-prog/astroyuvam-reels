#!/usr/bin/env python3
"""Siradaki yayina kadar hangi bekleme ortaminin kullanilacagini yazar."""
import datetime as dt
from paylas import zayif, oku, zaman, TR, ONDEN, GEC, DENEME

ORTAM = (360, 120, 45, 15)      # GitHub'daki bekle-N ortamlari (dakika)
PAY = 8                         # makinenin acilmasi icin pay

def sec(plan, durum, simdi):
    kalan = []
    for x in plan:
        if x.get('onay') is False or zayif(x): continue
        d = durum.get(x['id'], {})
        if d.get('durum') in ('yayinda', 'atlandi', 'supheli', 'iptal') or d.get('hata', 0) >= DENEME: continue
        kalan.append(((zaman(x) - simdi).total_seconds() / 60, d.get('hata', 0)))
    if not kalan: return 'bitti'
    fark, hata = min(kalan)
    if hata and fark < 20: return 'bekle-15'          # hata aldiysa biraz bekleyip yeniden dene
    if fark <= ONDEN: return 'hemen'
    return 'bekle-%d' % next(t for t in ORTAM if t <= fark - PAY)

if __name__ == '__main__':
    print(sec(oku('plan.json', []), oku('durum.json', {}), dt.datetime.now(TR)))
