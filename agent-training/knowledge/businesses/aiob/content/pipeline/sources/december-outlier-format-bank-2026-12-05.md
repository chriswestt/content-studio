# December 2026 outlier format bank

Built 2026-12-05 (America/Los_Angeles) by Content Strategist, for Chris West / AIOB. Chris-facing pack: `/workspace/pipeline/out/reels-docx/Chris West December Viral Formats 2026-12-05.docx`. Raw pull and analysis: `/workspace/cs6-outliers/`.

## Why this exists

Chris, 2026-12-05 (t132u): “for December I want to go super open accordion and just copy videos that have already gone viral in my niche and other niches. For example the ‘ranking videos’ or the listicle videos, or the comment GIF video was one that I saw was an outlier for a lot of people.” Then (t133u): “we need to go out and find these outliers first.” Then (t134u): “I legit just want to copy it exactly.”

That last line overrides the older “spin the angle, never copy exactly” rule for December only. Remakes are 1:1 in format, words, on-screen text, shots, pacing and music style. Change only what must change so the video stays true for Chris: no invented life details, no income promises, never state AIOB's price, never name the original creator in the remake. Ranked / tier-list reels stay on business topics only. Skits and POV are logged but not recommended.

The daily 7am reel routine was not changed. This bank is for Chris to review before any mix change.

## Method

- Public, read-only catalogs only. No likes, follows, comments, DMs or posts on any account. Composio key was not used and was not printed.
- TikTok: yt-dlp flat playlists, logged out, newest 120 posts per handle. Window: last 90 days (180 days if a creator had fewer than 10 posts in 90 days). Posts younger than 2 days were excluded so incomplete view counts would not look like underperformers.
- YouTube Shorts: yt-dlp flat playlists, newest 50 per channel, ranked against that set's median (not a strict 90-day window — see Gaps).
- Instagram: mostly login-walled; not treated as a primary source.
- Outlier rule: views ≥ 2× that creator's own median in the window. Views, likes, comments and dates come from the public metadata.
- Deep pass on 185 selected videos (top multiples plus keyword hits for ranking, listicle, GIF, timer, vs, comment prompts): downloaded, 1 fps contact sheets, Tesseract OCR as a locator only, ffmpeg scene cuts, Whisper transcripts. Format tags and remake cards were written from those assets, then every number and URL in the bank was checked against the raw JSON, not invented.
- Writing / extraction: Claude Opus 4.7 for the first batches, then Codex after the org hit its Claude monthly spend limit. Fallback path is `/workspace/pipeline/bin/llm`.
- Secondary context only (not used as official stats): Volume public “what's working” pages for 2026-12-05, and Virlo's GIF-comment research page, used to locate the GIF-only prompt. All stats below are from our own pulls.

## Coverage

