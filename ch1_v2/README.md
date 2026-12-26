# Chapter 1 《溯源》 v2 — fully video version of Yi's script (2026-12-21)

Final script (confirmed by the user 2026-12-23): OneDrive, `SpringFestival/2027/Scripts/CCANB_Chapter_1_Drama.docx`. The shot list was rewritten that day to match it word for word; the earlier list is in `archive/`.

Yi's new script replaces "Two Rivers, One Family". The old trial (living room, S01–S34) stays in the parent folder untouched; nothing here reuses its shots.

**What changed on 2026-12-24:** the girl is live on stage, Grandpa is a new AI character, the film is 1080p, and real voices and Chinese subtitles are added in January 2027. The current film is `cuts/ch1_v2_stage_v5.mp4`. The next section describes film v4, which it grew from.

## What film v4 was
- A ~2:00 film of the whole opening drama: water drop → Alice with her red lantern → drums and rivers → Grandpa and the Chinese characters → Tianshan and the Kizil Caves → title card, ending on rising drums that hand over to the live 《山河击鼓》.
- Dialogue in English (Yi's English script), Chinese-only subtitles added in the edit (script and user, 2026-12-23). English lines and Chinese subtitles are both Yi's wording, unchanged.
- Chinese characters (S12, S17): the early and modern forms of 山, 水, 日, 月 are drawn in the edit, not by the video model, which cannot be trusted to write real characters. Yi's script asks for historically informed forms, so have Yi check them.
- Backgrounds follow the script's set (pillars, rocks, white silk, drums) and real places: Qiankun Bend (S08, and at night in S12), Kuimen (S09, and in red-gold-blue light in S23), southern Tianshan (S18–S20), Kizil Caves (S21, S22), Kizil Cave 38 murals from real photos (S21B, made in the edit). Photos and credits in `locations/`; wording in `cast.json` (WORLD, TIANSHAN, KIZIL).
- The B-roll shots (S01, S02, S06, S07, S08, S09, S12, S21, S23) contain no people, so they work as projections behind live actors.

## Cast
- **Grandpa** is an AI character described in words only (`cast.json`; the wording of the portrait is in `scripts/dreamina/save_drafts.py`). Portrait: `cast/grandpa_look.png`. His look is meant to be close to the actor; no photo is uploaded.
- **Cindy** (Alice in older files) is a real actor live on stage, so no picture of the girl is needed. The `ALICE` pictures are the AI girl of film v4.
- **Voices** are recorded for real in January 2027. The AI voices were used only up to film v4.

## Files
Scripts, lists and notes come from GitHub. `clips/`, `edit_test/clean/`, `audio/`, `looks/`, `locations/`, `cast/`, `compare/` and `narration/` come from OneDrive (`SpringFestival/2027/AI_Film_Files/ch1_v2/`), except `glyphs/` and the two `credits.csv` files, which are in GitHub. Finished films are in OneDrive under `2027/Videos/`.
- `shots_source.py` → `shots.csv` (25 shots, 22 of them generated: scene, kind, speaker, cut_s, gen_s, cast, en, zh, frame, prompt).
- `build_prompts.py` → `prompts.json` (`--nodes` for CLI node ids).
- `make_film_1080p.py` → the current film, `cuts/ch1_v2_stage_v5.mp4` (2026-12-25): 1080p, new Grandpa in every shot, all nine landscapes made again in true 1080p, no girl, no voices, no subtitles, sound of film v4. Still enlarged from 720p: only the stage scenes S03, S10, S18. Older: `stage_v4` (S01, S02, S06, S12 still old), `stage_v3` (old landscapes), `stage_v2` (old Grandpa). Uses `render_text.js`, `edit_test/clean/` and `audio/film_v4_music_effects.wav`.
- `make_reel_v2.py` + `score_bed.c` + `render_text.js` → film v4 (720p, with the girl, AI voices and subtitles).
- `scripts/remove_girl/`: `run_all.sh <new folder>` rebuilds the four clips without the girl (S03, S10, S18, S22).
- `scripts/colour/fix_robe.sh`: turns Grandpa's robe from plum back to indigo in the walking-away shot (S22).
- `scripts/sound/make_music_effects.py <out.wav>`: the v4 sound without voices.
- `scripts/review/`: `review_film.sh <film>` checks a finished film; `find_speech.py` lists spoken words in a sound file; `clip_motion.py` compares two test clips.
- `scripts/dreamina/`: price checks, drafts, runs and downloads. `run_shots.py` and `run_jobs.py` spend credits: ask the user first. The other scripts are free, except `make_stills_ch2_4.py run`, which made the look options for Chapters 2 to 4. All of them use the original canvas; `run_shots.py` uses yours if you set `DREAMINA_CANVAS`. Start requests at least 50 seconds apart, or Dreamina refuses the second one.
- `scripts/review/look_options.py`: the choice sheets for Chapters 2 to 4, with stage previews. `fix_stills.py`: small repairs to four of those pictures.

## Model comparison: Seedance 2.5 and 2.6 Flash (2026-12-25)
Same prompt, same two pictures (portrait + empty stage), 7 s, 1080p, 16:9, m2v mode, one take each. Files: `compare/walkin_seedance2.5_vs_2.6flash/`. Scripts: `scripts/dreamina/save_walkin_test.py`, `run_shots.py`; `scripts/review/compare_faces.py`, `true_1080p.py`.

| | Seedance 2.5 | Seedance 2.6 Flash |
|---|---|---|
| Credits per second at 1080p | 76 | 40 |
| Credits with an old video as input | 152 | 72 |
| Face against the portrait | very close | very close |
| True 1080p detail (enlarged 720p = 30-33%) | 38% | 40% |
| Mouth closed as asked | yes | yes |
| Followed the staging | walks past the pillar and stops in front of it, hands folded, turns to the front; head touches the top edge for the first 2 s | stops at the pillar and covers it, arms down, keeps looking up; face a little larger, darker during the walk |

Seedance 2.6 (not Flash) costs 130 a second at 1080p. One take each, so small differences may be chance. The user chose 2.6 Flash.

Learned from the other four shots (2.6 Flash): use one place per shot. With two places as references (stage + Kizil cliff) the stage melted into the cliff, and with a reference picture of him on the dark stage the mountains faded out at the end. One portrait plus one picture of him in costume kept his face and robe the same in every shot.

## Rules carried over from AGENTS.md
- 1080p 16:9 (since 2026-12-24); say the cost and wait for a yes before each generation batch; no retry loops; log every job in `runlog.md`.
- No photos of real people go to Dreamina, GitHub or OneDrive. If Dreamina rejects something, report it and don't reword around it.
