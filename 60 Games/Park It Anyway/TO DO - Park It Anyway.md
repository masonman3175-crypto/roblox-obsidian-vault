# To do | Park It Anyway

Cade's list, 2026-12-22, given after place version 128. Tick things off here. Rule from earlier rounds: **a few at a time, look at the work before reporting.** **UI is first (Cade, 2026-12-22).** The order after that is Claude's suggestion.

## 1. UI (built 2026-12-22, ticked = built and playtested, waiting for Cade's verdict)
**Likes, keep:** purple haze and blur behind menus, the window gradient idea, particles, coins, the X, menu sounds, speedometer, Play button, timer, the +300 list on the side, paint cards behind a crate.
- [x] **Out:** hanging star, disco ball, ice cream cone, swirls, flower garland. Everywhere.
- [x] **Colour:** too dark purple, reads as a vibe coded website. More pink and blue, pastel, cartoon. Corners a little less round. More animation.
- [x] **Your Ride:** no Play button. Upgrades overhauled and moved to their own stand. Bigger, matching icons. 15K, not 15,000. New upgrade sound.
- [x] **Shop:** cars only from crates, unowned ones as a silhouette. Basic cars gone (done by another session). Car and paint icons redone. Drift: more kinds than fruit, winter ones, galaxy and gold redone. Outlines and auras shown on a car silhouette.
- [x] **Crates:** one per kind of thing, cars included. Design in ChatGPT, build in Blender, opening animation with real build-up.
- [x] **Settings:** slides out from the side, tilted, no solid window. Music, sound effects (city sounds inside it), menu clicks, camera shake. Title and gear smaller, headings left. Ten music options, no synthwave: pastel pink and blue, cartoon.
- [x] **Driving screen:** say what the x5 and its bar mean without words, balance the top, tidy the side list, results pieces fly in and out one by one, no Enter key chip.
- [x] **Play in the lobby** gets you there faster than walking.
- [ ] **Goals:** keep the button for now. The real menu comes later.

### Round 2, Cade's feedback on version 143 (2026-12-22, ticked = built and playtested, waiting for his verdict)
**Likes, keep:** the colours, the crate build-up, Settings popping out and its tilt, unowned cars as ???, lobby Play going straight to the street, the shaky multiplier at the side, prices as they are.
- [x] **Crates look too basic** ("I can count the number of shapes on it"). Redo all five in Blender, cartoony but real. Outline is not it, Aura must not be a treasure chest.
- [x] **Crate opening** more epic, and different per rarity you are about to get.
- [x] **Everything a bit smaller.** The size makes it feel little kiddy. Settings too: plus buttons and sliders run into each other.
- [x] **Shop cards:** backgrounds behind the icons need more detail.
- [x] **Tune Up stand:** ugly next to the CARS stand, and right in your face when you join. Make it a real car shop you go into (floor underneath, GTA style): your car stands there, press upgrade per part. Maybe a side button too. The Tune Up window goes.
- [x] **Tune shop look:** felt like a candy store. Now a service floor in the parking tower that looks out over our real city ([[Park It Anyway - Tune Up City View]]). Waiting for Cade's feedback.
- [x] **Trail behind the turning car** in the previews looks awkward.
- [x] **New upgrade sound.** Neither the first nor the second was good.
- [x] **Music:** none of the ten. Wants chill: acoustic, guitar, piano, strings, no upbeat synth. Twelve new ones are in, waiting for his verdict.
- [x] **Menu sounds:** his picks for hover and click are in (`UIKit.Sounds`), two more hover sounds are noted there as spares.
- [x] **Top button on the street** says Start, not Play.
- [x] **Garage marker** says Garage or shows a home, not the ice cream truck.
- [x] **Pop-ups last too long,** and a row of giant see-through numbers glitches across the street.
- [x] **Results at the side:** back towards the earlier look, one clean smaller panel, not loose see-through pieces. Tilt it like Settings.
- [x] **Parking pays only 4 to 5K.** Up by a lot, so it beats just smashing.
- Later, not this round: redo the car models, make upgrades and cosmetics do something, maybe every car its own power.

