# Podcast shorts: the STICK-FIGURE twin

A second cut of an approved short: **the same audio**, with the live recording replaced by a flat
stick-figure explainer. It runs alongside the kinetic short as an A/B on content type: same words, same day,
only the picture changes. Owner approved the look on 2026-12-16 after a prototype on a published short.

Build it only for a short whose kinetic version is approved. Everything in `podcast-shorts.md` sections 1 and 5
still applies: the clips table, title truth, `<id>.facts.md`, the distribution kit.

## 1. The look

References (always link back):
- Style: @itsfinancialeducation, "Putting your house in a trust is step one",
  https://www.instagram.com/reels/DgFhdlbuPzV (90.5 s). Copy its grammar, never its characters, scenes or text.
- Layout: @robertmckeaveney, https://www.instagram.com/reels/Dg6x99WzwX5 (the full zone map, with frames,
  is the screen-layout reference in the `recoup-internal-marketing` skill).

**Frame (1080x1920).**
- The scene fills the frame down to a ground line at y 1580.
- Below the ground line is a near-black band. It sits only in the bottom 17%, which is the platform-UI zone.
  It holds a faint tracked watermark (`RECOUP PODCAST · GUEST, COMPANY`) and nothing that must be read.

**Captions.**
- One line of 1 to 4 words at y 1012 (the 51 to 58% band), in white Nunito 800 at 58 px, centred.
- Each word has a 3 px black outline, plus a feathered dark shade behind the line: a radial gradient sized to
  the text plus 110 px each side. The shade fades with the caption. It keeps text readable over lit windows,
  with no box edges.
- Each line swaps on the phrase. Fillers, stutters and doubled words are left out; commas are stripped.

**Background.** Each beat has a single-hue radial gradient with faint specks, and every beat is a hard cut to
a new hue. The hue carries the mood (`HUE` in the kit):

| Hue | Mood |
|---|---|
| night | status quo |
| amber | explanation |
| crimson | danger, or the owner reveal |
| teal | the fix |
| steel | the system |
| gold | the verdict |

**Figures.**
- Thick white strokes, a round head and no face.
- A small chest accent tells figures apart. Only the protagonist wears the red cap.
- Five poses: stand, point, hold (phone), shrug, cheer.
- One or two figures stand on the ground line.

**Props.**
- One hero object glows gold (`glowBox`).
- Documents are cream papers with a coloured header bar, a monospace title and field rows. A change is drawn
  on the paper: a red strike through the old value, then a red stamp for the new one.
- Other props: kiosk (an upload screen), tower (a company; its windows light up on the word), scales,
  coins, song card, lamp, night window, skyline.

**Labels.** Small dark pills with monospace caps, tracked out (`chip`). A ✓ is drawn as a path (`tick`),
because the ✓ glyph renders as a box in Plex.

**Pacing.**
- A new scene every 3 to 7 s, with one new idea on screen at a time.
- Each element pops in on the word it illustrates, scaling from 0.6 to 1 with a small overshoot.
- Abstract nouns become objects: ownership is a document, a company is a tower, a route is a pipe.
- Frame 0 is already a complete picture: the hero object glowing, plus one question chip of 4 words or fewer.
  That chip is the short's on-screen hook (triple hook).

**Zones.** Keep every chip, paper and label **out of the caption band** (y 980 to 1115):
- headline chips go at y 200 to 560;
- the focal prop goes around the eye line (y 620 to 715);
- secondary chips go at y 1160 to 1300.

Scenery may pass behind the caption: tower windows, a dotted path, the post of the scales.

## 2. Build (one folder per short, outside this skill)

1. **Audio, identical to the kinetic short.** Take the track from the approved kinetic export, which already
   has the loudness pass (about -14 LUFS) and the last-word fade. The kinetic export ends on a silent end
   card, about 5 to 6 s long. The twin leaves it off, so at the full render pass
   `--audio-from exports/shorts/<slug>.mp4`: the sandbox trims that track to the comp's duration (the short's
   `length_s`). Don't use the comp's pre-loudness `mix.m4a`; on 2026-12-16 it came out 2 dB quieter than the
   kinetic post.
   Word timings: map `edit/transcripts/guest.json` words through the short's pieces in `edit/shorts.json`
   onto the short's own timeline, as `[[start, end, word], ...]`.
2. **Scaffold.** Run `templates/podcast/shorts/stick-figure/new-clip.sh <project>/edit/stick/<id> <short's comp mix.m4a>`
   (used only for previews).
   It copies the kit, the Sandbox runner, the contact-sheet script and the fonts, plus a starter
   `beats.example.mjs` (a synthetic three-beat line) and its `words.example.json`.
3. **Beat sheet, in `gen/beats.mjs`.**
   - Split the transcript into 5 to 8 beats at idea boundaries. Each cut lands about 0.1 s before the beat's
     first word.
   - For each beat, choose its hue and its one object metaphor.
   - Give every element the start time of the word it pops on.
   - Every name, figure and claim on screen comes from `<id>.facts.md`. Nothing new is invented.
   - Caption chunks are `captionChunks(words, starts, drop, dur)`: the start time of each chunk's first word,
     and the start times of the words to leave out.
4. **Custom motion** goes in `buildComp({ init, script })`: a song card flying to the kiosk, coins, a tilting
   beam, tower windows lighting up. Every visual stays a pure function of `t`. The GSAP timeline only drives
   a clock, and there's no randomness.
5. `node gen/beats.mjs` writes `comp/index.html`.

## 3. Render and QC (Vercel Sandbox only)

`node --env-file=<env> gen/render.mjs --hfsnap <times>` takes snapshots. `--full --audio-from <kinetic export>`
renders, muxes the kinetic audio unchanged, and pulls back `video.mp4`, `video_sheet.jpg` and `cover.png`.
About 1 minute either way.

1. **Snapshot sheet at every caption's midpoint**, before any render. Check that:
   - each caption reads cleanly, and no chip or paper sits in the caption band or under the shade;
   - no element overlaps a figure's head;
   - no prop or chip extends below 1600 or into the right 150 px of the lower half;
   - frame 0 is a complete picture;
   - no scene has a large empty area.
2. **Full render**, then read the 16-frame `video_sheet.jpg`. Check that the file has an audio stream, that its
   duration is the short's `length_s`, and that its integrated loudness is within 0.5 LU of the kinetic
   export's (ffmpeg `ebur128`).
3. The QC rungs from `podcast-shorts.md` section 4 that apply: claims against `<id>.facts.md`, verbatim
   captions, no dashes, frame 0.
4. **The first twin of an episode goes to the owner as a prototype.** The rest follow once it is approved.

## 4. Posting the twin (the A/B)

- **One twin per kinetic short, posted the same day.** It is its own post, not a repost.
- **Two fixed daily slots, alternating which format goes first** (kinetic first on odd days, stick-figure
  first on even days). That way the time slot doesn't decide the result.
- **Copy.** Same quote and links as the kinetic post. The hook line is reworded so the two posts don't
  read as duplicates.
- **Tracking.** `utm_term=<sN>-stick`. Each post gets a `posts-log.md` row tagged `format: stick` against the
  kinetic row's `format: kinetic`.
- **Reading the result.** At the ~48 h re-pull, compare the two posts in each pair, one platform at a time:
  views, watch time or completion where the platform reports it, likes, shares, saves, and attributed visits.
  Use the paired difference, not the totals.
- **Post-live steps:** the same steps as the kinetic short (`podcast-shorts-post-steps.md`).
