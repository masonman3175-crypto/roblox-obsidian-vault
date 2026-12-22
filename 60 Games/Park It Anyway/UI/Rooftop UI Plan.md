# Park It Anyway | Interface

The current direction is thin white type, subtle gray labels, tight corners and narrow edges that change brightness across the surface. Keep the 3D world colorful. The Apple reference is about light and translucency. It is not a list of buttons to add.

## Current screens

- [[Arrival.png]] shows the rooftop loading card. Its simple progress bar inspired the speed line. The loader has its own owner, so read the live Studio version before editing.
- [[Lobby.png]] shows two separate controls, Garage and Play. Play walks to the existing arch around the stands. The trip and cinematic still belong to the existing controllers.
- [[Garage.png]] shows the truck. [[Smoke.png]] shows existing cosmetic options reached from Garage or B on the roof. MenuFocus softens the world while a modal is open and clears when it closes.
- [[SpeedLine.png]] and [[Slide.png]] show the only permanent bottom display while driving. The number uses the existing absolute forward speed in MPH. A white line smoothly fills a gray track from zero to the configured maximum. The score appears above only once it is nonzero. No dial, gear, key guide or on-screen reset and return buttons. The keyboard shortcuts still work. No new garage return trigger or tutorial was added.
- [[DarkView.png]] is a temporary dark lighting test. Controls, Effects and Dock images predate this revision.

## Glass and testing

Glass uses a gradient on the edge, a second gradient on the translucent surface, and a soft shadow. Roblox's [UIBlur beta](https://devforum.roblox.com/t/studio-beta-uiblur/5025072) is gated to Studio and created at runtime. The instance existed but the tint test did not show local blur in this Studio session. The road uses the translucent fallback without global blur. The garage and color list also have real background blur via Lighting.MenuFocus.

In Studio Play, checked Play, Garage, color list, close, drive-out, standstill, acceleration, drifting and a dark lighting preview. Simulated frame sizes 320×650, 650×320 and 1920×1080 passed center and bounds checks. Tested zero, reverse, full and over-range speed values against the bar. No physical phone or purchase test.

## Studio handoff

In ultimate msyteru, see StarterPlayerScripts.Joyride.Controllers. Glass owns shared styling. Dashboard owns the speed line and score. HUDController updates the readout. TravelController keeps the existing shortcuts and drive-out handoff. Rooftop and MenuController own the dock and garage. The six matching sources in ServerStorage.Backups with suffix _BeforeSpeedLine_20261221 restore the previous dial version. Check for newer edits before reverting. See [[2026-12-21]].

## December 21 speed test archive

[[Speed108.png]] records the subsequent unboxed speedometer with red over 100 MPH, motion at speed, and edge-relative speed streaks. Dashboard, Glass and SpeedLinesController here are snapshots of that test. The December 22 Candy Dusk pass supersedes this design. Use the live sources and [[START HERE - Park It Anyway]] for current work.
