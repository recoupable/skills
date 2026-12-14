# Podcast guest pipeline

The podcast is the top of the Agency Leads funnel, not a media project. A cold lead is
invited onto a 30 to 60 minute episode about their history in music and how they use AI;
the conversation tells us what to build for them. Started 2026-09-14. The operator's
working folder is `workspace/sales/podcast/` (pipeline README, invite templates, guest
folders, episode copy, cover generator); this file carries only what a cold reader needs
to run it the same way.

## The loop and the Attio mapping

| Step | What happens | Agency Leads |
|---|---|---|
| 1. Invite | Ten invites a day to qualified leads: people who own or run a music business and have said something public about AI or automation in it within the last 12 months. The invite sells the episode, not Recoup. | `New`, `lead_source = Podcast`; `project_type` stays unset until discovery confirms a build |
| 2. Reply | Any reply. Flag after 3 days with no time on the calendar, ahead of anything further down the board. | `In Conversation` |
| 3. Booked | The same day a time exists, a confirmation email in the invite's thread with the **timeline PDF** attached (see *Booked: the timeline PDF* below). It is the guest's written record of what happens next. | `Call Booked` |
| 4. Record | The guest brief (see *48 hours before: the guest brief*) goes out 48 hours before. Booking the recording and joining it is the guest's consent to recording and publication; the timeline PDF has already named the platforms and the tag list. Do not ask for a written consent reply (operator ruling 2026-10-19). A guest who withdraws before publication is not published. Then 30 to 60 minutes remotely: their history in the industry, where AI does real work in the business today, the numbers behind it. Recorder notes go to the private guest folder. | `Call Booked` |
| 5. Publish | **Owned by the podcast skill:** post-production through scheduling follows the `recoup-internal-podcast` skill's `references/podcast-episode.md`; sales resumes at the live-links email. Within 48 h, once the consent is on file and the guest has approved their cover photo: YouTube (show playlist), Spotify, Apple, socials; the episode is added to the site's `content/podcast/episodes.json` in the same PR; the guest gets the full episode and clips. | unchanged |
| 5b. Wrap-up | The day the last short posts (about a week after the episode): one threaded email that closes the run and asks for guest recommendations (see *The wrap-up email*). Goes to the guest and anyone they looped in (comms, assistant). | unchanged |
| 6. Day 7 after release | One short email with three concrete things we could build for them, drawn from the call notes. One sentence each, no price. | `Scoping`, `project_type = Build` |
| 7. Reply | A proposal for a 2 to 4 week build, priced from the current private rate card with a deposit plus delivery split, in the order `gtm/playbooks/discovery-and-proposals.md` (marketing repo) sets. Terms are proposals until accepted. | `Proposal Sent` |
| 8. Deposit paid | The build runs. | `Won` |
| 9. Delivered | Testimonial request and a post-mortem in the private guest folder. After three paid, completed, reviewed builds, review the rate. | unchanged |
| No reply after 3 touches, or a decline | Close it honestly. | `Lost`, `lost_reason` set |

No new stages, no new list; a guest is an agency lead with a different first touch. This
file is public: no names, emails, deal terms, price figures or the exclusion list here.

### The invite

40 to 75 words: one real reason for writing, one sentence about the show, one specific
question. The hook is the only line that takes research; everything else is written fresh
for each guest. Operator rulings from the 2026-09-22 run (five rounds of review copies)
are marked; treat them as defects to check before every review copy, not style tips.

```
Subject: Interview request: {{topic, a few lowercase words}}

Hi {{first_name}},

{{HOOK: the specific thing they said or did about AI in their business. The phrase that
names the source ("your transparency report", "told Billboard") links to it.}} {{One
question about it that only they can answer.}}

I host the Recoup Podcast, 14k YouTube subscribers. {{A plain ask, worded differently
from every other email in the batch.}}
```

Checklist before any review copy leaves (each one was a real defect on 2026-09-22):

