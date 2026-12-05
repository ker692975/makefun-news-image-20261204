# The World in One Day — 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ker692975/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ker692975/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A make.fun bounty entry for **"Sum up 4 December's world news in one image"**
(bounty: https://make.fun/bounty/news-image-20261204 — $100, 50 paid places,
ends Sun 6 Dec 2026 00:00 UTC).

The program draws a 1024×1024 PNG newspaper front page — masthead
**"THE WORLD IN ONE DAY"**, dateline **Friday, 4 December 2026** — with
a Bitcoin hero card and falling-line chart, 12 illustrated feature cards
(each with a hand-drawn scene, status badge, location line, two-line
summary and sources line), a "WHERE IT HAPPENED" world map with 8
numbered pins, a "THE DAY IN NUMBERS" panel, 8 more stories as
one-liners, and a DATE CHECK strip naming the other-day news that was
deliberately left out.

## How to run

```sh
python3 main.py            # writes /output/entry.png (or entry.png here)
python3 main.py out.png    # writes to the given path
```

Requires Python 3.12+ and nothing else: **standard library only**
(`zlib`, `struct`, `hashlib`, `math`, `sys`). No pip installs, no network
access, no wall-clock time, no randomness.

## Determinism

The output is byte-identical on every run:

- the PNG is encoded by hand (8-bit RGB, no ancillary chunks, fixed
  compression level 9), so no timestamps or encoder variance can creep in;
- all text, colours, positions and story data are constants in `main.py`;
- there is no use of `time`, `random`, environment variables, or I/O
  other than writing the output file.

Verified: two consecutive runs produced identical SHA-256 hashes
(`b015cdc980b3b86de625905ee65e8bda0b4fee6991c2ef04e85d13805913c243`),
27,959 bytes, exactly 1024×1024.

**Parent fix (2026-12-05 ~09:50 CST):** the number bar's gold figure
$3,817 (+1.2%) did not match any Dec 4 source — Dec 4 spot was
$3,796.10 at 5:01 PM ET, +1.68% vs the prior close, with a day range
of $3,653.60–$3,814.00. Changed to $3,796 (+1.7%) in `main.py`;
re-verified two runs byte-identical, new SHA-256
`a50efe02eae2f6853ba64dec799a22ce431cb7c8b1870c73ad804f76574a2be7`,
27,964 bytes, 1024×1024. The imagine_media copy was updated to match.

**Recorded redesign (2026-12-05 evening, OpenCode session
ses_dba6ee449ffeokKo6za6u3DaSa):** the program was rewritten in the
prize-winning broadsheet format — every function restructured, the font
re-encoded, story data as dicts with badge/location/sources/scene
fields, 12 hand-drawn scene pictograms, and the default output fixed
to `/output/entry.png`. All story headlines, summaries, one-liners and
date-check strings are byte-identical to the v1 (gold stays $3,796).
Two consecutive runs byte-identical, SHA-256
`71e47af6fb9628153614d378b8e9f4b609b301476c3bea55973ce0a194d6284e`,
32,981 bytes, 1024×1024. A follow-up fix in the same session cleared
the numbers-bar title overlapping the BTC stat (title now scale 1,
stats origin moved right) and spread the Kyiv/Sarov map pins apart.

## Design

- **Paper look:** warm off-white page, black masthead, thin double rule,
  white story cards with a 1 px border and a coloured region bar on top.
- **Hierarchy:** the masthead and date dominate; headlines are bold and
  large (scale-2 bitmap type); summaries are one line of fine print.
- **Region grouping:** cards are ordered by region — North America (4),
  Europe (2), Asia (3), Middle East (2), plus one global markets card.
- **Text rendering:** a hand-authored 5×7 bitmap font defined in `main.py`,
  scaled by an integer factor. The program raises an error instead of
  silently cutting text off: headlines are limited to two wrapped lines
  and summaries to one line inside the card, and every character used must
  exist in the font. ASCII only (no accented characters).
- **Legibility fixes made during visual inspection:** the number bar's
  title overlapped the first stat, so the stats were shifted right; the
  chart's "$126K OCT 2025" label sat on the first data point, so it was
  moved right. See `SESSION_LOG.md` for the full list.

## Story list (all first reported Friday 4 December 2026)

