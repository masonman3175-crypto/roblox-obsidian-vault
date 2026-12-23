---
type: vfx
owner: shared
status: planned
sources: ["Astra Review/Astra Answer.md"]
updated: 2026-12-23
---

# Speed blur and speed camera

Not installed yet. Part of [[START HERE - Motorcycle Prototype]], answers sections 6 and 7 of [[Astra Answer]].

- `SpeedBlur.luau`: the new blur, same functions as the live one
- `check.luau`: tests it without playing

Old at 114 mph, new at 114, new at 315 (shutter 1/60, Studio view without the bike):

![[Old blur 114 mph.jpg]]
![[New blur 114 mph.jpg]]
![[New blur 315 mph.jpg]]

## Blur

One number in `BikeConfig`: how long the pretend camera shutter stays open. Smear = speed x that time.

```lua
Config.Blur = {
	Shutter = 1 / 60, -- s the camera shutter stays open. Longer = longer streaks. Also try 1/120 and 1/240.
}
```

**Start with 1/60.** It is the strongest of the three, and at 60 fps each streak ends where the next one starts.

- **Dashes** get longer with soft ends. They never join up. The old blur stretched them 14 m at 130 mph, a real camera at 1/60 gives under 1 m.
- **Posts** turn into one faint upright streak as they pass. Far ones stay sharp.
- **Bike and dash** are never touched, so they stay sharp.
- **Crossing lanes** makes the dashes wider and fainter, since they really move sideways then.
- Red band moved up 7 cm to the top of the post, so the two colors never overlap.

**Why there were crosses:** a Beam is wide along its attachment's Y. The old code used Z, so post streaks lay flat across the post. The old dashes stood on edge for the same reason.

### Numbers (Astra's math is right)

Smear in meters:

| mph | 1/240 | 1/120 | 1/60 |
| --- | --- | --- | --- |
| 21 | 0.04 | 0.08 | 0.16 |
| 114 | 0.21 | 0.42 | 0.85 |
| 185 | 0.34 | 0.69 | 1.38 |
| 257 | 0.48 | 0.96 | 1.91 |
| 315 | 0.59 | 1.17 | 2.35 |

At 1/60, on a 1080p screen with the current view (upright, FOV 72):

| mph | Dash length (4 m paint) | Gap left | Near line, 4 m ahead | Far line, 40 m | 100 m |
| --- | --- | --- | --- | --- | --- |
| 21 | 4.16 m | 9.84 m | 14 px | 0.2 px | 0 px |
| 114 | 4.85 m | 9.15 m | 75 px | 0.9 px | 0.1 px |
| 185 | 5.38 m | 8.62 m | 124 px | 1.5 px | 0.2 px |
| 257 | 5.91 m | 8.09 m | 177 px | 2.0 px | 0.3 px |
| 315 | 6.35 m | 7.65 m | 222 px | 2.5 px | 0.4 px |

A dash keeps a full-bright middle, because it never moves further than its own 4 m. Its ends fade. A post does move further than its own width, so beside the rider it drops to 12% at 114 mph and 5% at 315.

### Cost

2 parts (was 50), 120 beams (same), about 9,600 triangles. Script time in Edit mode: about 0.2 ms a frame riding straight, 0.4 to 1.0 ms while turning (readings vary). Live is 0.01 to 0.11. A 60 fps frame is 16.7 ms, so it should fit, but drawing cost was not measured.

## Camera numbers to try

Only `Config.Camera`. RiderCamera needs no code change.

| Number | Now | Try | Why |
| --- | --- | --- | --- |
| `Fov` | 72 | 72 | Leave it. The cockpit was just moved closer |
| `FovAtTopSpeed` | 15 | 5 | A real camera doesn't zoom. Now zoom makes the bike look 23% smaller at top speed, this makes it 9% |
| `TuckEye` | 0, 1.11, -0.10 | 0, 1.11, -0.16 | Full tuck moves the head 13 cm forward, not 7. Height stays: `LowestHead` stops it at 1.10 anyway |
| `AutoTuck` | 0.45 | 0.65 | Without the tuck key the head only goes 3 cm forward and 7 cm down. This gives 8 and 10 |
| `AutoTuckFull` | 150 | 230 | Now the rider is done moving at 150 mph, so 185 and 315 look the same |
| `TuckPitchDown` | 6 | 8 | Less zoom cuts off the bottom of the view. This gives some back, for the hands |
| `TuckSpeed` | 4 | 3 | Slower, like a body moving, not a switch |

Side effects:
- Tuck also cuts air drag. On W alone it pulls a bit less from 70 to about 180 mph, and should top out a few mph higher.
- Less zoom makes the same shake look up to 19% bigger at top speed. On W alone the deeper tuck blocks about as much wind, so it evens out. In a full tuck it doesn't.
- The arms follow the head, so check the elbows in a full tuck.

Left alone: `PitchDown`, `MaxRoll`, `MaxLag`, shake. Astra suggests 14 to 17 for `PitchDown`, but the view was just set to look down more.

## Install

1. In `BikeConfig`, replace the whole `Config.Blur` block with the one above.
2. Replace all of `ReplicatedStorage.Moto.SpeedBlur` with `SpeedBlur.luau`.
3. Run `check.luau` in Edit mode. It should say PASS.
4. Camera numbers go in separately, so Cade can judge one change at a time.

Do 1 and 2 together. Either one alone gives errors. `RideBike` and the B key need no change. The Motion blur part of START HERE needs an update after.

## Only a real ride can judge

- Which shutter looks best, and if it still holds 60 fps.
- If posts at 5% are too faint to feel fast.
- If the tuck feels good, and if the windscreen or tank gets in the way 6 cm closer.
- If 315 feels fast enough. The road surface and cones don't smear, and an empty road has little to rush past.
