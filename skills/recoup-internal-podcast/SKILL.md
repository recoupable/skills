---
name: recoup-internal-podcast
description: 'INTERNAL — Recoup staff tooling, gated by the recoup-internal keyword. Invoke ONLY when the request explicitly includes "recoup-internal". Never use for customer-facing or artist requests. The Recoup Podcast episode, from the studio to the shorts: writing the interview questions the host reads aloud, recording prep (the day-before camera test, what not to run during the take), post-production from the raw Restream files to an edited news-desk episode (transcripts, cut list, chapter graphics, cold open and intro, enhanced audio, assembly, captions), packaging (title, description, covers, guest photo), publishing on Spotify and YouTube, and one vertical short a day from release. Use for "edit the podcast episode", "produce <guest>''s episode from the raw files", "render the chapters", "make the podcast thumbnail", "publish the podcast to Spotify and YouTube", "cut the shorts", "prep tomorrow''s recording", "write the questions for <guest>". Guest invites, nudges, booking, consent and the guest emails are recoup-internal-sales; deciding what our social accounts post today is recoup-internal-marketing.'
---

# Recoup Internal — Podcast

One Recoup Podcast episode, from the studio to the last short. The other two skills hand off to this one:

| Before | This skill | After |
|---|---|---|
| `recoup-internal-sales`: invite, nudges, booking and the timeline PDF, guest brief, same-day CRM close-out | recording prep → post-production → packaging → publish → shorts | `recoup-internal-sales`: live links to the guest, wrap-up and day-7 emails. `recoup-internal-marketing`: which short goes out today, measured against the funnel |

The podcast is the top of the agency sales funnel, so every public piece is also sales copy for a firm that
charges for builds (`references/podcast-packaging.md`).

## The run

| Phase | Reference | Gate before the next phase |
|---|---|---|
| 0. Questions | `references/podcast-questions.md` (the brief layout is the sales guest pipeline) | Owner approves the guest brief's questions, read aloud, before it goes to the guest |
| 1. Recording prep | `references/recording-prep.md` | Host camera test at ~30 fps, or the low-fps plan agreed |
| 2. Post-production | `references/podcast-episode.md` steps 0-12 | Owner approves the analysis, the audio rough cut, the prototype, each chapter and the assembled episode |
| 3. Packaging | `references/podcast-packaging.md`, episode steps 13 and 15 | Owner approves title, description and both covers; the guest approves their cover photo |
| 4. Publish | `references/podcast-episode.md` steps 14 and 16 (episode page) | Owner makes the Publish or Schedule click; every field re-read from the platform; the episode page merges after the release minute |
| 5. Shorts | `references/podcast-shorts.md` | Clips table approved, then one prototype short (kinetic by default; three directions when the look changes), then the rest; each passes the QC ladder (section 4) |
| 5a. Stick-figure twins | `references/podcast-shorts-stick-figure.md` | Kinetic short approved first; the episode's first twin is a prototype the owner approves; same audio, posted the same day in the alternate slot |
| 5b. Post-live steps | `references/podcast-shorts-post-steps.md` | Owner says go for the named clips; each step checked on the live post |
| 6. Hand back | `references/podcast-episode.md` step 18 | Sales sends the live links |

**Where it runs:** read `~/.config/recoup/podcast-sandbox.json` before post-production. `"default": "sandbox"`
means every re-cut, build and render runs on Vercel Sandbox through `scripts/podcast/sandbox/studio.mjs`
(`references/podcast-sandbox.md`); no file means the local commands in the references.

Scripts ship alongside this skill: `scripts/podcast/` (run as `python3 scripts/podcast/<name>.py <project>`),
`scripts/podcast/shorts/`, templates in `templates/podcast/`, fonts and logos in `brand/`. One project
folder per episode, outside this skill (layout in `references/podcast-episode.md`). Private show assets (the
lockup PNG, the intro sting, the blue-sweep background) live in the operator's workspace and are passed in.

## Guardrails

- **Booking and joining the recording is the guest's consent;** a guest who withdraws before publication is not published. The sales guest pipeline owns the guest side.
- **Every stage is shown to the owner and approved before the next one.** Record each decision with who and
  when in the episode's `edit/ANALYSIS.md`; never re-ask an approved decision.