1. **Subject is `Interview request: <their topic>`**, e.g. `Interview request: the
   transparency report`. Not `Recoup Podcast: <Name>?` and not a headline.
2. **No sign-off in the body.** The house footer already carries the name; a name line
   above it is redundant. Every guest email, review copies included, ends with that footer:
   `templates/email-signature/` (see "The house footer" below).
3. **No stock close.** "Up for it?" and its cousins ("worth it?", "still open to it?") read
   as automation, worse when repeated across a batch. End on the specific question or a
   plain ask that no other email in the batch uses.
4. **Run the whole `unslop` skill, including its final self-audit ("what makes this
   obviously AI-generated?"), per draft and across the batch.** No sentence may appear in
   two emails of the same batch; the podcast sentence is the usual offender. Cut
   unverifiable claims ("nobody talks about this"), flattery ("so you'd know") and invented
   reactions ("the line I keep thinking about"). Never record "unslop: done" unless the
   self-audit happened.
5. **Link the source.** Any piece the body mentions (a post, report, column, interview)
   carries a hyperlink to it on the phrase that names it; the plain-text part prints the
   URL after the phrase. Open every URL before the review copy.

- **Hook:** one fact, one source, dated inside the last 12 months and read at the source.
  Research tools mis-attribute quotes between people and summarisers paraphrase; confirm
  the exact words on the page. No AI statement found means they are not a fit for this
  funnel; if the operator still wants the guest (a history episode), flag it in the lead
  file and let them decide.
- **Links:** "Recoup Podcast" links to
  `https://recoupable.dev/podcast?utm_source=email&utm_medium=invite&utm_campaign=<yyyy-mm>&utm_content=<lead-slug>`
  so a visit attributes to one guest; review copies use `utm_medium=review` so internal
  clicks never count. The source link is the only other link in the body. No booking link in
  the body of a first touch; scheduling comes after they say yes. The house footer's links
  (LinkedIn, Schedule a meeting) are exempt: the footer stays whole on every email.
- **Before sending:** email verified; not a customer or a live agency lead (CRM and login
  records, read-only); not on the exclusion list; a review copy in the operator's inbox;
  the exact draft approved by the operator. Ten a day is a target, not an approval.
- **After sending:** sent copy, source links, provider id and approval evidence go in the
  private guest folder; the CRM note names the file; a dated follow-up task (+5 business
  days) written as a runbook.

### Nudges

Silence after 5 business days gets one nudge, sent as a reply in the invite's thread
(`In-Reply-To` and `References` set to the invite's Message-ID, subject
`Re: <invite subject>`). Second nudge at +10, `Lost` at three touches.

- **Lead with value, not the follow-up.** Open on a dated news item they likely missed that
  bears on the interview question: a comparable deal, ruling or filing, linked and read at
  the source. Pick the small press release over their own partner's announcement, which
  they already know. Never open with "following up", "bumping this", "in case it got
  buried" or "one more angle"; those read as a pitch.
- **State the contrast flat.** When they have a comparable deal of their own, one plain
  sentence on how it differs ("With <buyer> you kept a JV to keep signing."), then the
  question. Without one, tie the news to the thing they said in the invite's hook. No connective framing
  ("You went the other way", "That difference is").
- **Link one reference episode** if the invite didn't: a past episode in their language or
  on a close topic, `utm_medium=nudge`. Open it before the review copy.
- **Close with a plain time ask**, e.g. "What's your availability?". Still no booking link.
- **Re-run checklist items 2 to 5 on the draft before the review copy**: no sign-off, no
  stock close ("Up for it?", "Still open to it?"), the full unslop self-audit, every link
  opened.
Nudges drafted and never sent are the common failure: check for them at the start of
every run.

### Running the day

- **Start with status, not research.** Provider `last_event` for every sent invite (only
  `bounced` means anything within minutes of sending; `opened`/`clicked` in the first
  seconds are mail scanners), per-lead page views by `utmContent`, due follow-up tasks and
  any unsent nudge drafts.
- **Check the research budget first.** A lead-research agent that runs out of credits
  mid-run leaves the day short; confirm the balance, run the named-person enrichment
  early (it is the cheapest source of verified addresses), and say plainly when the list
  is short and why instead of padding it.
- **Verification ladder:** an address published by the person (best), an SMTP `RCPT TO`
  probe with a random-address control (works only on Google-hosted mail; Outlook,
  Proofpoint, Rackspace and small hosts reject or drop the probe), then an enrichment
  address on a catch-all domain, where a bounce on send is the only signal. Never guess a
  pattern.
- **Login-record lookups:** some identity APIs sit behind a bot filter that rejects
  default HTTP-library user agents with 403; a 403 there is not a permission answer. Use
  curl or set a user agent before concluding access is broken.
- **Show the whole draft, send review copies of every round.** The operator reviews in
  their inbox; each fix round is a fresh review copy, and the approval quote goes in the
  sent record.

### Booked: the timeline PDF

Every booking gets the same follow-up, sent the day the time is confirmed (by the guest
picking a slot, by their booking page, or by the operator booking on the guest's own
scheduler). Nothing about the recording is left to the calendar invite alone.

1. **Fix the calendar invite first.** Title `Recoup Podcast recording: <Guest Name>`, the
   recording-studio link as the location, and the scheduler's auto-generated video link
   and reschedule text removed. A guest who books through our own sales scheduler gets its
   meeting link and sales description: replace both with the studio link and the house
   recording description. A booking made on the guest's own scheduler carries *their*
   video link; the guest must get ours from us.
2. **Build the timeline PDF.** One Letter page, house style (`references/pdf-house-style.md`),
   titled *Your episode, step by step*, with the guest's name, title and company, then a
   *Recent episodes* strip: the latest three published episodes, each with its official site
   cover (`https://recoupable.dev/podcast/<slug>-wide.jpg`), release date, guest and company.
   Three numbered steps, each with a real date:
   1. *Your interview outline arrives*: the date, 48 hours before the recording.
   2. *We record*: date and time in the guest's timezone, the studio named, "join from the
      link in your calendar invite", scheduled length and expected recording length.
   3. *It goes live, and we tag you*: where it goes out (show platforms and socials) and
      **who we tag**: every account for the guest and their companies, each one checked on
      the platform before it goes in.
   Close with "Anything off?": reply to change the tag list before anything goes out.
   Store the HTML beside the PDF in the private episode folder (`episodes/<date>-<slug>/`).
3. **Send it as a threaded reply.** `Re: <invite subject>`, `In-Reply-To`/`References` on the
   invite's Message-ID, BCC the cofounder, PDF attached. Body is two sentences: they are
   confirmed for the Recoup Podcast (linked, `utm_medium=reply`) at the date and time, and the
   attached one-pager covers next steps (outline date, the studio, the tag list). The
   send-path gotcha: a payload with a PDF attachment overflows a command-line argument, so
   pipe it to the HTTP client from stdin.
4. **Approval as usual:** the exact draft and the PDF shown to the operator; a review copy
   when they ask for one. The approval quote goes in the sent record.
5. **Close out:** stage `Call Booked`, the sent file names the PDF, and two dated runbook
   tasks: the guest brief 48 hours before, and a studio test the day before.

A confirmation without the PDF is incomplete: the timeline is what makes a cold guest show
up prepared and makes the tag list theirs to correct before publication.

### 48 hours before: the guest brief

One Letter page in the guest's language, same brand kit as the timeline: a topic label linked to its
source, the episode question as the headline, the guest line, a date / time (guest's timezone) / length /
studio strip, a short "no script" intro, six or seven timed segments to about 30 minutes (one marked as the
big one; each tagged *Your story* or *In the news*), a quickfire row, a "one thing to bring" card and a "how
it works" card with the studio link. Every prompt rests on a public, dated source read at the page, linked under it. Prompts follow *Writing the prompts to be read aloud* below.

1. **Research** (save `research.md` beside the brief): career, company news, the guest's own words in the
   last 12 months, two or three trade-news items from the last quarter, and the tag list. Pull the guest's
   LinkedIn and Instagram posts through the Recoup API: create a research artist
   (`<Guest> (podcast guest research)`), set its `profileUrls` (`LINKEDIN`, `INSTAGRAM`), read the social ids from
   `GET /api/artists/{id}/socials`, then `POST /api/socials/{social_id}/scrape?posts=20` and poll `GET /api/apify/runs/{runId}`. `posts` is a query
   parameter; in the body it is ignored and LinkedIn returns the profile only. Their most-liked recent post
   is often the best hook.
2. **Scope:** honour any topic the guest ruled out; leave off controversy the guest has not raised and flag
   it to the operator; material the guest sent privately shapes the questions but is not cited.
3. **Build and render:** start from the latest sent brief's HTML in the private episode folder
   (`episodes/<date>-<slug>/guest-brief/guest-brief.html`), render with
   `scripts/build_pdf.py --max-pages 1` and read the preview. A page that spills with room
   to spare usually has an unbalanced `</div>`.
4. **Email:** threaded reply, brief attached; one line on where the conversation starts, the studio link,
   and an answer to anything the guest asked (a late start, a time zone). No consent ask, no sign-off.
   Review copy, approval, send, then close out: sent record, email log row, README status, CRM note,
   brief task completed, studio-check task.

### Writing the prompts to be read aloud

The host reads each segment's prompt nearly verbatim during the take, so every prompt is a spoken question
first and a document second. Rules from coding 195 host questions across CNN, Bloomberg, Fox News, All-In,
Moonshots and TBPN (2026-12; research in Business `content/podcast/reference/anchor-questions-2026-12/`):

1. **Setup, then one short ask last.** One or two short sentences of setup, then a question of 12 words or
   fewer that ends the prompt. No prompt ends on a command ("Walk us through...", "Talk about...") or a list of
   asks. If the setup needs more than about 30 words, cut it rather than restating.
2. **At most two numbers, rounded, as words you'd say.** "About seventeen billion", not "$17 billion+".
   One number per sentence. The full figures go on the screen graphic or in the host plan, never stacked
   in the question. No symbols that don't read aloud ("+", "~", "/", parentheses).
3. **Give the guest something to push against.** Prefer the host's own read ("It feels like everything's for
   sale."), a critic's view in someone else's mouth ("Some would say..."), or the guest's own words quoted back
   ("You wrote that..."), over a neutral request for a summary.
4. **End on a choice, a forecast or a plain why/what.** Either/or ("the majors, or the indies?"), "how long
   until...", or a yes/no that invites the reason. One ask per prompt; the quick round is the only list.
5. **Write it the way it's said.** Contractions, "you" (never the guest's title), a spoken opener where it
   helps ("So,", "And,"), the guest's first name only at the first question. Read every prompt aloud before the
   review copy; anything you stumble on gets rewritten.
6. **Sources sit under the prompt, not inside it.** The prompt carries no links; a small "Sources" line under
   it links each public, dated source the prompt relies on, so the guest can check and the host doesn't
   read link text aloud.
7. **Follow-ups live in the host plan.** For each segment, one or two short follow-ups (10 words or fewer:
   yes/no, either/or, "So you're saying...?") go in the episode `plan.md`, not on the guest's page.

Checklist per prompt before the review copy: words in the prompt (aim 20 to 40), words in the final ask
(12 or fewer), numbers (2 or fewer, rounded), ends on a question mark, no link or symbol inside the prompt.

### Right after the recording (same day)

The recording is the discovery call; close it out before anyone opens the raw files. Learned on the
2026-10-13 run, where the release plan, two deliverables and their dates were agreed only on tape.

1. **File the recorder notes** in the private episode folder (`episodes/<date>-<slug>/recording/`):
   the summary and the transcript, verbatim as pasted, each with a header that says where the interview
   starts and ends and what is off air. Above the pasted summary, write what was agreed off air: release
   date, every deliverable promised with its date (clip folder, live links, analytics), tag handles, cuts
   or off-the-record requests, and any correction the guest made. Then two lists: the recorder's
   mishearings (names, companies, products), and **claims to check before any card**: every figure the
   guest gave, anything the guest corrected on tape, and dates that contradict the record. Check the
   plan's never-raise items were not raised.
2. **Write the episode README** status: recorded, release and deliverables as agreed, next steps.
   Update the plan's status line and the guest's email index.
3. **CRM:** a note naming the files; complete the outline task; one dated runbook task per promise made
   on tape, plus release day and the day-7 email. **Day 7 counts from release, not from the recording.**
   The stage stays `Call Booked` until the episode is live.
4. **Collect build angles** for the day-7 email while the call is fresh: each workflow the guest described,
   with the numbers they gave. Not an offer until drafted and approved.
5. **Hand over to post-production** at the raw files (`recoup-internal-podcast` → `references/podcast-episode.md`).

### The house footer

Every guest email ends with the house footer from `templates/email-signature/`: the Recoup icon,
a vertical bar, the bold name, "Cofounder, Recoup", then `recoupable.dev · LinkedIn · Schedule a
meeting`. It goes out whole on every email, first touches included; the Links rule above limits
the body, not the footer. Read the files; do not retype them. Send `html` and `text` both, with `signature.txt` at
the end of the text part.

- **Resend (from `sweetman@recoupable.dev`, with `reply_to: sweetman@recoupable.com`):** attach `recoup-icon-black.png` with
  `content_id: recoup-icon`; `signature.html` already points at `cid:recoup-icon`.
- **Gmail connector (from `sweetman@recoupable.com`, e.g. a reply on a thread the guest started
  there):** the send tool strips hosted images, so the icon must be an inline attachment. Attach
  `recoup-icon-black.png` with `inline: true` and change the `img` src to `cid:attN`, where N is its
  position in `attachments`. Read the sent copy back and confirm the `img` survived before telling
  the operator the review copy is right; a blank first cell means the icon was dropped.

### The live-links email (release day)

Sent the day the full episode is live, after the first short posts, so the guest has every link before
anyone else shares it. It delivers what was promised on tape: the links, the clips folder and the tag list.

```
Subject: Re: <invite subject>        (threaded on the guest's latest message)
To: the guest + anyone they looped in; CC the cofounder; BCC the operator

Hi {{first_name}},

The episode is live: {{episode title}}.

YouTube: {{youtu.be link}}
Spotify: {{episode link}}
Episode page: {{site episode URL}}?utm_source=email&utm_medium=reply&utm_campaign=<YYYY-MM>&utm_content=<guest-slug>

We cut {{n}} short clips and are posting one a day through {{last day}}, starting today with
"{{clip 1 hook}}". The attached one-pager lists every clip, the day it goes out, and a link to watch it.
All {{n}} are in this folder as vertical, captioned videos if you or your team want to post any of them:
{{Drive folder link}}

Each post tags {{you and the company, per platform, only the tags actually used}}.

Is there any clip you'd rather we not post?
```

**The attachment: a one-page clips sheet.** Lockup header, "One clip a day, <first> to <last>", the guest
line (name, role, company link), then a grid of clip cards (cover still, day and date, hook, "Watch clip"
linking that clip's file in the Drive folder; today's card marked "Live today", or the guest's own pick
marked as theirs), a full-episode card (YouTube, Spotify, the Drive folder) with the tag line, and a forest
"Share any of them" note. Same brand kit as the guest's other PDFs. Card stills are the shorts' own covers
(scaled to 360x640); hooks are the approved clips table, word for word; each link is that clip's file in the
Drive folder. Generated from a `clips.json`:

```
python3 scripts/podcast_clips_sheet.py clips.json --brand <recoup-sky brand kit> \
  --out clips.html --pdf recoup-podcast-clips-<guest-slug>.pdf
```

  Keys and a runnable example: `templates/podcast-clips-sheet/clips.example.json`. The script fails on a
  missing still or link, more than one page, or an em or en dash. Read the rendered page before attaching.
  Store the JSON, stills, HTML and PDF in the private episode folder (`episodes/<date>-<slug>/release/clips-sheet/`).

Rules:

1. **Share the folder on send day, then check it signed out.** Set the Drive folder to "anyone with the
   link: viewer" just before sending; the folder and one clip URL must load without a login. Until then
   every link in the email and the PDF is a dead end for the guest.
2. **Only what is true today.** Tag only the platforms and handles the posts actually carry; a platform
   promised on tape but not posted to is left out, not listed.
3. **Same send path as every guest email:** threaded reply (`In-Reply-To` = the guest's latest Message-ID,
   `References` = the whole chain), review copy to the operator first, exact draft approved, then send;
   approval quote, Resend id and the review copy id in the sent record.
4. **Close out:** guest email log row, episode README "Released" status, CRM note and the release-day
   runbook task completed. The wrap-up and day-7 tasks stay open.

### The wrap-up email

Sent the day the last short goes out, so the guest hears "it's done" from us instead of
noticing the posts stop. It has two jobs: close the run with a thank-you, and turn the guest
into the source of the next guest. First run 2026-10-11. Write it on that day; the day-7
build email is a separate decision (see below).

```
Subject: Re: <invite subject>        (threaded on the latest message in the guest thread)
To: the guest + everyone they looped in (comms team, assistant); CC the cofounder

Hi {{first_name}}{{ and comms contact first_name}},

The last of the {{n}} clips went out today, so the episode run is complete. Thank you {{both}}.
{{One line acknowledging something they actually did, e.g. listened, reshared, posted a clip;
leave it out if nothing happened.}}

Attached is a one-page recap of the episode and how each clip did, plus a spreadsheet with every
post on every platform, so you can reshare whichever channels suit you. The video files are
still in the folder if you'd rather post from your own accounts: {{clips folder link}}

One ask before we close the thread: who should we have on next? {{Their strongest point from
the episode, restated as they made it}} is the thread we want to keep pulling, so we're looking
for {{two or three kinds of people tied to that point, e.g. the other side of the deals they
described}}. If someone comes to mind, an intro or just a name helps.

Recoup Podcast: https://recoupable.dev/podcast?utm_source=email&utm_medium=reply&utm_campaign=<yyyy-mm>&utm_content=<guest-slug>
```

**The attachments: a one-page recap and every post.** The guest gets two files.

- **Spreadsheet (the links):** one row per post, `item,title,date,platform,account,url,views,metric,as_of`
  (item is `Full episode` or `Clip <n>`), built from the post ledger, every URL opened (200) before it goes
  in. `Full episode` rows are only the places the whole episode plays (YouTube, Spotify, Apple); a launch
  post that carries a clip is a clip post, not the episode (the first run listed the LinkedIn launch post
  as the episode, caught by the operator). `views` is the platform's own count pulled that day (YouTube
  views, Instagram plays, LinkedIn and X impressions), blank where none is readable (Spotify, Apple).
  LinkedIn impressions: `GET /api/posts/{id}/stats` with each LinkedIn post's id from `POST /api/posts`.
