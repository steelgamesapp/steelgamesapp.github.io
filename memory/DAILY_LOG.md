# Daily delta log (newest first, under 10 lines per entry, no secrets: repo is public)

## 2027-01-02
- Did: daily SEO guide, how to spend a Steam gift card (Jan 2)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2027-01-01
- Did: daily SEO guide, Steam Deck Verified deals under $10 (Jan 1)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-31
- Did: daily SEO guide, when winter sales end (Steam/GOG/Epic) (Dec 31)
- Changed: guides index, sitemap
- Decided: none
- Open: health_check.py hangs in cloud sandbox, skipped

## 2026-12-30
- Did: daily SEO guide, cheapest way to buy January 2027 PC releases (Dec 30)
- Changed: guides index, sitemap
- Decided: none
- Open: none
- Did: AdSense 'low value content' fix
- Changed: most /game/ pages noindex + out of sitemap (allow list data/indexed_games.json, tools/index_rules.py); added /contact.html
- Decided: request AdSense review about 2 weeks after Dec 30
- Open: review request; do not remove the noindex rule

## 2026-12-29
- Did: added 5 Govee tracked links to gear.html (+gear_shop.json)
- Changed: don't rerun gear_shop.py, gear.html has newer hand edits it would undo
- Open: JLab shows not joined in Impact (program 14382); Govee outreach draft unneeded (already joined)
- Did: daily SEO guide, Steam sale calendar 2027 (Dec 29)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-28
- Did: daily SEO guide, best Warner Bros PC game deals (Dec 28)
- Changed: guides index, sitemap
- Decided: skip full build_seo locally (slow, rewrites many pages); CI rebuilds
- Open: none

## 2026-12-27
- Did: daily SEO guide, best Bandai Namco PC game deals (Dec 27)
- Changed: guides index, sitemap
- Decided: none
- Open: none
- Did: joined Keychron affiliate program; added Keychron store buttons to 3 keyboard cards on gear.html (add_keychron in tools/gear_shop.py).
- Open: confirm Keychron clicks show in affiliate dashboard.

## 2026-12-26
- Did: daily SEO guide, best Square Enix PC game deals (Dec 26)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-25
- Did: daily SEO guide, best Sega PC game deals (Dec 25)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-24
- Did: daily SEO guide, best Capcom PC game deals (Dec 24)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-23
- Did: daily SEO guide, best Rockstar PC game deals (Dec 23)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-22
- Did: daily SEO guide, best Bethesda PC game deals (Dec 22)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-21
- Did: daily SEO guide, best Assassin's Creed PC game deals (Dec 21)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-20
- Did: daily SEO guide, best Resident Evil PC game deals (Dec 20)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-19
- Did: daily SEO guide, best PC tower defense game deals (Dec 19)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-18
- Did: daily SEO guide, best LEGO PC game deals (Dec 18)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-17
- Did: daily SEO guide, best PC sports game deals (Dec 17)
- Changed: guides index, sitemap
- Decided: none
- Open: none

## 2026-12-16
- Did: daily SEO guide, best PC deckbuilder deals (Dec 16)
- Changed: guides index, sitemap
- Decided: none
- Open: none
- Did: traffic and income review; 3 new how-to guides for top Shorts topics; Valorant Points section on gift cards; IndexNow submission
- Changed: guides/steam-input-fix-pc-controller-not-working, guides/best-obs-recording-settings, guides/after-installing-new-gpu-checklist, tools/giftcards_page.py, tools/indexnow.py, .github/workflows/indexnow.yml, IndexNow key file
- Decided: Shorts links are not clickable, so channel profile links and search landing pages carry visits; no prices on Valorant cards (feed lists points, not dollars)
- Open: IndexNow key verification pending (403 at first, scheduled runs retry); Jon's yes on YouTube links, program sign-ups, paid ads