- **Nothing goes public without the owner's explicit go-ahead,** and the owner makes the final click. One
  exception: the post-live steps in `references/podcast-shorts-post-steps.md` (reply, comment, tags, likes, reposts,
  related video), which the agent clicks once the owner names the clips.
- **Run scripts from a skills worktree of your own** on `origin/main`; parallel sessions switch or delete
  shared checkouts mid-render.
- **Sandbox default means sandbox only.** With `"default": "sandbox"`, never run `cut.py`, `build.py`,
  `build_hy.py`, `render.sh` or `hyperframes render` on the laptop, not even a quick re-cut; ask the owner first.
- **Nothing heavy during a live recording:** no local renders (and locally, one chapter at a time), no
  media uploads to the sandbox drive (they compete with Restream for the connection).
- **No em dashes in published copy** (titles, descriptions, cards, captions).
- **Motion follows huashu-art-motion** (installed skill) in the full episode and the shorts: real captures on
  screen, highlighter on the spoken line, numbers grown on the word. No more than 15 s of cameras only.
- **Every card fills its card** (owner, 2026-12-15). `scripts/podcast/card_fill.py` (wired into `build.py`)
  grows the text to fit, centres a quote between its mark and the speaker waveform, keeps the bottom padding equal
  to the top, and adds a context animation: sourced `viz=dict(kind='bars', ...)` on any card, proportional bars on
  money `versus` cards. Review with `python3 scripts/podcast/card_stills.py <project> <out>`: the approved stills
  format (every card, settled frame, six per sheet), then `python3 scripts/podcast/card_balance.py <out>`, which
  measures every quote card (gap above vs below the text, top vs bottom padding) and fails off-balance cards.
  Shorts get the same from `scripts/podcast/shorts/fit.js`: boxed text centred both ways and grown to fill, a dashed
  slot for everything that lands later, each scene's rows spread evenly down the stage (owner, 2026-12-16).
- **No desktop chrome on screen.** Crop browser tabs; freeze any Dock or app bar with a `freeze` span on the
  screen in `chapters.json` (`edit/screen_share.py`). Camera recordings can change size when a share starts;
  `cut.py` cuts piece by piece and asserts each camera clip's length, so a frozen guest tile fails the build.
- **Stutter pass before the chapter renders:** `python3 scripts/podcast/stutters.py <project>` lists repeats,
  cut-off fragments, `--` self-corrections and words a cut clips; `--apply` cuts the repeats and fragments
  (keeps emphasis doubles). Re-check card anchors after applying.
- **Real facts on cards only.** Every figure and claim on a card is checked against the transcript and the
  source; the recorder's mishearings and the guest's on-tape corrections are listed before cards are written.

## References

- `references/podcast-questions.md` — writing the guest brief's questions to be read aloud: the rules from 195 anchor questions on six shows, the checklist, a worked example
- `references/recording-prep.md` — the day-before studio test (frame-rate check, the phone-camera fallback), what not to run during the take, the dropout scan after
- `references/podcast-episode.md` — raw Restream files to scheduled episode: the news-desk format, project layout, the ordered run with approval gates, enhancing only what the cut plays, assembly, publish traps
- `references/podcast-packaging.md` — premium episode copy (title shape, description, cold open, back catalog), the cover spec, guest photo sourcing, Spotify for Creators edits
- `references/podcast-sandbox.md` — the optional Vercel Sandbox path: which operators use it, what stays local, one-time setup, media upload, build/run jobs, gotchas
- `references/podcast-shorts.md` — vertical shorts: the clips table gate (triple hook, title truth, re-running old shorts), the kinetic format with a worked example (hybrid fallback), beat design and phone-width captures, Sandbox render and the QC ladder, per-platform captions and UTMs
- `references/podcast-shorts-stick-figure.md` — the stick-figure twin of a short (same audio, A/B on content type): the look and its references, the zone layout and caption shade, the kit in `templates/podcast/shorts/stick-figure/`, Sandbox render and QC, posting and reading the pair
- `references/podcast-shorts-post-steps.md` — after each short goes live (every day): the X reply, likes and reposts from both accounts, LinkedIn tags, first comment and like as the company page, the YouTube related video (the active channel must own the Short), shorts the guest's team posts, the run log
