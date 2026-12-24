# Windscreen test (2026-12-24)

Step 1 of [[60 Games/Motorcycle Prototype/Astra Round 3/Astra Answer 3|Astra's round 3 answer]]. **Cade picked halfway between A and B: 0.89 see-through, shine 0.06, color 42, 48, 52. In the game, place version 96 (undo = 95).** Cade thinks C and D are invisible and that this was never the big realism problem.

![[All versions side by side.jpg]]

Part: `ReplicatedStorage.Moto.BikeMeshes.body__screen_1`. One layer, no textures, no shadow, not in the bike blur, no script changes its look.

| Version | See-through | Shine | Color | Sky through it, darker by | Road through it, darker by |
|---|---:|---:|---|---:|---:|
| A, now | 0.85 | 0.10 | 20, 24, 28 | 14.0 to 14.6% | 10.3 to 17.3% |
| B | 0.925 | 0.02 | 65, 72, 76 | 5.8 to 6.1% | 1.8 to 5.8% |
| **C, my pick** | 0.945 | 0.02 | 65, 72, 76 | **4.2 to 4.4%** | 1.3 to 4.2% |
| D | 0.965 | 0.02 | 65, 72, 76 | 2.7 to 2.8% | 1.0 to 2.7% |

- Astra's target was 3 to 5%. Compared with E, no windscreen, on the same frozen frame.
- **Speed, 25 s each at about 281 to 312 mph on the empty shoulder:** C 19.0 and 19.9 ms, A 19.1 and 19.5. Slowest 1%: C 36.9 and 38.6, A 38.4 and 39.2. No real difference.
- Not exactly as Astra asked: stopped is on the shoulder (that's where Start over puts you), the hard lean is 178 mph instead of 151, and the speed test was on the shoulder, so the traffic wasn't identical between runs.
