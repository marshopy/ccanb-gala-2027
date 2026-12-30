# CCANB Spring Festival Gala 2027: AI films for Chapters 1 to 4

This is the instruction file for any coding agent (Codex, Claude Code, …). `CLAUDE.md` just points here.

## Current work
- **Chapter 1 《溯源》** is in `ch1_v2/`. The current film is `ch1_v2/cuts/ch1_v2_stage_v5.mp4` (1080p, 144 s), built by `ch1_v2/make_film_1080p.py`. Read `ch1_v2/README.md` first. What is left: real voices and Chinese subtitles in January 2027 (`docs/ch1-plan.md`).
- **Chapters 2, 3 and 4** have still pictures (2026-12-25), in `ch2/`, `ch3/` and `ch4/`. The user approved all eleven recommended pictures on 2026-12-25; they and the video plan are in `docs/ch2-4-stills-review.md`. Only test clips exist (`ch2/clips/`, `ch4/clips/`); no final video yet. The Dreamina plan ended on 2026-12-27, and clips made without a plan carry a "Dreamina AI" mark.
- The girl's name is **Cindy** (Alice in the Word scripts and in older files). She is a real actor live on stage and is never on screen.
- **Grandpa in Chapter 1** is an AI character on screen, described in words only. His portrait is `ch1_v2/cast/grandpa_look.png` (`GRANDPA_look2_gptimage2.6_t1`, picked by the user 2026-12-25).
- **Grandpa in Chapter 4** is the same AI Grandpa, also only on the screen, not live (user, 2026-12-25). Plan in `docs/ch2-4-stills-review.md`.
- The venue is the same as in 2026: normal widescreen, 16:9 (user, 2026-12-25).
- Model for video: **Seedance 2.6 Flash, 1080p, 16:9**, 40 credits a second (user's choice, 2026-12-25). For calm backgrounds that start from a finished still, Seedance 1.0 Fast (9 credits a second, 5 or 10 s) passed a first test; see `docs/ch2-4-stills-review.md`. Stills: Seedream 5.5, 1.5K, 8 credits each.
- Communication is in English. Subtitles are in Chinese only. The Word files are the final scripts.
- Keep every script in the chapter's `scripts/` folder.
- `docs/setup-guide.md` is for people with little technical background (user, 2026-12-25): basic tools only, plain words, every step explained. Put anything that needs the command line, GitHub or an AI assistant in `docs/technical-guide.md`.

## Real people
- **No photo of a real person goes to Dreamina, GitHub or OneDrive.** The photos in `ch1_v2/cast/grandpa_source*` stay on the project owner's Mac.
- School photos for Chapter 3: permission has been given (user, 2026-12-25). They go into `ch3/photos/`, are edited only on the Mac, and that folder is never copied to GitHub, OneDrive or Dreamina.
- If Dreamina refuses a face, stop and report. Don't crop, stylize, edit or reword to get around it.

## Where files live
| Where | What |
|---|---|
| GitHub (**public** since 2026-12-25, user's choice), `ccanb-gala-2027` | Scripts, shot lists, prompts, IDs, `runlog.md` and the guides |
| OneDrive, `SpringFestival/2027/AI_Film_Files/` | Clips, pictures and sound, in folders with the same names as here |
| OneDrive, `SpringFestival/2027/Scripts/` | The four Word scripts (master copies) |
| OneDrive, `SpringFestival/2027/Videos/` | Finished films |
| The project owner's Mac only | Photos of real people, older films, media from the November trial |

- To work on a computer: clone the repository, then copy the OneDrive chapter folder over the same folder here. Don't build films inside OneDrive.
- The repository is public: check every change for private details (names of real people who haven't agreed, contact details, OneDrive links) before uploading it.
- After each session: copy new media to OneDrive, then commit the text changes. Commit or push only when the user asks.
- A Mac treats `Scripts` and `scripts` as the same name. Never put a folder called `Scripts` inside a chapter folder, and never put one called `scripts` at the top level.

## Before anything
1. Read the Dreamina CLI skill first: `~/.agents/skills/dreamina-canvas-cli/SKILL.md` and whatever it points to. Use its exact commands and flags. Don't guess.
2. Sign-in is done by the user, not by you. Show them the login command from the skill (`dreamina-canvas auth login`); they run it themselves (Claude Code: type `!` then the command; otherwise in their own terminal) and approve the code in their browser. Never ask for, print or store passwords or tokens.
3. Check `ffmpeg -version` and `python3 -c "import PIL"`. If missing, ask before installing.
4. Each person works in **their own Dreamina account**. The CLI only sees the signed-in user's canvases, so another user cannot open the original canvas below; make your own canvas and upload the approved pictures to it (`docs/technical-guide.md`, Part 7).

## Hard rules
- 1080p, 16:9 (user, 2026-12-24: "1080p is needed"); never above 1080p.
- Before every generation batch, say what you will generate (shots × takes × seconds, model, resolution), the cost (live `node quote` + the rates below), and wait for the user's yes. Website runs: say what drafts you saved and let the user generate.
- No automatic retry loops. Make exactly the number of takes a step says; re-rolls only when the user asks.
- If Dreamina's moderation rejects a job, report it. Don't reword to get around it.
- Start requests at least 50 seconds apart, or send several stills together in one run. Dreamina refuses a second request that follows too closely (nothing is charged).
- Log every job in `runlog.md`: time, step, shot, model, duration, resolution, node/submit id, status, credits before/after, output file.
- Name downloads `<shot>_<model>_t<take>.mp4` / `.png` inside the step's folder. Never overwrite a take.
- Stop at the end of each step and report: files made, credits used, anything that looks wrong.

## History: the November 2026 trial
The sections marked "trial" describe the first test. Its files are finished with. Keep them for reference only.
- CCANB gala, theme "Heritage Across Generations · 传承". The trial was a ~2:07 AI short drama: a Chinese-Canadian grandfather and his 10-year-old granddaughter in a New Brunswick living room at dusk, talking about where the family comes from. 34 shots, listed in `shots.csv`.
- It was a **full-AI trial**: AI-original characters and AI voices, made with Dreamina (`dreamina-canvas` CLI + the Dreamina website: Seedance 2.5 video, Seedream images). Nothing real-person here.
- The plan and scripts live in claude.ai docs that the user reviews in another chat. This file is the working copy for the terminal. The user may bring decisions back from that chat; follow them.

## Trial: costs and how generation was done (decided 2026-11-27; the website is no longer free)
- **CLI runs cost credits** (no unlimited benefit through the CLI). Measured: Seedance 2.5 720p text-only = 35 credits / 4 s; **with reference images ≈ 37 credits/s** (4 s = 148, 5 s = 185); Seedance 2.5 Flash ≈ 24/s; Seedream 5.5 image (1.5K) = 8.
- **Website runs are free** (unlimited 720p on the user's plan). So video is generated on the website:
  1. The agent saves the draft with the CLI: `dreamina-canvas node create video --mode m2v --model seedance_2.5 --ratio 16:9 --resolution 720p --duration <gen_s> --count 1 --title <shot>_seedance2.5_t<take> --prompt "…" --ref node:<character> --ref node:<room>` (no `--run`).
  2. The user opens the canvas on the website, checks the Generate button shows free, and generates.
  3. The agent finds the result with `node find --type video --name <shot>_` + `node show`, downloads with `resource download <resourceId> -o <folder>/<title>.mp4`, and logs it (credits 0).
- Watermark: the user turned on watermark removal in account settings; outputs after that have no "AI" badge. Older files (S01 clip, `test0_looks/`) still have it — blur it (ffmpeg `delogo`) before reuse.

## Trial: state on 2026-11-29
- Canvas (original account): "CCANB Ch1 Trial", project `6af80958-582d-4175-8203-9156499a58df`.
  Reference nodes there: grandpa `node_5xznat54j9`, granddaughter `node_eb6dbptxj1`, room `node_5dpkjgtrj0`.
- Credits spent in total: 115 (Step 0 35, Test 0 mini 48, Test 1 mini 32). Everything after that was free on the website.
- Refs chosen: `refs/grandpa.png` (GrandpaAI t1 front close-up), `refs/granddaughter.png` (GranddaughterAI t1 front, half-body), `refs/room.png` (Room t2). Badge removed.
- Shots done (Seedance 2.5, 720p, 1 take each): S01–S09. User approved `test3_sample/sample_18s.mp4` (S01–S05) and `test2_single/S08_S09_pair.mp4` (voice matches).
- Latest full cut: `test3_sample/sample_S01-S09_v3.mp4` (38.1 s).
- Known issues: S05, S06, S07 characters look into the lens instead of at each other (continuity rule broken); S02 girl is barefoot. Re-rolls only if the user asks.
- Next: shots S10–S34, in batches the user approves.

## Trial: voice (decided 2026-11-27)
- No voice-sample generation (old Step 2 is dropped). The written voice description in every dialogue prompt keeps voices consistent:
  - Grandpa: replace "Speak in the voice from @VoiceGP with" by "Speak in a warm, slightly low voice of a Chinese-Canadian man in his seventies, gentle and unhurried, natural English with a light Mandarin accent, with".
  - Granddaughter: replace "Speak in the voice from @VoiceGD with" by "Speak in a bright, clear voice of a ten-year-old girl, native Canadian English, curious and lively, with".
  - Use these words exactly, every time. Prompts already used are in `test2_single/video_prompts.json`.
- Backup voice refs, cut from approved dialogue: `refs/voice_gp.wav` (S06 + S08, 9.25 s), `refs/voice_gd.wav` (S05 + S07, 8.3 s). Use them (upload to the canvas, attach as audio refs) **only** if later shots drift from S03–S09, and then keep them fixed for the rest of the project.

## Trial: editing
- `make_reel.py out.mp4 S01=path S03=path@0.9 S07=path@1.4:3.65 …` builds a 1280×720 reel with bilingual subtitles (PingFang SC; the font path is macOS-specific). Stills get a slow push-in; clips are cut from `@start` for `cut_s` (or `:length` to override). This ffmpeg has no text filters, so subtitles are rendered with Pillow.
- Seedance puts 1–2.5 s of silence before dialogue. Never cut dialogue clips from 0: measure the speech first (RMS per 0.1 s of the audio) and place the cut around it. Cuts used so far: S03@0.9, S04@1.65, S05@1.9, S06@1.75, S07@1.4:3.65, S08@1.2:5.8, S09@0.9.
- Make a contact sheet (start/middle/end frames) for each new clip and check duration vs `gen_s`, face drift and gaze direction.

## Trial: keyframes and reference mapping
- In CLI prompts, `@GrandpaAI` / `@GranddaughterAI` / `@Room` become `{{node:<ref node id>}}`, and the same nodes are passed with `--ref node:<id>`.
- Keyframe rule (for storyboard stills) is in `prompts.md`.

## Trial: characters and continuity
- GrandpaAI: early 70s, short neat silver hair, clean-shaven, dark-brown wool cardigan over a cream shirt. Sits LEFT on the bench; in close-ups looks screen-right.
- GranddaughterAI: about 10, shoulder-length black hair with bangs, cream knit sweater, red knitted scarf. Sits RIGHT; looks screen-left.
- Room: dusk, wooden bench, small red paper lantern, big window with snowy trees and a distant river, warm amber lamp on the left.
- One speaker per shot. Same reference images in every shot.

## Trial: files
- `shots.csv`: 34 shots: shot, kind (BR = B-roll, DLG = dialogue, VO = voice-over, TOG = both together), speaker (GP/GD), cut_s (length in the edit), gen_s (length to generate), en, zh, frame.
- `prompts.md`: reference prompts (characters, room, voice samples), keyframe rule, B-roll prompts, all 31 full-AI shot prompts. `@Tree` = a frame from the S34 clip.
- `runlog.md`: every job so far. `make_reel.py`: reel builder.
- Folders: `refs/`, `step0_credit/`, `test0_looks/`, `test1_storyboard/`, `test2_single/`, `test3_sample/`, `voice/` (unused).

## Trial: original plan
- Step 0 credit check → done. Step 1 looks → done (2 variants, not 4). Step 2 voice samples → dropped. Step 3 animatic → mini version only (`test1_storyboard/mini_animatic.mp4`, S01–S05). Step 4 single-shot test → done on Seedance 2.5 only (no Flash takes). Step 5 18 s sample → done and approved.
- Full animatic (all 34 keyframes) and Flash comparison were not run; ask the user before doing either.
