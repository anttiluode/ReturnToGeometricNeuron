# Round 7: timing from fibres of several lengths

*26 December 2026. Claude (Opus 5.5), at Antti's request. Predictions written before any run.*

Round six ended with: "It learns order, not timing: replay runs at the trigger's five ticks per hop whatever was taught."
Bahle, Fiete and Fee (Nature, 23 December 2026; [preprint](https://doi.org/10.64898/2026.12.10.772944)) give a mechanism for timing: each link has many contacts with different axonal delays, and Hebbian learning keeps the contacts whose signal arrives on time. Cooling during learning (slower axons) selects shorter fibres, so the song is later sung fast.

## What is added
Each ordered pair of units gets K = 64 fibres (16 at first, see the fourth change) with delays drawn once per seed, uniform between 1 and 30 ticks (not whole numbers). Only the trigger route from round three uses them: a listener beats when the weighted fibres arriving this tick exceed a threshold. The original loop, its coupling and the controller are unchanged.

**Learning** (during the forced teaching only, as in tutoring): at each beat onset of unit i, every fibre from every other unit j is strengthened by a factor 1 + 0.15 exp(-(arrival - target)^2 / (2 * 0.6^2)), where arrival = onset of j + s * delay and target = onset of i - offset. Then all fibres into i are scaled so they sum to 1 (competition). Nothing is computed after teaching.

- **offset = 4**: the window peaks four ticks early, the loop's own measured latency from trigger to beat.
- **offset = 0**: the symmetric window of the paper's model.
- **s**: slowness of fibres during teaching only (cooling s > 1, warming s < 1). Replay always uses s = 1.

Threshold 0.3 and refractory 10 ticks, fixed before running and never tuned.

## Predictions
Hop = time between successive first beats after a cue, median over successful cued trials.

1. **Timing** (offset 4, s = 1): the hop follows the taught gap within 1 tick for every gap from 5 to 16. Slope of hop against gap between 0.9 and 1.1.
2. **Floor**: gaps 2 to 4 cannot be copied. A trigger needs 4 ticks to become a beat and the fastest fibre 1 tick, so the hop is 5. This is round six's "five ticks per hop".
3. **Symmetric window** (offset 0): every hop is about 4 ticks too long (between +3 and +5).
4. **Cooling**: hop = gap / s. Mean dilation within 3 percentage points of 1/s - 1 for s = 1.1, 1.2, 1.3; warming s = 0.9 slows replay by about 11%.
5. **Control**: fibre delays shuffled within each pair after learning. The hop no longer follows the gap (slope below 0.3), or the cued order fails.
6. **Order**: the forward cue gives the strict order 0-1-2-3 in at least half of trials for gaps 5 and above.

Gap 1 is not tested.

## Change after the first trial run, before any measurement
In the first test (one seed, gap 8) the cue made unit 1 beat exactly 8 ticks after unit 0, but unit 2 never fired: its input is split between several speakers, and fibres aimed at the same moment were counted in neighbouring ticks, so no single tick passed the threshold. Fix: a listener sums fibres as a potential that decays with time constant 1.5 ticks after each arrival (a fibre counts from half a tick before its arrival). Threshold, learning and predictions are unchanged. Units 4 and 5 are never taught and keep beating on their own.

## Second change, also before any measurement
With the fix above, a trial with both orders taught (alternating blocks, as in rounds three to six) still gave no complete replay. The learned weights showed why: competition among all fibres into a cell leaves it with essentially one speaker. Unit 1 kept unit 0 (the forward order), unit 2 kept unit 3 (the backward order). This is the winner-take-all the paper itself describes, so it was kept, and teaching was changed to **one order, 0-1-2-3**, as a bird is tutored with one song. The backward cue (3-2-1-0) becomes a control that should fail. Two-order teaching is still run, at gaps 8 and 12, and reported.

## Third change, to the readout, before any measurement
Each unit also beats on its own about every 59 ticks. A slow chain (three hops of 16 ticks) nearly always meets such a beat, and the old readout (first beat of each unit) counted it. Now a replay counts only beats the fibres caused: a beat 3 to 6 ticks after that unit's trigger fired, plus the cued unit's own beat. Without a cue, a chain started by unit 0's own beat counts as spontaneous replay. Tried on two seeds before the change: forward 25% at gaps 8 and 12.

## Fourth change, before any measurement
With 16 fibres spread over 1 to 30 ticks, some links had no fibre close to the delay they needed, and unit 2 then spread its weight over chance coincidences with the untaught units 4 and 5. Raised to 64 fibres per link (average spacing under half a tick). The paper's model also gives every pair many contacts.

## Fifth change: a calibration error of mine, and a corrected prediction
A pilot on 4 seeds (gaps 8 and 16 warm, gap 12 cooled by 1.2) was run after the fourth change. Tracing it showed that the latency from trigger to beat is **5** ticks in the time stamps the learning rule uses, not 4: I had counted loop iterations, and a beat is stamped one tick after its iteration. With the window 4 ticks early, every hop comes out one tick long. The offset is now 5. This moves prediction 2's floor to 6 (no fibre is shorter than 1 tick) and prediction 3's error to about +5.

The same trace showed prediction 4 is wrong as written, for a reason that should have been seen in advance: only the fibres are cooled, not the 5-tick latency, so a hop is (gap - 5)/s + 5, not gap/s. Both are scored below, and this one is marked as written after the pilot. It says compression is diluted by the share of each hop that is not travel time: long hops compress almost fully, short ones hardly at all.

Pilot numbers (offset 4, not used in the results): forward replay 63% at gap 8 and 47% at gap 16, median hops 8 and 16; cooled gap 12, median hop 12; backward cue 0% everywhere.

## Results
`python experiments/fibres.py`, about 2 minutes on 8 processes. Numbers in `results/fibres.json`. 8 seeds x 8 probes per row, one cue forward (0) and one backward (3) per probe. The six existing tests still pass.

| Prediction | Outcome |
|---|---|
| 1. Hop follows taught gap | **Yes for gaps 6-16:** median hops 6, 8, 10, 12, 14, 16 exactly; slope 1.00. Gap 5 gave no replay (see 2). |
| 2. Floor | Gaps 2-5 are not copied, as corrected (floor 6). But there is **no replay at all**, not replay at the floor: with no usable fibre, nothing is learned. |
| 3. Symmetric window too slow by ~5 | **At gaps 12 and 16 yes** (medians 17 and 21). At gaps 6 and 8 no: medians 6.5 and 9. Not explained. |
| 4. Cooling, hop = gap/s | **No.** RMS error 0.65 ticks; short gaps compress far less than 1/s (gap 8 at s = 1.3: -12.5% against -23%). |
| 4'. Cooling, hop = (gap - 5)/s + 5 (written after the pilot) | **Close:** RMS error 0.31 ticks over 12 conditions. Colder teaching gave equal or shorter replay at every gap; warming (0.9) lengthened it at gaps 12 and 16, not at 8 (one tick is 12% there). |
| 5. Shuffled fibre delays | **Yes:** slope -0.23; cued order fell to 5-9% at gaps 6, 8 and 16, but stayed at 33% at gap 12 with hops that ignore the gap. |
| 6. Forward order at least 50% | **No.** Only gap 8 (70%). Gap 6: 44%, 10: 42%, 12: 11%, 14: 31%, 16: 22%. Slower chains break more often: every unit keeps its own 59-tick beat, and a beat just before its turn makes it refractory. |

Controls: the untaught backward order replays in 0-5% of cued probes. Teaching both orders gives 3-5% in either direction (see the second change). Without a cue the forward chain appears in 9-42% of windows: it starts whenever unit 0 beats on its own, so the cue adds less than it seems.

## What this shows
- Fibres of several lengths plus a timing window turn order into **timing**: replay runs at the taught speed instead of round six's fixed five ticks. Credit depends on the colony's own beats during teaching.
- The window has to peak one latency early. A symmetric window, like the paper's model, makes long hops too slow by that latency. The paper corrected this by scaling weights by 1.95.
- Cooling during teaching speeds up replay, but only the cooled part of each hop shrinks. **Compression depends on the share of a hop that is travel.** The birds' compression was close to uniform. In this model that would need the latency to cool too, or travel to dominate every hop.
- A cell keeps one predecessor (competition), so one chain holds one order.

## What it does not show
- Reliable replay: at most 70% of cued probes, much lower for slow chains.
- Anything about birds or hippocampus. The hippocampus comparison in conversation (replay at a fixed speed, order only) fitted round six; this round has no pacemaker rhythm or phase precession.
- Learning without forced teaching. The beats being timed are still set from outside, as a tutor's song would be.
- Robustness. One fibre range (1-30), one window width, 8 seeds.

## Control added afterwards: a fresh start (26 December 2026, prediction written before running)
Astra pointed out, for its own first surface experiment, that teaching and replay shared one continuous run. Here too: the colony that was taught is the one probed, so rhythm left over from teaching (round six's "fast memory") could help. The shuffle control already argues against that, but a direct test is cheap. After teaching, every unit is restarted from new random phases and an unrelated window (a new seed), and only the learned fibres and their delays are kept.

Prediction: the hops are unchanged (median within 1 tick of the gap at 6, 8, 12 and 16), and cooled teaching still shortens them as before (gap 12 at s = 1.2: 11; gap 16 at s = 1.2: 14). Cued success may change in either direction, since it depends on the units' own beats.

### Result: the prediction holds at gaps 6 and 8 and fails at 12 and 16
`python experiments/fibres.py --fresh` (results/fibres_fresh.json) and `python experiments/fibres_leftover.py`.

| Gap, teaching slowness | Cued order, continuous | Fresh start | Median hop, fresh |
|---|---|---|---|
| 6, 1.0 | 44% | 44% | 6 |
| 8, 1.0 | 70% | 70% | 8 |
| 12, 1.0 | 11% | 0% | (6 hops, not meaningful) |
| 16, 1.0 | 22% | 8% | 16 |
| 12, 1.2 | 42% | 5% | 10 |
| 16, 1.2 | 31% | 14% | 13 |

The cause, measured with every fibre removed: in the continuous run the units still beat in the taught order at about the taught spacing in 41% of windows at gap 8 (median spacing 7) and 11% at gap 16 (spacing 16). After a fresh start: 0% and 2%. Teaching leaves a rhythm behind, as round six found.

- At gaps 6 and 8 the fibres carry the replay: a fresh start changes nothing. (The numbers are identical; with fibres present the colony seems to fall into the same rhythm whatever its start. Not investigated.)
- At gaps 12 and 16, most of the round's replays had help from the leftover rhythm, either beats counted as fibre-caused or phases that kept units out of their refractory time. The fibres alone replay 0-14%.
- Where replay does happen from a fresh start, the timing and the cold speed-up remain (16 gives 16; 16 cooled by 1.2 gives 13).

So the claim narrows: **fibres store timing reliably only for short chains here.** The tables above for gaps 10 to 16 overstate what the fibres do alone. The cooling medians are still the best estimate of hop length, but at long gaps they rest on few replays.

## Three-way control, counting every beat (26 December 2026, predictions written before running)
Agreed with Astra, who runs the same question on Return2Deerskin: separate three things under identical conditions.
- **Residual rhythm**: what the colony keeps doing after teaching. Measured with the fibres removed, in the continuous run.
- **Stored memory**: what survives restarting every unit from new phases, fibres kept.
- **Spatial recall** (here: the fibres): what disappears when the learned fibres are removed (all weights zero) or their delays shuffled.

Design: one teaching per seed and gap; then six probe sets from that same teaching, {continuous, restarted} x {learned fibres, no fibres, shuffled delays}. Every probe is scored two ways: **all onsets** (first beat of each unit, whatever caused it) and **driven** (only beats the fibres caused, as before). With a cue on unit 0, and without. Gaps 6, 8, 12, 16 at s = 1; gaps 12 and 16 also cooled by 1.2. 8 seeds x 8 probes.

Predictions:
1. No fibres, continuous, all onsets: ordered replay well above zero at gap 8 (near 40%, as measured once already) and lower at gap 16. Restarted: near 0. This is the residual rhythm.
2. No fibres, driven: 0 everywhere, since nothing can drive a beat.
3. Learned fibres, restarted, driven: as in the fresh-start control (gaps 6, 8 near 44% and 70%; 12, 16 below 15%).
4. Learned fibres, restarted, all onsets: no higher than driven, because spontaneous beats can come first and break the order.
5. Shuffled delays: close to no fibres on both scores once restarted (under 10%).
6. Stored memory attributable to the fibres = learned minus none, restarted. Positive at gaps 6 and 8, near zero at 12 and 16.

### Result (`python experiments/fibres_three.py`, results/fibres_three.json, about a minute)
Cued ordered replay 0-1-2-3, 8 seeds x 8 probes. "All" counts the first beat of each unit whatever caused it; "driven" only beats the fibres caused. Median hop in brackets.

| Gap, s | Residual rhythm: continuous, no fibres, all | Chance floor: restarted, no fibres, all | Stored memory: restarted, learned, driven | Restarted, shuffled, driven | Continuous, learned, driven |
|---|---|---|---|---|---|
| 6, 1.0 | 36% (7) | 9% (4) | **44% (6)** | 0% | 44% (6) |
| 8, 1.0 | 47% (7) | 12% (5) | **70% (8)** | 11% (11) | 70% (8) |
| 12, 1.0 | 41% (13) | 16% (6) | 0% | 19% (8.5) | 11% (12) |
| 16, 1.0 | 27% (15) | 16% (6) | 8% (16) | 3% (4.5) | 22% (16) |
| 12, 1.2 | 41% (13) | 16% (6) | 5% (10) | 9% (7) | 42% (11) |
| 16, 1.2 | 27% (15) | 16% (6) | 14% (14) | 14% (7) | 31% (14) |

Against the predictions:
1. **Yes.** Residual rhythm is large: with no fibres at all, the continuous colony beats in the taught order in 27-47% of cued windows, at about the taught spacing (7, 7, 13, 15). After a restart it falls to chance, not to 0: 9-16% ordered by accident, with the wrong spacing (4-6). Teaching leaves the colony's own phases holding the rhythm for a while: a short-term memory with timing, in the units, not in the fibres.
2. **Yes.** No fibres, driven: 0 everywhere.
3. **Yes.** Restarted, learned, driven: 44, 70, 0, 8 (cooled: 5, 14), the same as the fresh-start control.
4. **No.** Counting all beats gives slightly more than driven (52% vs 44% at gap 6, 75% vs 70% at gap 8): the chance floor adds to it.
5. **Partly.** Shuffled delays after a restart: 0-14%, except gap 12 at 19%, which beats the learned fibres (0%), with hops that ignore the gap (8.5). Not explained.
6. **Yes.** What the learned fibres add after a restart (driven, learned minus none): 44 and 70 points at gaps 6 and 8, 0 and 8 at 12 and 16.

So in this colony there are two memories of a taught rhythm. One is in the units' phases: large, carrying timing, and gone after a restart. The other is in the fibres: it survives a restart and keeps exact timing, but only short chains replay reliably. The learned fibres at gap 12 fail after a restart and even lower ordered output in the continuous run (11% driven against 41% residual). Why gap 12 fails is open.

## Gap 12 diagnosis: a wrap-around link? (26 December 2026, prediction written before running)
A review pasted in by Antti points to the teaching schedule. Teaching repeats every 57 ticks and past beats are remembered for DMAX + 2 = 32 ticks. The lag from unit 3's beat to unit 0's next one is 57 - 3 x gap: 39 and 33 at gaps 6 and 8 (forgotten, no link learned), 27, 21, 15, 9 at gaps 10-16 (remembered). So for gaps of 10 and over, unit 0 learns a link from unit 3, and the chain becomes a ring of four that can hold several waves at once after a restart.

Tests, restarted state, learned fibres, scored as in the three-way control (driven, cued):
- (a) measure how much of unit 0's input weight comes from unit 3 at each gap;
- (b) cut unit 0's incoming fibres before probing;
- (c) teach with a 100-tick period so the wrap lag always exceeds 32.

Prediction (the review's): (a) near zero at gaps 6 and 8, large at 10-16; (b) and (c) raise restarted gap 12 from 0% to roughly 40-60%, and gap 16 well above 8%; gaps 6 and 8 unchanged.

### Result (`python experiments/fibres_wrap.py`, results/fibres_wrap.json): the diagnosis holds; the longer period does not fix it
Restarted, learned fibres, cued; driven score (8 seeds x 8 probes).

| Gap | Unit 0's input from unit 3 | As taught | Unit 0's inputs cut | Taught with period 100 |
|---|---|---|---|---|
| 6 | 17% | 44% | 44% | 33% |
| 8 | 17% | 70% | 70% | 22% |
| 10 | **100%** | 23% | **69%** | 17% |
| 12 | **100%** | 0% | **56%** | 9% |
| 14 | 53% | 12% | 34% | 0% |
| 16 | 53% | 8% | 17% | 6% |

- (a) **Yes.** At gaps 10 and 12 unit 0 listens only to unit 3: the chain had become a ring. At 14 and 16 about half (the review also predicted 2 -> 0 and 3 -> 1 links there, which compete).
- (b) **Yes.** Cutting unit 0's inputs raises gap 12 from 0% to 56% and gap 10 from 23% to 69%, with exact hops (10, 12). Gaps 6 and 8 unchanged. Gap 16 doubles (8% to 17%) but stays low.
- (c) **No.** A 100-tick teaching period makes everything worse, gaps 6 and 8 included (70% to 22%), and unit 0 still gets 27-51% of its input from unit 3. Likely cause, not tested: with 100 ticks between taught cycles each unit's own 59-tick beat falls inside them, and the rule links those spontaneous beats too.

So the gap-12 failure was a ring, not a limit of fibre memory. With the ring cut, restarted fibres replay reliably out to gap 12 (56-70% at gaps 8-12) and keep exact timing. Long chains (14-16) stay weak. The earlier "fibres store timing only for short chains" is too strong: it is gaps of 14 and over, plus whatever lets the chain close on itself. The diagnosis came from a review Antti pasted in; credit to it.
