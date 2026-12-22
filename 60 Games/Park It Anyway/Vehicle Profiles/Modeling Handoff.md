# Park It Anyway | Vehicle modeling handoff

Choose a single numbered sheet. Start with its side profile for the silhouette and axle spacing. Use the two perspective drawings for the front and rear. All eight sheets are concept art. Where views disagree, the written counts and placement below take priority. Colors are proposed base colors under neutral lighting. Blue Hour and Afterburn are working names for the Skyline-inspired and Hellcat-inspired cars. Keep them unbranded.

## Fit the existing game

- First check the current Studio vehicle dimensions, parking gap tests and camera. Live code takes precedence over the archived truck. The old Blender truck used a 7-stud body width, 8-stud wheelbase and 3-stud tires. Use that as a ruler. The proposed outer dimensions include fixed bodywork and roof props at rest. No proposal below has been driven or cleared for a space.
- Use the Blender axes in `../Truck/build_truck.py` with X right, Y forward, Z up and the origin on the road halfway between axles. The corresponding Roblox axes are X right, Y up, negative Z forward. Model one wheel at its hub with an X axle. Position wheel centers at half the wheelbase forward and aft, one tire radius above the road.
- Check `../Truck/ModelFactory.luau` for the archived chassis, body roll, steering hub and wheel spin arrangement. Keep the moving pieces below separate and name their pivots. Merge rigid details where practical. The old Body and Wheel export alone cannot carry every moving accessory. Supply a separate mesh or a named attachment for each one.
- Keep the physical chassis separate from presentation. Do not expand a parking collider to include the strawberry, mirrors, the paddle or other moving accents. If the silhouette gives a misleading fit, revise it and check the gap again. Keep the truck physics unchanged while reviewing art.
- Save a Blender source, FBX, and a neutral front, rear and side preview for the chosen vehicle. In Studio, review the chase camera at rest, at full steering lock, during suspension compression and while parking. Verify no tire, driver, bodywork, prop or adjacent parked car visibly clips. Check the lowest and highest roof details against the surroundings.

## 01 School Bus | Short bus

![Three views](<Art/01 School Bus.png>)

- Length / width / height in studs — 15.0 / 7.1 / 8.1
- Wheelbase in studs — 8.6
- Tire diameter in studs — 2.6
- Base colors — #FFB617 / #292438 / #8C5038 / #C53432
- Suggested parts — StopPaddle, EntryDoorL, EntryDoorR, BrakeLenses

Use a short hood and a tall ribbed roof. Give the driver side one cab window and four passenger windows. The opposite side gets a folding door and three passenger windows. Keep two black rub rails below the glass. Set the emergency door between two stacks of round lamps. Seat backs should show through the windows.

Hinge the stop paddle at its forward edge. Swing it out during a drift and snap it back as the bus parks. Keep the arm outside the glass and clear of the front tire.

**Fit check** — Check rear overhang in the smallest parking gap. The stop paddle and mirrors stay cosmetic.

## 02 Blue Hour | Japanese street coupe

![Three views](<Art/02 Blue Hour.png>)

- Length / width / height in studs — 13.6 / 6.6 / 4.6
- Wheelbase in studs — 8.0
- Tire diameter in studs — 2.5
- Base colors — #1455E7 / #182039 / #B67A42 / #FF3349
- Suggested parts — Wheel, Caliper, BrakeRings, Wing, ExhaustTip

Keep the hood nearly level and the roof squared off. Use one door per side, a short rear quarter window and a single hood extractor. Leave a gap below the high wing. Set four round red lamps into the rear panel. Use a single heat-tinted exhaust on the left. Keep the lower grille open around a silver intercooler.

Use six bronze spokes on every wheel. Spin the spokes and disc together. Hold the yellow caliper on the steering hub. Brighten both pairs of rings on braking.

**Fit check** — Check the wing from chase view. The trunk and all four light rings should remain legible at phone size.

## 03 Afterburn | Supercharged muscle coupe

![Three views](<Art/03 Afterburn.png>)

- Length / width / height in studs — 14.4 / 7.2 / 4.8
- Wheelbase in studs — 8.4
- Tire diameter in studs — 2.8
- Base colors — #FF7616 / #272535 / #11131D / #F32732
- Suggested parts — WheelFront, WheelRear, Caliper, BrakeLoops

Give the orange body a high shoulder and broad rear hips. Use the twin hood vents from the front view. Keep the hood satin black and the roof orange. Set two long red light loops into a dark recess. Place a short lip above them and a pair of wide rectangular exhaust outlets below. Keep the plate blank.

Use five split spokes and separate red calipers. Let the body squat briefly as drift boost releases. Keep the lip rigid so its silhouette stays low.

**Fit check** — Sweep the front tires through full steering lock while the nose dips. Widen the inner wells if the tires clip.

## 04 Hot Dog | Diner roadster

