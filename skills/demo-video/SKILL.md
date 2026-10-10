---
name: demo-video
description: This skill should be used to make a narrated demo video of a website, where an AI voice explains each step while the browser shows it, delivered as one MP4 with captions. Used by /noxadevteam:demo-video, after a build to show the client what was made, and whenever the user asks for 'a demo video', 'a walkthrough video', 'a video where AI explains the site', 'a narrated demo', 'a product demo video' or 'record a demo'. Franco owns it. The tool writes the voice first, then records the browser doing each step while that step's voice plays, then joins voice, video and captions.
---

# Demo Video

A script (what to say, what to click) goes in; a narrated MP4 comes out. Owner: **Franco**.
Every word the user reads follows `plain-language-brief`.

## The tool

`scripts/demo.py` in this skill's folder. In the installed plugin:
`ls -d ~/.claude/plugins/cache/omhar/noxadevteam/*/skills/demo-video/scripts/demo.py | sort -V | tail -1`.
Use the full path in every command; shell variables do not carry over between commands.

| Job | Command |
|---|---|
| Make the video | `python3 demo.py make <script.json> --out <folder>` |
| See which voices work here | `python3 demo.py voices` |
| Delete one run | `python3 demo.py clean <run-folder>` |

The first run installs the tool by itself into `~/.cache/noxadevteam/demo-video` (about 1
minute). It shares Chromium with `video-capture`, and FFmpeg comes with it. No setup by the user.

**`--out`:** the session scratchpad outside a project; `.noxa/<slug>/artifacts/demo` inside one
(gitignored). The tool makes a run folder there holding `demo.mp4`, `demo.srt` (captions),
`script.json` and `manifest.json` (each step's start time and voice length).

## The voice

`--engine auto` (the default) picks the first that works:

| Engine | Needs | Sound | Cost for a 2-minute video |
|---|---|---|---|
| ElevenLabs | `ELEVENLABS_API_KEY` in the environment | Most human | about $0.16 |
| OpenAI (`gpt-4o-mini-tts`) | `OPENAI_API_KEY` | Natural | about $0.03 |
| The computer's own voice | nothing (macOS `say`, Windows built-in, Linux `espeak-ng`) | Clear but robotic | free |

- On a Mac, the free voice sounds much better with a Premium voice: System Settings,
  Accessibility, Spoken Content, System voice, Manage Voices, add "Ava (Premium)". The tool
  picks it up by itself.
- `--voice` sets the voice: a Mac voice name, an OpenAI voice (`alloy`, `coral`, `sage`...), or
  an ElevenLabs voice ID.
- The user sets a key once in their own terminal, never in the chat. Never print a key.

## Writing the script

Learn the site first: the plan's User Flow and `brief.md` when they exist; otherwise open the
site with Playwright and list its main pages and the main thing a user does.

```json
{
  "title": "Bayview Dental booking demo",
  "url": "http://localhost:3000/",
  "width": 1440, "height": 900,
  "steps": [
    {"say": "This is the new Bayview Dental website. Patients can book a visit in about a minute.", "do": []},
    {"say": "Let's book one. Tap Book now.", "do": [{"click": "text=Book now"}]},
    {"say": "Pick the service, then type your name and phone.", "do": [
      {"select": "#service", "value": "Check-up"},
      {"fill": "#name", "text": "Maria Santos"}]},
    {"say": "Press the button, and the visit is booked.", "do": [{"click": "role=button[name='Book my visit']"}]}
  ]
}
```

| Action | Does |
|---|---|
| `{"goto": "/path"}` | open a page (relative to `url`, or a full URL) |
| `{"click": "<selector>"}` | glide the cursor there, show a click ring, click |
| `{"fill": "<selector>", "text": "..."}` | click the field and type, letter by letter |
| `{"select": "<selector>", "value": "..."}` | choose an option in a dropdown |
| `{"hover": "<selector>"}` | glide the cursor there and hover |
| `{"press": "Enter"}` | press a key |
| `{"scroll": 600}` / `"bottom"` / `"top"` | scroll smoothly |
| `{"wait": 1500}` | wait, in milliseconds |

Selectors are Playwright selectors: CSS (`#name`), text (`text=Book now`) or role
(`role=button[name='Save']`). Prefer role and text; they survive restyling.

**Rules for the words:**
- 5 to 12 steps; 1 or 2 short sentences each. Speech runs at about 2.5 words a second, so a
  12-step video is about 1 to 2 minutes.
- Say what the user sees and gets, in plain words: "Patients pick a free time", not
  "the SlotPicker component renders".
- The first step says what the site is and who it is for. The last says the result.
- Never claim a number, a review or a feature the site does not have (the Truth Gate).
- Type obviously sample data, never a real person's details. Record a demo account, never a
  real one, and nothing secret on screen.
- If the voice mispronounces a name, spell it the way it sounds in `say`; the screen still
  shows the real name.

## Running and checking

1. Run `make`. Exit codes: `2` bad script, `3` a step failed (the error names the step and
   action: fix the selector and run again), `4` the site is not reachable, `6` install failed,
   `7` the voice failed.
2. Check before you hand it over: take 3 frames at the start times in `manifest.json` (the
   `video-capture` tool's `frames` command, or FFmpeg) and confirm each screen matches its
   words. Delete those frames after.
3. Give the user the path, the length, and the voice used. With the free voice, add one line on
   how to get a better one (the Premium Mac voice, or a key).

## Clean-up

- `make` deletes its own working files (the raw recording and voice clips) unless `--keep`.
- `demo.mp4` is the user's deliverable: tell them where it is, and delete the run with `clean`
  once they have saved it where they want, or when they say so.
- A failed run: `clean` it before you finish.
