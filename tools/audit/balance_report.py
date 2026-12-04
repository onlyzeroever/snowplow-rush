#!/usr/bin/env python3
"""Summarise balance sweeps (tools/audit/balance.js): old vs new, per area x machine x upgrade level.
   python3 tools/audit/balance_report.py OLD.json NEW.json [--md out.md] [--outliers out.json]
Per cell: runs, mean % cleared, mean stars, share of 3-star runs, median 3-star time / clock (bot's own 'd'; runs that
never reach 3 stars count as 1.5), hits per minute. Outliers: the same run (job, machine, level, seed) changing by 25+
points of snow cleared, errors, long stuck spots."""
import json, sys, statistics as st
from collections import defaultdict
ORDER = ['shovel', 'pusher', 'blower', 'tractor', 'truck', 'super', 'loader', 'snowcat', 'rotary', 'icebreaker', 'monster', 'jet', 'mech', 'dragon', 'ufo']
AREAS = ['suburbs', 'farm', 'city', 'themepark', 'harbour', 'ski', 'pass', 'north', 'secret']
ARRIVE = {'suburbs': 'shovel', 'farm': 'tractor', 'city': 'truck', 'themepark': 'super', 'harbour': 'loader', 'ski': 'snowcat', 'pass': 'rotary', 'north': 'rotary'}

def load(p):
    d = json.load(open(p)); return {(r['job'], r['tool'], r['lv'], r.get('sd', 0)): r for r in d['res'] if 'job' in r}

def cell(rs):
    ok = [r for r in rs if not r.get('err') and r.get('pct') is not None]
    if not ok: return None
    def dd(r):
        t = (r.get('tStar') or [None, None, None])[2]; c = r.get('time') or 0
        return (t / c) if (t and c) else 1.5
    secs = sum((r.get('steps') or 0) / 30 for r in ok)
    return dict(n=len(ok), pct=st.mean(r['pct'] for r in ok), stars=st.mean(r['stars'] for r in ok), three=sum(r['stars'] >= 3 for r in ok) / len(ok),
                d=st.median(dd(r) for r in ok), hpm=(sum(r.get('hits') or 0 for r in ok) / secs * 60) if secs else 0)

def main():
    a = sys.argv[1:]; md = a[a.index('--md') + 1] if '--md' in a else None; oj = a[a.index('--outliers') + 1] if '--outliers' in a else None
    O, N = load(a[0]), load(a[1])
    grp = defaultdict(lambda: ([], []))
    for k, r in N.items(): grp[(r['area'], r['tool'], r['lv'])][1].append(r)
    for k, r in O.items(): grp[(r['area'], r['tool'], r['lv'])][0].append(r)
    lines = ['| area | machine | lv | runs | % cleared old > new | stars old > new | 3-star share old > new | 3-star time / clock old > new | hits/min old > new |', '|---|---|---|---|---|---|---|---|---|']
    keys = sorted(grp, key=lambda k: (AREAS.index(k[0]) if k[0] in AREAS else 99, ORDER.index(k[1]) if k[1] in ORDER else 99, k[2]))
    for k in keys:
        o, n = cell(grp[k][0]), cell(grp[k][1])
        if not n: continue
        f = lambda x, y, fmt: (fmt % x if x is not None else '-') + ' > ' + (fmt % y)
        tag = ' (arrive)' if ARRIVE.get(k[0]) == k[1] else ''
        lines.append(f"| {k[0]} | {k[1]}{tag} | {k[2]} | {n['n']} | {f(o and o['pct'], n['pct'], '%.0f')} | {f(o and o['stars'], n['stars'], '%.2f')} | {f(o and o['three'], n['three'], '%.2f')} | {f(o and o['d'], n['d'], '%.2f')} | {f(o and o['hpm'], n['hpm'], '%.1f')} |")
    # area totals
    lines += ['', '| area | runs | % cleared old > new | stars old > new | 3-star share old > new | hits/min old > new |', '|---|---|---|---|---|---|']
    for ar in AREAS:
        o = cell([r for r in O.values() if r['area'] == ar]); n = cell([r for r in N.values() if r['area'] == ar])
        if not n: continue
        lines.append(f"| {ar} | {n['n']} | {o['pct']:.0f} > {n['pct']:.0f} | {o['stars']:.2f} > {n['stars']:.2f} | {o['three']:.2f} > {n['three']:.2f} | {o['hpm']:.1f} > {n['hpm']:.1f} |" if o else f"| {ar} | {n['n']} | - > {n['pct']:.0f} | - | - | - |")
    out = []
    for k, r in N.items():
        o = O.get(k); e = r.get('err')
        if e or (r.get('stuckMax') or 0) >= 3 or (o and abs(r['pct'] - o['pct']) >= 25):
            out.append(dict(job=k[0], tool=k[1], lv=k[2], sd=k[3], area=r['area'], new=r.get('pct'), old=o and o.get('pct'), stars=r.get('stars'), old_stars=o and o.get('stars'), err=e, stuck=r.get('stuckMax'), stalls=r.get('stalls')))
    out.sort(key=lambda x: (x['new'] or 0) - (x['old'] or 0))
    lines += ['', f'outliers (25+ points apart, errors, stuck 3 s+): {len(out)} of {len(N)} runs; new worse: {sum(1 for x in out if x["old"] is not None and x["new"] < x["old"])}, new better: {sum(1 for x in out if x["old"] is not None and x["new"] > x["old"])}, errors: {sum(1 for x in out if x["err"])}, stuck: {sum(1 for x in out if (x["stuck"] or 0) >= 3)}']
    txt = '\n'.join(lines); print(txt)
    if md: open(md, 'w').write(txt + '\n')
    if oj: json.dump(out, open(oj, 'w'))

main()