### Round 3, Cade's feedback on version 160 (2026-12-22, ticked = built, waiting for his verdict)
**Likes, keep:** lobby size, Start button, the wrench and chime upgrade sound, results tilt, money for parking, amount of traffic, the corner. "Game's feeling pretty fun."
- [x] **Music:** the twelve chill songs are out. Twelve new ones: chill hip hop and lo-fi, more piano than guitar, a bit upbeat, nothing sad.
- [x] **Clicks:** the old hover and click are back. Sliders are silent. Buying an upgrade only makes the wrench sound.
- [x] **Every car has its own power and its own four upgrades,** paid per car, and each upgrade is a part you see on the car. Colour shows the level: steel, green, blue, pink, gold.
- [x] **Max** does nothing when pressed.
- [x] **Crates:** less tacky. Simple toy shapes with a dark outline, on a dark blue and purple space background.
- [x] **Shop:** a bit smaller, "What's inside" fills its panel evenly, a tab is only built when you open it (lag).
- [x] **Results:** awning and ribbon are back, "Go again" is a real button.
- [x] **Garage:** door opens faster, the marker is only a small icon with an outline.
- [x] **Admin button** (only Cade, and anyone in Studio): coins, luck for the next crate, unlock items, max upgrades, and eight smash sounds to listen to.
- [x] **Smash sound:** Cade picked 1, 2, 3, 4 and 6. They are in the game, layered.
- [ ] **Prices:** Cade tests them at the end.

### Round 5, Cade's feedback on version 172 (2026-12-22, ticked = built, waiting for his verdict)
- [x] **First song** is one he rated high.
- [x] **Legendary films:** start sooner, one of its own per crate type, Drift too. Continue button on the reveal.
- [x] **Gold** looks like gold.
- [x] **Power** is shown while driving and flashes when it works.
- [x] **Speed** a little down, **coins** grow with every upgrade.
- [x] **Sounds:** real crashes, engine, skid.
- [x] **Clipping:** garage exit, shops by the Ferris wheel, then the rest of the map. Leftovers are in the session log (Session 13).

## 2. Clean up
- [x] **REMIND CADE once the UI is locked in:** "fix all the clipping issues".
- [ ] **Plain building sides:** polish them.
- [x] **Clipping (first full pass done):** the garage, the stands, and a good number of spots in the city, also round the Ferris wheel. Find them with a script that looks for walls on the same line and pieces poking through each other, then look at each one. Cade can send screenshots of any he sees.
- [x] **Garage drive-out clips again** (Cade, 2026-12-22: write it down, not now).
- [x] **Way back to the lobby:** when you drive around with no round running, show a waypoint to the garage.

## 3. Parking
- [ ] **Much more satisfying park:** a better animation, maybe something happens in the car with the ice cream.
- [x] **Much more money for parking,** so it is worth it next to just smashing.

## 4. Cars, upgrades, crates
- [ ] **Car models** in Blender, and more cars. Eight designs with sizes and drawings are ready: [[Modeling Handoff]] in `Vehicle Profiles`.
- [x] **Upgrades should do more, every car its own power** (done in round 3; cosmetics are still looks only) (Cade, 2026-12-22). Now: top speed +2%, launch +6%, drift boost +10%, smash +12% per level, cosmetics are looks only. Idea: every car its own power. Mind the rule: no pay-to-win.
- [x] **Upgrade system:** redone in round 3, per car. Later: coin multipliers, scores up to the millions.
- [ ] **Later, not now:** a car for about 100 Robux. Cars have powers now, so check it against the no pay-to-win rule first. Coins must never be sold for Robux either.
- [x] **Crates:** real 3D crates from Blender with a whole opening animation. Odds, pity and region rules stay as they are.

## 5. Sound
- [x] **New music:** he hates the current track.
- [x] **Sound effects that make smashing feel good.** Picked by Cade, on since 2026-12-22. Waiting for his verdict in the game.

## 6. Multiplayer
- [ ] **Cade's ideas, keep brainstorming with him:** cars that crash send each other flying, a donut rolling event, crashing into some buildings, a meteor.
- [ ] **A reason to say "yo, join me in this game".** Right now there is none. Cade's ideas: events, random destruction, running into another player's car makes it explode or something like that. Pick the ideas with him before building.

## Still open from version 128
- [ ] Cade's verdict on: amount of traffic, lag, the awkward corner, prices and payouts.
- [ ] Test on phones, controllers and with two players.

## Round 6 (2026-12-22, feedback on v181)
- [x] Films: no blur, no flicker, longer, build-up
- [x] Quieter crashes
- [x] Car power in the Cars tab and Your Ride
- [x] Plain building sides
- [ ] Cade: watch all five films, listen to crashes, look from the lookout
- [ ] Check frame rate with the new houses, on a phone too
