import json, sys, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, '/home/claude/sizework')
from size_model import Job, META, blade_px, MACH

MACHS = ['shovel', 'pusher', 'blower', 'tractor', 'truck', 'super', 'loader', 'snowcat', 'rotary', 'icebreaker', 'monster', 'jet', 'mech', 'dragon']
SPEED = {t['id']: t.get('spd', [t['speed'], t['speed']]) for t in MACH['tools']}
for k, v in MACH['rides']['lv0'].items(): SPEED[k] = [v['speed'], MACH['rides']['lv6'][k]['speed']]
UW = [24, 40, 56, 72, 88, 104, 120, 136, 152, 160]

def one(jid):
    J = Job(jid); lw = J.lane[J.free]
    out = {'job': jid, 'area': J.m['area'], 'ph': J.ph, 'lane_med': float(np.median(lw)), 'lane_p25': float(np.percentile(lw, 25)),
           'lane_p10': float(np.percentile(lw, 10)), 'rows': []}
    for tid in MACHS:
        for trims in (0, 1):
            if trims and tid in ('shovel', 'pusher', 'blower', 'tractor', 'truck'):
                continue
            F, R = J.reach_states(tid, bool(trims))
            turn, tight = J.drive_stats(F, R); room = J.room_ahead(F, R)
            row = {'m': tid, 'trims': trims, 'turn': round(turn, 1), 'tight': round(tight, 1), 'room': round(room, 1)}
            for lv in (0, 6):
                bw = blade_px(tid, lv)
                reach, scen, off = J.blade_stats(tid, R, bw)
                row[f'bw{lv}'] = bw; row[f'reach{lv}'] = round(reach, 1); row[f'scen{lv}'] = round(scen, 1); row[f'off{lv}'] = round(off, 1)
                row[f'use{lv}'] = round(J.useful_width(tid, R, bw), 1)
            if tid in ('super', 'icebreaker') and not trims:
                row['uw'] = {bw: round(J.useful_width(tid, R, bw), 1) for bw in UW}
                row['reach_uw'] = {bw: round(J.blade_stats(tid, R, bw)[0], 1) for bw in UW}
            out['rows'].append(row)
    return out

if __name__ == '__main__':
    t0 = time.time(); ids = list(META)
    with Pool(2) as p:
        res = p.map(one, ids, chunksize=2)
    json.dump(res, open('/home/claude/sizework/model_all.json', 'w'))
    print('done', len(res), f'{time.time()-t0:.0f}s')
