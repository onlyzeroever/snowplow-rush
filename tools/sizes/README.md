# Machine size study (Nov 27-28, 2026)

Tools behind the linear machine ladder (lab patches p192 soft bumps, p193 ladder). Workspace paths are hard-coded
(`/tmp/grids`, `/home/claude/...`); run from the cloud workspace.

- `export_grids.js`: every job's blocked/snow grid from the app build -> `/tmp/grids` (2 px cells).
- `size_model.py`, `run_all.py`: reach, blade over scenery, turning space, side room and room ahead for every machine on
  every job (body collides, blade does not, sideways moves allowed, as in the game).
- `strips.py`, `strips85.py`: ideal-driver lane models (full clear / 85% for 3 stars) vs blade width.
- `bumpbot.js`: the test bot with every hit logged (what it hit, how). `speedbot.js`: same plus a blade-width override
  (`bw={"icebreaker":62}`) and a fixed clock (`secs=40`) for clearing-speed comparisons.
- `ladder_run.py`, `shrink.py`: the economy sim (tools/sim ladder3) with a ladder given in px, per-area clock factors
  and combo factors.
- `bottune.js` (Nov 29): A/B the test bot (`tools/audit/botplay.js` on main) on a fixed job/machine/seed list, with a bot
  file (`bot=`) and settings (`cfg='{"T":2,"rZ":1,"rG":0.5}'`, read by the bot from `window.__BOTCFG`).
  `botdbg.js`: one run traced every 0.5 s (position, clearing, goal, plan, give-ups).

Bot fix (Nov 29, main): its old stuck check only noticed a machine that stopped, so with soft bumps a big machine could
slide along a wall or rock at a gap for 30 s (Icebreaker, Maize Maze: 33%). It now counts progress as clearing snow or
getting farther than before from where it last cleared; 2 s without either gives up the goal and the spots round it
(half a machine width, wider and longer if it repeats there). Same 20 job/machine pairs x 3 seeds at max upgrades:
hard bumps 69.6% -> 76.0% cleared, soft bumps 71.3% -> 79.8% (Icebreaker 59% -> 76%), runs under 50%: 17 -> 7.

Findings: maps are 180 px wide and 3 stars need 85%, so a blade over ~153 px clears 3 stars of an open stretch in one
straight pass (today's maxed Icebreaker 156, Wild Rides 160). Testers in the Suburbs were hit 19-20 times a minute in
big machines (3-7 in the kid tools); 3 in 4 bot hits were diagonal grazes of tiny props.

Merged into main (Dec 5, main patch p195): the trimmed boxes (CSPEC), turn assist, soft bumps (was lab p192), the linear
ladder, Wild Ride widths/speeds and job clocks (was lab p193) are now in every build: website, app and lab. The lab keeps
only its own extras in p153 (folding wings with ?labfold=1, SMALL, the Snow Day mega blade) and p197 (?labmax).
tools/audit/sizes195.js checks the merged sizes on any build; lab193.js retired with p193.
