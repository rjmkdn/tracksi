"""Reads every tracks/*.gpx, computes stats, finds photos, writes tracks.json (runs automatically on GitHub)."""
import glob, json, math, os, re
import xml.etree.ElementTree as ET
from datetime import datetime

PHOTO_EXT = ('.jpg', '.jpeg', '.png', '.webp')
UNSUPPORTED = ('.heic', '.heif')

def norm(s):
    """Lowercase, letters and digits only, so 'Wapta Traverse', 'wapta-traverse' and 'Wapta_Traverse' all match."""
    return re.sub(r'[^a-z0-9]', '', s.lower())

def haversine(a, b):
    R = 6371000
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.asin(math.sqrt(h))

def read_gpx(path):
    root = ET.parse(path).getroot()
    nodes = root.findall('.//{*}trkpt') or root.findall('.//{*}rtept')
    pts = []
    for n in nodes:
        ele, t = n.find('{*}ele'), n.find('{*}time')
        when = None
        if t is not None and t.text:
            try: when = datetime.fromisoformat(t.text.strip().replace('Z', '+00:00'))
            except ValueError: pass
        pts.append((float(n.get('lat')), float(n.get('lon')),
                    float(ele.text) if ele is not None and ele.text else None, when))
    return pts

def gain_loss(eles, thr=5):
    if not eles: return 0, 0
    gain = loss = 0
    ref = eles[0]
    for e in eles[1:]:
        d = e - ref
        if d >= thr: gain += d; ref = e
        elif d <= -thr: loss -= d; ref = e
    return gain, loss

def find_photos(stem):
    """Photos live in a tracks/ folder whose name matches the GPX name (ignoring case, spaces, - and _)."""
    target, photos, heic = norm(stem), [], 0
    for entry in sorted(os.listdir('tracks')):
        folder = os.path.join('tracks', entry)
        if os.path.isdir(folder) and norm(entry) == target:
            for d, _, files in os.walk(folder):
                for f in files:
                    low = f.lower()
                    if low.endswith(PHOTO_EXT): photos.append(os.path.join(d, f).replace(os.sep, '/'))
                    elif low.endswith(UNSUPPORTED): heic += 1
    if heic:
        print('  WARNING: %d HEIC/HEIF photo(s) for %s skipped - browsers cannot show them. Export as JPG first.' % (heic, stem))
    return sorted(photos)

tracks, used = [], set()
for path in sorted(glob.glob('tracks/*.gpx')):
    try:
        pts = read_gpx(path)
        if len(pts) < 2: continue
        stem = os.path.splitext(os.path.basename(path))[0]
        dist = sum(haversine(pts[i][:2], pts[i+1][:2]) for i in range(len(pts)-1))
        eles = [p[2] for p in pts if p[2] is not None]
        gain, loss = gain_loss(eles)
        times = [p[3] for p in pts if p[3]]
        step = max(1, len(pts) // 1000)
        sampled = pts[::step] + ([pts[-1]] if (len(pts)-1) % step else [])
        photos = find_photos(stem)
        used.add(norm(stem))
        print('%s: %d photos' % (stem, len(photos)))
        tracks.append({
            'name': stem.replace('_', ' ').replace('-', ' ').strip(),
            'coords': [[round(p[0], 5), round(p[1], 5)] for p in sampled],
            'photos': photos,
            'stats': {
                'distance_km': round(dist / 1000, 1),
                'gain_m': round(gain), 'loss_m': round(loss),
                'max_elev_m': round(max(eles)) if eles else None,
                'min_elev_m': round(min(eles)) if eles else None,
                'date': times[0].date().isoformat() if times else None,
                'duration_min': round((times[-1] - times[0]).total_seconds() / 60) if len(times) > 1 else None,
            },
        })
    except Exception as e:
        print('Skipped', path, '-', e)

for entry in sorted(os.listdir('tracks')):
    if os.path.isdir(os.path.join('tracks', entry)) and norm(entry) not in used:
        print('NOTE: folder tracks/%s does not match any .gpx name, so its photos are not used.' % entry)

with open('tracks.json', 'w') as f:
    json.dump(tracks, f)
print('Wrote %d tracks' % len(tracks))
