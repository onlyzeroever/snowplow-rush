# Machine-size model for Snowplow Rush (Nov 27).
# Reads the exported job grids (/tmp/grids: bit1 = blocked cell, 2 px cells) and the game's own machine numbers
# (/tmp/machines.json), and for every job x machine x setting works out, the same way the game's checkJob/markReach do
# (body collides, blade does not):
#   reach    - % of the job's snow the blade can ever touch (body positions reachable from the start, both facings)
#   overhang - average % of the blade that sits over buildings/props (scen) or off the map (off) while you drive
#   turn     - % of the places you can drive where the machine can turn on the spot
#   tight    - % of the places you can drive where the body has 8 px or less of side room in total (4 px a side)
# Positions are on a 1 px lattice (P.x/P.y are continuous in the game).
import json, sys, os
import numpy as np
from scipy import ndimage as ndi

GRID = '/tmp/grids'
META = {m['id']: m for m in json.load(open(f'{GRID}/meta.json'))}
MACH = json.load(open('/tmp/machines.json'))
VSPEC = {'loader': (12, 22, 8), 'icebreaker': (14, 24, 7), 'tractor': (8, 12, 5), 'truck': (10, 18, 6), 'super': (12, 22, 7),
         'snowcat': (13, 21, 7), 'rotary': (13, 23, 8), 'monster': (12, 16, 7), 'jet': (11, 20, 6), 'mech': (15, 13, 6),
         'dragon': (9, 19, 4), 'ufo': (11, 11, 0)}
CSPEC = {'loader': (11, 20), 'icebreaker': (12, 20), 'super': (11, 20), 'snowcat': (12, 19), 'rotary': (12, 20),
         'monster': (11, 14), 'jet': (10, 18), 'mech': (13, 12), 'dragon': (8, 17)}
KID_TH = {'shovel': 3, 'pusher': 4, 'blower': 6}


def prefix(a):
    S = np.zeros((a.shape[0] + 1, a.shape[1] + 1), np.int32)
    S[1:, 1:] = a.astype(np.int32).cumsum(0).cumsum(1)
    return S


def body_rects(tid, trims):
    """px rect offsets [x0,x1)x[y0,y1) of the body for orientation 0 (f0/f2) and 1 (f1/f3)."""
    if tid in KID_TH:
        r = (-5, 5, -5, 1)
        return [r, r]
    hw, hh = (CSPEC[tid] if trims and tid in CSPEC else VSPEC[tid][:2])
    return [(-hw, hw, -hh, hh), (-hh, hh, -hw, hw)]


def blade_rects(tid, bw):
    """px rect offsets of the blade for facings 0..3 (game bladeRect / kidBladeRect)."""
    half = bw // 2
    if tid in KID_TH:
        th = KID_TH[tid]
        return [(-half, -half + bw, -11 - th, -9), (7, 9 + th, -3 - half, -3 - half + bw),
                (-half, -half + bw, 1, 3 + th), (-9 - th, -7, -3 - half, -3 - half + bw)]
    hw, hh, bt0 = VSPEC[tid]
    bt = bt0 + 2
    return [(-half, -half + bw, -hh - bt, -hh), (hh, hh + bt, -half, -half + bw),
            (-half, -half + bw, hh, hh + bt), (-hh - bt, -hh, -half, -half + bw)]


def cell_bounds(P, a0, a1, n):
    """cells overlapped by px [P+a0, P+a1) clipped to [0,n]."""
    return np.clip(np.floor_divide(P + a0, 2), 0, n), np.clip(-np.floor_divide(-(P + a1), 2), 0, n)


def lane_width(free):
    """local free width (px): side of the biggest all-free square (in cells, x2) that contains the cell."""
    rows, cols = free.shape
    S = prefix(free)
    out = np.zeros(free.shape, np.int16)
    for k in range(1, min(rows, cols) + 1):
        if k > rows or k > cols:
            break
        win = S[k:, k:] - S[:-k, k:] - S[k:, :-k] + S[:-k, :-k]      # window starting at (y,x) of size k
        E = (win == k * k)
        if not E.any():
            break
        # opening: cells covered by any all-free k x k window
        SE = prefix(E)
        cov = np.zeros(free.shape, bool)
        # cell q covered if some p in [q-k+1, q] (both axes) has E[p]
        ys = np.arange(rows); xs = np.arange(cols)
        y0 = np.clip(ys - k + 1, 0, E.shape[0]); y1 = np.clip(ys + 1, 0, E.shape[0])
        x0 = np.clip(xs - k + 1, 0, E.shape[1]); x1 = np.clip(xs + 1, 0, E.shape[1])
        c = SE[y1[:, None], x1[None, :]] - SE[y0[:, None], x1[None, :]] - SE[y1[:, None], x0[None, :]] + SE[y0[:, None], x0[None, :]]
        cov = c > 0
        out[cov] = 2 * k
    return out


