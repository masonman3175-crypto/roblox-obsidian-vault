# Park It Anyway | Rooftop UI plan

The focal point on arrival is the view. Keep the center open and let one bright Play button lead. Use the chunky shapes, ink outlines and layered colors from the vault’s Rhos cartoon reference and Custom Shop UI. Borrow checkers from racing flags and the pink and blue of the truck. Use the existing Gvesster assets via UIKit and ShopCatalog.

| Entry | View and action |
| --- | --- |
| Play | Walk directly to the GO DRIFT arch. Movement can interrupt the walk. |
| Cars | Rotating truck preview, equipped smoke and Go Drift. Show only the truck we can actually drive. No invented prices, stats or locked filler. |
| Effects | Six illustrated drift smoke cards with color samples. Preserve ownership, actual prices, equip, tip and purchase handling. |
| Controls | Quick reference for the current keyboard controls. |
| Close | One modal at a time. Dismiss from the corner or with Back. Restore the rooftop on exit. |

Keep the existing driving shortcuts, travel and scoring. No extra currencies, permanent offers, reward timers or settings until there is a system behind them. Validate at normal size and narrow view widths. Check mode changes, modal stacking, icons, truck framing and return to the roof.

## Studio handoff

In StarterPlayerScripts.Joyride.Controllers, MenuController connects the UI to the current catalog and Rooftop builds the dock, headers and truck preview. Roll back by restoring MenuController from ServerStorage.Backups.MenuBeforeDock_20261221 and removing Rooftop. No change to the physical stands, catalog, price lookup, shop service or driving code.

Verified Play from spawn, garage departure, return via Roof, Controls and six effect images in Client Play. Simulated 390 x 740 available layout space in a temporary client clone. Narrow shop reflows into two columns. No real device or purchase test. Manual movement or obstacles may interrupt the walk and show a reminder. Studio still reports the existing EditableMesh restriction on driving, so the parts truck is used.
