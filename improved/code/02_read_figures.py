"""Read figure A (percentile of the change in robot density) and figure B (raw change) from the vector drawings
the authors published, as printed. Usage: python3 02_read_figures.py <figures_and_tables folder> <out csv>
Writes one row per circle, in drawing order. The output is derived from proprietary data: keep it out of any repository."""
import os, re, sys, zlib
import numpy as np, pandas as pd

NUM = r'-?\d*\.?\d+'
def need(p):      # a file of the authors' archive is left out of this repository
    if not os.path.exists(p): sys.exit(f'Missing {p}: download robots_at_work.7z from https://doi.org/10.7910/DVN/5JWBXU and extract it (see inputs/SOURCES.tsv)')

def stream(path):
    raw = open(path, 'rb').read()
    out = []
    for m in re.finditer(rb'stream\r?\n(.*?)endstream', raw, re.S):
        try: s = zlib.decompressobj().decompress(m.group(1))
        except zlib.error: continue
        if b' cm' in s and b' c\n' in s: out.append(s.decode('latin1'))
    assert len(out) == 1, (path, len(out))
    return out[0]

def parse(path):
    lines = [l.strip() for l in stream(path).replace('\r', '\n').split('\n')]
    circles, segs, labels, cur, tm = [], [], [], None, None
    for l in lines:
        if re.fullmatch(rf'{NUM} {NUM} m', l):
            cur = [('m', [float(v) for v in l.split()[:2]])]
        elif cur and re.fullmatch(rf'({NUM} ){{6}}c', l):
            cur.append(('c', [float(v) for v in l.split()[:6]]))
        elif cur and re.fullmatch(rf'{NUM} {NUM} l', l):
            cur.append(('l', [float(v) for v in l.split()[:2]]))
        elif l in ('S', 's', 'f', 'B', 'b') and cur:
            kinds = ''.join(k for k, _ in cur)
            if kinds == 'mcccc':
                on = np.array([cur[0][1]] + [v[4:6] for _, v in cur[1:]])   # points on the circle
                x0, y0 = on.min(0); x1, y1 = on.max(0)
                circles.append(((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2))
            elif kinds == 'ml':
                segs.append((*cur[0][1], *cur[1][1]))
            cur = None
        elif l.endswith(' Tm'):
            tm = [float(v) for v in l.split()[:6]]
        elif l.endswith('> Tj'):
            h = re.search(r'<([0-9A-Fa-f]+)>', l).group(1)
            labels.append((bytes.fromhex(h).decode('utf-16-be'), tm))
    return np.array(circles), segs, labels

def axis(segs, labels, which):
    """Tick strokes: short two-point paths that start on the axis. Ticks and numeric labels come in the same order."""
    if which == 'x':
        t = [s[0] for s in segs if s[0] == s[2] and 0 < abs(s[1] - s[3]) < 600]
        lab = [float(a.replace('\u2212', '-')) for a, tm in labels if tm[0] == 1 and re.fullmatch(r'[-\u2212]?\d*\.?\d+', a)]
    else:
        t = [s[1] for s in segs if s[1] == s[3] and 0 < abs(s[0] - s[2]) < 600]
        lab = [float(a.replace('\u2212', '-')) for a, tm in labels if tm[0] == 0 and re.fullmatch(r'[-\u2212]?\d*\.?\d+', a)]
    assert len(t) == len(lab) >= 3, (which, t, lab)
    b, a = np.polyfit(t, lab, 1)
    # tick strokes are whole graph units: a fit is exact when no tick is off by more than one unit
    off = np.abs(np.array(t) - (np.array(lab) - a) / b).max()
    return a, b, off, t, lab

def read(path):
    c, segs, labels = parse(path)
    ax, bx, ox, tx, lx = axis(segs, labels, 'x'); ay, by, oy, ty, ly = axis(segs, labels, 'y')
    longest = [s for s in segs if s[0] != s[2] and s[1] != s[3]]
    fit = [((s[3] - s[1]) * by) / ((s[2] - s[0]) * bx) for s in longest]
    info = dict(n=len(c), xticks=lx, yticks=ly, x_per_unit=bx, y_per_unit=by, tick_off_x=ox, tick_off_y=oy, zero_x=-ax / bx, line_slopes=fit)
    return c, ax + bx * c[:, 0], ay + by * c[:, 1], info

if __name__ == '__main__':
    folder, out = sys.argv[1], sys.argv[2]
    need(f'{folder}/micro_raw_prod_ch_rob_pctile.pdf'); need(f'{folder}/micro_raw_prod_ch_rob.pdf')
    cA, pct, yA, iA = read(f'{folder}/micro_raw_prod_ch_rob_pctile.pdf')
    cB, rob, yB, iB = read(f'{folder}/micro_raw_prod_ch_rob.pdf')
    ok = lambda n, t, d='': print(('PASS ' if t else 'FAIL ') + n, d)
    ok('238 circles in each figure', len(cA) == 238 and len(cB) == 238, (len(cA), len(cB)))
    ok('ticks fit to one graph unit', max(iA['tick_off_x'], iA['tick_off_y'], iB['tick_off_x'], iB['tick_off_y']) <= 1)
    ok('radius sequence identical', np.allclose(cA[:, 2], cB[:, 2], atol=1e-6))
    ok('height sequence identical', np.allclose(cA[:, 1], cB[:, 1], atol=1e-6))
    dev = np.abs(pct - np.rint(pct)).max()
    ok('percentiles are whole numbers from 1 to 100', dev < .01 and np.rint(pct).min() == 1 and np.rint(pct).max() == 100, f'largest gap {dev:.4f}')
    ok('ends of figure B equal the printed -2.617 and 28.028 within 0.005', abs(rob.min() + 2.617) < .005 and abs(rob.max() - 28.028) < .005, f'gaps {rob.min()+2.617:.4f} {rob.max()-28.028:.4f}')
    print('one graph unit:', f"A {iA['x_per_unit']:.5f} percentile points, B {iB['x_per_unit']:.6f} robots per million hours, height {iA['y_per_unit']:.6f} log points")
    print('fitted line drawn in figure A, slope per 1.0 of percentile:', [round(100 * s, 4) for s in iA['line_slopes']])
    pd.DataFrame(dict(i=range(1, len(cA) + 1), pct=np.rint(pct).astype(int) / 100, ch_rob=rob, ch_prod_A=yA, ch_prod_B=yB, radius=cA[:, 2],
                      at_zero=np.abs(cB[:, 0] - iB['zero_x']) <= 1)).to_csv(out, index=False)
