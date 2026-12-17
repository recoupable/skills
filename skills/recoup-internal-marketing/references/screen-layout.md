# Screen layout: where every element sits on a 9:16 frame

Lessons extracted 2026-12-16 from a 23.5 s Reel by @robertmckeaveney, a talking head who draws the
layout grid over himself. Studied from 25 frames sampled across the run. Coordinates below are
converted to a 1080x1920 canvas; percentages are of frame height.

**Source (always link back here):** https://www.instagram.com/reels/Dg6x99WzwX5/
(share link https://www.instagram.com/share/GkVQBKjdN). Post caption "Everything has a space on
screen"; 394K likes, 1,014 comments, 9,304 reposts, 157K sends when logged 2026-12-16.

![Zone map, drawn by us from the reference](screen-layout.svg)

`screen-layout.svg` is our own drawing of the zones. The stills below are frames from the source
reel, kept for study with credit to @robertmckeaveney (`screen-layout-frames/`, named by timestamp).
A small Instagram overlay (the handle and caption box) appears at the bottom right of some frames;
it is from the viewer, not the reel.

| Frame | What it shows |
|---|---|
| ![](screen-layout-frames/00.3s-eyeline-wrong.jpg) | **0.3 s.** Red dashed line at 21%: eyes placed too high |
| ![](screen-layout-frames/03.0s-eyeline-right.jpg) | **3.0 s.** Green dashed line at ~34%: the eye line |
| ![](screen-layout-frames/07.5s-safe-margins.jpg) | **7.5 s.** Red margins: top 11%, bottom 17%, left and right 14% |
| ![](screen-layout-frames/10.0s-visual-boxes.jpg) | **10.0 s.** Green boxes: headline on top, visual box under the caption |
| ![](screen-layout-frames/12.0s-right-column.jpg) | **12.0 s.** Red right column: the icon rail |
| ![](screen-layout-frames/13.5s-bottom-bar.jpg) | **13.5 s.** Red bottom bar: handle and description |
| ![](screen-layout-frames/15.0s-template.jpg) | **15.0 s.** Every zone at once: the full template |
| ![](screen-layout-frames/22.0s-profile-card-cta.jpg) | **22.0 s.** Profile card overlay as the closing follow prompt |

Use this file for any vertical video we build (podcast shorts, explainers, stick-figure, launch films).
It is the layout half of the checklist; `hooks.md` owns what the hook says.

## 1. The zones

| Zone | y range (of 1920) | x range (of 1080) | What goes there |
|---|---|---|---|
| Top margin, no-go | 0 to 210 (top 11%) | full width | Nothing that must be read (status bar, Reels header) |
| Headline box | 225 to 410 (12 to 21%) | 290 to 790 | Hook title / on-screen headline, short, centred |
| Eye line | 620 to 715 (32 to 37%) | full width | The speaker's eyes. Not at 21%: he marks that red as wrong |
| Caption band | 980 to 1115 (51 to 58%) | 150 to 930 | Open captions, one line, centred |
| Visual box | 1160 to 1580 (60 to 82%) | 150 to 920 | Images, b-roll, screenshots, props, charts |
| Bottom no-go | 1600 to 1920 (bottom 17%) | full width | Platform UI: handle, caption, audio label |
| Right no-go | 900 to 1920 (lower half) | 930 to 1080 (right 14%) | Like / comment / share icon column |
| Left margin | full height | 0 to 150 (left 14%) | Keep clear; he marks it red alongside the right |

Read the frame top-down as: headline, face, caption, visual. Each element has one home and never
borrows another's.

## 2. Captions

- **Placement: just below the centre (51 to 58%)**, under the chin, over the chest. That is where the
  eye already is after reading the face, and it is clear of every platform overlay.
- **Style:** white bold sans, thin dark outline for contrast, **no box**, no karaoke highlight.
- **Over busy scenery** (lit windows, patterns), add a feathered dark shade behind each caption: a
  radial gradient from 0.8 black at the centre to 0, sized to the text plus ~110 px each side and
  ~60 px above and below, fading in and out with the caption. It reads as shade, not a box. Owner
  approved 2026-12-16 after captions over lit building windows were hard to read.
- **Size and length:** 1 to 3 words per card ("have it here", "never put", "your images",
  "anywhere here", "instead", "put them here"). The card swaps on every short phrase, so a single line
  never wraps.
- **Constant position.** The caption never moves for the whole video, even while graphics appear
  above and below it. The viewer learns where to look once.

## 3. Hook and pacing (how the video itself teaches)

- **0 to 4 s, no captions.** The hook is a visual demonstration: a red dashed line across his
  forehead ("wrong" eye line at 21%), then a green one through his eyes (right, at ~34%). The graphic
  *is* the hook. Burned captions start once the explanation starts.
- **One overlay per idea, drawn on the word.** Red margins on "never put your images anywhere here";
  green dashed boxes on "put them here / or here"; red right column on "anything over here"; red
  bottom bar on "or down here … and description".
- **Assemble, then hold.** At ~14 s all the zones appear together as the "template" and stay up
  through "this simple … space on screen … content looks". The full picture lands only after each
  part has been introduced.
- **Ending:** a profile card (handle, follower count, bio) is overlaid at the top on "the best
  marketer in the world", as an on-screen follow prompt.

## 4. Applying it to our builds

- **QC each frame against the zone table**: caption inside 980 to 1115, nothing readable below 1600
  or right of 930 in the lower half, headline inside 225 to 410. Check the `hyperframes snapshot`
  still sheet before rendering, then check frames from the finished render as usual.
- **Flagged conflict, owner to rule:** `video-pipeline.md` → *Captions and the safe zone* puts
  captions at y 1300 to 1480 in an ink pill. That sits in this reference's *visual box*, and its
  lower edge gets within ~120 px of the bottom no-go. It is also a different framing: that rule was
  written for LinkedIn's 4:5 crop (y 285 to 1635), which the 980 to 1115 band also satisfies.
- **Scene-led formats** (stick-figure, faceless explainer): there's no face, so the scene's focal
  object takes the eye-line slot (32 to 37%), the caption keeps its 51 to 58% band over the scene,
  and secondary props go in the visual box. Decided 2026-12-16 by an owner A/B on a stick-figure
  prototype: captions at 51 to 58% beat a black caption band at ~78% (the stick-figure reference's own
  layout). Move the ground line down to ~1580 so the only black band is the bottom no-go, keep every
  chip and label out of the caption band, and let scenery (buildings, posts, paths) pass behind the
  caption with the shade above.
