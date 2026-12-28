"""Su an yayinda olan hikayeleri sayar (yalnizca okur)."""
from paylas import istek, uid
d = istek(f'{uid()}/stories', get={'fields': 'id,timestamp,media_type'}).get('data', [])
print('AKTIF HIKAYE:', len(d), [x['timestamp'] for x in d])
