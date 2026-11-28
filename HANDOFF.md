# Flight 808: handoff notes

Read this first when picking the project up in a new chat. Current build: **v0.35.0** (the version is shown on the front page).

## What it is
An all-audio, hands-free, voice-controlled time-loop mystery in an airplane cabin. The player is an undercover air marshal in seat 24C. A humming idol possesses the nearest of CEO Tobias Rook's group (Rook, Dana, Tiny, Felix); the host takes it and walks out the rear door, and two minutes later a kaiju takes the plane and the loop resets. Restraining the host makes the possession jump to the next nearest after 30 seconds.

- Live page: https://medtechspurs.github.io/Plane/ (GitHub Pages serves `index.html` from `main`)
- Also published as a Claude artifact: https://claude.ai/artifact/48sQ5mJVCVS9PfXhjcLhJo (publish `dev/flight-808.html`; capabilities dictation + tts)

## Files
- `dev/flight-808.html`: **the source of truth**. One file: title, style, markup, one script. Edit this, never `index.html`.
- `dev/build.py`: writes `index.html` from the source and extracts `dev/g.js` for Node.
- `dev/stub.js`, `dev/fuzz.js`, `dev/fuzz2.js`: Node harness. Random typed commands; every sentence the game speaks must be pre-enumerated (`distinct missing: 0`). `fuzz2` runs with confirmations on.
- `dev/mk.js`: regenerates `voice/lines.json` and `SCRIPT.md` (every spoken sentence).
- `voice/voices.json`: ElevenLabs voice id per speaker. `tools/render_voices.py` renders clips into `voice/<who>/<id>.mp3`.
- `sfx/`: recorded sounds (exit door, air rush, portal, kaiju, impact, klaxon, engine, cart).

Workflow for every change: edit the source, bump the version on the front page, then
`cd dev && python3 build.py && node --check g.js && node fuzz.js && node fuzz2.js && node mk.js`, commit, push, republish the artifact.

## Rules that must hold
- John's ElevenLabs API key lives only in his own browser (localStorage `f808_elkey`). Never store, repeat or commit it. The repo and the site are public.
- Every spoken sentence is pre-written and enumerable by `allLines()`. Clip id = FNV-1a hash of `who|sentence`.
- Always show a version number on the front page.
- Nothing has been heard by the assistant: mixes, timings and speech-recognition behaviour are unverified until John reports them.

