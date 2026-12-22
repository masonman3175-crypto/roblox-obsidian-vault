# Station Quarter | Street art plan

Start at the garage intersection. The Studio view in Old.png shows why a texture pass alone fails. Identical wide blue panes continue around the corner, the ground floor is opaque, the shade is horizontal and the street ends in sky.

Use a stylized American neighborhood under an elevated line. From the supplied street photos take the narrow storefronts, dark steel stairs, deep cornices, window units, café seating and flowering trees. From the painted avenue take layered silhouettes, warm walls and cool shadows. Keep individual shapes readable at chase-camera speed.

1. Replace just the two matching corner shells. Split each frontage into two unequal addresses. Vary height, spacing, trim, parapets and roof equipment. Wrap the architecture around the turn.
2. Make the sidewalk explain each shop. A market gets produce and shelves, a café gets pendants and tables, a record store gets album art, a laundry gets circular machine doors. Set glass in front of visible space. Use localized color on lettering, sloped awnings and props.
3. Break up repetitive trees with branching crowns and street furniture. Put a moving train on the existing elevated alignment. Hide the exposed endpoints with distant buildings. Keep detail away from driving lanes.
4. Preserve the tower, roof, spawn, cars and street layout. Stage replacements off-tree, retain originals in ServerStorage and review both approaches at driving height in Studio. No shop gameplay. Treat this intersection as the test for future blocks.

## Built in Studio

Workspace.StationQuarter contains the street art. Quarter.luau is the Edit command for the specific Apex site. Rail.client.luau mirrors StarterPlayer.StarterPlayerScripts.StationQuarterRail. Restore.luau uses ServerStorage.BeforeStationQuarter to revert the pass in Edit. Check for later edits before running either command.

Compare Old.png and Market.png from the same camera. Records.png faces the opposite corner. Street.png and Night.png share a camera, with the afternoon time set on the test client only. Train movement verified in Play. The shops are display sets and distant buildings are noncolliding scenery. The scope ends here. Profile mobile performance before spreading this density to more blocks.
