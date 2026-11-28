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

Findings: maps are 180 px wide and 3 stars need 85%, so a blade over ~153 px clears 3 stars of an open stretch in one
straight pass (today's maxed Icebreaker 156, Wild Rides 160). Testers in the Suburbs were hit 19-20 times a minute in
big machines (3-7 in the kid tools); 3 in 4 bot hits were diagonal grazes of tiny props.
