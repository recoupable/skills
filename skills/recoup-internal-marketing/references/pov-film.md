# POV film: "The world through the eyes of [object]"

A 15 second vertical film, photoreal 3D, seen from inside one small object as it moves through a real
music business workflow. Eyelids open, the title names the object, lit signs name each stop, the
workflow fails in a real way, we see what that cost, the eyelids close. No voice and no footage;
picture and sound are both made in code. `templates/pov-film/` ships beside this skill and holds the
finished royalty penny film as the worked example.

**Use it** to show one workflow a catalog owner lives with: a sale, a sync deal, an AI licence,
unclaimed royalties. **Do not use it** for a product screen, or for an object that has no workflow
to move through.

## Pick the topic

Do these in order. In the first batch six drafts were built before the owner ruled on the topics, and
four were dropped. The three films built this way next were all approved at the first draft.

1. **Start from a workflow, not an object.** Research how it runs today: the stops, who has to act at
   each one, and where it goes wrong. Keep a source link for the failure.
2. **Choose the object last.** It is the thing that moves through the workflow: the penny being paid
   out, the song (a record) being sold or licensed. A pen, a guitar or a tape is a prop, because
   nothing happens to it.
3. **The obstacle is a real failure of that workflow**, such as WRITER 3 NOT SIGNED or NO OWNER FOUND.
   A bump, a scratch or dust is not an obstacle.
4. **Pass the one-sentence test.** "A [thing] goes through [stops], gets stuck because [real failure],
   and ends up [result]." Read it to someone outside music, or to a fresh agent with no context, and
   ask what happened and why. If they cannot say, drop the topic; do not fix it with a caption.
5. **Get the concept table approved before any scene code or draft.** One page, one row per film:

   | Film | Stops (signs) | Obstacle | Ending | Workflow | Caption question | Source |
   |---|---|---|---|---|---|---|

Check `pov-film-topics.md` first, so a dropped idea does not come back.

## Rules for the film

1. **A big lit sign names every stop.** Square to the camera, in focus, readable for at least 0.7
   seconds, never covered by the title. The signs carry the only words apart from the title and short
   labels on props. The story must work muted.
2. **End on a consequence**, not a mood: the heap marked UNCLAIMED, the TV slot taken by another song.
   The caption then asks the owner one question about their own catalog ("Is your name on every
   song?").
3. **One object, one ride, one obstacle.** The obstacle is physical and fills the frame.
4. **The object is recognisable in the first second** and keeps one label and one colour throughout.
   A rival object gets a clearly different colour and appears before it matters.
5. **The timeline lives in `perf.py`.** Camera, eyelids, picture and sound all read it. Never time a
   cue anywhere else.
6. **No ride holds one composition for more than 3 seconds.** Dip, rise, bank or duck under something.
7. **The first frame is not black.** It is the feed thumbnail, so start with the eye partly open.
8. **No real artist, song, company, award name or trophy**, and no hands or faces.
9. **Check every claim, figure and date** in the caption against its source again before scheduling.
10. **Render on Vercel Sandbox only**, never on the laptop.

## Shape

| Time | Beat |
|---|---|
| 0 to 2.8 s | Eyelids open on the first stop, its sign lit. Title on screen by 0.6 s, gone by 2.7 s |
| 2.8 s | We slide off. A blink hides the change of set |
| 3 to 8 s | The ride past the next stops, one sign each. Music comes in |
| 8.2 s | The obstacle slams down. Its sign says what failed. Music stops |
| 8.6 to 10.7 s | What the failure does: we wait, get diverted, or the missing piece arrives |
| 10.7 to 13.7 s | The last stop. Same tune, changed |
| 13.7 to 15.5 s | Pull back on the consequence, eyelids close |

Give the obstacle sign the most time. If the beats are tight, take the time from a stop with no sign.

## What makes it look real

- **Dust and lint are thin, off-white or gray, frayed and uneven**, with a few loose hairs. Thick,
  smooth or coloured strands read as cables.
- **Small debris looks like crumbs or pebbles**, never stars or spikes.
- **One accent colour for the failure.** Everything else keeps the material's real colour.
- Bumps, scratches and haze on every surface. Shallow focus sells the small scale.

## Build

Needs the podcast skill's sandbox setup on this machine (`studio.mjs setup` in
`recoup-internal-podcast`; one time) and an env file with `VERCEL_TOKEN`, `VERCEL_TEAM_ID` and
`VERCEL_PROJECT_ID`. Run every `gen/` command from the film folder. Each command below starts its own
sandbox, stops it, and logs the cost to `ledger.jsonl`.

1. **Concept table approved** (above). Then `bash templates/pov-film/new-film.sh <film dir>` and write
   `CONCEPT.md` there: the beats with times, the signs, the caption question and its source.
2. **Timeline.** Edit `perf.py`: the times, `TITLE`, `TITLE_END`, the camera path, `lids(t)`, and
   `air(t)` for floating dust. Keep the `FPS, NF, END` line in its form, because the renderer reads it.
3. **Sets and sound.** Replace the sets in `scene.py` and the cues in `audio.py`. Copy the penny's sign
   style. `kit.py` has the meshes, materials, lights, camera and frame loop; leave it alone unless
   every film needs the change. No penny content (coins, ROYALTIES, UNCLAIMED) may be left at the end.
4. **Look, then draft.** The two together cost about $0.17 to $0.35 a film:

   ```bash
   E="--env-file=<env file>"        # zsh: write the flag out in full instead of using $E
   node $E gen/sbx.mjs snapshot     # once every 14 days: a sandbox image with Blender installed
   node $E gen/sbx.mjs look hero 20 100 170 247 290 360 --final
   node $E gen/sbx.mjs draft draft  # rough film with sound: draft.mp4 and draft_sheet.jpg
   ```

   `--final` prints the true seconds per frame. Aim for 10 or less: fewer objects, instanced meshes,
   less glass.
5. **The owner approves the draft**, seen next to the final quality stills. No full render before that.
6. **Full render and join.** Eight sandboxes, about $1.50 to $3 (the penny took 15 minutes and $1.80).
   Render one film at a time: three at once passed the account's sandbox limit and lost segments.
   A failed segment prints its own `--only` command. The join fails if a frame is missing.

   ```bash
   node $E gen/render.mjs
   node $E gen/sbx.mjs final film
   ```
7. **The owner approves the finished film**, then it is scheduled.

## Check before showing the owner

- Look at `sheet.jpg`, then at the frames on both sides of every segment join.
- Loudness is within 1 of -14 LUFS and the peak is at or below -1 dB.
- Watch it once with sound and once muted. Someone who only sees it muted can name the stops, what
  failed and how it ended.
- The cover is a frame where the title and the first sign are both fully readable.
- Say plainly what was not checked, such as motion or sound.

## After posting

Add the film to `pov-film-topics.md` with the owner's ruling. Fill in the 48 hour views when they are
in. An approval says the topic is clear; the views say whether it works.
