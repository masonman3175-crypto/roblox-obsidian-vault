# Park It Anyway | Interface

The current direction is light white lettering, soft gray secondary text, translucent charcoal and thin white edges. The same shapes, type weights and hover response carry from the rooftop to the road. Keep the 3D world colorful. Only open garage panels blur the view. The older Controls, Effects and Dock captures are historical.

## Screens

- [[Arrival.png]] shows the existing preload progress and Continue fallback with updated typography. No extra loading delay.
- [[Lobby.png]] shows Garage and Play. Both Play actions walk the avatar toward the arch, leaving the existing trip and garage cinematic in charge. The approach uses a walking path around the stands. Player movement can interrupt it.
- [[Garage.png]] shows the actual vehicle preview. [[Smoke.png]] shows the existing cosmetic choices under Garage → Smoke color, also accessible with B on the roof. Plain color labels replace flavor names. No new products or entitlement changes.
- [[Slide.png]] shows the analog dial, immediate digital speed, drive state and active keys. The dial uses the existing forward-speed conversion. D, N and R describe motion. Drift follows the vehicle's drift state.
- The bottom strip shows Drive, Drift, Reset and Roof. The existing T shortcut is still available. Touch hides keyboard hints and keeps the reset and roof actions. Mobile driving controls are outside this change.

## Studio handoff

In ultimate msyteru, see StarterPlayerScripts.Joyride.Controllers. Glass owns shared styling. Dashboard owns the dial, score plate and live hints. HUDController updates instrumentation. TravelController keeps the existing remotes and DriveOutController handoff. Rooftop and MenuController own the dock and garage. ReplicatedFirst.LobbyLoading draws before the other modules are ready, so its color and font values are local.

ServerStorage.Backups has the previous sources with suffix _BeforeGlassUI_20261221. For the earlier pre-dial version use _BeforeSpeedo_20261221 for HUDController, TravelController, Rooftop and MenuController. Preserve newer edits to shared files before reverting. Only remove modules once no scripts reference them.

[[2026-12-21]] records the playtest.
