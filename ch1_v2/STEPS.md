# ch1_v2 — steps for Claude Code (Dreamina CLI)

> **History.** These steps made film v4 (720p, with the girl and AI voices) on December 23 and 24, 2026. For the current film see `README.md`; for a new chapter see `../docs/technical-guide.md`, Part 14. Don't upload photos of real people, even where a step below says so.

Read first: `../AGENTS.md` (rules, CLI workflow, costs, editing notes), `README.md`, `cast.json`, `shots.csv`, and the Dreamina CLI skill `~/.agents/skills/dreamina-canvas-cli/SKILL.md`. Use the skill's exact commands and flags; don't guess.

Do one step at a time. At the end of each step, stop and report: files made, credits before/after, anything that looks wrong. Wait for the user's go-ahead before the next step and before anything that costs credits.

## Step 1 — Canvas and source photos (no cost)
1. Check sign-in. If signed out, show the user the login command from the skill; they run it themselves.
2. Note the credit balance in `runlog.md` (add a "v2" section).
3. Create a new canvas named "CCANB Ch1 v2 溯源" (ask the user first if they'd rather reuse "CCANB Ch1 Trial").
4. Upload `cast/grandpa_source.jpg` (the actor) and `cast/alice_source.png` (AI placeholder for Alice) as image nodes. If the Grandpa photo is refused for size, upload `cast/grandpa_source_up.png` (same photo, 3× upscale) instead.
5. Write the node ids into `cast.json` → `GRANDPA.source_node`, `ALICE.source_node`. Leave `ref_node` empty for now.
6. If Dreamina refuses the actor's photo for moderation or real-person reasons, stop and report. Don't crop, stylize, edit or reword to get past it.

## Step 2 — Character looks (Test 0, ≈ 32 credits)
1. For each slot, Seedream 5.5 image-to-image from its `source_node` with that slot's `look_prompt` from `cast.json`. 2 takes each, 1.5K, portrait ratio (3:4) if the image command offers one, else 16:9.
2. Quote the cost live first and wait for a yes (or save them as website drafts if the user prefers to generate there).
3. Download to `looks/` as `GRANDPA_look_seedream5.5_t1.png`, `…_t2.png`, `ALICE_look_…`. Make one side-by-side sheet per slot (source + takes) so the user can choose.
4. Check: Grandpa is still clearly the actor (face, glasses, age) and Alice is still the same girl.
5. After the user picks: copy the pick to `cast/grandpa_look.png` / `cast/alice_look.png`, put the chosen image's node id in `ref_node`, run `python3 build_prompts.py --nodes`.

## Step 3 — Two test shots (Test 2)
1. S05 (Alice speaks) and S19 (Grandpa speaks, the longest line), 1 take each, Seedance 2.5, 720p, 16:9, `--duration` = `gen_s`, prompt from `prompts.json`, `--ref node:<ref_node>` for each character in the shot's `cast` column.
2. Save them as website drafts (no `--run`), as in AGENTS.md "Costs and how generation is done". The user generates on the website and checks the Generate button first: if it shows a credit cost instead of free, the user decides.
3. Download to `clips/` as `<shot>_seedance2.5_t1.mp4`, make contact sheets, check duration vs `gen_s`, face match, lip-sync and voice.
4. If the video model refuses the actor's face, stop and report (fallback decided 2026-11-27: AI elder look + his own recorded voice; the user decides).
5. Once the user approves the voices, cut `cast/voice_grandpa.wav` (8–10 s of clean speech from S19) and `cast/voice_alice.wav` (from S05). Use them as audio references only if later shots drift, as in AGENTS.md "Voice".

## Step 4 — The rest, scene by scene
1. Batches: Scene 1 = S01–S04, S06; Scene 2 = S07–S11; Scene 3 = S12–S16; Scene 4 = S18, S20–S22; Transition = S23. S17, S21B (real Cave 38 photos from `locations/`, slow push-in) and S24 are made in the edit, not generated. S16 is generated with Grandpa's whole line; only "Of course!" is on camera.
2. Before each batch, list shots × seconds and the cost if it isn't free; wait for a yes. 1 take each; re-rolls only when the user asks.
3. Grandpa's narration (VO rows in `shots.csv`): first check whether the CLI skill offers text-to-speech or audio generation. If it does, propose making the narration as audio in one voice matching S19, and keep the VO clips silent. If not, rebuild with `python3 build_prompts.py --nodes --vo-in-clip` so the VO clips speak the narration off-screen; in the edit, lift that audio onto one narration track.
4. Log every job in `runlog.md`.

## Step 5 — Rough cut
1. `make_reel_v2.py <out>` builds the whole cut from its segment table (in-points, dialogue sources, fixes, timed Chinese subtitles, character forms, murals, title). Text is drawn by `render_text.js` (macOS, no Pillow). Narration: put `narration/<shot>.wav` (S02 S03 S06 S07 S08 S10 S21 S21B) in place and rebuild; it is mixed in automatically. Early forms are in `glyphs/`; Yi must approve them.
2. Measure speech before cutting dialogue clips (AGENTS.md "Editing").
3. Full-length cut first: `cuts/ch1_v2_full_v3.mp4` (2:46, 720p, 24 fps). The 2:00 mark does not apply for now (user, 2026-12-24); the user decides what to trim after watching it. `GP` in the builder sets Grandpa's speaking pace.
4. Last film made this way: `cuts/ch1_v2_film_v4.mp4` (2:24). The current film is `cuts/ch1_v2_stage_v5.mp4`, built by `make_film_1080p.py`. The builder now works on one timeline: pictures in `SEG`, voices in `VOICE`, subtitles in `subtitles.json` (timed to the recordings), temporary score in `score()` + `score_bed.c`. Rule: dissolve between places, clean cut inside a conversation. `--no-score` builds it without the music, ready for real music.

## Budget
- Looks: 4 images × 8 = 32 credits.
- Video: 22 shots, 148 s generated. Free if 720p is still unlimited on the website; otherwise 38 credits/s with or without references, so ≈ 5,620 credits for one take of everything (measured 2026-12-23).
