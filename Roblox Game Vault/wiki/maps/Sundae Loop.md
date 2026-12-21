---
type: map
owner: shared
status: dropped
sources: []
updated: 2026-12-21
---
# Sundae Loop

Archived layout. The developer selected an open city direction. See [[Park It Anyway City]] instead of building this loop.

Original Blender test lot for [[Park It Anyway Build Order]]. The island and oversized sundae are a proposed visual theme. No Studio edits, imports, uploads or playable map switch yet.

![[60 Games/Park It Anyway/Sundae Loop/Overview.png]]

## Vehicle fit

Read the active Joyride Config in Edit mode via Studio MCP. Chassis 6.6 × 12.6 studs, wheelbase 8, top speed 115 studs/s and full-speed yaw 1.75 rad/s. A simple constant-speed turn gives 65.7 studs of radius. The 92-stud inner guide allows extra space for slip (unverified in play). The main lane spans radii 70–146 with an outside apron.

- Start near (-190, 0, 124) facing +X. Bay 01 is 146 studs ahead and 33 studs outward. Try 60 studs/s first. Check roof occlusion and release time with the live camera. The render uses the existing Blender truck as a size reference.
- Each bay has four ground anchors for 11-stud sedans. The gap is 11.5 studs. A 12.6-stud aligned truck would overlap both ends by 0.55 studs when centered. This is intentional for a future double contact. Test with soft targets only. Recheck compression, padding and the actual overlap window before scoring. The painted P area is larger than the true gap.
- Bay 02 and 03 are tangent to opposite bends. No ramp until flat approaches are tested. The gold crossing is paint only. The mint bypass at Z = -88 clears the first stripe by about 17 studs even after subtracting half the chassis diagonal. No active hazards.

![[60 Games/Park It Anyway/Sundae Loop/Bay.png]]

## Integration after the shared sedan test

1. Files live under `60 Games/Park It Anyway/Sundae Loop/`. Make changes on a copy. Running build_loop.py in background Blender 5.2 regenerates outputs beside it and overwrites the generated blend. Keep the original Project Joyride Blender folder available.
2. With upload approval, trial the GLB in an isolated test copy. Preserve relative transforms. Verify the asphalt spans 778 × 408 studs and top surface is at local Y=0. Correct import scale using that measurement. The island is larger than the asphalt. Preview cars, ocean and truck are excluded. Check lettering, surface flicker and material splits on import.
3. Anchor the artwork and exclude it from collisions, touch, queries and driving sweeps. Use one uninterrupted flat driving collider under the oval. Match the existing ground raycast group. Add perimeter containment and recovery before public play. Keep Claude's current test lot available.
4. anchors.json uses Roblox local [X,Y,Z] ground points and forward vectors. Apply the same map pivot to all points and rotate vectors only. Add vehicle vertical offsets from the real rig. Use one bay first and spawn live sedans from the game factory. Do not import display cars as collision objects.
5. Verify 10 passes each direction, a missed slide and a safe exit, then test a phone and an observer. Revisit the start distance if new players overshoot. See [[Park It Anyway Flying Cars and Dodges]] before activating a crossing.

Export checked at 13 mesh nodes and 29,164 triangles. Import fidelity, actual driving clearance, camera and frame costs remain unverified.