| # | Region | Headline | Source |
|---|--------|----------|--------|
| HERO | Global | Bitcoin crashes below $50,000 | Motley Fool, "Crypto Market Today, Dec. 4", 4 Dec 2026 (BTC $48,239, -8.6%); CoinMarketCap, "Bitcoin Price Drops to $48K", 4 Dec 2026 (first below $50,000 since Aug 5 2024; Fear & Greed 3/100); Decrypt, 4 Dec 2026 (intraday low $49,546; $1.1bn liquidated in 24h) |
| 1 | N. America | US jobs fall by 6,000 | Reuters, "US economy unexpectedly shed jobs in November", 4 Dec 2026 (payrolls -6,000 vs +90,000 expected; unemployment 4.0%) |
| 2 | N. America | Nvidia sinks 7.8% | Motley Fool, "Stock Market Today, Dec. 4", 4 Dec 2026 (NVDA -7.81% to $138.81; Nasdaq -2.37%, S&P -1.47%) |
| 3 | N. America | OpenAI revenue stalls | Wall Street Journal via Motley Fool / TipRanks, 4 Dec 2026 (annualised revenue ~$50bn, ~20% below internal Q4 target) |
| 4 | Europe | Kyiv hit by missiles again | Reuters, "New Russian attack on capital by ballistic missiles, Kyiv mayor says", 4 Dec 2026 (Friday-evening ballistic attack; 4 injured by drone debris) |
| 5 | Asia | Papua riots kill 62 | BBC, "How deadly riots in Indonesia's Papua region unfolded", 4 Dec 2026 (police: at least 62 killed, 50+ civilians) |
| 6 | Middle East | 3 more tankers hit in Hormuz | IRGC claim via One Turn / UpdateFoxNews, 4 Dec 2026 (three tankers hit mines overnight); US CENTCOM, 4 Dec 2026 (second IRGC mine-laying sea drone destroyed) |
| 7 | Middle East | Gaza force in 30-60 days | AP, "International stabilization force could enter Gaza in a month", 4 Dec 2026 (Board of Peace chief Mladenov; ~500 troops in first 60 days) |
| 8 | N. America | Trump mum on Epstein bill | Reuters, "Trump says will look at Epstein bill", 4 Dec 2026 ("We'll take a look at it. It has not been sent to me yet") |
| 9 | Europe | Blast at Russian nuke site | BBC, "What we know about deadly accident at Russian nuclear centre", 4 Dec 2026 (5 killed at Sarov) |
| 10 | Asia | Fake liquor kills 15+ | Reuters, "At least 15 dead in India's Odisha from suspected fake liquor", 4 Dec 2026 (Balasore district; 21+ hospitalised) |
| 11 | Asia | Kim home after China trip | AP, "Kim Jong Un gets a look at China's urban development as he wraps up a rare state visit", 4 Dec 2026 (returned to North Korea early Friday morning) |
| 12 | N. America | Wall St to trade all night | BBC, "Wall Street to launch all-night share trading", 4 Dec 2026 (five exchanges, from Sunday) |

Also today (one-liners): Trump pardons Billie Holiday, 80 years on
(BBC, 4 Dec 2026); Supreme Court lets Fort Hood execution go ahead
(BBC, 4 Dec 2026); second judge blocks Trump's giant arch plan (BBC,
4 Dec 2026); billionaires' wealth hits record $20tn — UBS (BBC, 4 Dec
2026); Abby Choi killers jailed for life in Hong Kong (SCMP, 4 Dec
2026); Japan court recognises same-sex marriage, a first (Straits
Times, 4 Dec 2026); US warns UK over BBC licence fee on streaming
(Reuters, 4 Dec 2026); Gaza floods swamp 22,500 tents, 5,000 families
(ABC News, 4 Dec 2026).

## Dropped stories (considered, rejected)

These looked like 4 December stories at first glance but the underlying
event happened on an earlier date — the exact misdating trap from the
previous run, so each was verified and is named in the DATE CHECK strip
instead:

- **Edmundo Gonzalez returns to Venezuela.** Landed at Maiquetia airport
  on **Thursday 3 Dec 2026** (AP photo caption and report, published
  4 Dec). The return itself is Dec 3 news.
- **Kim Jong Un's state visit to China.** The visit ran **1–3 Dec 2026**
  and ended on 3 Dec (Chinese Foreign Ministry, 3 Dec). Only his
  return to North Korea on Friday morning is Dec 4 news, and that is
  the card used.
- **Senegal boat tragedy.** The boat left Bargny and ran aground on
  **3 Dec 2026** (BBC, 3 Dec; 100+ feared dead). Already covered in the
  Dec 3 entry.
- **Kyiv mall strike.** The shopping-centre strike that killed 4 was
  **3 Dec 2026** (BBC/AP, 3 Dec). The Dec 4 card is the separate
  Friday-evening ballistic-missile attack.
- **Nobel Peace Prize chair ousted.** Decision reported **3 Dec 2026**
  (AP). Already in the Dec 3 entry.

Also considered but cut for space (all genuinely 4 Dec, kept as spares):
US warns Britain not to extend BBC licence fee (used as a one-liner
instead); UK/France dismiss fake Burnham–Macron call (BBC, 4 Dec);
Cuba condemns leaflet-dropping plane (BBC, 4 Dec); Nepal's first DNA
identifications of August flood victims (4 Dec); Australia's first
major heatwave of the season, 44.9C in Morawa (4 Dec); Anthropic
fast-tracked into the Nasdaq-100 (MarketWatch, 4 Dec); MiniMax shares
+42% on its M4 model launch (SCMP, 4 Dec).

## Files

- `main.py` — the program (stdlib only).
- `entry.png` — the generated 1024×1024 entry image.
- `README.md` — this file.
- `LICENSE` — MIT.
- `.makefun/owner.json` — owner identity for make.fun.
- `SESSION_LOG.md` — contemporaneous session log (research, builds,
  verification, fixes).

## Submission status

**Not submitted.** This package was built locally only: no GitHub push,
no make.fun submission, no wallet connection, no signature, no payment.
To submit, push this folder to GitHub as a public repo and submit it on
make.fun, signing with the owner's Solana wallet.
