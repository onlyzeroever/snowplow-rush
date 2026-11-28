# Time for an ideal driver to reach 85% (3 stars): lanes one blade wide; take the fullest lane stretches first.
import json, numpy as np, time, sys
sys.path.insert(0, '/home/claude/sizework')
from strips import load, META
def need85(F, bc, frac=0.85):
    rows, cols = F.shape
    P = np.zeros((rows, cols + 1), np.int32); P[:, 1:] = F.cumsum(1)
    total = int(F.sum()); target = frac * total; best = None
    for o in range(0, bc, max(1, bc // 8)):
        edges = sorted(set([0, cols] + [e for e in range(o, cols, bc) if 0 < e < cols]))
        seg = np.concatenate([(P[:, b] - P[:, a]) for a, b in zip(edges, edges[1:])])
        seg = np.sort(seg[seg > 0])[::-1]
        k = int(np.searchsorted(np.cumsum(seg), target) + 1)
        if best is None or k < best: best = k
    return best
def t85(jid, b):
    m, F = load(jid); bc = max(1, b // 2)
    return min(need85(F, bc), need85(F.T, bc) + F.shape[0] * 0) * 2
W = [76, 80, 84, 88, 92, 96, 100, 104, 108, 110, 112, 116, 120, 124, 128, 136, 144, 152, 156, 160]
t0 = time.time(); out = {}
for jid, m in META.items():
    out[jid] = {'area': m['area'], 't85': {b: t85(jid, b) for b in W}}
json.dump(out, open('/home/claude/sizework/strips85.json', 'w')); print('done', len(out), f'{time.time()-t0:.0f}s')
