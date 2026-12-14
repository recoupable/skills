# Podcast questions: writing prompts the host reads aloud

The host keeps the guest brief open beside the studio and reads each segment's headline and prompt nearly
verbatim during the take. So every prompt is a **spoken question first and a document second**: the guest reads
it the day before, the host says it on tape, and the edit puts it on a card. The brief's layout (one Letter page,
timed segments, the two cards) is the `recoup-internal-sales` guest pipeline, *48 hours before: the guest brief*;
this file is how its questions are worded.

Approved by the owner 2026-12-14 ("excellent") on the Music Ben brief, A/B against the old wording.

## Where the rules come from

195 host questions from 24 interviews in 2026, coded by length, setup, ask form and spoken devices: CNN,
Bloomberg, Fox News, All-In, Moonshots, TBPN. The per-show notes, the benchmarks and the worked example live in the
private Business workspace, `content/podcast/reference/interview-questions/`. Read its README before writing a
new kind of segment.

| Show | Median question | The ask at the end | Questions with any number |
|---|---|---|---|
| CNN | 30 words | mostly 11 words or fewer | 3 of 30 |
| Bloomberg | 62 | usually 4-12 words | 9 of 32, never more than two |
| Fox News | 27 | 18 of 21 are 12 words or fewer | 7 of 32 |
| All-In | ~100 | the last 5-15 words | 16 of 32; stacked figures were the hardest to follow |
| Moonshots | 32 | about 12 words | 4 of 35 |
| TBPN | 44 | 15 words or fewer | 8 of 34, all rounded |

Every show, whatever its length: setup first, one short ask last; numbers out of the question; something for the
guest to push against. "Walk us through" was rare (Fox: never).

## The rules

1. **Setup, then one short ask last.** One to three short sentences of setup, then a question of 12 words or
   fewer that ends the prompt. Never end on a command ("Walk us through...", "Talk about...") or a list of asks.
   If the setup needs more than about 30 words, cut it rather than restating.
2. **At most two numbers, rounded, as words you'd say.** "About seventeen billion dollars", not "$17 billion+".
   One number per sentence. The full figures go on the screen graphic or in the host plan. No symbols that
   don't read aloud ("+", "~", "/", parentheses).
3. **Give the guest something to push against.** The host's own read ("It feels like everything in music is
   for sale."), a critic's view in someone else's mouth ("Some would say..."), or the guest's own words quoted
   back ("Your report said..."), over a neutral request for a summary.
4. **End on a choice, a forecast or a plain why/what.** Either/or ("the majors or the indies?"), "how long
   until...", or a yes/no that invites the reason ("Are they right?"). One ask per prompt; the quick round is
   the only list.
5. **Write it the way it's said.** Contractions; "you", never the guest's title; a spoken opener where it helps
   ("So,", "And,", "Now"); the guest's first name only in the first question. Short sentences, even fragments
   ("Not a label.").
6. **Sources sit under the prompt, not inside it.** The prompt carries no links. A small "Sources" line under
   it links each public, dated source the prompt relies on, so the guest can check it and the host doesn't read
   link text aloud.
7. **Follow-ups live in the host plan.** One or two per segment, 10 words or fewer (yes/no, either/or, "So
   you're saying...?"), in the episode `plan.md`, never on the guest's page. Anything held back (a sensitive
   method question, a competitor overlap) stays in the plan too.

## Writing them

1. Pick the segment's one point from the research. One fact or one quote of the guest's carries it; the rest
   goes to the screen graphic (`screen/` in the episode folder) or the plan.
2. Draft the ask first (12 words or fewer), then the shortest setup that earns it.
3. Read every prompt aloud. Anything you stumble on gets rewritten.
4. Check each prompt: 20 to 40 words; final ask 12 words or fewer; 2 numbers or fewer, rounded and spelled
   as spoken; ends on a question mark; no link or symbol inside the prompt; sources line present.
5. Write the follow-ups into `plan.md`.

## Worked example (Music Ben, 2026-12-15, the core segment)

Before (read stiffly: five figures, a symbol, links inside, ends on a three-part command):

> By July you'd counted $17 billion+ across 27 deals, led by Concord and BMG at about $7 billion, rivalling
> EMI's 2007 takeover. Walk us through the full year: the numbers you're ready to share, the deal that defined
> 2026 and the one nobody noticed.

After (29 words, two rounded numbers, a 6-word ask; "which one did nobody notice?" moved to the plan's follow-ups):

> By July you'd counted about seventeen billion dollars in deals. Concord and BMG alone were around seven.
> Now you've got the whole year. What's the deal that defined 2026?

Two more from the same brief: "A catalog company, Duetti, paid for the Loverboy campaign. Not a label. Some would
say catalog money is the new label. Are they right?" and "...AI licensing is the next fight. Who wins that money
in 2027, the majors or the indies?"
