# Ideal-driver ("lawnmower lanes") clearing model on the real job grids.
# A driver covers the map in straight lanes one blade wide (vertical lanes, or horizontal lanes across the map, whichever
# is shorter), skipping lane stretches with no snow. Path length = sum over lanes of the rows (cols) where the lane holds
# snow + the sideways moves between lanes. Time = path / speed. Reversing is free in the game (the blade swaps ends).
#   min_free: a lane stretch counts only if it holds at least this many snow cells (1 = clear everything; 3 = skip slivers
#   under 6 px, about what a 3-star run can leave)
import json, numpy as np, sys
GRID = '/tmp/grids'
META = {m['id']: m for m in json.load(open(f'{GRID}/meta.json'))}

def load(jid):
    m = META[jid]; g = np.fromfile(f'{GRID}/{jid}.bin', np.uint8).reshape(m['rows'], m['cols'])
    return m, ~((g & 1).astype(bool))

def lane_len(F, bc, min_free=1):
    """best total path (cells) for vertical lanes bc cells wide over free mask F[rows, cols]"""
    rows, cols = F.shape
    P = np.zeros((rows, cols + 1), np.int32); P[:, 1:] = F.cumsum(1)
    best = None
    for o in range(bc):
        edges = sorted(set([0, cols] + [e for e in range(o, cols, bc) if 0 < e < cols]))
        tot = 0; lanes = 0
        for a, b in zip(edges, edges[1:]):
            cnt = int(((P[:, b] - P[:, a]) >= min_free).sum())
            if cnt: tot += cnt; lanes += 1
        tot += max(0, lanes - 1) * bc          # sideways moves between lanes
        if best is None or tot < best: best = tot
    return best

def job_time(jid, b_px, min_free=1):
    m, F = load(jid); bc = max(1, b_px // 2)
    tv = lane_len(F, bc, min_free)
    th = lane_len(F.T, bc, min_free) + F.shape[0]      # horizontal lanes: + the drive down the map
    return min(tv, th) * 2, ('v' if tv <= th else 'h')

if __name__ == '__main__':
    jid = sys.argv[1]
    for b in [56, 80, 88, 92, 96, 104, 110, 112, 116, 120, 124, 156]:
        print(jid, b, job_time(jid, b), job_time(jid, b, 3))
