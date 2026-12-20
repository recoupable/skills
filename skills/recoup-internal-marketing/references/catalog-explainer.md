# Catalog explainer: a 45 s 3D object film with a comment ending

Owner approved the prototype 2026-12-19 ("What a buyer sees inside your catalog"). Use it to teach one
idea to **catalog rights holders** with no presenter. Clone the project; change the story, not the system.

**Reference project:** `~/Movies/catalog-buyer-prototype/` on the owner's Mac (its `README.md` lists the final
files). Not in this repo: `src/render.mjs` is adapted from a downloaded kit that came with no license file, so
never commit it here. If the folder is missing, ask for it before rebuilding.

## Rules

- **General education.** No Recoup pitch, link, logo or name, on screen or in the voice.
- **The ending is a comment.** Voice: "Want the full story? Comment 'catalog'." A comment box types the
  keyword on the spoken word while the caption says `Comment CATALOG`. One plain keyword per video.
- **Write the full story before posting**: a short guide with the detail, a checklist and the sources. Share
  it, and name who sends it to commenters.
- **Every claim has a source opened that day**, listed in `STORYBOARD.md`. Numbers carry an on-screen note:
  what they cover, who published them, "example only". A company's own guide is not neutral evidence; say so.

## Story shape (about 120 words of voice)

| Time | Beat | In the reference |
|---|---|---|
| 0-3 s | The viewer's object, title on screen | A closed record case: "To you, this is a catalog of songs." |
| 3-7 s | Open it: someone else sees it differently | Lid lifts, records glow: "income, and risk" |
| 7-34 s | Three reasons, one picture each; one has a number | Age (two stacks grow to scale), hits (one bright record), paperwork (a missing split) |
| 34-38 s | The consequence | The records still spin, the offer tag drops |
| 38-40 s | The useful action | The missing split fills in: "Find the gaps before a buyer does." |
| 40-45 s | Comment ending | The case closes, the box types the keyword |

## Look

- **One hero object** that opens, changes and closes, plus simple props. Rounded, matte, toy-like, one soft
  shadow, pale blue sky and floor. No people, no stock footage.
- **Recoup Sky colors:** dark green `#132B26` object, lime `#D6FF62` for money or "good", blue `#007EBD`,
  ink `#152E37` text, coral only for a problem. DM Sans throughout.
- **Glow means something** (here, what a song earns). Quantities are drawn to scale and labels count up with
  the shape, so a total never shows before its stack is built.
- **One idea per shot**, about 11 shots, slow push-ins. Cuts and moves land on spoken words.

## Layout (`references/screen-layout.md` on this style)

- Hero object above the caption band; each shot has its own shift and zoom (`FRAME` in `src/timeline.js`).
- **Captions:** one line, 1 to 4 words, 45 px in the 720-wide page (about 68 px at 1080), centred near y 1048,
  never moving. White with a thin ink outline and soft shade over the object; **plain ink over open sky**,
  where white plus shade reads as a smudge. Merge any card shorter than about 0.3 s into its neighbour.
- **Title** y 285 to 430 for the first 2.6 s. **Source note and comment box** from y 1200, 770 px wide.
- The object may cross the side margins. Text may not.

## Build

1. **Topic, script and storyboard** in `STORYBOARD.md`, with sources. Owner approves.
2. **Voice:** `audio/tts.py` saves each line plus word times to `audio/words.json`. It uses an unofficial
   Microsoft voice tool with unclear business terms; confirm the voice with the owner before posting.
3. **Timing** in `src/timeline.js`: shots, captions, `TYPE_AT` (the keyword) and the note, all from word times.
   Change the length there, in `audio/mix.py` and in `sandbox.mjs`.
4. **Scene** in `src/scene.js`; frame averaging, glow, captions and comment box in `src/main.js` and
   `src/film.html`.
5. **Stills first:** `node --env-file=<env> sandbox.mjs stills <outdir> <t1,t2> 8 7`, at least one per shot,
   with the zones drawn over them. Owner approves the look before the full render.
6. **Sound:** `audio/mix.py` makes the music and effects in code. Apply plain gain to about -14.5 LUFS with
   peaks at or under -2 dBFS.
7. **Full render on Vercel Sandbox, never the Mac:** `sandbox.mjs video <outdir> 24 12`. It has no graphics
   card, which this light scene tolerates: 24 machines took 9 to 10.5 minutes, about $2.50 estimated from
   list price (bill not checked). A heavy scene (the ear prototype) estimated at $31; benchmark first. To fix
   one caption, re-render only its parts.
8. **Join and convert:** join the parts in order, add the sound, then convert to limited-range `yuv420p`,
   bt709, under 30 MB. The parts come out full range, which some apps display wrongly.

## Check the finished file

- Frame count is seconds x 30; it decodes cleanly; no black or frozen stretch; loudness as above.
- A sheet of about 32 frames against the zone lines: no text above y 210, below y 1600, or right of x 930 in
  the lower half.
- The last 5 seconds frame by frame: the keyword types on the word and stays readable to the end.
- The agent cannot hear it. The owner listens before it is posted.

## Evidence

One owner-approved prototype, not yet posted: no reach or comment numbers. Two earlier comment-gates brought
zero leads (`SKILL.md`, Step 5), so log comments and guide requests for each video and review after the first
few.
