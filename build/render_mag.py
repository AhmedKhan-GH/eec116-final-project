#!/usr/bin/env python3
"""render a flat .mag to PNG (PIL) and build compare_tg2.png: student sketch crop (left) vs new layout (right).
usage: render_mag.py [cell.mag out.png]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(B, '..')
S = 9
LAY = [('nwell', (200, 200, 255, 60)), ('pwell', (255, 235, 200, 60)), ('ndiffusion', (60, 190, 60, 255)), ('pdiffusion', (245, 150, 40, 255)),
       ('ntransistor', (30, 120, 30, 255)), ('ptransistor', (200, 100, 20, 255)), ('ndcontact', (60, 190, 60, 255)), ('pdcontact', (245, 150, 40, 255)),
       ('psubstratepcontact', (60, 190, 60, 255)), ('nsubstratencontact', (245, 150, 40, 255)),
       ('polysilicon', (215, 30, 30, 235)), ('polycontact', (215, 30, 30, 235)),
       ('metal1', (40, 90, 255, 150)), ('metal2', (255, 90, 200, 120))]
CON = ['ndcontact', 'pdcontact', 'psubstratepcontact', 'nsubstratencontact', 'polycontact', 'm2contact', 'pm12contact']
def parse(fn):
    L = {}; cur = None; lab = []
    for l in open(fn):
        t = l.split()
        if not t: continue
        if t[0] == '<<': cur = t[1]; continue
        if t[0] == 'rect' and cur: L.setdefault(cur, []).append(tuple(map(int, t[1:5])))
        if t[0] == 'rlabel': lab.append((t[7], int(t[2]), int(t[3])))
    return L, lab
def render(fn, scale=S):
    L, lab = parse(fn); L.pop('checkpaint', None); xs = [r[0] for v in L.values() for r in v]; xe = [r[2] for v in L.values() for r in v]
    ys = [r[1] for v in L.values() for r in v]; ye = [r[3] for v in L.values() for r in v]
    x0, x1, y0, y1 = -6, max(xe), -6, 105
    Wp, Hp = (x1 - x0 + 2) * scale, (y1 - y0 + 4) * scale
    img = Image.new('RGBA', (Wp, Hp), (30, 30, 34, 255))
    def X(x): return int((x - x0 + 1) * scale)
    def Yp(y): return int((y1 - y + 2) * scale)
    def draw(layers, col, outline=None):
        ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for (a, b, c, e) in layers: d.rectangle([X(a), Yp(e), X(c) - 1, Yp(b) - 1], fill=col, outline=outline)
        return Image.alpha_composite(img, ov)
    for name, col in LAY:
        rects = list(L.get(name, []))
        if name == 'metal2': rects += L.get('m2contact', []) + L.get('pm12contact', [])
        if name == 'metal1': rects += [r for k in ('pm12contact', 'm2contact') for r in L.get(k, [])]
        if name == 'polysilicon': rects += L.get('pm12contact', [])
        img = draw(rects, col)
    d = ImageDraw.Draw(img)
    for k in CON:
        for (a, b, c, e) in L.get(k, []):
            d.rectangle([X(a), Yp(e), X(c) - 1, Yp(b) - 1], outline=(255, 255, 255, 255))
            d.line([X(a), Yp(e), X(c) - 1, Yp(b) - 1], fill=(255, 255, 255, 255)); d.line([X(a), Yp(b) - 1, X(c) - 1, Yp(e)], fill=(255, 255, 255, 255))
    for (n, x, y) in lab:
        d.text((X(x) + 2 if x < 5 else X(x) - 36, Yp(y) - 12), n, fill=(255, 255, 255, 255))
    d.text((X(0), 2), os.path.basename(fn), fill=(255, 255, 255, 255))
    return img.convert('RGB')
if __name__ == '__main__':
    if len(sys.argv) == 3: render(sys.argv[1]).save(sys.argv[2]); sys.exit()
    sk = Image.open(os.path.join(P, 'sketches', 'sketch2.png')).convert('RGB').crop((470, 330, 790, 800))
    sk3 = Image.open(os.path.join(P, 'sketches', 'sketch3.png')).convert('RGB').crop((590, 290, 1000, 490))
    lay = render(os.path.join(P, 'cells', 'tg2.mag'))
    h = 760
    sk = sk.resize((int(sk.width * h / sk.height), h)); lay = lay.resize((int(lay.width * h / lay.height), h))
    W = sk.width + lay.width + 30; out = Image.new('RGB', (W, h + 40), (20, 20, 22))
    out.paste(sk, (10, 30)); out.paste(lay, (sk.width + 20, 30)); d = ImageDraw.Draw(out)
    d.text((10, 8), "student sketch2 Combo TG", fill=(255, 255, 255)); d.text((sk.width + 20, 8), "tg2.mag (50x99): m1 blue, m2 pink, poly red, ndiff green, pdiff orange, X = contact/via", fill=(255, 255, 255))
    out.save(os.path.join(B, 'compare_tg2.png')); print('saved compare_tg2.png', out.size)
