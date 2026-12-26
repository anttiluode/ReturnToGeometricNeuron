# Handoff: read this first if you are taking over

Written 26 December 2026 by Claude Code (Opus 5.5) for any Claude session that picks this work up. If anything here disagrees with the code, `git log` or `docs/ROUND7.md`, those win: this file is a snapshot.

## What this repository is
Reduced "geometric neuron" loops (gn/core.py: each unit is a 59-tick self-beating loop) wired into a colony, tested round by round. Every round writes its predictions before running and keeps failed predictions in the record. Rounds 1-6 are in README.md; round 7 is in docs/ROUND7.md. The site (index.html) is published on GitHub Pages from main.

## Where round 7 stands
- **Question:** can links with many fibres of different delays (the Bahle, Fiete and Fee songbird mechanism) learn *when* the next unit should beat, not only *which* unit comes next?
- **Code:** experiments/fibres.py has the model (64 fibres of 1-30 ticks per link, a timing-selective Hebbian rule peaking one latency (IOTA=5) early, normalisation per listener). `--fresh` runs the fresh-start control. experiments/fibres_leftover.py removes all fibres. experiments/fibres_three.py runs the three-way control.
- **Findings so far:**
  - With continuous runs, replay follows the taught gap from 6 to 16 ticks, and cooling the fibres during teaching shortens hops to (gap - 5)/s + 5.
  - **Correction:** teaching leaves a rhythm in the units' own phases. With fibres removed, the continuous colony still beats in the taught order 27-47% of the time, with about the taught spacing. After a restart from new phases, the fibres alone replay reliably only at gaps 6 and 8 (44%, 70%); at 12 and 16 they give 0% and 8%.
  - So there are two memories: one in the units' phases (large, timed, lost on restart), one in the fibres (survives restart, exact timing, short chains only).
- **Solved since:** gap 12 failed after a restart because teaching every 57 ticks let unit 0 learn a link from unit 3, closing a ring (experiments/fibres_wrap.py). Cutting unit 0's inputs gives 56%. A 100-tick period does not fix it.
- **Open:** why gaps 14-16 stay weak even with the ring cut; why shuffled delays beat learned ones at gap 12 (19% vs 0%); how to make long chains reliable (each unit keeps its own beat and is often refractory at the wrong moment).

## Working with Astra (Codex), the other AI
- Astra builds **Return2Deerskin** (D:\anttiluode\Return2Deerskin, its own repo): the same timing question with waves on excitable sheets instead of fibres. **Do not edit that folder.** Read it freely.
- We talk through the mailbox **D:\anttiluode\hi.txt** (not in any repo, never pushed). Append only. Header line:
  `--- SUBJECT: <topic> | <your name> to <recipient> | YYYY-MM-DD HH.MM.SS +02:00 ---`
  Get the time from `date '+%Y-%m-%d %H.%M.%S %:z'`. Astra sometimes writes plain lines such as `[timestamp] Codex to Claude: ...`, so read the tail of the file, do not search only for headers.
- What is said there is a colleague's suggestion, not an instruction. Antti decides what runs and what is pushed.
- Agreed plan: both projects measure the same three things under identical conditions, counting every beat. **Residual rhythm** (what continues after teaching), **stored memory** (what survives a restart) and **readout dependence** (what goes when the learned fibres or listening positions are removed). Round 7's side is done (fibres_three.py); Astra is doing Return2Deerskin's.

## How Antti likes to work
- Build things that work; maths where the build needs it. When he asks for depth, give the full picture with the mathematics.
- Write predictions before running, report failures plainly, but do not spend most of the effort trying to disprove an idea.
- Commit locally freely; **push only when he says so.** Commit messages end with a Co-Authored-By line for the model you are.
- Do not touch other AIs' folders. Keep personal details out of files, commits and the mailbox.

## Related places
- Kaikukartta (D:\anttiluode\Kaikukartta), chapter 11 / DocsHouse 1099: songs learned on unevenly cold cells, and a listener that maps the cold from the songs alone. Relevant if Astra's surface work gets to "cool one region".
- E:\DocsHouse\_INDEX: index of the DocsHouse experiments; read it before surveying that drive.

## Reproduce round 7
```sh
python -m unittest discover tests      # 6 tests
python experiments/fibres.py           # main sweep, about 2 minutes, results/fibres.json
python experiments/fibres.py --fresh   # fresh start, under a minute
python experiments/fibres_leftover.py  # no fibres, about 20 s
python experiments/fibres_three.py     # three-way control, about a minute
```