- **PDF (the executive summary, not the links):** the episode recap (title, published date, length, a
  two-sentence summary, five takeaways, three of the guest's lines word for word, the full-episode links)
  and a table of how every clip did by platform, with the top clip marked. Summary and takeaways come from
  the published description and the verified clip copy; every quote is checked against the transcript.
  Generated from the spreadsheet plus a short `summary.json`, so the numbers never disagree:

```
python3 scripts/podcast_wrap_summary.py <guest>-recoup-podcast-posts.csv summary.json \
  --brand <recoup-sky brand kit> --out recap.html --pdf recoup-podcast-recap-<guest-slug>.pdf
```

  `summary.json` keys: `guest, role, company, role_url, slug, campaign, label, length, summary,
  takeaways[], quotes[], as_of, sources` (the footer line: when the numbers were pulled and what each
  platform's number means). It uses the same brand kit and layout as the guest brief and the timeline PDF
  (lockup header, sky labels, the meta strip, pale card, forest note), so the guest's three PDFs read as one
  set. The script fails on more than one page or an em or en dash. Read the preview before attaching.
  Store the CSV, JSON, HTML and PDF in the private episode folder (`episodes/<date>-<slug>/release/wrap-up/`).

Rules:

1. **Make the guest ask specific.** Name the kinds of people, tied to the guest's own point on
   the episode. "Any recommendations?" gets a polite "I'll think about it" and no names.
   Check the guest pipeline in Business (`content/podcast/leads/`) first: when it holds a warm path through this guest, ask for that
   person (or company) by name. When the guest's network has no path to catalog rights holders,
   keep the kinds-of-people ask rather than naming weak names. A client guest gets no ask.
2. **Only real things.** A number (views across the clips, a tagged visit count) goes in only
   if it was pulled that day, with the pull time on the page; a reshare or post is acknowledged only if it happened.
   Otherwise leave both out rather than estimating.
3. **Address everyone who was looped in.** A guest's comms team often joins the thread after
   recording; they are the people most likely to repost later, so they get the folder link too.
4. **Same send path and checklist as every guest email:** threaded reply, no body sign-off,
   no stock close, unslop with the self-audit, review copy in the operator's inbox, exact
   draft approved, approval quote in the sent record.
5. **Late is still sent.** If the day passed, open with one line owning it ("Sorry this is two
   weeks late."), then total views and the top clip with its count where the platforms report them, pulled fresh
   that day; replace "went out today" in the template with "all {{n}} clips are out".
6. **Clips folder and Gmail threads.** Upload the clips with the `gws` CLI (the Drive connector
   can't take 10 MB+ files), share it anyone-with-the-link viewer, and open the folder and one clip
   signed out. When the guest thread lives in a personal Gmail
   account Resend can't thread from, create a Gmail draft as a reply; the operator attaches what the
   connector couldn't. Once every attachment and edit is in, and before send, verify the saved draft
   in RAW format (other formats omit attachments):
   recipients, CC, each attachment matches the local file, and links are direct, not
   `google.com/url?q=` redirects.
7. **Close out:** sent record (the UTC send time and its Central Time conversion), the guest's email log row, the episode
   README "Run closed"; a day's batch of wrap-ups ships as one Business PR. Every name they send
   becomes a lead with `lead_source = Podcast` and "referred by <guest>" in the first invite's hook research.

**Wrap-up vs. day-7.** The shorts run one a day for seven days, so the wrap-up and the day-7
build email can fall on the same day. Don't send two emails in one day. Send the wrap-up
first; send the day-7 build email only if the call surfaced a real build, and a few days later
in its own thread. A guest who is not a build lead (a consultant, a peer) gets the wrap-up only.
No service pitch inside the wrap-up itself, and confirm each build email with the operator first;
an existing client's next build goes through their client scope, not this email.

### The day-7 follow-up

Subject `Three things we could build for {{company}}`. One line from the recording, then
three numbered sentences, each naming a workflow they described, what we would build, and
the result they would see. Close with one question: which of the three is worth a 20 minute
call. No price, no deck, no link but the episode.

### Measure

Vercel Web Analytics on `/podcast`: `podcast_platform_clicked`, `podcast_episode_clicked`,
`subscribe_submitted` (source `/podcast`), `podcast_guest_requested`. In the CRM: guests by
`lead_source = Podcast` at each stage, and the count that reached `Won`. The number that
matters is paid builds per ten invites; report it monthly against the invite batches by
`utm_campaign`.


## Episode packaging and production

Episode copy, the cover spec, guest photo sourcing and Spotify for Creators edits live in the
`recoup-internal-podcast` skill (`references/podcast-packaging.md`), with post-production and shorts.
