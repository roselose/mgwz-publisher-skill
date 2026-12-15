# Publishing Guardrails（护栏）

> 与 references/RULES.md 配套：RULES.md 是发文规则唯一来源，本文件是执行纪律（核对、冷却 gate、工人边界）。路径中的数据文件均位于独立数据目录 `data/`。

## Read only what the round needs (2026-11-24 optimization)

- Each round reads only `data/STATE.md` (queue state) and `references/RULES.md` (the consolidated rulebook), plus the one CSV row STATE.md points to.

- Never read RECORD.md (21MB archive) in full. For a targeted check use `head -3`, `grep TICKER`, or `sed -n 'LINEp'` and read only the returned lines. The main agent splices publish records into RECORD.md by line number, never by loading the whole file.

- Never read long-term memory files, past dated logs, other companies' work directories, or PATCH_QUEUE.md in full. Before appending to PATCH_QUEUE.md, `grep TICKER` for existing entries only.

- When a rule changes, update RULES.md only. The cron body carries no rule text; it only points to STATE.md and RULES.md.

## Snapshot a cover redo before touching it

- Capture the live post state before any redo work, store it where worker and checker can read it, and refuse to start when the snapshot read fails.

## Replace only the cover and prove nothing else moved

- Change only the featured media id and the cover image reference, leave every other field as captured, then compare the live post field by field against the snapshot and revert any unauthorized difference before reporting.

## Triage a publishing stall by liveness, not by clock alone

- Check recent activity before touching a long running round, leave it alone when it shows recent activity, and treat it as dead only when it shows no activity and its marker has outlived normal step time, then stop it, clear its marker and rerun that one article.

## Treat a browser approval wait as a blocked source, not as live work

- Treat a browser step that waits for user approval as a blocked source, abandon that source for the current article, finish from Wikipedia, Yahoo, SEC and Wikimedia, and report the skipped site in the round receipt.

## Read coalesced rounds as yielding, not as failure

- Treat a cancelled round with a coalesced reason as yielding to an in progress round, and keep the cooldown and the one article per round limit intact during any recovery.

## Apply the standing merger, delisting and rename rule without asking

- Never ask the user to choose how to handle a pending merger, acquisition or privatization that would change the company name or ticker, a delisting, or a confirmed rename, because the user set a standing rule for these cases on 2026-12-10 and RULES.md section 18 carries the full text.

- Publish a company with a pending merger, acquisition or privatization under its original name and ticker, note the pending agreement in the first paragraph, and record the case in MERGER_TRACKING.md for the Friday check after 16:00 New York time.

- When the Friday check finds the deal terminated or failed, or the company acquired and delisted or privatized, update the original article with the latest position.

- When a merger completes with a new name and ticker, rewrite the article fully under the new name, note the original name and rename date in the first paragraph, replace the URL slug with the new ticker, and produce a new cover while removing the old cover from the article without deleting it from the site.

- Publish a voluntary or confirmed delisting as a historical article under the original company, and publish a delisting notice with a move to OTC as a normal OTC article.

- When a business transformation confirms a rename with a new ticker, turn the original company article into a historical article and publish a new article under the new name, ticker and business.

- Verify the deal, delisting or rename status from the filing and the live quote before you publish, and never hold the queue or skip the article while waiting for a user choice on one of these cases.

## Dig for the logo before falling back to text, and verify it on the cover before publishing

- Search Wikimedia Commons, the English Wikipedia infobox and the company website for an official logo before you use company name text on a cover.

- Look at the finished cover before you publish it and confirm the logo is present, transparent and free of any backing block.

- Read every word of the logo subtitle against the background and reject the cover when any subtitle word is unreadable, even when the main wordmark is clear.

- Treat a flat hard edged rectangle of any colour behind a logo as a backing block and reject the cover.

- Place a light logo that needs a dark area on a naturally dark part of the background image that has texture, gradient and depth, and never add a flat block and never change the logo colour.

## Verify a post from content.raw, not content.rendered

- Read a post for verification from content.raw with context set to edit, and check the live front page as well.

- Never use content.rendered for verification, because it carries injected directory content and is truncated, so body strings cannot be found in it.

## Carry a built draft through to a verified publish

- Treat a built draft as unfinished work, not as a finished round, and check for unpublished drafts at the start of every round and again before the round ends.

- Check the time since the last verified publish from modified_gmt before you end a round, publish each pending draft yourself after your own live check or hand it to the next round with an explicit pending note, and never end a round silently while a draft waits unpublished.

- Report a gap since the last publish when it grows, and name the pending drafts and the next publish step instead of reporting draft success alone.

## Verify a worker claim yourself before you trust it

- Let workers build drafts only, and never let a worker publish an article, edit a published article, or write a record as the main agent.

- Re-read the live post yourself before you accept any worker claim that an article is verified, published, or unchanged.

- Re-check every fact yourself, including headcount wording against the filing text, and re-check the cooldown from the live modified_gmt value instead of trusting a timestamp a worker reports.

- For a Canadian company, check headcount against the annual information form rather than data vendors, and keep employee and contractor counts separate when the filing splits them.

