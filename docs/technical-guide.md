# Technical guide: command line, AI assistant and GitHub

**Project:** CCANB Spring Festival Gala 2027, with Chapter 1 《溯源》 as the worked example
**Updated:** December 25, 2026

> **Most people don't need this file.** The [setup guide](setup-guide.md) covers everything with a web browser and one free program. This guide is for people who want to work with the Dreamina command line, Claude Code, GitHub and the helper scripts, and for AI assistants that work on the project.

Take it one step at a time. Each step ends with a **"You should see"** note. If you see something different, stop and look at [Part 11, When something goes wrong](#part-11-when-something-goes-wrong).

---

## Contents

1. [How the pieces fit together](#part-1-how-the-pieces-fit-together)
2. [What you need before you start](#part-2-what-you-need-before-you-start)
3. [Install the tools](#part-3-install-the-tools)
4. [Get the project folder](#part-4-get-the-project-folder)
5. [Sign in to Dreamina](#part-5-sign-in-to-dreamina)
6. [First test: rebuild the film without spending anything](#part-6-first-test-rebuild-the-film-without-spending-anything)
7. [Set up your own Dreamina canvas](#part-7-set-up-your-own-dreamina-canvas)
8. [Create your first shot](#part-8-create-your-first-shot)
9. [The voices](#part-9-the-voices)
10. [Put new shots into the film and make changes](#part-10-put-new-shots-into-the-film-and-make-changes)
11. [When something goes wrong](#part-11-when-something-goes-wrong)
12. [Rules to follow on this project](#part-12-rules-to-follow-on-this-project)
13. [Reference: all the shots and what they cost](#part-13-reference-all-the-shots-and-what-they-cost)
14. [Start a new chapter](#part-14-start-a-new-chapter)

**If you only want to edit the film** (timing, order, music, voices, subtitles), do Parts 1 to 4, then Part 6, then Part 10. You don't need a Dreamina account for that.

**If you want to create new shots**, do every part in order.

**If you want to start another chapter**, do Parts 1 to 8, then Part 14.

---

## Part 1. How the pieces fit together

The film is made in two stages.

**Stage 1: Dreamina creates the raw material.** Dreamina is an online AI service. You give it a written description and some reference pictures, and it returns a short video clip, a picture, or a voice recording. This stage uses *credits*, which are Dreamina's form of payment.

**Stage 2: Your own computer puts the film together.** A script in the project folder takes all the clips, Chinese characters, music and sound, and builds one finished video. Real voices and subtitles are added the same way in January 2027. This stage is free, and you can repeat it as often as you like.

These are the tools involved:

| Tool | What it does | Where it runs |
|---|---|---|
| **Dreamina website** | Shows your clips and pictures on a board called a *canvas* | Web browser |
| **Dreamina CLI** (`dreamina-canvas`) | Lets your computer talk to Dreamina by typed commands | Your computer |
| **Claude Code** | An AI assistant that reads the project's instructions and runs the commands for you | Your computer |
| **GitHub** (`gh`) | Keeps the scripts and guides, with their history | Online and your computer |
| **OneDrive** | Keeps the clips, pictures, sound and finished films | Online and your computer |
| **ffmpeg** | Cuts, joins and mixes video and sound | Your computer |
| **Python** and **uv** | Run the scripts that build and check the film | Your computer |

A few words that come up often:

- **Terminal:** the Mac app where you type or paste commands.
- **Repository:** the project's folder on GitHub. Copying it to your computer is called *cloning*.
- **Canvas:** your project board on Dreamina.
- **Node:** one item on the canvas, such as one picture or one video clip. Each node has an ID that looks like `node_1z6rqh97x2`.
- **Draft:** a node that has been written and saved but not created yet. Saving a draft is free.
- **Quote:** the price Dreamina gives for a draft before you create it.
- **Take:** one attempt at a shot. The first attempt is `t1`, the second is `t2`, and so on.

---

## Part 2. What you need before you start

**A Mac.** The film was built on a Mac with an Apple chip, running macOS 27. The final build uses the Mac's own Chinese fonts and text drawing, so it will not run on Windows or Linux. Creating clips with Dreamina does work on Windows and Linux; only the final assembly needs a Mac.

**Free disk space.** The scripts from GitHub are tiny (about half a megabyte). The Chapter 1 media from OneDrive is about 1.1 GB. Keep at least 5 GB free so there is room for the tools and new versions of the film.

**Access to the project.** There are two halves, and you need both:

| Half | What it holds | What to ask the project owner for |
|---|---|---|
| **GitHub** | Scripts, shot lists, prompts and these guides | Nothing. The repository `ccanb-gala-2027` is public. To upload changes, you need a free GitHub account and an invitation |
| **OneDrive** | Video clips, pictures, sound, the Word scripts and the finished films | Access to the shared folder `SpringFestival/2027` |

**A Dreamina account with credits**, if you want to create new material. Sign up at [dreamina.capcut.com](https://dreamina.capcut.com). Check there which plans are available in your region and how many credits each one includes. For planning:

- One second of 1080p video with **Seedance 2.6 Flash** cost **40 credits**.
- One still picture with **Seedream 5.5** cost **8 credits**.
- Creating every current Chapter 1 shot once would cost about **4,400 credits**.
- Allow extra for second attempts and changes of plan. Chapter 1 used 12,109 credits in total, because it was first made at 720p and most of it was then made again in 1080p.

**A Claude account that includes Claude Code** (Pro, Max, Ultra, Team, Enterprise or Console). The free Claude plan does not include it. You can also use Codex, because the project's instructions work with both.

> **About photos of real people.** The shared files contain none. Please keep it that way: never add a photo of a real person to GitHub, OneDrive or Dreamina.

---

## Part 3. Install the tools

### Step 3.1: Open Terminal

1. Press **Command + Space**. A search box appears.
2. Type `Terminal` and press **Return**.
3. A window opens with a line of text ending in `%`. That is where you paste commands.

To run a command from this guide, copy it, click in the Terminal window, paste with **Command + V**, and press **Return**. Wait until the line ending in `%` comes back before you paste the next one.

If Terminal asks for your password, it means your Mac login password. Nothing appears on screen while you type it. That is normal. Type it and press **Return**.

### Step 3.2: Install Apple's command line tools

These include Python, Git and a small compiler that the older film's music generator needs.

```bash
xcode-select --install
```

A window pops up. Click **Install**, accept the terms, and wait for it to finish.

**You should see:** a message that the software was installed. If you see "command line tools are already installed", that's fine too. Carry on.

### Step 3.3: Install Homebrew

Homebrew is a free tool that installs other tools. First check whether you already have it:

```bash
brew --version
```

If you see a version number, go to Step 3.4. If you see `command not found`, install it:

1. Go to [brew.sh](https://brew.sh).
2. Copy the install command shown near the top of that page.
3. Paste it into Terminal and press **Return**.
4. When it finishes, it prints a section called **Next steps** with two or three commands. Copy and run those as well. Without them, your Mac won't find Homebrew.
5. Close Terminal and open it again.

**You should see:** a version number when you run `brew --version`.

### Step 3.4: Install ffmpeg

```bash
brew install ffmpeg
```

Then check it:

```bash
ffmpeg -version
```

**You should see:** a first line that starts with `ffmpeg version`. This film was built with version 9.1.

### Step 3.5: Check Python

```bash
python3 --version
```

**You should see:** `Python 3.9` or any higher number. You don't need to install any extra Python packages for building the film.

### Step 3.6: Install Claude Code

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

The installer shows no progress while it downloads, so give it time. When it finishes, close Terminal, open it again, and check:

```bash
claude --version
```

**You should see:** a version number followed by `(Claude Code)`.

You will sign in to Claude the first time you start it, in Step 4.4.

### Step 3.7: Install the Dreamina command line tool

This is the official installer from Dreamina's own website:

```bash
curl -fsSL https://dreamina.capcut.com/canvas-cli/install.sh | bash
```

It installs two things:

- the `dreamina-canvas` program, in the folder `~/.local/bin`
- a *Skill*, which is a set of instructions that teaches an AI assistant how to use Dreamina, in the folder `~/.agents/skills`

(The `~` symbol means your home folder.)

Close Terminal, open it again, and check:

```bash
dreamina-canvas --version
```

**You should see:** a version number, possibly inside a long block of text that contains `"version":"1.4.0"`. This film was made with version 1.4.0. If you see `command not found`, go to [Part 11](#part-11-when-something-goes-wrong).

> On Windows, open PowerShell and use this instead: `irm https://dreamina.capcut.com/canvas-cli/install.ps1 | iex`

### Step 3.8: Let Claude Code find the Dreamina Skill

The installer puts the Skill in a shared folder. Codex should find it there. Claude Code looks in a different folder, so create a link between the two:

```bash
mkdir -p ~/.claude/skills
ln -s ~/.agents/skills/dreamina-canvas-cli ~/.claude/skills/dreamina-canvas-cli
```

If it says `File exists`, the link is already there and you can carry on.

Check it:

```bash
ls ~/.claude/skills/dreamina-canvas-cli
```

**You should see:** `SKILL.md` and `references`.

### Step 3.9: Install the GitHub tool and sign in

```bash
brew install gh
gh auth login
```

Choose **GitHub.com**, then **HTTPS**, then **Login with a web browser**. Copy the code it shows, press **Return**, and approve it in the browser.

**You should see:** `Logged in as` followed by your GitHub name.

### Step 3.10: Install uv

`uv` runs the scripts that remove a person from a shot and check picture quality. It fetches what they need by itself.

```bash
brew install uv
```

**You should see:** a version number when you run `uv --version`.

### Step 3.11: Check everything at once

Paste this whole block:

```bash
for tool in ffmpeg python3 clang claude dreamina-canvas gh uv; do
  if command -v $tool >/dev/null; then echo "OK       $tool"; else echo "MISSING  $tool"; fi
done
```

**You should see:** seven lines that all start with `OK`. If one says `MISSING`, go back to that tool's step.

---

## Part 4. Get the project folder

The scripts come from GitHub and the media comes from OneDrive. The folders have the same names in both places, so you put one on top of the other.

### Step 4.1: Get the scripts from GitHub

```bash
mkdir -p ~/workspaces
gh repo clone marshopy/ccanb-gala-2027 ~/workspaces/ccanb-gala-2027
```

**You should see:** a few lines that end with `done`. If you see `Could not resolve to a Repository`, check the spelling of the address.

### Step 4.2: Copy the media from OneDrive

1. In Finder, open the shared OneDrive folder `SpringFestival/2027/AI_Film_Files`.
2. Right-click the folder `ch1_v2` and choose **Always Keep on This Device**. Wait until the cloud icons are gone. This can take a while, because it is about 1.1 GB.
3. In Terminal, type `cd ` with a space after it, drag the `AI_Film_Files` folder from Finder into the Terminal window, and press **Return**.
4. Now copy the media over the scripts:

```bash
rsync -a --ignore-existing ch1_v2/ ~/workspaces/ccanb-gala-2027/ch1_v2/
```

This doesn't replace files that are already there.

**You should see:** nothing at all, and then the line ending in `%` comes back. Check the result:

```bash
ls ~/workspaces/ccanb-gala-2027/ch1_v2
```

The list should now include `clips`, `audio`, `looks` and `locations` as well as the scripts.

> **Work in this folder, not in OneDrive.** OneDrive can show a file's name while the file itself is still online, and then the film can't be built.

### Step 4.3: Know what is inside

| Inside `ch1_v2` | What it is | Comes from |
|---|---|---|
| `README.md` | Notes about Chapter 1. Read this first | GitHub |
| `make_film_1080p.py` | The script that builds the current film | GitHub |
| `scripts/` | Helper scripts: Dreamina, removing the girl, sound, colour, checking | GitHub |
| `shots.csv` | The shot list from the script: every line in English and Chinese | GitHub |
| `cast.json` | Descriptions of the characters and places | GitHub |
| `nodes.json`, `jobs.json` | Which Dreamina item belongs to which shot | GitHub |
| `glyphs/` | The ancient forms of 山, 水, 日 and 月 | GitHub |
| `clips/` | Every video clip Dreamina made, named by shot, model and take, such as `S08_seedance2.6flash_t1.mp4` | OneDrive |
| `edit_test/clean/` | The shots with the girl removed, and one with the robe colour corrected | OneDrive |
| `audio/` | The music and sound without voices | OneDrive |
| `cast/` | The AI Grandpa's portrait and older character pictures | OneDrive |
| `looks/` | Character tries, and the reference pictures for the landscapes (`REF_…`) | OneDrive |
| `locations/` | Photos of the real places with their credits, and the approved place pictures in `stills/` | OneDrive |
| `cuts/` | The films you build. It doesn't exist until you make it in Part 6 | your Mac |

`make_reel_v2.py`, `prompts.json`, `subtitles.json` and `narration/` belong to the older film v4, which had the girl on screen and AI voices.

In the main folder, `AGENTS.md` holds the project rules, and `runlog.md` is the diary of everything that was created and what it cost. `docs/` holds this guide and the Chapter 1 plan. In OneDrive, `ch2`, `ch3` and `ch4` hold the look options for the other chapters.

The finished films are in OneDrive, in `SpringFestival/2027/Videos`. The current one is `ch1_v2_stage_v5.mp4`.

### Step 4.4: Start Claude Code in the folder

```bash
cd ~/workspaces/ccanb-gala-2027
claude
```

The first command means "go into this folder". Always do this first, because Claude Code reads the project's rules from the folder it starts in.

The first time, a browser page opens and asks you to sign in to Claude. Do that and come back to Terminal. If it asks whether you trust this folder, say yes.

Now type this to Claude:

> Read AGENTS.md, ch1_v2/README.md and docs/ch1-plan.md, then tell me in plain language what this project is and what state it is in. Don't create anything.

**You should see:** a short summary of the film. That means Claude has read the project correctly.

To leave Claude Code, type `/exit`.

---

## Part 5. Sign in to Dreamina

Do this step yourself. Never give your Dreamina password to anyone, including an AI assistant.

1. In Terminal, outside Claude Code, run:

   ```bash
   dreamina-canvas auth login
   ```

2. Your browser opens a Dreamina page. If it doesn't, copy the link shown in Terminal into your browser.
3. Sign in with the Dreamina account that has your credits.
4. Check that you are in the right account, then approve the request.
5. Go back to Terminal and wait for it to confirm.

If you're already inside Claude Code, you can type `! dreamina-canvas auth login` instead. The `!` runs the command in the same window.

Check that it worked:

```bash
dreamina-canvas auth account
```

**You should see:** your account details, including `availableCredits`. Write that number down, so you can compare it after each job.

> **Check when your credits expire.** Credits can disappear when a plan ends. Look at the expiry date in your account on the website before you plan a large batch.

---

## Part 6. First test: rebuild the film without spending anything

This proves that your computer is set up correctly. It uses only the files in the folder. It doesn't contact Dreamina and costs nothing.

```bash
cd ~/workspaces/ccanb-gala-2027/ch1_v2
mkdir -p cuts
python3 make_film_1080p.py cuts/my_test.mp4
```

It took a little over three minutes on the Mac used for this film. An older Mac will take longer. Your fans may spin up, which is normal.

**You should see:** a list of times and shot names, and then a last line ending in `my_test.mp4  144.0 s`.

Watch the result:

```bash
open cuts/my_test.mp4
```

It should look and sound the same as `ch1_v2_stage_v5.mp4` in the OneDrive `Videos` folder. There are no voices and no subtitles yet. That is correct: they are added in January 2027. If it matches, your editing setup is complete.

**Good to know:** the script never overwrites a film. If you run it again with the same name, it stops and asks for a new one. Use a new name each time, such as `my_test_2.mp4`.

**If you only want to edit the film, skip to [Part 10](#part-10-put-new-shots-into-the-film-and-make-changes).**

---

## Part 7. Set up your own Dreamina canvas

Each Dreamina account can only see its own canvases, so you can't open the original one. You need a canvas of your own with the approved reference pictures on it. These pictures keep the faces and places the same from shot to shot.

If you are using the same Dreamina account that made the film, the original canvas "CCANB Ch1 v2 溯源" is already there and you can skip to Part 8.

### The easy way: ask Claude

Start Claude Code in the project folder and paste this:

> I'm using my own Dreamina account, so I need my own canvas. Please:
> 1. Create a new canvas called "CCANB Ch1" and give me its link and its project ID.
> 2. Upload these six approved pictures to it as image nodes: ch1_v2/cast/grandpa_look.png, and from ch1_v2/locations/stills the approved stills for the set (take 2), Kizil, Yellow River, Kuimen and Tianshan (take 1 each).
> 3. Keep a backup copy of ch1_v2/nodes.json and jobs.json, because they hold the original account's IDs.
> 4. Put my new node IDs into nodes.json, under the names that are already there.
>
> Uploading is free. Don't create any picture or video, and stop when you're done.

Claude will ask for permission before it runs commands. Read what it wants to do, then approve.

### By hand

If you would rather do it yourself, or want to understand what Claude is doing, follow the steps below.

> **How to read Dreamina's answers.** Dreamina often replies with a long block of text full of brackets and quotation marks. You only need one or two pieces of it. Near the start, `"ok":true` means the command worked. Then look for the name mentioned in the step, such as `"nodeId"`, and copy the value that follows it, without the quotation marks. In Terminal you can press **Command + F** to search for the name.

**1. Create the canvas and select it.**

```bash
dreamina-canvas canvas create "CCANB Ch1" --use
```

The answer includes a `projectId`, which is a long code with dashes, and a `webUrl`, which is the link to open the canvas in your browser. Keep both.

**2. Upload a picture.** Replace `YOUR_PROJECT_ID` with your own code:

```bash
cd ~/workspaces/ccanb-gala-2027/ch1_v2
dreamina-canvas resource upload --file cast/grandpa_look.png --name GRANDPA_look --project-id YOUR_PROJECT_ID
```

The answer includes a `resourceId`.

**3. Place the uploaded picture on the canvas.** Replace `YOUR_RESOURCE_ID`:

```bash
dreamina-canvas node create image --title GRANDPA_look --resource-id YOUR_RESOURCE_ID --import-kind local_upload
```

The answer includes a `nodeId`, such as `node_abc123`. This is the ID you need.

**4. Repeat steps 2 and 3 for the other pictures,** and write each node ID into `nodes.json` next to its name:

| Picture | Name in `nodes.json` |
|---|---|
| `cast/grandpa_look.png` | `GRANDPA_look2_gptimage2.6_t1` |
| `locations/stills/STILL_set_seedream5.5_t2.png` | `STILL_set_seedream5.5_t2` |
| `locations/stills/STILL_kizil_seedream5.5_t1.png` | `STILL_kizil_seedream5.5_t1` |
| `locations/stills/STILL_yellow_river_seedream5.5_t1.png` | `STILL_yellow_river_seedream5.5_t1` |
| `locations/stills/STILL_kuimen_seedream5.5_t1.png` | `STILL_kuimen_seedream5.5_t1` |
| `locations/stills/STILL_tianshan_seedream5.5_t1.png` | `STILL_tianshan_seedream5.5_t1` |

Some shots need another picture as well, from the `looks` folder. [Part 13](#part-13-reference-all-the-shots-and-what-they-cost) says which. Upload those only when you make that shot.

Open your canvas link in the browser. The six pictures should be there.

> **Why the original scripts don't work for you yet.** Most scripts in `ch1_v2/scripts/dreamina/` contain the original canvas ID, because they are the record of how Chapter 1 was made. `run_shots.py` can use your canvas. Run `export DREAMINA_CANVAS=YOUR_PROJECT_ID` in Terminal first.

---

## Part 8. Create your first shot

Start with one shot, and don't run a whole batch until you're happy with it. This example uses **S08**, the great bend of the Yellow River. It is 7 seconds long and cost 280 credits.

Every shot follows the same six steps:

1. Save a draft (free).
2. Ask for the price (free).
3. Decide whether to go ahead.
4. Create it (**this spends credits**).
5. Download it.
6. Check it and write it down.

### The easy way: ask Claude

> Prepare a new take of shot S08 as a draft on my canvas: Seedance 2.6 Flash, 1080p, 16:9, 7 seconds, starting from the Yellow River still, with the wording from ch1_v2/scripts/dreamina/save_landscapes.py. Show me the live price and my balance, then wait for my yes before creating it.

When Claude shows the price, reply `yes` only if you agree with it. Afterwards Claude downloads the clip, checks it, and records it in `runlog.md`.

You can also ask Claude to save the draft only. Then open your canvas in the browser, select the shot, look at the price on the **Generate** button, and click it yourself.

### By hand

**1. Save the draft.** Replace `YELLOW_RIVER_NODE` with your ID from Part 7:

```bash
cd ~/workspaces/ccanb-gala-2027/ch1_v2

PROMPT="High aerial shot. The camera glides forward slowly and evenly toward the great horseshoe bend of the Yellow River, brown with silt, flowing visibly around the terraced headland, with the dry, layered Loess Plateau to the horizon under hazy late-afternoon sun. The whole bend stays in view. Exactly the place in the first frame from beginning to end; the land keeps its shape. One continuous shot, no cut, no dissolve. Photorealistic, cinematic, natural fine detail, sharp from front to back. No people, no vehicles, no modern buildings, no music, no text."

dreamina-canvas node create video \
  --mode first_last_frame \
  --model seedance_2.6_flash \
  --ratio 16:9 \
  --resolution 1080p \
  --duration 7 \
  --count 1 \
  --title S08_seedance2.6flash_t2 \
  --prompt "$PROMPT" \
  --ref node:YELLOW_RIVER_NODE
```

What the main options mean:

- `--mode first_last_frame` means "start the video from this picture". Shots that only follow a picture's look, such as Grandpa's, use `--mode m2v` instead. Part 13 shows which mode each shot used.
- `--duration` is the length in seconds.
- `--ref` adds a reference picture. Add one line for each picture listed for that shot in Part 13.
- `--title` is the shot name, the model and the take number. S08 already has take 1 with this model, so the next is `t2`.

Copy the `nodeId` from the answer. Nothing has been spent yet.

**2. Ask for the price.**

```bash
dreamina-canvas node quote --node-id YOUR_NODE_ID
```

Look for `totalMaxCredits`. For this shot it was `280`. If the number is much higher than you expect, stop here.

**3. Approve that price.** Put the quoted number after `--credit-ceiling`:

```bash
dreamina-canvas node confirm --node-id YOUR_NODE_ID --credit-ceiling 280
```

The answer includes a `creditConfirmationToken`. It is a temporary approval code. Don't save it or share it.

**4. Create the shot.** This is the step that spends credits:

```bash
dreamina-canvas node run --node-id YOUR_NODE_ID --credit-token YOUR_TOKEN
```

Copy the `submitId` from the answer. It is your receipt. If anything interrupts you, this code lets you find the job again.

**5. Wait for it to finish.**

```bash
dreamina-canvas operation wait YOUR_SUBMIT_ID
```

If it stops waiting before the clip is ready, run the same command again. **Don't run the shot again**, or you may pay twice.

When it's done you'll see `succeeded` and a `resourceId`.

**6. Download the clip.**

```bash
dreamina-canvas resource download YOUR_RESOURCE_ID -o clips/S08_seedance2.6flash_t2.mp4
open clips/S08_seedance2.6flash_t2.mp4
```

### Check the clip before you make another

- Is it the right place, with nothing modern in it?
- Does the land keep its shape, or does something melt or jump?
- Are there any extra people or strange writing?
- If Grandpa is in it: is it the same face, hair, glasses and robe as in the portrait, and does his mouth stay closed? His voice is recorded later, so his lips must not move.

Then check your balance with `dreamina-canvas auth account`, add a line to `runlog.md` with the date, shot, length, cost and file name, and copy the new clip to the same folder in OneDrive.

### Then do the rest, one shot at a time

Create the shots one by one, at least 50 seconds apart, and check your balance after each. During this project, a discount ran out in the middle of a batch and it cost 1,292 credits instead of the 722 we had planned. Working one at a time prevents that.

---

## Part 9. The voices

**The show uses real voices.** They are recorded in January 2027 and added on the Mac, which costs no credits. The lines to record are listed in [ch1-plan.md](ch1-plan.md): 11 for Grandpa and 4 for Cindy.

How to record:

1. Use a quiet room and a phone, held about 20 cm away.
2. Record one line per file, two tries each.
3. Leave one second of silence before and after each line.
4. Name the files by person and line number, such as `grandpa_03.m4a`.
5. Give the files to Claude and say which line each one is.

Grandpa's mouth stays closed or can't be seen in the pictures, so any recording fits.

**If you ever need an AI voice** for a trial, Dreamina can copy the sound of a voice from a short sample. Use a voice sample only with that person's permission. Film v4 used 15 credits per line with the model Seed Audio. Listen to the whole result: one of ours arrived with about eight seconds of unwanted music before the voice.

---

## Part 10. Put new shots into the film and make changes

### Using a new take

The film doesn't pick up a new take by itself. The script `make_film_1080p.py` lists which clip to use for each shot, and exactly which seconds of it.

The safest way is to ask Claude:

> I made a new take of S08: ch1_v2/clips/S08_seedance2.6flash_t2.mp4. Use it in the film in place of the current take, keep the timing of the music, and build a new version. Check every cut around it before you tell me it's done.

### Changes that cost nothing

These need only a rebuild. Describe what you want in your own words, and give the time in the film:

| What you want | Example of what to say to Claude |
|---|---|
| Smooth a join | "The change at 1:37 feels sudden." |
| Shorten the film | "Suggest what to trim to reach two minutes, but keep room for every spoken line." |
| Change the order | "Show the river before the ice." |
| Change a colour | "Grandpa's robe looks purple at 1:50. Match it to the other shots." |
| Add real music | "Replace the temporary music with this file." |
| Add voices and subtitles (January) | "Here are the recordings. Place each line, re-time the pictures to fit, and add the Chinese subtitles as a separate layer." |

### Changes that need a new shot (and credits)

- a different face, costume, background or camera angle
- a shot that is longer than the clip we have

### Building a new version

Always use a new file name:

```bash
cd ~/workspaces/ccanb-gala-2027/ch1_v2
python3 make_film_1080p.py cuts/ch1_v2_stage_v6.mp4
open cuts/ch1_v2_stage_v6.mp4
```

To check a finished film for black or frozen parts, loudness and sudden jumps:

```bash
bash scripts/review/review_film.sh cuts/ch1_v2_stage_v6.mp4 my_review
```

### Sharing your changes

1. Copy new clips and pictures to the same folder in OneDrive, under `AI_Film_Files`.
2. Copy a finished film to OneDrive, in `SpringFestival/2027/Videos`.
3. Ask Claude: *"Commit my text changes on a new branch, push it, and open a pull request. Show me the list of files first."*

The list must contain no videos and no photos. The project's ignore list keeps them out, but look anyway. If you work with your own Dreamina account, leave out `nodes.json` and `jobs.json` for Chapter 1, because they hold the original account's IDs.

---

## Part 11. When something goes wrong

### Installing

**`command not found: dreamina-canvas` or `command not found: claude`**
Your Mac isn't looking in the folder where the program was installed. Run this, then close and reopen Terminal:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
```

**`command not found: brew` right after installing Homebrew**
You missed the "Next steps" commands at the end of the installation. Run the Homebrew installer again and follow its last few lines.

**The Dreamina installer fails**
Check that [dreamina.capcut.com](https://dreamina.capcut.com) opens in your browser. A work or school network may block it, so try your home network. Copy the current command again from [Dreamina's own guide](https://dreamina.capcut.com/resource/how-to-use-dreamina-cli). Avoid installers from any other website.

### Signing in

**The browser page says the request has expired**
Run `dreamina-canvas auth login` again and approve the new page.

**You're signed in to the wrong account**
Run `dreamina-canvas auth logout`, sign out on the website, and then sign in again.

### Creating shots

**"Input image copyright verification failed" (code 20110)**
Dreamina refused a picture. Stop there. Don't crop, redraw or edit the picture to get around it. This is a project rule. Photos of real people are not used at all; the film has an AI-made grandfather.

**"Price no longer matches the quote" (code 20075)**
The price changed after you asked for it. You were not charged. Ask for a new quote and decide again.

**A shot is refused right after another one (code 7)**
The two requests were too close together. You were not charged. Wait 50 seconds, check that the shot is still empty on your canvas, and send it again.

**It stops and asks for confirmation**
That is the safety check before spending credits. Nothing has been charged.

**The connection dropped after you started a shot**
Don't start it again. Use the `submitId` to check on it:

```bash
dreamina-canvas operation wait YOUR_SUBMIT_ID
```

If you've lost the ID, open your canvas in the browser and see whether the clip is there.

**"Node not found", or a shot has the wrong face**
Your `nodes.json` probably still has the original account's node IDs, or the script uses the original canvas. Go back to Part 7.

### Building the film

**`exists; pick a new version name`**
You already have a film with that name. Use a new one.

**`font not found`**
The big golden characters use the font Kaiti. Open the app **Font Book**, search for `Kaiti SC`, click **Download**, and build again.

**`No such file or directory`**
Either you're not in the `ch1_v2` folder, or some media is missing. Run `cd ~/workspaces/ccanb-gala-2027/ch1_v2` and try again. If it still fails, do Step 4.2 again and make sure that OneDrive has really downloaded the files.

**`clang: command not found`, or a message about developer tools**
Repeat Step 3.2.

**An ffmpeg error about an unknown filter or option**
Your ffmpeg may be too old. Run `brew upgrade ffmpeg`.

### If you're still stuck

Copy the full error message, start Claude Code in the project folder, and say:

> I was doing [the step] in the setup guide and got this message. Explain what it means and how to fix it. Don't spend any credits.

---

## Part 12. Rules to follow on this project

These come from `AGENTS.md`. Claude follows them automatically, and you should too when working by hand.

1. **See the price before you spend.** Get a live quote for every shot and agree to it first.
2. **1080p and 16:9.** Don't create anything larger.
3. **Never overwrite a take.** Give each new attempt the next number.
4. **Don't keep retrying automatically.** If a shot fails or looks wrong, stop and think about why.
5. **If Dreamina refuses something, stop and report it.** Don't reword or edit to get around the refusal.
6. **Photos of real people never go into GitHub, OneDrive or Dreamina.**
7. **Write every job down** in `runlog.md`.
8. **Never share passwords or sign-in codes**, and never save them in the project folder.
9. **Keep the script's words exactly as written.** The final scripts are the Word files in OneDrive, in `SpringFestival/2027/Scripts`.
10. **Mind the folder names.** A Mac treats `Scripts` and `scripts` as the same folder. Never copy the Word folder `Scripts` into a chapter folder, because it replaces the helper scripts there. This happened once.

---

## Part 13. Reference: all the shots and what they cost

These are the clips in the current Chapter 1 film. The prices are for one take in Seedance 2.6 Flash at 1080p, at the December 2026 rate of 40 credits per second. Always check the live quote, because prices can change.

The **References** column tells you which pictures to add with `--ref`. "Portrait" is `cast/grandpa_look.png`. Names that start with `REF_` are in `looks/`, and names that start with `STILL_` are in `locations/stills/`.

| Shot | What happens | Seconds | Credits | Mode | References |
|---|---|---|---|---|---|
| S01 | A drop of water falls in the dark | 4 | 160 | m2v | REF_cracked_earth |
| S02 | Rings of light become mountains | 8 | 320 | m2v | REF_silver_ring, REF_silver_mountains |
| S06 | Mountains glow with the drumbeat | 7 | 280 | m2v | REF_drum_mountains |
| S07 | Snow peaks and melting ice | 6 | 240 | m2v | REF_snow_peaks, REF_melting_ice |
| S08 | The Yellow River bend | 7 | 280 | first frame | STILL_yellow_river |
| S09 | The Yangtze gorge at dawn | 5 | 200 | first frame | STILL_kuimen |
| S12 | The river turns to gold at night | 6 | 240 | m2v | REF_golden_river, STILL_yellow_river |
| S21 | The Kizil Caves | 6 | 240 | first frame | STILL_kizil |
| S23 | Night flight through the gorge | 8 | 320 | m2v | STILL_kuimen, REF_final_flight |
| SET | The empty stage with stone pillars | 5 | 200 | first frame | STILL_set (take 2) |
| GRANDPA_walkin | Grandpa walks in and stops by the pillar | 7 | 280 | m2v | STILL_set (take 2), portrait |
| GRANDPA_lookup | He looks up at the golden characters | 12 | 480 | m2v | portrait, REF_grandpa_on_stage, STILL_set (take 2) |
| GRANDPA_smile | He smiles toward Cindy | 10 | 400 | m2v | portrait, REF_grandpa_on_stage, STILL_set (take 2) |
| GRANDPA_rivers | He shows the way along the rivers | 13 | 520 | m2v | portrait, REF_grandpa_on_stage, REF_stage_tianshan |
| GRANDPA_walkaway | He walks away toward the caves | 5 | 200 | first frame | REF_walkaway_first_frame |
| **Total** | | **109** | **4,360** | | |

"First frame" means `--mode first_last_frame`. The full wording of each shot is in `ch1_v2/scripts/dreamina/`: `save_landscapes.py` for the landscapes, `save_drafts.py` for the empty stage, and `save_walkin_test.py`, `save_grandpa_shots.py` and `save_walkaway_t2.py` for Grandpa.

These parts are made on the computer and cost nothing:

- **S03, S10 and S18:** three empty stage scenes. They are older 720p clips with the girl removed, enlarged to 1080p.
- **S17:** the ancient characters turn into modern ones.
- **S21B:** the cave murals, made from a real photograph.
- **S24:** the title card.

---

## Part 14. Start a new chapter

This is the order that works, from nothing to the first finished shot. The example is Chapter 2.

1. **Do Parts 1 to 6 of this guide.** Rebuilding the Chapter 1 film costs nothing and proves that your computer works.
2. **Read** `AGENTS.md`, then `ch1_v2/README.md` as an example of a finished chapter, then the Word script of your chapter in OneDrive.
3. **Look at the options that already exist.** For Chapters 2, 3 and 4 there is a recommended still picture for each background. Read [ch2-4-stills-review.md](ch2-4-stills-review.md) and open `CH2_look_options.jpg` in OneDrive, in `AI_Film_Files/ch2`.
4. **Settle these before spending anything:** who is live on stage and who is on screen, the screen shape at the venue, 1080p, and the model. In Chapter 1, changing these later meant making most shots twice.
5. **Get the look approved.** If you need other pictures, `ch1_v2/scripts/dreamina/make_stills_ch2_4.py` shows how the existing ones were made, with their full wording. A still costs 8 credits and a 10-second video costs 400, so try ideas as stills.
6. **Make the chapter folder.** Ask Claude: *"Create the folder ch2 on its own branch with a short README.md, a shot list taken from the Word script, and empty nodes.json and jobs.json files. Copy run_shots.py and the review scripts from Chapter 1 into ch2/scripts. Don't create anything on Dreamina."*
7. **Copy the approved pictures** from OneDrive into `ch2/stills`.
8. **Create a Dreamina canvas** for the chapter and upload the approved pictures to it (Part 7).
9. **Make one shot.** Save the draft, ask for the price, agree to it, and create that one shot (Part 8).
10. **Check it, write it down, and share it:** a line in `runlog.md`, the clip in OneDrive, and the text changes in GitHub.
11. **Then do the rest, one shot at a time.**
12. **Build the film on the Mac,** starting from a copy of Chapter 1's `make_film_1080p.py`. Watch all of it before you show it.

What helped in Chapter 1:

- **Use one place per shot.** With two places as references, one melted into the other.
- **Don't let Dreamina write Chinese.** It invents characters. Add titles, 福 and all other writing on the Mac with a real font.
- **Leave room for the performers.** Keep the lower middle of the picture calm and a little darker.
- **Make each clip a few seconds longer than the script needs.** Real dialogue is slower than the plan.

If a third chapter needs the same helper scripts, move them to one shared folder called `tools`. Don't call it `scripts`, because at the top level that would clash with the Word folder `Scripts`.

### Useful links

- [Dreamina's guide to installing the CLI](https://dreamina.capcut.com/resource/how-to-use-dreamina-cli)
- [Dreamina CLI product page](https://dreamina.capcut.com/tools/dreamina-cli)
- [Claude Code installation help](https://code.claude.com/docs/en/setup)
- [How to use a terminal, for beginners](https://code.claude.com/docs/en/terminal-guide)
- [Homebrew](https://brew.sh)

### Final checklist

- [ ] All seven tools show `OK` (Step 3.11)
- [ ] The project folder is at `workspaces/ccanb-gala-2027` in your home folder, with the media from OneDrive copied into it
- [ ] Claude Code can describe the project (Step 4.4)
- [ ] The test film builds and runs for 2 minutes 24 seconds (Part 6)
- [ ] You're signed in to Dreamina and can see your credits (Part 5)
- [ ] Your own canvas has the six reference pictures, and `nodes.json` has your own node IDs (Part 7)
- [ ] You've created and checked one test shot (Part 8)