class Job:
    def __init__(self, jid):
        m = META[jid]
        self.m = m
        self.cols, self.rows, self.pw, self.ph = m['cols'], m['rows'], m['pw'], m['ph']
        g = np.fromfile(f'{GRID}/{jid}.bin', np.uint8).reshape(self.rows, self.cols)
        self.blk = (g & 1).astype(bool)
        self.free = ~self.blk
        self.nfree = int(self.free.sum())
        self.S = prefix(self.blk)
        self.PAD = 100
        pb = np.ones((self.rows + 2 * self.PAD, self.cols + 2 * self.PAD), bool)
        pb[self.PAD:-self.PAD, self.PAD:-self.PAD] = self.blk
        self.Sp = prefix(pb)                       # blocked incl. off-map
        po = np.ones_like(pb); po[self.PAD:-self.PAD, self.PAD:-self.PAD] = False
        self.So = prefix(po)                       # off-map only
        self.X = np.arange(self.pw + 1); self.Y = np.arange(self.ph + 1)
        self._lane = None

    @property
    def lane(self):
        if self._lane is None:
            self._lane = lane_width(self.free)
        return self._lane

    def fits(self, r):
        x0p, x1p, y0p, y1p = r
        X, Y = self.X, self.Y
        okx = (X + x0p >= 0) & (X + x1p <= self.pw)
        oky = (Y + y0p >= 0) & (Y + y1p <= self.ph)
        cx0, cx1 = cell_bounds(X, x0p, x1p, self.cols)
        cy0, cy1 = cell_bounds(Y, y0p, y1p, self.rows)
        S = self.S
        n = S[cy1[:, None], cx1[None, :]] - S[cy0[:, None], cx1[None, :]] - S[cy1[:, None], cx0[None, :]] + S[cy0[:, None], cx0[None, :]]
        return (n == 0) & oky[:, None] & okx[None, :]

    def reach_states(self, tid, trims):
        """bool array [2, ph+1, pw+1]: body states reachable from the start (move any direction, turn on the spot)."""
        br = body_rects(tid, trims)
        F = np.stack([self.fits(br[0]), self.fits(br[1])])
        if not F.any():
            return F, F
        lab, n = ndi.label(F, structure=ndi.generate_binary_structure(3, 1))
        sx, sy = self.m['start']
        sx = int(np.clip(round(sx), 0, self.pw)); sy = int(np.clip(round(sy), 0, self.ph))
        k = lab[0, sy, sx] or lab[1, sy, sx]
        if not k:  # the game's unstick(): nearest place the machine fits
            anyF = F[0] | F[1]
            d, (iy, ix) = ndi.distance_transform_edt(~anyF, return_indices=True)
            ny, nx = iy[sy, sx], ix[sy, sx]
            k = lab[0, ny, nx] or lab[1, ny, nx]
        return F, (lab == k)

    def blade_stats(self, tid, R, bw):
        """coverage % of the snow, average blade share over scenery / off-map while driving."""
        cov = np.zeros((self.rows, self.cols), bool)
        scen_sum = off_sum = tot_sum = 0.0
        nstate = 0
        rects = blade_rects(tid, bw)
        for f, (bx0, bx1, by0, by1) in enumerate(rects):
            ax = f % 2
            Ra = R[ax]
            cnt = int(Ra.sum())
            if not cnt:
                continue
            # coverage: per parity class the cell rect is a fixed translation of (u,v) = (X//2, Y//2)
            for py in (0, 1):
                for px in (0, 1):
                    sub = Ra[py::2, px::2]
                    if not sub.any():
                        continue
                    a0 = (px + bx0) // 2; a1 = -((-(px + bx1)) // 2)
                    b0 = (py + by0) // 2; b1 = -((-(py + by1)) // 2)
                    # sub[v,u] at position (2u+px, 2v+py) covers cells u+[a0,a1), v+[b0,b1)
                    SS = prefix(sub)
                    H, Wd = sub.shape
                    q_y = np.arange(self.rows); q_x = np.arange(self.cols)
                    v0 = np.clip(q_y - b1 + 1, 0, H); v1 = np.clip(q_y - b0 + 1, 0, H)
                    u0 = np.clip(q_x - a1 + 1, 0, Wd); u1 = np.clip(q_x - a0 + 1, 0, Wd)
                    c = SS[v1[:, None], u1[None, :]] - SS[v0[:, None], u1[None, :]] - SS[v1[:, None], u0[None, :]] + SS[v0[:, None], u0[None, :]]
                    cov |= c > 0
            # overhang over reachable states for this facing
            ys, xs = np.nonzero(Ra)
            P = self.PAD
            cx0 = np.floor_divide(xs + bx0, 2) + P; cx1 = -np.floor_divide(-(xs + bx1), 2) + P
            cy0 = np.floor_divide(ys + by0, 2) + P; cy1 = -np.floor_divide(-(ys + by1), 2) + P
            area = (cx1 - cx0) * (cy1 - cy0)
            Sp, So = self.Sp, self.So
            nb = Sp[cy1, cx1] - Sp[cy0, cx1] - Sp[cy1, cx0] + Sp[cy0, cx0]
            no = So[cy1, cx1] - So[cy0, cx1] - So[cy1, cx0] + So[cy0, cx0]
            scen_sum += float(((nb - no) / area).sum()); off_sum += float((no / area).sum()); nstate += cnt
        reach = 100.0 * (cov & self.free).sum() / max(1, self.nfree)
        return reach, 100 * scen_sum / max(1, nstate), 100 * off_sum / max(1, nstate)

    def room_ahead(self, F, R):
        """average straight-line room (px) before the body hits something, along the way it faces."""
        tot = 0.0; n = 0
        for ax in (0, 1):
            Ra = R[ax]
            if not Ra.any():
                continue
            A = F[ax].T if ax == 0 else F[ax]          # ax0 faces up/down -> runs along y
            Rr = Ra.T if ax == 0 else Ra
            lab, _ = ndi.label(A, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))
            sizes = np.bincount(lab.ravel())
            run = sizes[lab]
            tot += float(((run[Rr] - 1) / 2.0).sum()); n += int(Rr.sum())
        return tot / max(1, n)

    def useful_width(self, tid, R, bw):
        """average width (px) of open ground under the blade while you drive (blade over props / off the map not counted)."""
        rects = blade_rects(tid, bw); tot = 0.0; n = 0; P = self.PAD
        for f, (bx0, bx1, by0, by1) in enumerate(rects):
            Ra = R[f % 2]
            if not Ra.any():
                continue
            ys, xs = np.nonzero(Ra)
            cx0 = np.floor_divide(xs + bx0, 2) + P; cx1 = -np.floor_divide(-(xs + bx1), 2) + P
            cy0 = np.floor_divide(ys + by0, 2) + P; cy1 = -np.floor_divide(-(ys + by1), 2) + P
            area = (cx1 - cx0) * (cy1 - cy0); depth = (cy1 - cy0) if f % 2 == 0 else (cx1 - cx0)
            Sp = self.Sp
            nb = Sp[cy1, cx1] - Sp[cy0, cx1] - Sp[cy1, cx0] + Sp[cy0, cx0]
            tot += float((2.0 * (area - nb) / depth).sum()); n += len(xs)
        return tot / max(1, n)

    def drive_stats(self, F, R):
        """turn-on-the-spot share and tight share of the reachable body states."""
        pos = R[0] | R[1]
        npos = int(pos.sum())
        if not npos:
            return 0.0, 0.0
        turn = 100.0 * (pos & F[0] & F[1]).sum() / npos
        # side room: run length of fitting positions across the direction of travel
        tight_n = 0; tot = 0
        for ax in (0, 1):
            Fa = F[ax]
            Ra = R[ax]
            if not Ra.any():
                continue
            # ax0 = facing up/down -> side room along x (rows); ax1 -> along y (columns)
            A = Fa if ax == 0 else Fa.T
            Rr = Ra if ax == 0 else Ra.T
            # run lengths along axis 1
            lab, n = ndi.label(A, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))
            sizes = np.bincount(lab.ravel())
            run = sizes[lab]
            tight_n += int((Rr & (run - 1 <= 8)).sum()); tot += int(Rr.sum())
        return turn, 100.0 * tight_n / max(1, tot)


def blade_px(tid, lv):
    for t in MACH['tools']:
        if t['id'] == tid and 'blade' in t:
            return t['blade'][lv]
    r = MACH['rides']['lv0' if lv == 0 else 'lv6'][tid]
    return r['blade']


if __name__ == '__main__':
    import time
    jid = sys.argv[1] if len(sys.argv) > 1 else 'driveway'
    J = Job(jid)
    t0 = time.time()
    lw = J.lane
    print(jid, 'lane median px', float(np.median(lw[J.free])), 'p25', float(np.percentile(lw[J.free], 25)), f'{time.time()-t0:.2f}s')
    for tid in ['shovel', 'tractor', 'truck', 'super', 'rotary', 'icebreaker', 'monster']:
        for trims in (False, True):
            t0 = time.time()
            F, R = J.reach_states(tid, trims)
            turn, tight = J.drive_stats(F, R)
            out = []
            for lv in (0, 6):
                bw = blade_px(tid, lv)
                out.append((bw,) + tuple(round(v, 1) for v in J.blade_stats(tid, R, bw)))
            print(f'{tid:10s} trims={int(trims)} turn={turn:5.1f} tight={tight:5.1f}', out, f'{time.time()-t0:.2f}s')