- Treat a worker timestamp that disagrees with modified_gmt as a failed cooldown check, and hold the publish until the real cooldown has passed.

- Report an unauthorized publish or edit to the user at once, re-verify the article item by item, fix any real error you find, and correct the record to show what actually happened and when.

- Check tender offer and control filings as well as the 10-K and quarterlies when you verify a history section, since a tender offer can change the history after the last filing.

## Gate every publish on the latest live publish, measured by tool

- Before every publish call, list the recently published posts from the live site and take the latest modified_gmt value as the immediately preceding live state change.

- Treat a correction applied to a live post as a state change, so its modified_gmt is the predecessor when it is the latest value, and never measure from the publish date alone.

- Compute the elapsed seconds from that latest modified_gmt value to now with a tool, and do not use an assumed predecessor, your own last publish, or a timestamp a worker reports.

- When the computed elapsed time is under 300 seconds, wait until 300 seconds have passed and then query the live published list again immediately before you publish.

- Never call publish when the computed elapsed time is under 300 seconds, even when the target time is already visible to you.

- In a parallel instance, query the live published list again immediately before your own publish call, because another instance may have published after your earlier check.

## Recheck the live status of the post before you publish

- Read the post live status again immediately before your publish call and confirm it is still a draft.

- When the post is already live, do not call publish on it and apply your corrections by editing the live post only.

- When another instance published the post while you were checking it, treat your draft as superseded and merge only the corrections your check found into the live post.

- Record that the post was already live and name the corrections you merged, instead of recording a fresh publish.

## Chain every publish gate and the publish call so a failed gate stops the publish

- Chain the live status check, the cooldown computation, the placeholder scan and the publish call in one shell command with `&&` between each step, so a failed gate stops the chain before the publish call runs.

- Never separate a gate assertion from its publish call with a newline or a semicolon, because a newline lets the publish call run even when the assertion fails.

- Re-run the whole chain from the first gate when any step fails, instead of rerunning only the publish call on its own.

## Check the body for unresolved placeholders before you publish

- Search the body in content.raw for the literal string __COVER_URL__ before every publish call and refuse to publish while it is present.

- Search content.raw for any other unresolved placeholder of the form double underscore text double underscore and replace each one with its real value before you publish.

- When a placeholder is still present, fix the body in the draft and re-read content.raw to confirm no placeholder remains, then run the live status and cooldown gates again before you publish.

## Keep the publish step in the main agent only

- Never put a publish command, an edit command for a published post, the WordPress application password, or a REST publish credential in a worker task.

- Give a worker only the draft task, the company sources, and the local draft file path, tell it to return the draft text and not to call any publish or edit command, and check the task text before you spawn the worker and remove any publish instruction, publish command, or credential.

- At the start of every round, list recently published posts and unpublished drafts from the live site and compare that list with the record, so a worker publish shows up before you publish anything else.

- When you find a post a worker published without your check, set that post back to draft status at once when it is out of queue order, re-verify it item by item, trim any section over 300 words, and publish it again only when its turn arrives and your own live check passes.

- When a worker published post is already in queue order and passes your live check, keep it published only after your own re-measurement and re-verification, and still report the bypass to the user and correct the record.

## Publish pending drafts in queue order

- List every unpublished draft in record order before you publish anything in a round, publish the oldest pending draft first and work forward in record order, and never publish a later article while an earlier pending draft waits unpublished.

- Hold the queue only when the oldest pending draft waits for a user choice outside the standing merger, delisting and rename rule, and surface that choice instead of publishing a later article.

## Re-measure word counts yourself before you publish

- Count the first paragraph yourself from content.raw before you publish and never accept a worker word count, and count the products and services section yourself from content.raw in the same check.

- Trim any section over 300 words to 300 words or fewer before you publish it, treat a worker count that disagrees with your own count as a failed check, and re-measure the whole article before you publish it.

- When a worker already published an article, re-measure both sections from the live post at once and trim any over-limit section before you leave the article published.

## Check the actual permalink before claiming it is taken

- Before you claim a permalink is taken, fetch the actual bare URL for that ticker and confirm what it returns.

- Never infer that a bare link is taken from a similar ticker, because a longer code lives at its own link and leaves the short link free.

- When the bare URL returns no article, treat the bare permalink as available and use it, and do not propose a suffixed link on an unchecked assumption.

- When you present a collision to the user, name the live URL you checked and what it returned, so the choice rests on a checked fact.

## Leave a link conflict draft for the user to publish by hand

- When the bare permalink is genuinely taken by a live page, build the article as a draft on a suffixed slug and leave it as a draft.

- Use a suffixed slug that names the company, as with lu-lufax-holding for LU and mc-moelis-company for MC.

- Notify the user that the draft is ready and ask the user to publish it by hand, and do not publish the draft yourself.

- Never ask the user another options question for a link conflict, because the user set the draft only rule on 2026-11-30.

- When the user retracts a publish instruction, treat the retracted instruction as never sent and leave the article as a draft until the user publishes it.