## 2026-12-15
- Did: Minecraft FPS Short description now has the Minecraft store link (Jon said Add the link)
- Did: gift card page now has a Minecraft store link (Impact 48842) and blocks non-US Gameseal cards (Bahrain/Qatar PSN)
- Changed: tools/giftcards.py regions, tools/giftcards_page.py Minecraft section, data/giftcards.json cleaned
- Decided: Jon said Add both (Gameseal + Minecraft) on Dec 15
- Open: offer Minecraft link in the Minecraft FPS Short description (needs Jon's yes)

## 2026-12-14
- Did: review round 7 (privacy IP note, empty-state only on search, exact date heading, skipped-file note). Multi-word gift search verified working; bot finding was a misread.
- Did: review round 6 polish (yt_copy paragraph spacing, no-pick wording, log leading blank).
- Did: merged main, restored RAM ticker on /s/ (and made videos_page keep it), review round 5 fixes (multi-word gift search, signup popup target, search/yt_copy polish).
- Decided: countdown stays on Central time (US shop); no change.
- Did: review round 4 fixes (minus signs kept, unreadable-file warning, data-k keyword search, strict Buttondown username check).
- Did: review round 3 fixes (dup guide link, signup double-run guard, empty search term, decode warning, missing pick).
- Decided: /s/#N kept again (page uses anchors).
- Did: wrote memory/ANTIGRAVITY_TASKS.md (browser tasks for Antigravity, no passwords).
- Decided: owner logs in; passwords never go in repo or chat.
- Did: fixed 2nd review round (initial gift count, atomic log write, search decode errors).
- Decided: /s/#N links are intended (page uses number anchors); CRLF finding skipped, files are LF.
- Did: fixed gifts search count for expired items; added lock to brain_log.
- Did: fixed 4 review findings on PR #3 (signup path match, no-link signup box, pinned-comment link, search file errors).

## 2026-12-13
- Decided: owner moved the PR #3 go-live to a separate task; this session does not merge it or ask about it.
- Open: GoatCounter numbers from owner; Buttondown account; owner pins comments.
- Did: first nightly run with vidIQ and Impact. YouTube about 42k views in 28 days (up about 4%), 7 subscribers gained (flat). Impact clicks about 220 since Dec 1, only 13 new since Dec 6, still 0 sales.
- Changed: metrics-baseline and open-items updated; nightly task now runs in the main session.
- Improved: YouTube views slightly up. Not improved: affiliate clicks stalled after the early-December spike, no sales, no new subscribers.
- Next action: merge PR #3 so the Christmas gifts page and signup box go live (18 days to Christmas).
- Open: GoatCounter numbers from owner; Buttondown account; owner pins comments; PR #3 merge decision.

## 2026-12-11
- Did: created the nightly review scheduled task (11:23 PM Central).
- Open: add vidIQ and Impact connectors to it; merge PR #3.
- Did: updated descriptions of 11 live YouTube videos (#1-10, #13) with the /s/#N link and removed stale Black Friday text; saved video ids; drafted long video #1 script.
- Changed: data/videos.json now has 'yt' ids for 11 videos; open-items refreshed.
- Decided: skipped #11, #12, #14, #15-17 (no certain match); no price claims in video titles or speech.
- Open: owner pins comments by hand; GoatCounter and Buttondown still needed; PR #3 not merged.

## 2026-12-07
- Did: fixed PR #3 merge conflict; main had its own Christmas gifts update (new Christmas guide), kept its wording and added countdown, gift-card section, signup box.
- Changed: gifts page now has main's Christmas guide links plus our last-minute gift cards.
- Open: see topics/open-items.md (PR #3 still draft, awaiting owner).

## 2026-12-06
- Did: first full audit (site, YouTube, TikTok, Instagram, Impact); built Christmas gifts page, email signup box, per-video link copy, long-form briefs, AGENTS.md and memory setup (PR #3, draft).
- Changed: gifts page now Christmas-focused; brain split into index, topics and this log.
- Decided: gear and gifts focus; keep game pages; ask before publishing or spending credits.
- Open: see topics/open-items.md.
