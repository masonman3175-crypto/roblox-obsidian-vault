# Sky Garden audio audition

Open Mixer.html alongside the six OGG files. Press Play rooftop, then try Glass bells and Wooden keys. Listen.mp3 is a louder 29-second comparison with bells near 0.45s and wooden keys near 16s. The two calls are deliberately closer together in the preview.

Original synthesized sounds generated with render.cjs. No outside samples. From this folder, node render.cjs rebuilds the six files and preview with Node and FFmpeg including libvorbis and libmp3lame. Rebuilding replaces the exports.

## Claude handoff

Draft audio for [[Rooftop Lobby Brief]]. No uploads or IDs yet. Leave the lobby silent if assets aren't approved and available. Never block loading or extend the title card for audio.

| File | Use | Starting gain in mixer |
| --- | --- | --- |
| garden.ogg | 37s looping wind and leaves | 42% |
| city.ogg | 47s looping distant traffic and two faint horn events | 43% |
| chirp.ogg and trill.ogg | Alternate near the tree, 13–27s apart | 13% |
| bell.ogg or wood.ogg | Choose one on first successful reveal, once per join | 26% |

Treat these as relative audition levels. Tune quietly in Studio against actual game audio. Fade the ambient loops up on arrival and out on exit. Favor garden near the tree and city near the rail. Keep birds localized and avoid repeating a cue on reset. Cancel scheduled calls and clean up loops when leaving. Test actual Roblox playback and seams after import. The browser mix is mono and simulates positions through gain changes only.
