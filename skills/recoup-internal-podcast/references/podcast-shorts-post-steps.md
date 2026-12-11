# Shorts: the manual steps after each post goes live

`POST /api/posts` publishes the video and caption. Everything else is done by hand on every short, every day,
after it is live: the X link reply from the company account, X likes and reposts from both the company account and the
owner's personal account, the LinkedIn @-tags, first comment and likes, the YouTube Short's related video, and the
Instagram Collab invite. The owner does the Collab invite in the app.
The agent does the rest in the owner's Chrome, one batch at a time. The owner has pre-authorized every live
short, so no "go" is needed. A scheduled job on the owner's always-on machine can run this: every 30 minutes it
checks for clips whose posts are all live (section 1), then runs the agent in Chrome on those clips, keeps a done
list and a skip list (a clip on the skip list is paused), and emails the owner a report after each batch.

## 1. Confirm the posts are live

Read the post ids from the clip's `publish/sN/schedule-results*.json`, written when the clip was scheduled
(one key per platform, `ig` / `x` / `yt` / `li`, each with the `id` and `status` from `POST /api/posts`
and the requested `publish_at`). Check each with `GET https://api.recoupable.dev/api/posts/{id}?account_id=<publishing account>`
(`x-api-key`). Skip `cancelled` rows (replaced posts, or platforms §6 handed to the guest's team). Every
other platform must say `posted` with `text_verified: true`; the response carries the live URL (X status, LinkedIn `ugcPost` URN, YouTube
watch id, Instagram reel). A clip still `scheduled` is not touched.

## 2. Copy for each language

Keep the copy in the clip folder (`li-first-comment.txt`), and type it rather than paste it.

| | English short | Other-language short |
|---|---|---|
| X reply | `Full episode: <episode page>?utm_source=x&...&utm_term=<sN>` | `<"Full episode" in the language> (<language>): https://youtu.be/<that language's episode id>` |
| LinkedIn first comment, line 1 | `Full episode (English): https://youtu.be/<episode id>` | same shape, that language's episode |
| LinkedIn first comment, line 2 | episode page with `utm_source=linkedin...&utm_term=<sN>` | episode page with `utm_term=<sN>` |
| YouTube related video | full episode on the English channel | full episode on that language's channel |

The episode page's link preview is English only, so another language links its own YouTube episode first,
which shows the card in that language. `utm_term` is `s1..s7` as in `podcast-shorts.md`; when one episode
ships in two languages, prefix the language (`en3`, `es3`) so the two runs stay apart.

## 3. X (switch to the company account first)

1. Open `x.com/<company>/status/<id>`. Chrome may open on the owner's personal account. Switch from the
   account button at the bottom left, every session.
2. Like the post, type the reply in the reply box, wait for the link card, then click Reply.
3. Repost it (Repost, not Quote) from the company account.
4. Like and repost it from the owner's personal account too: switch accounts, like it, repost it, then switch back.
5. Check that the reply shows in the thread. Scrapers like fxtwitter can be slow to update the reply count.
6. **Check the likes on `x.com/<company>/status/<id>/likes` and the reposts on `.../retweets`, opened as the company
   account.** Only the author can see those lists, and both accounts must be on each. Don't trust the heart or the count: after an account switch they
   show the previous account's state, and they can take minutes to update. If one is missing, switch to that account,
   like or repost again, switch back to the company account and re-check the list.

## 4. LinkedIn (company page)

1. **Tag the guest and their company.** In the post's ⋯ menu, choose Edit post. Move the cursor with the
   keyboard (cmd+ArrowUp, then ArrowRight × the character offset; a blank line between paragraphs counts as 2),
   select the name with shift+ArrowRight, type `@<first word>` and choose the right entry from the list (the
   person whose headline names the company; the company's full page name). **Tag whichever name comes later in
   the text first**, so the offsets for the earlier name don't move. Check that both names are bold, then Save.
2. **Switch identity**: click the avatar next to the like button, choose the company page, then Save. The box
   should read "Comment as <company>".
3. Like the post as the company page.
4. **Post the first comment from the browser, never through the API**, because a comment posted through the
   API shows no preview image. Confirm the box still reads "Comment as <company>". Type line 1 followed by a
   space, wait for the preview card *with its image* (if it has none, delete the link and type it again), press
   End, then shift+Enter, type line 2 and click Comment.
5. Last, like the post as the owner's personal profile (switch identity), so the switch can't move the comment
   to the wrong account. Check the post's reactions list (or the "reacted with" labels) names both accounts,
   then switch the identity back to the company page.

## 5. YouTube related video (Studio)

1. **Studio's active channel must own the Short.** If it doesn't, the edit page may still load, but the related-video
   picker comes up empty ("No matching results" for every search) or Studio shows "Oops, something went wrong".
   Switch from the avatar: Switch account, then pick the channel, and reload the video.
2. Under Audience, set "No, it's not made for kids". If it is blank, the Short won't save.
3. Click Related video, choose the full episode (the landscape tile with the episode title), then Save.
4. Check it on the live Short:
   `curl -s -A "Mozilla/5.0" https://www.youtube.com/shorts/<short id> | grep -o '"videoId":"<episode id>"' | wc -l`
   should return 1 or more.

## 6. Shorts the guest's team posts

When the guest's team posts some shorts on their own Instagram or YouTube, cancel ours on those platforms only,
and only while they are still `scheduled` (`DELETE /api/posts/{id}?account_id=...`); never delete a post that is already live.
Our X and LinkedIn posts stay, and still get §3 and §4. Record which clips they post in the run log, so a later
session doesn't report the missing posts as a failure.

## 7. Record and hand off

After each batch, append to the podcast run log: which clips and steps were done and verified, the channel
gotchas you hit, and what is left (the owner's Collab invites, the next clip's post time). Report to the owner
in a table with one row per clip and links to the live posts. When the owner approves a clip, add who and when
to the log.