![Three views](<Art/04 Hot Dog.png>)

- Length / width / height in studs — 14.8 / 6.6 / 5.4
- Wheelbase in studs — 8.6
- Tire diameter in studs — 2.6
- Base colors — #CB3C22 / #F8AD43 / #FFDF24 / #9FCA32
- Suggested parts — PickleWing, Canopy, TailLenses, WhitewallWheel

Build two bun halves around one rounded sausage. Cut the wheel wells into the buns. Seat the canopy forward of center. Break the mustard into two runs at the glass. Use a pickle slice as a wing on two metal posts. Pair small ruby lights with a chrome bumper and two central exhausts. Keep the rear mustard curl visible.

Mount both spoiler posts on a single pivot. Tip the pickle a few degrees opposite the slide, then settle it once. Keep the mustard attached to the sausage.

**Fit check** — Test the whitewalls during compression. Leave a visible gap between the canopy, mustard and spoiler.

## 05 Fire Engine | Ladder truck

![Three views](<Art/05 Fire Engine.png>)

- Length / width / height in studs — 15.0 / 7.2 / 7.7
- Wheelbase in studs — 8.5
- Tire diameter in studs — 2.7
- Base colors — #D31C2A / #FFF1D9 / #AAB4C6 / #FFB52B
- Suggested parts — Ladder, LadderBase, BeaconL, BeaconR, HoseReel

Build a flat two-axle cab with a cream cap. Set three gauges above two brass couplings. Use one shutter over each rear wheel and two red beacons on the roof. Recess the red hose reel between the taillights. Aim its brass nozzle down and right. Keep the chevrons below the reel readable from across the intersection.

Place the ladder pivot over the rear axle. Let the ladder lift slightly over a bump, then land on its cab support. Keep the hose and nozzle fixed together.

**Fit check** — Check the stowed ladder against overhead props and the camera. Keep it between the bumpers in plan view.

## 06 Shopping Cart | Motorized grocery cart

![Three views](<Art/06 Shopping Cart.png>)

- Length / width / height in studs — 10.5 / 5.7 / 6.1
- Wheelbase in studs — 6.5
- Tire diameter in studs — 1.5
- Base colors — #009F9D / #D1D9E2 / #202F55 / #E93829
- Suggested parts — CasterFork, CasterWheel, Groceries, SteeringWheel

Start with the driver seat. Fit the basket around the avatar, with a steering wheel up front and groceries behind. Keep the silver grid open and the top rail teal. Put the red engine on the lower shelf, with two pipes exiting to the right. Use a pair of circular brake lamps. Keep the paper bag below the handle.

Separate each caster fork from its tire. The fork steers and the tire rolls. Bounce both baguettes as one piece around the bag opening when the cart lands.

**Fit check** — Needs a short axle layout. Fit the avatar before building the wire grid. Check hand, knee and camera clearance.

## 07 UFO | Hover saucer

![Three views](<Art/07 UFO.png>)

- Length / width / height in studs — 9.0 / 8.0 / 3.9
- Wheelbase in studs — 5.4*
- Tire diameter in studs — Hidden
- Base colors — #C2C4CB / #4A4C57 / #8DA9C6 / #B5FCC6
- Suggested parts — Hull, Dome, FrontLamps, RearLamps, LiftRing

Start with a shallow silver disc. Bevel its outer edge, inset a charcoal band and place one smoky blue half dome on top. Keep the facets visible on the silver shell. Two short warm white lamps mark the front. Two red lamps mark the back. Set both pairs into the band and leave the sides plain. Use one mint ring underneath.

Bank the visible disc a few degrees in a turn. Let it settle level as the drift ends. Move the dome and ring with the disc so the seams stay closed.

**Fit check** — Use hidden ground contacts. Check that the outer rim clears the pavement at full bank. Keep the glow close to the road.

## 08 Cake Slice | Strawberry shortcake

![Three views](<Art/08 Cake Slice.png>)

- Length / width / height in studs — 11.6 / 6.2 / 6.7
- Wheelbase in studs — 6.6
- Tire diameter in studs — 2.0
- Base colors — #EAB85F / #FFF2E9 / #CD454B / #ED9CA6
- Suggested parts — CakeBody, Icing, Strawberry, Wheel, TailLamps

The cake is the entire car. Stack two rectangular sponge layers with a red jam stripe between two thin cream bands. Add a white icing cap with two drips per long side. Press two red lamps into the lower sponge at the rear. The front gets two cream headlights and one dark window slit above the jam. Keep the four tires simple, with pink button hubs.

Mount the strawberry at its base. Let it tilt behind the body as the car turns, then rebound once. Keep the sponge and jam together so the layers stay aligned.

**Fit check** — Hide the chassis inside the lower sponge. Check that the tires clear the cake when steering and the strawberry leaves the parking target visible.