- 31 TikTok creators had enough in-window posts to compute a median (13 in or near Chris's niche: AI, business, money, entrepreneurship; 18 outside: finance, fitness, comedy, lifestyle, self-improvement).
- 13 public YouTube Shorts catalogs (Hormozi, Ottley, Saraev, Dan Martell, Cameron England, Andres Contreras, Ravi Abuvala, Daniel Iles, Cole Gordon, SooWei Goh, Codie Sanchez, Nik Setting, Ali Abdaal). Liam Ottley returned only 1 Short and was not used for a median.
- Plus 5 GIF-prompt example accounts found by search and then pulled with the same 2× rule (`special_edition_517`, `jaeee26`, `_mo.milli`, `kasiasworld_`, `emp.prjt`).
- Well over the 25-creator target. 185 videos downloaded and analysed; 184 analysed rows were 2× outliers (one Tori Dunlap “tell me” series item under 2× was kept only as series context).
- Niche handles that returned no public TikTok catalog (private, empty, or unresolved): including `codiesanchez`, `liamottley`, `nicksaraev`, `danmartell`, `ashtonhall`. Several of those were recovered via YouTube Shorts.

Raw files: `cat/*.json`, `yt/*.json`, `outliers.csv`, `creators.csv`, `selection.json`, `vid/`, `tr/`, `tr_hq/`, `frames/`, `bundles/`, `analysis_rows.json`, `families.json`, `mech.json`, `remake_cards.json`.

## The “comment GIF” format

Chris's name for it is accurate once you see the videos. It is **not** a video made of GIFs, and it is **not** a how-to about Instagram or YouTube GIF comments. It is a short video (usually 7–15 seconds) whose hook or CTA asks viewers to comment a GIF. The video is bait. The comment section is the content.

Mechanics, from five verified accounts:

- One persistent on-screen prompt for the whole clip, usually a scenario or a question, ending in “gif only,” “gifs only,” or “with one gif.”
- Almost no talking. A held pose, an object in frame, or a still meme, with music or a meme sound underneath.
- Zero or almost zero cuts. The viewer reads, then goes to comments to play.
- Comments are huge relative to likes. That engagement is the point.

We did **not** find this exact GIF-only prompt as an outlier inside Hudson Cosper, Tim Chao, or the other AI and business catalogs in this pull. Evidence for the exact format is from lifestyle and meme accounts. The closest money-niche cousin is Tori Dunlap (`herfirst100k`) silent “tell me…” prompt cards: same shot and comment-bait mechanic, but she asks for text replies, not GIFs. Those still ran as large outliers for her.

Related but different, and should not be confused with it:

- “GIFs to use” save-and-repost clips (e.g. emp.prjt). The video *is* a reaction GIF.
- “What's the context of this GIF?” talking heads (e.g. kasiasworld_, 384,300 views, 749.9×). High performing, but it is a question about a GIF, not a request to comment one.

### Verified GIF-only (or close) examples

- https://www.tiktok.com/@_mo.milli/video/7696492157594602766 — 323,100 views, 16,300 likes, 8,345 comments, 392.1× of a 824 median, Oct 14, 2026, 10s. Cleanest 1:1 copy: held pose, money scenario, “gifs only.”
- https://www.tiktok.com/@special_edition_517/video/7705856241158933773 — 498,700 views, 24,300 likes, 4,395 comments, 367.9× of a 1,356 median, Nov 8, 2026, 9s. Same format, object in frame. The car is not established as Chris's — format only unless he has a real visual.
- https://www.tiktok.com/@jaeee26/video/7682316612367600927 — 374,400 views, 40,600 likes, 25,600 comments, 436.9× of a 857 median, Sep 6, 2026, 10s. Static meme plus prompt. 25,600 comments. Dating topic is off-lane; swap only the question.
- https://www.tiktok.com/@herfirst100k/video/7683701647507229982 — 2.3M views, 50,000 likes, 9,729 comments, 178.3× of a 12,900 median, Sep 10, 2026, 8s. Money-niche cousin: silent “tell me” card, text replies rather than GIFs.

## Formats, ranked for a December remake

Ranked for a 1:1 remake, not by raw volume of podcast clips. The comment-GIF format is first because it is the cleanest copy and its median outlier multiple (207.3×) is an order of magnitude above the rest, even though fewer accounts in this pull used it. Then the formats that hit across the most creators and are straightforward to remake. Skits / POV are last and are not recommended.

| Rank | Format | Creators | Outliers | Median × | Highest × | Fully copyable in sample | Partial |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Comment-bait prompt (GIF-only / "tell me") | 5 | 6 | 207.3× | 436.9× | 1 | 3 |
| 2 | Listicle / rapid list | 8 | 10 | 8.8× | 54.0× | 3 | 7 |
| 3 | Talking head, one pinned take | 15 | 33 | 7.1× | 749.9× | 6 | 22 |
| 4 | Silent overlay + music | 7 | 12 | 5.7× | 178.3× | 3 | 9 |
| 5 | Ranking / tier list | 5 | 7 | 3.9× | 13.9× | 2 | 5 |
| 6 | Podcast / interview clip | 18 | 44 | 7.8× | 373.5× | 4 | 31 |
| 7 | Tutorial / screen demo | 5 | 5 | 5.4× | 131.7× | 1 | 4 |
| 8 | News / explainer voiceover | 4 | 9 | 5.1× | 2979.1× | 2 | 7 |
| 9 | Story / vlog with payoff | 12 | 16 | 6.3× | 34.1× | 0 | 13 |
| 10 | Stunt / challenge | 3 | 4 | 18.2× | 210.5× | 1 | 2 |
| 11 | Versus / comparison | 3 | 7 | 6.2× | 9.9× | 0 | 4 |
| 12 | Timer / countdown | 1 | 1 | 17.0× | 17.0× | 0 | 1 |
| 13 | Night selfie one-liner | 1 | 1 | 4.9× | 4.9× | 0 | 1 |
| — | Skit / POV (acted) [not recommended] | 11 | 14 | 14.2× | 96.3× | 1 | 8 |

### Breakdowns

#### 1. Comment-bait prompt (GIF-only / "tell me")

5 creators, 6 outliers, median 207.3×, highest 436.9×. Niche / YT-adjacent creators in this set: none in this sample.

- **What it is:** A short, roughly 7–15-second video displays a scenario or question asking viewers to answer with GIFs in the comments; the video is bait and the comment section is the content.
- **Hook:** Give viewers an easy-to-picture situation and ask for a GIF reaction: “Describe your dating life with one gif 😭” or “Your friend just stole $50M and sent you $5M saying - "Don't ask questions" How would you react? *gifs only*”.
- **Structure:** Show the complete prompt immediately → hold it while viewers read → let viewers supply the GIF answers in comments.
- **On-screen text:** Keep one readable prompt pinned throughout, including the instruction to answer with a GIF.
- **Pacing:** The six rows grouped in this family run 7.3–10.2 seconds with 0–2 detected cuts; they also include non-GIF questions and a GIF-to-use clip.
- **Edit style:** Use a static pose, still image or simple background with a persistent text block and optional ambient or meme audio.
- **CTA:** The prompt itself asks viewers to comment with a GIF.
- **Why it works:** A specific scenario gives viewers a low-effort way to express themselves and see other people's reactions.
- **Copy as-is:** Copy the full-length pinned prompt, short hold and GIF-only comment instruction 1:1.
- **Must change for Chris:** Use an AI or business scenario suited to Chris, and replace any personal claims or props that are not his.
- **Watch-outs:** The rows flag off-brand dating and car-flex prompts, a profane track and a meme-account format dependent on a reaction GIF.

**Best verified examples**

- https://www.tiktok.com/@jaeee26/video/7682316612367600927 — 374,400 views, 40,600 likes, 436.9x, Sep 6, 2026, 10s — “Describe your dating life with one gif 😭”
- https://www.tiktok.com/@_mo.milli/video/7696492157594602766 — 323,100 views, 16,300 likes, 392.1x, Oct 14, 2026, 10s — “Your friend just stole $50M and sent you $5M saying - "Don't ask questions" How would you react? *gifs only*”
- https://www.tiktok.com/@special_edition_517/video/7705856241158933773 — 498,700 views, 24,300 likes, 367.9x, Nov 8, 2026, 9s — “What's your reaction when you see my chopped top camaro (gif only)”

#### 2. Listicle / rapid list

8 creators, 10 outliers, median 8.8×, highest 54.0×. Niche / YT-adjacent creators in this set: AlexHormozi, AliAbdaal, CodieSanchezCT, andrescontrerasofficial, patrickbetdavid, sooweigoh.

- **What it is:** A presenter promises a set number of items and delivers them in sequence.
- **Hook:** Lead with the count and audience or payoff: “THERE'S 5 TYPES OF EMPLOYEES...” or “5 things a Grown Ass Man should NEVER do”.
- **Structure:** Promise the list → deliver numbered items with brief reasons or examples → end with a final item, takeaway or follow prompt.
- **On-screen text:** Pin the list title, mark individual items and optionally add speech captions or a visual framework.
- **Pacing:** The rows span 28.2–162.9 seconds and 0–60 detected cuts; some move rapidly through items in one continuous shot.
- **Edit style:** Examples use a locked talking-head shot or chalkboard, with speech captions and generally voice-led audio.
- **CTA:** Often there is no explicit CTA; examples include a follow request or a comment keyword for an offer.
- **Why it works:** A numbered promise tells viewers what they will get and gives them a reason to stay for the next item.
- **Copy as-is:** Copy the numbered-title format, sequential item markers and concise item-by-item delivery.
- **Must change for Chris:** Choose items and claims that reflect Chris's own knowledge and replace creator-specific offers with a truthful CTA.
- **Watch-outs:** Rows flag off-lane tough-guy topics, a second-presenter requirement and unverified personal revenue or experience claims.

**Best verified examples**

- https://www.tiktok.com/@patrickbetdavid/video/7704739641659772174 — 718,500 views, 47,400 likes, 54.0x, Nov 5, 2026, 65s — “5 things a Grown Ass Man should NEVER do”
- https://www.tiktok.com/@herfirst100k/video/7698475726873300255 — 534,900 views, 835 likes, 41.5x, Oct 19, 2026, 64s — “Business owners: How many of these do YOU have?”
- https://www.tiktok.com/@humphreytalks/video/7686203950709673246 — 673,400 views, 33,600 likes, 15.3x, Sep 16, 2026, 81s — “4 Things To Do With Your Money ASAP”

#### 3. Talking head, one pinned take

15 creators, 33 outliers, median 7.1×, highest 749.9×. Niche / YT-adjacent creators in this set: AlexHormozi, AliAbdaal, CodieSanchezCT, DanielIlesbiz, RaviAbuvala, aliabdaal, garyvee, grantcardone, hudsoncosper, leilahormozi, nicksaraev.

- **What it is:** A presenter delivers one central opinion or explanation directly to camera, often from a sustained setup.
- **Hook:** Open with a strong claim or challenge: “Here's the problem with AI offers right now and why they don't really work.” or “The art of not giving a f*ck…”.
- **Structure:** State the position → explain the problem or reasoning → use an example or analogy → land the takeaway.
- **On-screen text:** An opening hook card or title can frame the argument, followed by short speech captions and occasional graphics.
- **Pacing:** The family includes both continuous shots and edited examples; individual rows include 13.2 seconds with 10 cuts and 102.7 seconds with 12 cuts.
- **Edit style:** Use a close or seated direct-to-camera setup, speech-led audio and optional framing changes or illustrative cutaways.
- **CTA:** Many examples have no explicit CTA; some promote a resource or offer in the caption.
- **Why it works:** A clear position creates tension that the speaker resolves through a compact explanation.
- **Copy as-is:** Copy the direct opening, sustained delivery and example-to-takeaway structure.
- **Must change for Chris:** Use Chris's actual views, experience and substantiated figures, with a truthful offer if a CTA is included.
- **Watch-outs:** Rows flag personal business observations, contract losses, staff estimates and creator-specific resources that cannot be presented as Chris's without support.

**Best verified examples**

- https://www.tiktok.com/@kasiasworld_/video/7683021354542615821 — 384,300 views, 34,200 likes, 749.9x, Sep 8, 2026, 15s — “Context of the Gif of the two yt ladies and one is tapping her head?!?”
- https://www.tiktok.com/@grantcardone/video/7687326187399531790 — 5.1M views, 262,800 likes, 128.6x, Sep 19, 2026, 64s — “problems with my plane part 2”
- https://www.tiktok.com/@herfirst100k/video/7690248502915403039 — 1.4M views, 83,300 likes, 108.5x, Sep 27, 2026, 130s — “Influencers are quitting social media and getting corporate jobs again”

#### 4. Silent overlay + music

7 creators, 12 outliers, median 5.7×, highest 178.3×. Niche / YT-adjacent creators in this set: leilahormozi, ryanserhant, thetimchao.

- **What it is:** A visual clip carries its main message in on-screen text rather than spoken explanation.
- **Hook:** Open with a complete choice or question, such as “You can only pick 2” or “Pick two.”
- **Structure:** Show the full prompt → hold a simple visual while viewers read and decide → invite a response.
- **On-screen text:** A persistent text block can contain the whole question and its options; other examples use text to tell a personal story.
- **Pacing:** The rows span 7.6–90.8 seconds and 0–22 detected cuts; the short choice prompts hold a nearly static shot for about 8–9 seconds.
- **Edit style:** Short prompt examples use a selfie with small glances or gestures and a quiet audio bed, without spoken captions.
- **CTA:** The question itself or a caption such as “tell me👇” asks for a comment.
- **Why it works:** A complete, readable prompt gives viewers time to form an answer while the visual holds their attention.
- **Copy as-is:** Copy the pinned choice-card layout, silent hold and brief caption inviting an answer.
- **Must change for Chris:** Use choices relevant to Chris's audience and only personal facts he can truthfully claim.
- **Watch-outs:** Some rows depend on the creator's personal history, properties or lifestyle footage; the family also includes longer examples that are not simple question prompts.

**Best verified examples**

- https://www.tiktok.com/@herfirst100k/video/7683701647507229982 — 2.3M views, 50,000 likes, 178.3x, Sep 10, 2026, 8s — “Tell me one of your "worst" splurge purchases that you'll never regret. I'm talking the expensive things pe…”
- https://www.tiktok.com/@leilahormozi/video/7708182631002705166 — 39,900 views, 2,954 likes, 8.5x, Nov 15, 2026, 58s — “I got arrested 6 times before I could legally drink Now I own and run Acquisition.com”
- https://www.tiktok.com/@ryanserhant/video/7707052546908605710 — 600,000 views, 28,700 likes, 7.0x, Nov 11, 2026, 91s — “$38,000,000 55 Commonwealth Avenue, Boston, MA 5 BEDS | 5 FULL BATH | 2 HALF BATH | 10,803 Sq. Ft”

#### 5. Ranking / tier list

5 creators, 7 outliers, median 3.9×, highest 13.9×. Niche / YT-adjacent creators in this set: AliAbdaal, Cameron.England, DanMartell, aliabdaal, tanner.leatherstein.

- **What it is:** A presenter judges items against each other and places them on a visible tier board or bracket.
- **Hook:** Name what is being ranked immediately: “Ranking niches to start an Agency in” or “RATING BUSINESS IDEAS”.
- **Structure:** Introduce the ranking → name an item → give a verdict and brief reason → place it on the board → repeat.
- **On-screen text:** Keep a title and tier board visible, adding labeled chips or images as each verdict is given.
- **Pacing:** The seven rows run 26–142.7 seconds with 0–1 detected cuts; the changing rankings create the rhythm.
- **Edit style:** Use a fixed presenter shot with a composited tier list or bracket and voice-led audio; some examples omit speech captions.
- **CTA:** Often none; one caption asks viewers what belongs in S-tier.
- **Why it works:** Each visible placement invites viewers to anticipate and dispute the next judgment.
- **Copy as-is:** Copy the S-to-F board, item-by-item placement and brief-reason cadence.
- **Must change for Chris:** Rank subjects Chris can credibly judge and use his actual opinions and examples.
- **Watch-outs:** Rows flag off-brand sexual references and jokes, specialist luxury-goods expertise and an example whose final result is not established by the transcript.

**Best verified examples**

- https://www.tiktok.com/@tanner.leatherstein/video/7710299748267248910 — 395,100 views, 19,100 likes, 13.9x, Nov 20, 2026, 60s — “LV”
- https://www.youtube.com/shorts/I2ZZGSctU7U — 76,317 views, 1,557 likes, 5.3x, Dec 3, 2026, 59s — “$100M CEO ranks AI tools (dec 2026) ChatGPT” **[off limits (Chris 2026-12-09: no YouTube Shorts)]**
- https://www.youtube.com/shorts/AMZ0uEmXXAk — 110,183 views, 3,577 likes, 5.1x, Nov 5, 2026, 118s — “Skip Read Study” **[off limits (Chris 2026-12-09: no YouTube Shorts)]**

#### 6. Podcast / interview clip

18 creators, 44 outliers, median 7.8×, highest 373.5×. Niche / YT-adjacent creators in this set: AlexHormozi, Cameron.England, CodieSanchezCT, DanMartell, RaviAbuvala, aliabdaal, colethomasgordon, garyvee, imangadzhi, leilahormozi, niksetting, patrickbetdavid, ryanserhant, simonsquibb, sooweigoh, timchaos.mindset.

- **What it is:** A self-contained exchange or monologue is extracted from a real interview or podcast.
- **Hook:** Start on a pointed question or surprising admission: “I would have been completely irresponsible to have a baby at 20.” or “Why do you think Mr. Beast ruined his own channel?”.
- **Structure:** Open on the strongest claim or question → provide context and reasoning → give an example or implication → optionally point to the full episode.
- **On-screen text:** Use a topic hook or title and short speech captions; some clips identify speakers or add a comment keyword.
- **Pacing:** The 44 rows span 9.2–132 seconds with 0–28 detected cuts, from sustained close-ups to alternating interview angles and B-roll.
- **Edit style:** Typical examples show seated speakers and microphones, with close crops, captions and dialogue-led audio.
- **CTA:** Often none; some ask viewers to comment a keyword for the full episode.
- **Why it works:** A pointed excerpt gives viewers the tension and payoff of a longer conversation without requiring them to watch it all.
- **Copy as-is:** Copy the cold open, tight excerpt, speaker framing and caption treatment.
- **Must change for Chris:** Use a genuine conversation and Chris's own substantiated stories, opinions and episode destination.
- **Watch-outs:** Rows flag guest and interviewer requirements, archival footage, personal histories, revenue claims, sponsorships and credentials belonging to the original speakers.

**Best verified examples**

- https://www.tiktok.com/@timchaos.mindset/video/7714115901691383053 — 168,800 views, 13,500 likes, 373.5x, Nov 30, 2026, 12s — “tell”
- https://www.tiktok.com/@melrobbins/video/7707349468642938143 — 6.5M views, 975,400 likes, 141.0x, Nov 12, 2026, 101s — “Top OB-GYN: "Ask For This at Your Next Doctor's Visit"”
- https://www.tiktok.com/@garyvee/video/7712183801115430158 — 1.2M views, 46,600 likes, 56.5x, Nov 27, 2026, 21s — “Get your parent's names out of your f***** mouth”

#### 7. Tutorial / screen demo

5 creators, 5 outliers, median 5.4×, highest 131.7×. Niche / YT-adjacent creators in this set: DanMartell, nicksaraev, rowancheung, sooweigoh, tanner.leatherstein.

- **What it is:** A presenter shows a process, tool or practical example while explaining how it works.
- **Hook:** Introduce the tool or practical demonstration, as in “Announces AI product 'Grok Bot'  |  So it's been” or “Look, that's a quick trick”.
- **Structure:** Introduce the use case → show the setup or inputs → demonstrate the process and output → optionally offer a template.
- **On-screen text:** Speech captions and occasional labels identify the tool, screen or step; one call example uses chapter labels.
- **Pacing:** The five rows span 22.1–84.7 seconds with 0–19 detected cuts, including an unbroken call and demos with screen cutaways.
- **Edit style:** Examples combine a talking head or narration with screen recordings, interface close-ups or a hands-on demonstration.
- **CTA:** Some offer a template through a link or comment keyword; others have no CTA.
- **Why it works:** Showing the steps and output makes an abstract process concrete.
- **Copy as-is:** Copy the use-case-first walkthrough, labeled screen inserts and input-to-output sequence.
- **Must change for Chris:** Demonstrate Chris's own relevant workflow and data, and make any template offer truthful.
- **Watch-outs:** Rows flag private sales calls and price figures, third-party internal data, claimed partnerships and expertise or products Chris may not have.

**Best verified examples**

- https://www.tiktok.com/@rowancheung/video/7698855705037622558 — 751,400 views, 1,020 likes, 131.7x, Oct 20, 2026, 57s — “Announces AI product 'Grok Bot'  |  So it's been”
- https://www.youtube.com/shorts/1r1c6QsoBmI — 9,436 views, 361 likes, 6.7x, Apr 29, 2026, 85s — “15 minutes earlier... ($15k close)” **[off limits (Chris 2026-12-09: no YouTube Shorts)]**
- https://www.tiktok.com/@tanner.leatherstein/video/7704364190110092558 — 153,600 views, 10,400 likes, 5.4x, Nov 4, 2026, 42s — “Look, that's a quick trick”

#### 8. News / explainer voiceover

4 creators, 9 outliers, median 5.1×, highest 2979.1×. Niche / YT-adjacent creators in this set: DanMartell, nicksaraev, rowancheung.

- **What it is:** A narrator introduces a development or claim and explains it with supporting visuals.
- **Hook:** Lead with a surprising concrete detail: “This robot costs $399” or “This machine hunts”.
- **Structure:** State the development → identify its source → explain how it works or why it matters → show evidence or a caveat → optionally ask viewers to follow.
- **On-screen text:** Use an opening hook, speech captions and occasional labels or diagrams over supporting footage.
- **Pacing:** The nine rows run 33.1–140.4 seconds with 4–35 detected cuts, often alternating the presenter with source footage.
- **Edit style:** A presenter speaks to camera or narrates over product footage, screenshots and diagrams; audio is generally voice-led.
- **CTA:** Some examples ask viewers to follow for updates; others have no explicit CTA.
- **Why it works:** A surprising fact earns attention and the visual explanation makes the mechanism easier to follow.
- **Copy as-is:** Copy the concrete news hook, source-to-mechanism sequence and labeled visual explanation.
- **Must change for Chris:** Choose a relevant, verified story, accurately attribute sources and use material Chris has rights to show.
- **Watch-outs:** Rows flag unverified news claims, third-party footage rights, sponsored access and product footage or mock-ups that may be unavailable.

**Best verified examples**

- https://www.tiktok.com/@rowancheung/video/7691014942849387807 — 17M views, 15,500 likes, 2979.1x, Sep 29, 2026, 105s — “just announced dots”
- https://www.tiktok.com/@dylan.page/video/7697952781142854934 — 25M views, 3.5M likes, 5.1x, Oct 18, 2026, 86s — “This Is Insane!🤯🚨”
- https://www.youtube.com/shorts/sluENNu90IE — 58,506 views, 1,970 likes, 4.0x, Nov 20, 2026, 47s — “GTA made $2 billion in one day” **[off limits (Chris 2026-12-09: no YouTube Shorts)]**

#### 9. Story / vlog with payoff

12 creators, 16 outliers, median 6.3×, highest 34.1×. Niche / YT-adjacent creators in this set: Cameron.England, aliabdaal, garyvee, hudsoncosper, ryanserhant, simonsquibb, sooweigoh.

- **What it is:** A real incident or personal decision unfolds toward a reveal, outcome or lesson.
- **Hook:** Begin with the unusual situation or decision: “Hey, what's up? I was wondering if I could sell my Diet Coke silver bar to you.” or “So I spent eight years in total in medical training to be a doctor and then I decided to quit.”
- **Structure:** Set up the situation → show the obstacle, decision or negotiation → reveal the outcome → draw out the lesson or reaction.
- **On-screen text:** Use dialogue captions and, where useful, a short hook or label for the payoff.
- **Pacing:** The 16 rows span 20.1–102.7 seconds with 0–48 detected cuts, from a continuous car story to a multi-shot negotiation.
- **Edit style:** Examples use handheld real-world footage or a seated storyteller, with dialogue captions and illustrative inserts.
- **CTA:** Often none; an example asks viewers to guess a value, while another points to a work-with-me offer.
- **Why it works:** A specific unresolved situation gives viewers a reason to follow the story to its outcome.
- **Copy as-is:** Copy the situation-to-obstacle-to-payoff sequence and clear reaction or lesson at the end.
- **Must change for Chris:** Use a real event, decision and outcome from Chris's own experience.
- **Watch-outs:** Rows depend on personal career histories, cooperating participants, rare props, celebrity access or real opportunities that cannot be invented.

**Best verified examples**

- https://www.tiktok.com/@humphreytalks/video/7692137229992480031 — 1.5M views, 35,500 likes, 34.1x, Oct 2, 2026, 71s — “Hey, what's up? I was wondering if I could sell my Diet Coke silver bar to you.”
- https://www.tiktok.com/@garyvee/video/7711469153567247630 — 655,000 views, 30,000 likes, 30.8x, Nov 24, 2026, 68s — “He tried warning us in 2008”
- https://www.tiktok.com/@simonsquibb/video/7693996424203078934 — 6.2M views, 835,300 likes, 13.4x, Oct 7, 2026, 73s — “He’s just trying to be a good dad... 🥺”

#### 10. Stunt / challenge

3 creators, 4 outliers, median 18.2×, highest 210.5×. Niche / YT-adjacent creators in this set: patrickbetdavid.

- **What it is:** A visible challenge or escalating set of scenarios leads to a physical or reaction payoff.
- **Hook:** State the rule up front: “Pop Balloon when you'd FIRE the employee”.
- **Structure:** Explain the challenge → present escalating scenarios or attempt the activity → show the decisive reaction or outcome.
- **On-screen text:** The balloon example displays each scenario as a caption; other challenge examples have no visible captions.
- **Pacing:** The four rows run 9.6–36.3 seconds with 0–13 detected cuts.
- **Edit style:** The business example uses a locked office shot, a balloon and spoken prompts; physical examples use handheld event or gym footage.
- **CTA:** The examples shown do not have an explicit CTA.
- **Why it works:** A clear rule lets viewers anticipate the threshold at which the participant reacts.
- **Copy as-is:** Copy the escalating-question structure and the balloon-pop decision mechanic.
- **Must change for Chris:** Use scenarios and judgments that fit Chris's actual business views.
- **Watch-outs:** Other rows require willing physical participants, a suitable venue or a real slap stunt; those elements are not necessary to copy the balloon format.

**Best verified examples**

- https://www.tiktok.com/@patrickbetdavid/video/7708513226035645709 — 2.8M views, 212,600 likes, 210.5x, Nov 15, 2026, 36s — “Pop Balloon when you'd FIRE the employee”
- https://www.tiktok.com/@larrywheels/video/7684730063257996558 — 403,200 views, 20,200 likes, 20.0x, Sep 12, 2026, 18s
- https://www.tiktok.com/@jakepaul/video/7658681516855282975 — 25M views, 3.8M likes, 4.5x, Jul 4, 2026, 10s

#### 11. Versus / comparison

3 creators, 7 outliers, median 6.2×, highest 9.9×. Niche / YT-adjacent creators in this set: aliabdaal.

- **What it is:** Two or more options are tested or contrasted against a visible criterion.
- **Hook:** Put the comparison on screen immediately: “Chocolate vs Milk” or “WHEN IS THE EXECUTIVE WORTH IT?”.
- **Structure:** Name the options → show each test or criterion → compare results → give a verdict or invite a judgment.
- **On-screen text:** Use a persistent versus title, option labels, checks or crosses, and occasional result or calculation cards.
- **Pacing:** The seven rows run 12.6–65 seconds with 1–43 detected cuts; food comparisons are often much faster-cut than the seated tool comparison.
- **Edit style:** Examples range from a presenter pointing at tool icons to close-up demonstrations with music or voiceover.
- **CTA:** Usually none; one comparison asks viewers whether the option is worth it.
- **Why it works:** A side-by-side choice gives viewers a concrete question and a reason to look for the verdict.
- **Copy as-is:** Copy the side-by-side labels, repeated comparison criteria and clear verdict.
- **Must change for Chris:** Use comparisons Chris can substantiate and recommendations that reflect his current views.
- **Watch-outs:** Rows flag specialist cooking production, a dog and props, and product-specific figures or policies that cannot be transferred to an AI offer.

**Best verified examples**

- https://www.tiktok.com/@humphreytalks/video/7709589676729945375 — 435,100 views, 21,000 likes, 9.9x, Nov 18, 2026, 65s — “WHEN IS THE EXECUTIVE WORTH IT?”
- https://www.tiktok.com/@aliabdaal/video/7650473184319311137 — 42,900 views, 1,140 likes, 8.0x, Jun 12, 2026, 13s — “Writing”
- https://www.tiktok.com/@bayashi.tiktok/video/7699438390436973832 — 23M views, 929,200 likes, 6.5x, Oct 22, 2026, 46s — “1 SEC / 10 MIN / 1 HOUR”

#### 12. Timer / countdown

1 creators, 1 outliers, median 17.0×, highest 17.0×. Niche / YT-adjacent creators in this set: andrescontrerasofficial.

- **What it is:** A visible timer frames an activity and makes its endpoint the payoff.
- **Hook:** State the timed premise immediately: “Taking sales calls for 8 hours straight”.
- **Structure:** Introduce the activity and timer → show the participants working and reacting → show the timer ending and the reaction.
- **On-screen text:** Keep the premise visible above the footage while the timer supplies the progress cue.
- **Pacing:** The single row is 15.2 seconds with 0 detected cuts.
- **Edit style:** A fixed vertical camera shows a group at a table with laptops and a prominent phone timer; audio is sparse speech.
- **CTA:** The example's caption asks viewers to fill out a form for more information.
- **Why it works:** A visible countdown creates a clear endpoint that viewers can wait to see.
- **Copy as-is:** Copy the visible timer, fixed framing and premise-to-endpoint sequence.
- **Must change for Chris:** Choose an activity Chris actually performs and use a truthful CTA.
- **Watch-outs:** The example requires a real eight-hour sales-call session and a group; its launch offer belongs to another company.

**Best verified examples**

- https://www.youtube.com/shorts/extJ3FWb2Lw — 27,260 views, 371 likes, 17.0x, Nov 14, 2026, 15s — “Taking sales calls for 8 hours straight” **[off limits (Chris 2026-12-09: no YouTube Shorts)]**

#### 13. Night selfie one-liner

1 creators, 1 outliers, median 4.9×, highest 4.9×. Niche / YT-adjacent creators in this set: andrescontrerasofficial.

- **What it is:** A brief handheld nighttime selfie delivers a pointed opinion and a punchline.
- **Hook:** Put the subject or position on screen immediately: “Tax the rich”.
- **Structure:** Quote a position → contrast it with an example → deliver the rhetorical punchline.
- **On-screen text:** Keep a small topic title near the top and short speech captions near the lower center.
- **Pacing:** The single row is 12.4 seconds with 0 detected cuts.
- **Edit style:** Use a close handheld selfie at night with voice-led audio and minimal visual editing.
- **CTA:** The example's caption directs viewers to a form for another creator's offer.
- **Why it works:** A familiar position and a sharp contrast compress an opinion into a quick reaction.
- **Copy as-is:** Copy the close night-selfie framing, short title and claim-to-punchline cadence.
- **Must change for Chris:** Use a subject and opinion Chris actually holds, and replace the original offer.
- **Watch-outs:** The row's political stance and game-specific premise must not be attributed to Chris without support.

**Best verified examples**

- https://www.youtube.com/shorts/LsXGPVlUMH0 — 7,780 views, 99 likes, 4.9x, Nov 17, 2026, 12s — ““Tax the rich”” **[off limits (Chris 2026-12-09: no YouTube Shorts)]**

#### Not recommended: Skit / POV (acted)

11 creators, 14 outliers, median 14.2×. This format is genuinely viral in the pull, and is logged so the bank is honest, but it stays off the remake list because of Chris's no-skits, no-POV rule.

An acted situation or POV uses character reactions and a reveal as the payoff.

- https://www.tiktok.com/@imangadzhi/video/7694300980669598998 — 8.5M views, 484,500 likes, 96.3x, Oct 8, 2026, 29s — “It's not what it looks like…”
- https://www.tiktok.com/@thetimchao/video/7713686852573728030 — 190,800 views, 18,100 likes, 86.7x, Nov 29, 2026, 11s
- https://www.tiktok.com/@ryanserhant/video/7699973205003373837 — 5.8M views, 728,400 likes, 67.8x, Oct 23, 2026, 18s — “POV: You Work With Gen Z”

### Also logged, not ranked as remake formats

- **Product / review / taste test** — 4 creators, 8 outliers, median 7.7×. Logged for awareness (product reviews, workout physique, luxury montage, office handshake trend, etc.), not as a December default.
- **Other** — 4 creators, 7 outliers, median 5.7×. Logged for awareness (product reviews, workout physique, luxury montage, office handshake trend, etc.), not as a December default.

## Remake cards

Twenty ready-to-copy remake cards are in the docx, each with the original link, verbatim spoken words and on-screen text, shot setup, pacing, music, caption, the 1:1 remake (say / show), and flags for anything that cannot be copied as-is. Source JSON: `/workspace/cs6-outliers/remake_cards.json`. High-quality transcripts for those twenty: `/workspace/cs6-outliers/tr_hq/`.

Cards included: GIF-only and “tell me” prompts (`_mo.milli`, `special_edition_517`, `jaeee26`, three Tori Dunlap cards), listicles (Codie Sanchez employee types, PBD “grown ass man” and “money as a teenager,” Tori Dunlap green-flag finances with the Xero ad stripped), talking heads (GaryVee, Leila Hormozi), Tim Chao silent overlay “Gemini neon boutt make me another M” (needs Chris's confirmation on the line), rankings (Cameron England agency niches; Dan Martell AI tools — drop “bro,” ranks must be Chris's), Andres timer (needs a real work block), Nick Saraev AI-automation tutorial (dated April 27, 2025; flagged), PBD balloon “fire the employee” stunt (confirm headcount / board lines).

Hard flags to keep in front of Chris:

- “Another M,” any roommate or deal dollar figure, cars, gifts, and parent moments need a confirmed fact before they are copied.
- The Camaro GIF card is format-only unless Chris has a real visual. Do not invent one, and do not use the May 13, 2025 $1,000 screenshot as his first client.
- Never state AIOB's price in a remake, caption, or on-screen line.
- “Bro” in a source script is replaced; Chris does not say it.

## Used in daily drops (don't reuse an original within 14 days)
| Date used | Original | Views | x median | Format |
|---|---|---|---|---|
| 2026-12-06 | https://www.tiktok.com/@_mo.milli/video/7696492157594602766 | 323,100 | 392.1x | comment-GIF held pose |
| 2026-12-06 | https://www.tiktok.com/@herfirst100k/video/7683701647507229982 | 2,300,000 | 178.3x | silent "tell me" prompt card |
| 2026-12-06 | https://www.tiktok.com/@patrickbetdavid/video/7708513226035645709 | 2,800,000 | 210.5x | pop-the-balloon challenge (two people) |
| 2026-12-06 | https://www.tiktok.com/@patrickbetdavid/video/7704739641659772174 | 718,500 | 54.0x | numbered listicle talking head |
| 2026-12-06 | https://www.tiktok.com/@garyvee/video/7708878477402983694 | 1,100,000 | 51.8x | pinned-take podcast clip template |
| 2026-12-06 | https://www.tiktok.com/@herfirst100k/video/7616157971248205087 | 187,900 | 14.6x | silent "pick two" list card |
| 2026-12-06 | https://www.tiktok.com/@leilahormozi/video/7710439094819589389 | 33,100 | 7.1x | single pinned talking head + definition card (new to the bank: Leila median 4,676; transcript in /workspace/cs6-outliers/tr/) |
| 2026-12-07 v2 | https://www.tiktok.com/@herfirst100k/video/7690248502915403039 | 1,400,000 | 121.7x | one-take selfie trend explainer |
| 2026-12-07 v2 | https://www.tiktok.com/@noahkagan/video/7373071897271078186 | 4,300,000 | 640.6x | two-person "3 worst businesses" Q&A |
| 2026-12-07 v2 | https://www.tiktok.com/@melrobbins/video/7707367871088758029 | 5,100,000 | 110.6x | podcast hot take + reaction cut |
| 2026-12-07 v2 | https://www.tiktok.com/@drjulie/video/7657960875504061718 | 1,900,000 | 10.4x | credential + "secret about your brain" |
| 2026-12-07 v2 | https://www.tiktok.com/@melrobbins/video/7715546408639663391 | 1,400,000 | 34.1x | "So what is X?" trait list + held title |
| 2026-12-07 v2 | https://www.tiktok.com/@jayshetty/video/7714032544559156493 | 1,400,000 | 13.0x | podcast "one question" + held title |
| 2026-12-07 v2 | https://www.tiktok.com/@tonyrobbins/video/7634997506971061534 | 1,600,000 | 14.5x | doubling-bet story + running number |
| 2026-12-07 v3 | https://www.tiktok.com/@herfirst100k/video/7690248502915403039 | 1,400,000 | 121.7x | one-take iPhone selfie monologue (topic respun to AI) |
| 2026-12-07 v3 | https://www.tiktok.com/@noahkagan/video/7373071897271078186 | 4,300,000 | 640.6x | 3-item list + pivot, shot as solo desk answer (original interview) |
| 2026-12-07 v3 | https://www.tiktok.com/@thedankoe/video/7506244140032724255 | 2,300,000 | 29.2x | parked-car selfie, one take, small title + yellow captions |
| 2026-12-07 v3 | https://www.tiktok.com/@thedankoe/video/7505554062725680414 | 1,100,000 | 14.0x | parked-car selfie, one take, "Stop being cheap" title |
| 2026-12-07 v3 | https://www.tiktok.com/@humphreytalks/video/7671383575027109133 | 1,100,000 | 20.0x | solo desk talking head + milestone graphic cards |
| 2026-12-07 v3 | https://www.tiktok.com/@tonyrobbins/video/7634997506971061534 | 1,600,000 | 14.5x | desk talking head + running-number overlay (stage/B-roll dropped) |
| 2026-12-07 v3 | https://www.tiktok.com/@drjulie/video/7657960875504061718 | 1,900,000 | 10.4x | desk one take (skull prop dropped) |
| 2026-12-10 | https://www.tiktok.com/@theholisticpsychologist/video/7660316103696010509 | 1,800,000 | 19.4x | A1 format: one static, eye-level, chest-up shot, seated on a pink couch in front of a bookshelf, 0 cu |
| 2026-12-10 | https://www.tiktok.com/@garyvee/video/7713995069845507341 | 239,100 | 13.8x | A1 topic: 25th birthday: stop blaming parents, it's your fault now (entrepreneurship) |
| 2026-12-10 | https://www.tiktok.com/@theholisticpsychologist/video/7713301635711241485 | 1,000,000 | 10.8x | A2 format: same seated couch setup (static, eye-level, chest-up, 0 cuts, boom mic in front: Chris dro |
| 2026-12-10 | https://www.tiktok.com/@kevinolearytv/video/7709137681950838030 | 384,400 | 31.8x | A2 topic: success is what you deliver, not hours worked |
| 2026-12-10 | https://www.tiktok.com/@tonyrobbins/video/7648284919315172638 | 1,100,000 | 10.1x | A3 format: one handheld selfie (arm's length, slightly low), cap on, bright daylight, 0 cuts, backgro |
| 2026-12-10 | https://www.tiktok.com/@patrickbetdavid/video/7714117476904209677 | 564,200 | 68.8x | A3 topic: 5 ways to become a dangerously good public speaker |
| 2026-12-10 | https://www.tiktok.com/@nischa.me/video/7415516184864361760 | 1,500,000 | 289.3x | A4 format: first ~9s: seated at home, eye-level, waist-up, static, 0 cuts; white rounded caps title b |
| 2026-12-10 | https://www.tiktok.com/@businessbarista/video/7553629603328183566 | 3,700,000 | 407.0x | A4 topic: 9 principles founders need in a post-AI world (book summary) |
| 2026-12-10 | https://www.tiktok.com/@mrballen/video/7686770016036850958 | 1,400,000 | 13.8x | A5 format: one static seated shot, eye-level, chest-up, in front of a plain backdrop, cap backwards,  |
| 2026-12-10 | https://www.tiktok.com/@hudsoncosper/video/7625369706576350494 | 418,300 | 55.8x | A5 topic: worst eras of making money online; meme models cooked, learn high-ticket sales |
| 2026-12-10 | https://www.tiktok.com/@drewafualo/video/7672037715734433055 | 6,600,000 | 9.6x | A6 format: one handheld selfie, arm's length, plain white wall/ceiling with a recessed light, red top |
| 2026-12-10 | https://www.tiktok.com/@garyvee/video/7715192859791543565 | 89,700 | 5.2x | A6 topic: $100 flea-market flips; critics whining about gas money |
| 2026-12-10 | https://www.tiktok.com/@drewafualo/video/7672959823817739550 | 7,600,000 | 11.0x | A7 format: one handheld selfie at home (gallery wall of framed prints behind), arm's length, 0 cuts,  |
| 2026-12-10 | https://www.tiktok.com/@patrickbetdavid/video/7716619987015830797 | 64,100 | 7.8x | A7 topic: how to succeed in a world of AI: the few who still read win |

## Chris-requested remakes

| Date used | Original | Stats | Format |
|---|---|---|---|
| 2026-12-06 | https://www.instagram.com/reel/DgbJJCNNj_3/ | 1,132 likes, 325 comments, views not in public metadata, 6.8s, posted Dec 1, 2026 3:18 PM PT, @lior | walking laptop POV + static title + caption listicle |
| 2026-12-06 | https://www.instagram.com/reel/De9nMhhRwOL/ | 1,332 likes, 1,594 comments, views not in public metadata, 6.7s, posted Oct 26, 2026 7:33 AM PT, @lior | outdoor walk-up + static title + caption listicle |

New format (not an acted "POV: you are X" skit): one continuous ~7s iPhone take, phone pointed down, other hand carrying an open laptop, walking an indoor hallway, one static three-line title for the whole clip, no talking, the value list lives in the caption. Easy to film alone. Chris asked for this exact reel (t143u). Remake: `reels/2026-12-06-remake-DgbJJCNNj_3.md`. Pulled with yt-dlp Chrome impersonation, no login and no Composio/Apify spend. Caption closer changed so Chris is not promising a 200-idea DM he does not have ready. Official YC RFS lists are per-batch, not one 68-item "don't exist yet" post; flagged in the remake for Chris to confirm the attribution.

New format (not an acted "POV: you are X" skit): one continuous ~7s iPhone take, slightly elevated, Chris walking toward the camera looking at a phone, one static two-line title for the whole clip, no talking, the value list lives in the caption. Easy to film with a friend or a propped phone on any outdoor walkway he has access to; no resort required. Chris asked for this exact reel (t146u). Remake: `reels/2026-12-06-remake-De9nMhhRwOL.md`. Pulled with yt-dlp Chrome impersonation, no login and no Composio/Apify spend. Caption, SAUCE opener and the 9 offers are Chris's, used exactly. Music was not identifiable from the file. The "don't exist yet" hook is the original's; these offers already exist, flagged in the remake.

2026-12-06 fresh Hudson/Tim check (newest 60): no new replicable outlier true for Chris; details in creator-hudson-tim-pull-2026-12-06.md.

2026-12-07 fresh Tim Chao outliers added (pulled with yt-dlp, faster-whisper + 1 fps contact sheets in /workspace/cs-daily-1207/):
- https://www.tiktok.com/@thetimchao/video/7716326246677777694 — 9,159 views, 4.1x of 2,248.5 median, Dec 6, 2026, 9s. Night selfie one-liner: dark car, seatbelt, lip-syncs a song, checks watch, smiles; three-line text whole clip. Easy alone (parked car or dark room). Used 2026-12-07.
- https://www.tiktok.com/@thetimchao/video/7716003366836505887 — 8,876 views, 3.9x, Dec 5, 2026, 12s. Silent desk montage at night: propped-phone wide + side shots, tired stretch, then typing; nostalgic song; one text line whole clip ("documenting the boring and tiring parts… spawn point"). Easy alone at his desk. Used 2026-12-07.
Also used 2026-12-07 from this bank: @herfirst100k 7647992182661549342 (tell-me card), @herfirst100k 7698475726873300255 (count listicle), @garyvee 7712183801115430158, @melrobbins 7713237135012203789, CodieSanchezCT 3NDIHrvyVCM.

## Gaps

- Instagram was mostly login-walled in the original pull. Later exceptions: https://www.instagram.com/reel/DgbJJCNNj_3/ and https://www.instagram.com/reel/De9nMhhRwOL/ (both @lior) downloaded with yt-dlp Chrome impersonation on 2026-12-06, no login. If the comment-GIF version Chris saw was an Instagram Reel, the original pull may not include that exact post. The TikTok versions above are the same mechanic.
- GIF-only prompts were not outliers inside the in-niche catalogs we pulled.
- Timer / countdown and night selfie one-liner each had only one tagged outlier in this analysed sample. Stronger prior evidence already lives in `sources/rapid-list-format-refs-2026-12-04.md` and the Hudson night-selfie bank; treat those as part of this bank.
- YouTube Shorts used each channel's newest 50, not a strict 90-day window. The Nick Saraev tutorial card is from 2025-04-27 and is flagged.
- Some large outside-niche outliers (MrBeast, Khaby, Alix Earle) are stunts, seeding or celebrity life and are not remake plans.
- AIOB's price does not appear in this bank, the docx, or the remake cards.

## Status

Format bank is ready for Chris. Daily 7am drop is unchanged until he approves a new mix.

## Mega-outlier log, 1M+ views and 5x+ median (added 2026-12-07 PM, Content Strategist executor)
Chris (2026-12-07): December format copies come from huge outliers, 1M+ views and far above the creator's own median, from any niche; Tim Chao is out of Set A entirely. Fresh logged-out yt-dlp pull of the newest 60 TikToks per creator on 2026-12-07 ~3:05 PM PT (raw: `/workspace/cs-daily-1207v2/cat/`, ranking script `rank.py`; posts under 2 days old excluded). Multiples are against that newest-60 median. Transcripts: faster-whisper base.en (`a/*.txt`); frames: 1 fps contact sheets (`a/*-sheet.jpg`).

| Original | Views | Median | Multiple | Format | Used |
|---|---|---|---|---|---|
| https://www.tiktok.com/@noahkagan/video/7373071897271078186 | 4,300,000 | 6,712 | 640.6x | two-person Q&A "What are the 3 worst businesses?" + word-pop captions + B-roll (2024 pinned post) | 2026-12-07 v2 |
| https://www.tiktok.com/@herfirst100k/video/7690248502915403039 | 1,400,000 | 11,500 | 121.7x | one-take selfie trend explainer ("we need to talk about why") | 2026-12-07 v2 |
| https://www.tiktok.com/@melrobbins/video/7707367871088758029 | 5,100,000 | 46,100 (12-05 pull) | 110.6x | podcast hot take "people are going to come after me for saying this" + host reaction cut | 2026-12-07 v2 |
| https://www.tiktok.com/@melrobbins/video/7715546408639663391 | 1,400,000 | 41,100 | 34.1x | two-mic Q&A "So what is narcissism?" + held title "How to Spot a…" + trait list | 2026-12-07 v2 |
| https://www.tiktok.com/@jayshetty/video/7711381614005112095 | 2,100,000 | 107,300 | 19.6x | 10s podcast Q&A "best advice you've ever received?" one-line answer | not yet |
| https://www.tiktok.com/@tonyrobbins/video/7634997506971061534 | 1,600,000 | 110,700 | 14.5x | story demo with running number ("golf bet, a dime a hole, doubled") + held title card | 2026-12-07 v2 |
| https://www.tiktok.com/@tonyrobbins/video/7693678508198858015 | 1,500,000 | 110,700 | 13.6x | live coaching exchange (heavy topic: suicide) | no (not copyable) |
| https://www.tiktok.com/@jayshetty/video/7714032544559156493 | 1,400,000 | 107,300 | 13.0x | podcast Q&A "the one question that unlocks someone's personality" + held title | 2026-12-07 v2 |
| https://www.tiktok.com/@drjulie/video/7657960875504061718 | 1,900,000 | 182,100 | 10.4x | credential + "a little secret about your brain" one-take explainer | 2026-12-07 v2 |
| https://www.tiktok.com/@ryanserhant/video/7655382022323555598 | 1,500,000 | 91,750 | 16.3x | "Morning routine of a CEO 4:30-8:00 AM" day-in-life | no (needs a real routine filmed) |
| https://www.tiktok.com/@melrobbins/video/7713237135012203789 | 4,400,000 | 41,100 | 107.1x | (already used 2026-12-07 AM) | used |
Not copyable for Chris (celebrity, luxury, food, skit, giveaway): mrbeast, simonsquibb, imangadzhi skits, grantcardone jet, ryanserhant POV skits, humphreytalks, jayshetty celebrity guests.
Handles that returned nothing logged out today (retry with `--impersonate chrome`): stevenbartlett, ryantrahan, iamramitsethi, thefinancebro, jackneel, codiesanchez, ali_abdaal, healthygamergg, dr.k, vivianatu, luke.belmar, myrongolden, alexhormozi, hormozi, lewishowes, colegordon.

### Solo-shootable mega-outliers (added 2026-12-07 evening, v3 redo)
Chris's v2 feedback: podcast, two-person or filmed-by-someone-else originals are out; he has no camera operator. Pulls: logged-out yt-dlp catalogs `/workspace/cs-daily-1207v3/cat/`, `cat2/`; candidates in `/workspace/cs-daily-1207v3/a/`. Solo = selfie, parked-car selfie, phone propped at desk, text-over-B-roll or one-take solo talking head.

| Original | Views | Median | Multiple | Solo format | Used |
|---|---|---|---|---|---|
| https://www.tiktok.com/@thedankoe/video/7506244140032724255 | 2,300,000 | 78,650 | 29.2x | parked-car selfie, one take, title "give yourself 2-3 months" | 2026-12-07 v3 |
| https://www.tiktok.com/@humphreytalks/video/7671383575027109133 | 1,100,000 | 55,000 | 20.0x | solo talking head to camera + "$50K" balance/checklist graphic cards | 2026-12-07 v3 |
| https://www.tiktok.com/@thedankoe/video/7505554062725680414 | 1,100,000 | 78,650 | 14.0x | parked-car selfie, one take, title "Stop being cheap" | 2026-12-07 v3 |
| https://www.tiktok.com/@herfirst100k/video/7669551915524558111 | 959,100 | 11,500 | 83.4x | solo at a table, "I'm a multi-millionaire and apparently I'm doing 'rich' incorrectly" | no (under 1M) |
| https://www.tiktok.com/@herfirst100k/video/7669951357209660702 | 906,500 | 11,500 | 78.8x | parked-car selfie | no (under 1M) |
| https://www.tiktok.com/@garyvee/video/7711469153567247630 | 669,300 | 21,600 | 31.0x | solo seated with newspaper prop | no (under 1M, prop) |
| https://www.tiktok.com/@herfirst100k/video/7669955600842755359 | 724,800 | 11,500 | 63.0x | selfie, music only | no (under 1M, no talk) |
| https://www.tiktok.com/@humphreytalks/video/7644607053159320845 | 645,000 | 55,000 | 10.6x | solo desk, "Exact Order To Invest Your Money" table overlay | no (under 1M) |

Not solo (podcast / two-person / street interview / stage): Noah Kagan 7373071897271078186, Mel Robbins, Jay Shetty, Iman Gadzhi podcast clips, Simon Squibb street interviews. Animated: Dan Koe 7182943064992877866, 7195954389381549355. Ad reads: yourrichbff 7690966581148470541, 7686514673524559118. YouTube Shorts catalogs (`yts/`) had nothing at 1M+.

### Solo-shootable mega-outliers (added 2026-12-08 morning, daily Set A)
Fresh logged-out yt-dlp catalogs (newest ~60 TikToks; `/workspace/cs-daily-1208/cat/`, `rank.py`), medians over that window, posts under 2 days old excluded. Transcripts faster-whisper base.en, 1 fps contact sheets in `/workspace/cs-daily-1208/a/`.

| Original | Views | Median | Multiple | Solo format | Used |
|---|---|---|---|---|---|
| https://www.tiktok.com/@sabrisuby/video/7665488929885277461 | 12,200,000 | 6,860 | 1,778.4x | silent, phone on the ground, two-line top text "What's your financial situation? / Me:" while he does a tiny chore (Ferrari valve cap) | 2026-12-08 |
| https://www.tiktok.com/@sabrisuby/video/7664839883218865429 | 8,600,000 | 6,860 | 1,253.6x | same template, "Current financial situation" with a Rolex box at a table | no (same template) |
| https://www.tiktok.com/@austinhankwitz/video/7548964286287170847 | 2,100,000 | 9,663 | 217.3x | desk talking head, mic, white rounded title box "How I'd Invest $100K Right Now…" + word-pop captions (PAID AD, reach likely boosted) | 2026-12-08 |
| https://www.tiktok.com/@dannyduncan69/video/7667307153513843998 | 3,400,000 | 70,450 | 48.3x | 5s silent selfie, centered caps text block "JUST RAWDOGGED IT… (NEW PR)" | 2026-12-08 |
| https://www.tiktok.com/@dannyduncan69/video/7666969154536230174 | 2,600,000 | 70,450 | 36.9x | same 5s selfie text template | no |
| https://www.tiktok.com/@thedankoe/video/7195954389381549355 | 2,800,000 | 105,650 | 26.5x | calm VO + small lowercase text over dark minimal visuals (Chris: his own dark B-roll) | 2026-12-08 |
| https://www.tiktok.com/@mrwhosetheboss/video/7691704917643332872 | 14,500,000 | 647,250 | 22.4x | solo at a counter, "Which AI can…?" test, each model's answer on the phone with logo badge, reveal + winner | 2026-12-08 |
| https://www.tiktok.com/@marktilbury/video/7702896813157715222 | 12,800,000 | 1,300,000 | 9.8x | calculator per-hour math, "X can actually save you $5,000", big yellow number captions (Chris: one location) | 2026-12-08 |
| https://www.tiktok.com/@drjulie/video/7521765680228699415 | 1,500,000 | 182,100 | 8.2x | one-take desk explainer, pours ink into a glass of water: "The water is you and the ink is…" | 2026-12-08 |
| https://www.tiktok.com/@thedankoe/video/7197800985505320235 | 1,000,000 | 105,650 | 9.5x | same animated VO template ("Normalize not having an opinion…") | no |
Rejected today (not solo or not copyable): @imangadzhi car/podcast skits (106x, 25x), @grantcardone private-jet walk (51x), @ryanserhant POV office skit (63x), @erikakullberg acted career skits (5.8-7.4x), @ashtonhallofficial outdoor sprint with dog (36.5x), @marktilbury multi-person challenges.

### Solo-shootable mega-outliers (added 2026-12-09 morning, daily Set A)
Fresh catalogs: logged-out yt-dlp TikTok (newest ~60, --impersonate chrome) and YouTube Shorts (newest 60) in `/workspace/cs-daily-1209/cat/`, `ycat/`, `ycat2/`; plus unused rows re-ranked from the 12-07/12-08 catalogs. `rank2.py` = 1M+ and 5x+ the creator's median; TikTok posts under 2 days excluded. YouTube Shorts video download was bot-walled (sign-in check), so YouTube visuals come from the public thumbnail + TubeAlfred transcript; TikTok transcripts faster-whisper base.en, contact sheets in `/workspace/cs-daily-1209/a/`.

| Original | Views | Median | Multiple | Solo format | Used |
|---|---|---|---|---|---|
| https://www.youtube.com/shorts/K7UvJQsjMOM (@GrahamStephan) | 2,400,000 | 39,500 (Shorts) | 60.8x | desk + mic, top title box "Ranking BEST Credit Cards", off-camera voice reads each item, instant tier answer, S-F chart lower-left | 2026-12-09 (Hudson reads) | **[off limits for new picks (Chris 2026-12-09: no YouTube Shorts); this one stays in the 2026-12-09 drop only because Chris praised the format]**
| https://www.tiktok.com/@drjulie/video/7502840212733594902 | 5,500,000 | 304,150 | 18.1x | one-take desk, lights a match/candle, "I'm a psychologist and here's a rule that I live by… Believe in the behavior." white caption boxes | 2026-12-09 |
| https://www.youtube.com/shorts/NoITOvzX5Kg (@MattDAvella) | 6,400,000 | 175,000 (Shorts) | 36.6x | "I took cold showers for 30 days. Here's why you might want to try it yourself" self-shot B-roll + VO, "the flinch" | 2026-12-09 | **[off limits (Chris 2026-12-09: no YouTube Shorts)]**
| https://www.tiktok.com/@mrwhosetheboss/video/7699090197996129544 | 9,800,000 | 647,250 | 15.1x | "6 things that X does that Y can't" countdown, to-camera number cuts + hands demo B-roll | 2026-12-09 |
| https://www.tiktok.com/@grantcardone/video/7686723197823192333 | 1,100,000 | 50,650 | 21.7x | off-cam "What's the biggest problem with owning planes?" one-take point-and-rant, status turn closer | 2026-12-09 (Hudson films) |
| https://www.tiktok.com/@drjulie/video/7435694233312316705 | 2,200,000 | 304,150 | 7.2x | 9.8s "Quick question from a psychologist… Would they hang around?" while pouring tea | 2026-12-09 |
| https://www.tiktok.com/@grantcardone/video/7677913682491280654 | 1,600,000 | 50,650 | 31.6x | desk lunch, off-cam "What are five things that are worth the money?", counts 5 on fingers, top label + caps captions | 2026-12-09 |
| https://www.youtube.com/shorts/7XoPJY-VM-A (@DrJulie) | 3,200,000 | 346,000 (Shorts) | 9.2x | YouTube copy of the "rule I live by" match video | no (TikTok copy used) | **[off limits (Chris 2026-12-09: no YouTube Shorts)]**
| https://www.youtube.com/shorts/S4k-BHLIlYI (@MyronGolden) | 1,700,000 | 14,000 (Shorts) | 121.4x | seated headset-mic studio talk "mortgage freedom hack" | no (filmed by a crew) | **[off limits (Chris 2026-12-09: no YouTube Shorts)]**
| https://www.youtube.com/shorts/oE-fyJi3tB8 (@CharlieChang) | 1,400,000 | 5,850 (Shorts) | 239.3x | desk "5 tips" listicle | no (paid QuickBooks ad) | **[off limits (Chris 2026-12-09: no YouTube Shorts)]**
| https://www.tiktok.com/@marktilbury/video/7654323463766871319 | 8,100,000 | 1,300,000 | 6.2x | desk + laptop "spend $1T in 50 seconds" screen-record | not yet (needs a spend-sim site; weak AI spin) |
Rejected today: Humphrey Yang 7626085170260626718 stock-market analogy (acted two-character skit); Khaby Lame (stitches/outdoor skits); Logan Paul (gym/wife); Mrwhosetheboss boat race, Mark Tilbury pizza (locations); Dan Koe 7182943064992877866 (animated); Ali Abdaal 7623708656864955670 (AI tool news, likely boosted); Jordan Welch / Noah Kagan Shorts (street interviews); Erika Kullberg (acted skits).

### 2026-12-09 afternoon: Set A swap after "no YouTube Shorts" and "must be easy to replicate" (Content Strategist)

Chris 2026-12-09: no YouTube Shorts as outlier or reference sources (everyone goes viral on Shorts); originals must be visibly easy to copy (plain desk, selfie or one static shot; no heavy editing, odd angles, props or locations he lacks, interviewers); keep Dr. Julie and the Graham Stephan tier-list format; each reel is a FORMAT original (any niche) plus a TOPIC original (online money, proven now). TikTok only: Instagram is login-walled logged out. Frames of every pick viewed (1 fps contact sheets in /workspace/cs-daily-1209/fix2..fix6/). Stats from yt-dlp catalog medians; Hudson median 7,491 = his full 2,199-post catalog (2026-11-21).

| Slot | Role | Original | Views | Median | Multiple | What the frames show |
|---|---|---|---|---|---|---|
| A3 | format | https://www.tiktok.com/@hudsoncosper/video/7645446589380676895 (@hudsoncosper) | 1,600,000 | 7,491 | 213.6x | handheld night selfie outdoors, 0 cuts, one static top line, 2m43s |
| A3 | topic | https://www.tiktok.com/@hudsoncosper/video/7510394845102361886 | 392,600 | 7,491 | 52.4x | keep failing at models, fix = learn to sell |
| A4 | format | https://www.tiktok.com/@hudsoncosper/video/7485824227430518046 | 1,200,000 | 7,491 | 160.2x | dark car selfie, 0 cuts, 3-line title first ~9s only |
| A4 | topic | https://www.tiktok.com/@herfirst100k/video/7690248502915403039 (Tori Dunlap) | 1,400,000 | 11,500 | 121.7x | influencers quitting for jobs, build a business not a following |
| A5 | format | https://www.tiktok.com/@alixearle/video/7706609792491457823 | 12,400,000 | 1,800,000 | 6.9x | static propped-phone reading shot, 0 cuts, one caption, 13.7s |
| A5 | topic | https://www.tiktok.com/@tomnoske/video/7702590531754413333 | 43,700 | 684 | 63.8x | nobody tells you how long it takes, endurance |
| A7 | format | https://www.tiktok.com/@hudsoncosper/video/7639527551072783647 (used 2026-12-01, inside 14 days: flagged) | 3,500,000 | 7,491 | 467.2x | daytime window selfie, head on hand, 0 cuts, 54s |
| A7 | topic | https://www.tiktok.com/@ryanpineda/video/7705222194036608270 | 62,900 | 619 | 101.6x | boring trades/service business beats being a creator |

Rejected after viewing frames (not easy to replicate): @humphreytalks 7692137229992480031 (jewelry store, handheld, props), @ashtonhallofficial 7501750100788628767 (gym/bathroom mirror, B-roll), @sabrisuby 7664839883218865429 (Rolex box prop), @hudsoncosper 7467424300723670302 and 7468908870077779231 (mansion / skyline B-roll), @theicedcoffeehour 7690964487423397141 (podcast clip with stock inserts), @jayshetty 7711381614005112095 (podcast), @marktilbury 7654323463766871319 (studio set plus screen-record cuts).

Online-money topics working right now (TikTok, with views and multiple of that creator's median):
1. Build a business, not just a following: https://www.tiktok.com/@herfirst100k/video/7690248502915403039, 1,400,000, 121.7x (2026-09-27)
2. Be proof that what you sell works: https://www.tiktok.com/@hudsoncosper/video/7677317009780034846, 818,600, ~109x (2026-08-23)
3. Worst eras of making money online (forex vs life insurance), do high-ticket sales instead: https://www.tiktok.com/@hudsoncosper/video/7625369706576350494, ~418,100, ~56x (2026-04-05)
4. Failing business models, learn to sell: https://www.tiktok.com/@hudsoncosper/video/7510394845102361886, 392,600, 52.4x (2025-05-31)
5. AI hack with comment-keyword offer (ChatGPT text watermark remover): https://www.tiktok.com/@taki.gpt/video/7701155589883219201, 469,100, 125.7x (2026-10-27)
6. New AI tool demo (Wi-Fi sensing set up with Claude Code): https://www.tiktok.com/@gregisenberg/video/7714011782242635038, 166,400, 109.5x (2026-11-30)
7. Trades are the next wealth wave: https://www.tiktok.com/@ryanpineda/video/7705222194036608270, 62,900, 101.6x (2026-11-07)
8. Business is an endurance game: https://www.tiktok.com/@tomnoske/video/7702590531754413333, 43,700, 63.8x (2026-10-30)
Caveat: the real online-money creators' TikTok catalogs are small or empty logged out, so most of these clear the multiple bar but not 1M views.

### 2026-12-10 morning: daily Set A (FORMAT original + TOPIC original pairs, Content Strategist)
Method: fresh logged-out yt-dlp TikTok catalogs (newest ~60-80 per creator, `--impersonate chrome`) pulled 2026-12-10 ~6:00-6:20 AM PT; medians over that window; 1M+ and 5x+ for formats (posts under 2 days old excluded). Every format candidate viewed as a 1 fps contact sheet plus full-res frames; transcripts with faster-whisper. TikTok only. Working files: /workspace/cs-daily-1210/ (setA_sources.md has frame notes and transcripts). Scripts: reels/2026-12-10-daily-reels.md.

| Slot | Role | Original | Views | Median | Multiple | What the frames show / topic |
|---|---|---|---|---|---|---|
| A1 | format | https://www.tiktok.com/@theholisticpsychologist/video/7660316103696010509 (@theholisticpsychologist) | 1,800,000 | 92,850 | 19.4x | one static, eye-level, chest-up shot, seated on a pink couch in front of a bookshelf, 0 cuts |
| A1 | topic | https://www.tiktok.com/@garyvee/video/7713995069845507341 (@garyvee) | 239,100 | 17,350 | 13.8x | 25th birthday: stop blaming parents, it's your fault now (entrepreneurship) |
| A2 | format | https://www.tiktok.com/@theholisticpsychologist/video/7713301635711241485 (@theholisticpsychologist) | 1,000,000 | 92,850 | 10.8x | same seated couch setup (static, eye-level, chest-up, 0 cuts, boom mic in front: Chris drops it) |
| A2 | topic | https://www.tiktok.com/@kevinolearytv/video/7709137681950838030 (@kevinolearytv) | 384,400 | 12,100 | 31.8x | success is what you deliver, not hours worked |
| A3 | format | https://www.tiktok.com/@tonyrobbins/video/7648284919315172638 (@tonyrobbins) | 1,100,000 | 109,350 | 10.1x | one handheld selfie (arm's length, slightly low), cap on, bright daylight, 0 cuts, background incidental (a boat deck behind him; Chris shoots at his desk or outside his  |
| A3 | topic | https://www.tiktok.com/@patrickbetdavid/video/7714117476904209677 (@patrickbetdavid) | 564,200 | 8,205 | 68.8x | 5 ways to become a dangerously good public speaker |
| A4 | format | https://www.tiktok.com/@nischa.me/video/7415516184864361760 (@nischa.me) | 1,500,000 | 5,185.5 | 289.3x | first ~9s: seated at home, eye-level, waist-up, static, 0 cuts; white rounded caps title box at chest level "WHAT NOBODY TELLS YOU / ABOUT INHERITANCE TAX"; two small cre |
| A4 | topic | https://www.tiktok.com/@businessbarista/video/7553629603328183566 (@businessbarista) | 3,700,000 | 9,092 | 407.0x | 9 principles founders need in a post-AI world (book summary) |
| A5 | format | https://www.tiktok.com/@mrballen/video/7686770016036850958 (@mrballen) | 1,400,000 | 101,750 | 13.8x | one static seated shot, eye-level, chest-up, in front of a plain backdrop, cap backwards, flannel; no cuts in the talking except 2 still-image inserts (~2s each: the movi |
| A5 | topic | https://www.tiktok.com/@hudsoncosper/video/7625369706576350494 (@hudsoncosper) | 418,300 | 7,491 | 55.8x | worst eras of making money online; meme models cooked, learn high-ticket sales |
| A6 | format | https://www.tiktok.com/@drewafualo/video/7672037715734433055 (@drewafualo) | 6,600,000 | 688,350 | 9.6x | one handheld selfie, arm's length, plain white wall/ceiling with a recessed light, red top, 0 cuts, no captions or title, natural light |
| A6 | topic | https://www.tiktok.com/@garyvee/video/7715192859791543565 (@garyvee) | 89,700 | 17,350 | 5.2x | $100 flea-market flips; critics whining about gas money |
| A7 | format | https://www.tiktok.com/@drewafualo/video/7672959823817739550 (@drewafualo) | 7,600,000 | 688,350 | 11.0x | one handheld selfie at home (gallery wall of framed prints behind), arm's length, 0 cuts, no captions, counts points on her fingers, calm and sincere. |
| A7 | topic | https://www.tiktok.com/@patrickbetdavid/video/7716619987015830797 (@patrickbetdavid) | 64,100 | 8,205 | 7.8x | how to succeed in a world of AI: the few who still read win |

Visual caveats: both @theholisticpsychologist clips have a podcast-style boom mic in front of her (Chris drops it; phone propped at desk, same framing). The Tony Robbins selfie has a boat deck behind him (incidental; Chris shoots at his desk). The Hudson topic median is his full-catalog median from 2026-11-21 (today's logged-out pull was the newest 40 only). A6/A7 topics clear 5x but not 1M views.

New formats added to the bank today: "[type of person] explained in under 2 minutes" couch one-take with held title; "[X] IS A PHOBIA OF [Y]" caps title + phrase captions; "the one skill that decides…" handheld selfie with "sorry to be so boring" reveal; seated title box + credential chips cutting to top-down handwriting "Firstly / Secondly / Thirdly"; seated storyteller "What's the most ___ I've ever been?" with caps word captions and one red keyword; plain-wall selfie "one video for everyone just finding me" clap-back; at-home selfie "wanted to come on here and clear up some stuff… you don't have to agree with that".

Rejected after viewing frames: @erikakullberg 7525050795729898808 / 7454307439832288518 / 7435664793161223480 (acted green-screen skits), @theholisticpsychologist 7700689982754786591 (second person cut in), @dannyduncan69 7666969154536230174 (car POV with friend), @ashtonhallofficial 7616789954710031647 (two men sprinting on a road), @mkbhd 7610919657205255437 (studio, operator, product), @businessbarista 7553629603328183566 as FORMAT (graphic inserts, book prop; kept as TOPIC), @nischa.me ok (see F4), @rowancheung 7691014942849387807 / 7684003667581685022 (studio + heavy screen B-roll), @ludwig x3 (streamer gameplay / image pop-ups), @mrwhosetheboss 7534363945260371218 (pool + money props), @loganpaul 7705172227662171406 (gym, group), @mrballen 7665544836447014157 / 7670567643329350943 (lots of photo B-roll), @hrmanifesto 7706993385961180430 (acted skit ad), @sabrisuby 7559065690754370824 / 7698499209661664520 / 7698498002914118918 (stores, cars), @drewafualo 7694349670855888158 (costumes, group) / 7698827591918062879 (movie clips) / 7677262197315161374 (wedding dress), @brittany_broski 7107407489594920234 (face filter), @imangadzhi, @ryanserhant, @simonsquibb, @maxklymenko (skits / street interviews).

Online-money topics working right now (adds to the 2026-12-09 list; TikTok views and multiple of that creator's median):
9. Business book principles for a post-AI world: https://www.tiktok.com/@businessbarista/video/7553629603328183566, 3,700,000, 407.0x
10. Public speaking as the money skill: https://www.tiktok.com/@patrickbetdavid/video/7714117476904209677, 564,200, 68.8x
11. Success is what you deliver, not hours: https://www.tiktok.com/@kevinolearytv/video/7709137681950838030, 384,400, 31.8x
12. At 25 it's your fault, stop blaming parents: https://www.tiktok.com/@garyvee/video/7713995069845507341, 239,100, 13.8x
13. $100 flea-market flips side hustle: https://www.tiktok.com/@garyvee/video/7715192859791543565, 89,700, 5.2x
14. How to succeed in a world of AI (readers win): https://www.tiktok.com/@patrickbetdavid/video/7716619987015830797, 64,100, 7.8x