## State of the design (v0.35.0)
- Seating: Tiny 18, Dana 19, Rook 20, Kenzie alone at 22, marshal 24C, Felix 25. Rows 21 and 23 are empty so Kenzie has her own row. Possession order by distance from the bin over row 20 is unchanged (Rook, Dana, Tiny, Felix).
- Arriving somewhere, the marshal says "X is right here" only for people in that same row, Kenzie, Chase and Alice included. "What's going on here" / "who is here" / "look here" describe the row he is standing in.
- Small talk ("how are you", "what's up") has four answers per speaker, by moment: before the hum, humming, idol seen, door open (`SMALLT`, `smallLine`). Asked again in the same moment it gives a short "still fine" line; the possessed host still answers with their host line.
- Asked and answered: the same question to the same person in the same moment (and with the same answer due) gets a short brush-off from `AGAIN` (four per speaker, rotating) instead of the full line. Covers questions, telling about the hum, and asking for a number. Memory is per loop (`S.said`); the possessed host and the default "can't help" lines are exempt.
- Inventory: "inventory" / "what am I carrying" / "check my pockets" lists handcuffs (two pairs, live count), the Halcyon One phone, a badge and the coffee. Only the cuffs and phone do anything. No pick-up/drop yet.
- Quick orientation: "where am I", "what row am I on", "which way am I facing" and the like (`WHEREME`) always answer with just "Row N, facing the front/back of the plane" (plus the hum direction once it is on). They never trigger the plane overview, even on the first ask, and do not end a conversation.
- Talk range: talking, asking, telling, asking for a number and giving orders (cart orders included) need the marshal within two rows (`TALKFT`, 7.4 feet). Further off he says "X is too far to talk to. That's N rows ahead of/behind me. I need to get closer." Texts and calls are exempt. A conversation drops if the two end up more than about three rows apart.
- Voice levels: every clip is loudness-matched on first play (`loud`, speech-only RMS to `VOICE_RMS`). `LEVEL` sets the mix: conversation partner loudest, keeping half the normal distance fade (`TALKFADE`), marshal narration under them, overheard chatter by its per-speaker `g` and distance (Chase lowered to 1.5). While a conversation is open (`S.talk`), all overheard voices drop 35% (`ambBus`, `AMB_DUCK`), at John's request, replacing the earlier no-ducking rule. Unheard by the assistant.
- Loudness: v0.26.0 set the voice target (`VOICE_RMS`) far too low and made every voice quiet; fixed in v0.27.0 (0.2, measured over speech only). Master runs at 1.5 into a limiter; engine gain was scaled down to keep its old level. A Voice volume slider (`voxvol`, saved per browser) scales all voices. Real clip loudness has still never been measured by the assistant.
- Quiet on iPhone: iOS lowers Web Audio output while the microphone is capturing (WebKit bug 236219, open as of iOS 26.4), and hands-free keeps the mic open, so a web page cannot reach full volume there. v0.28.0 puts all voices on a `voiceBus` with a compressor (denser, louder speech under the same peak ceiling) and raises the marshal. "Voice output" in the settings card now says which path the last line used; browser/Claude fallback voices ignore the game's gains. The native app is the real fix.
- Speaker mode bug (fixed v0.29.0): the "speakers or a car" option multiplies sideways positions by 4 for stronger left-right, which also put a person beside you 4.4 m away, about as quiet as someone five rows off. Now the widened position only pans; loudness comes from the real distance (`SPKN`, `spkOne`, updated in `updListener`). Voice compression moved from the shared bus to each clip (`voiceIn`), because a shared compressor levelled far voices up to near ones.
- Chase-louder-than-Kenzie, diagnosed from John's on-device Sound check (v0.31.1, speaker mode, slider maxed): Marshal 0.80, Kenzie talking 1.42, Chase and Alice overheard 0.18, all ElevenLabs through the mixer. So the hierarchy entering the mix was right (8 to 1) but every level was about five times hotter than intended (the per-clip compressor's make-up gain was never budgeted) and the final limiter flattened it: Chase alone was already near full loudness and Kenzie could not rise above the ceiling. v0.32.0 trims after the compressor (`VTRIM`), resets `LEVEL` so only the conversation partner reaches the ceiling, caps the Voice slider at about 1.4x (new key `f808_vox2`), and places the partner about thirty degrees off centre (`talkEmitter`) instead of hard into one speaker. Expected readings at default slider: Marshal about 0.10, partner about 0.17, Chase five rows off about 0.02. Still unheard by the assistant.
- Answering back: John wants natural conversational flow anticipated (his example: Kenzie asks "Are you a fan?", he says "Yes, I am", and got a deflection). `QA` maps a character's question line to yes/no/maybe replies; `S.q` remembers the question their last line asked. Outside a specific question, yes/no/thanks in a conversation get per-character acknowledgements (`ANS`). This is a first pass over the obvious questions; extend `QA` whenever a character line invites a reply. Still missing: follow-ups to open questions ("What do you need, honey?"), compliments, insults, the marshal introducing himself.
- Mega Scroller (v0.35.0): home menu is just Messages, Calls, Mega Scroller (Halo still answers "hey Halo" but is not listed). Kenzie's handle creates a follow request (`megaReq`, kept between loops); in Mega Scroller you accept or decline; accepting adds her as the one account (`contacts.film`). "Open Kenzie" opens her account: a takeoff video to play and like. A like makes her exclaim at once if you are within talk range, otherwise the next time you are at her row or talk to her; after that, opening a conversation with her gets "do a video with me" (yes films it: she, the marshal's "I'm in sales", she posts), and the video appears as video two on her account and can be replayed. Likes and the filmed video are per loop (`S.mega`). Chase no longer appears on Mega Scroller.
- Ten-second clips (v0.35.0, John's "go viral" mini game): "record" films ten seconds of game time; `recSample` (each tick) and `recEvent` (from `note`) mark which subjects were in view from where the marshal stands, by row distance. The clip is labelled with the highest-scoring subject in `REC` (fixed points 0 to 10, each with a description and a Kenzie reaction). Then send to Kenzie (needs her follow and wifi; she reshares, reacts, phone reads a view count from `VIEWS`, the score, and whether it beats the saved best), keep (one slot, persists between loops, so post-wifi events like the open door and the kaiju can be posted next loop) or delete. Sending a clip also unlocks her "do a video with me". Purely for fun so far; not tied into the story.
- Timing: hum at minute 5, loop ends at minute 14, two minutes between someone leaving by the rear door and the kaiju.
- Confirmation: a command that matches an expected form word-for-word (`EXACT`, `exactCmd`: canonical verbs, proper names only, no mishearing repairs, nothing left over) runs at once. Anything else is repeated back for yes/no; unparseable input gets "that doesn't make sense to me". "Confirmations off" still disables asking entirely.
- Conversation mode: "talk to X" opens it; free speech goes to that person; anything else ends it.
- Names: the marshal uses names with rotating epithets until he has spoken to someone.
- Opening look: layout sentence, the bachelorette party (Megan, Tess, plus Priya, Carmen, Lauren, Harper), Chase, Alice, Tiny, Rook, Dana, Kenzie, Felix, the cart. Minor passengers (first class, consultants, Walt and June, barefoot man, clapper) are only described from their own row.
- The idol is a small green glowing figure with teeth, in **Kenzie's pink roller bag** in the bin over row 20. Kenzie (row 22) took it from a cave shrine on an island, and also took a chiming pendant from a statue of an old woman. The pendant is meant to be an immunity charm she is oblivious to; **it has no game effect yet**. The old woman on the island exists only in Kenzie's lines.
- Theft sequence (about nine seconds): bin latch, zipper, idol revealed (cabin sees it), stashed in the host's own bag (Rook: leather briefcase with two latches). Kenzie narrates to her stream and complains afterwards.
- Topics: "idol" is separate from "bag". Rook's people are baffled by "idol" until the cabin has seen it.
- Phone (Halcyon One): "take out my phone" lists Messages, Calls, Halo (snarky assistant) and Mega Scroller (photo feed; working name). Numbers are collected by asking in person and persist across loops. Texts and calls reach anyone in the cabin while wifi is up; wifi drops at alarm 3 and when a door opens. The clock keeps running.
- Internal ids differ from spoken names: `perrin` = Felix, `marisol` = Sofia, `brooke` = Megan, `film` = Kenzie, `hal` = Halo.

## Open items
- Placeholder stock voices: Tess, Megan, consultants, Walt, June, Kenzie, first class, generic passengers, Halo. Placeholder synthesized sounds: zipper, briefcase latches, message blip, ring.
- Nothing the player does in the two minutes after an exit changes the outcome yet.
- Left/right stereo not confirmed on headphones; none heard through the car's USB connection.
- Whether to thin overheard chatter from the minor groups.
- Final name for the photo app.
- Longer term: native iPhone app (head tracking, AirPods stereo with built-in mic, speech vocabulary hints) once John has a Mac.
