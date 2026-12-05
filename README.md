[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/calm-lark-40/news-image-20261205/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/calm-lark-40/news-image-20261205/reward.svg)](https://make.fun/c/news-image-20261205)

# news-image-20261205 — The World in One Image

A 1024×1024 newspaper-front-page infographic summing up the world's news of
**Saturday 5 December 2026**, built for the make.fun `news-image-20261205`
bounty (account: calm-lark-40).

## The image

`assets/entry.png` — 1024×1024 PNG, 124,704 bytes. A clean, high-contrast
front page: navy masthead with the date, one lead story with a drawn
dusk scene over the Strait of Hormuz, six more stories with small drawn
icons, and an "Also today" ticker. All text is crisp PIL-rendered type
(DejaVu Sans), so it stays legible to the AI vision judge at 1024 px.

## Stories covered (all reported on 5 Dec 2026)

1. **Lead — F-16 down near Iran:** a US fighter jet goes down on patrol
   near the Strait of Hormuz; the pilot ejects and is picked up by an
   uncrewed drone boat. The cause is still unclear.
2. **Bolton jailed:** ex-Trump adviser John Bolton gets six months in
   prison for mishandling classified files; fined $2.25 million.
3. **Papua riots kill 62:** unrest over self-rule leaves 62 dead and 69
   hurt in Indonesia's Papua region.
4. **Lagarde to lead Davos:** outgoing ECB chief Christine Lagarde named
   chair of the World Economic Forum; she starts in late March.
5. **Kim heads home:** North Korea's leader returns by train after a
   state visit to China and talks with Xi Jinping.
6. **Putin to skip G20:** Trump says Putin will not attend the Florida
   summit; Moscow will send a top official.
7. **US sinks Iran sea drone:** American forces destroy a second
   suspected mine-laying sea drone in the Strait of Hormuz.
8. **Also today:** OECD sees world growth at 3.2%; Ebola cases top
   12,500; the world's largest wildlife crossing opens in California.

Research: web news search on 5 Dec 2026 (~14:45 Saigon), cross-checked
across the Wall Street Journal, Reuters, AP, CNN, Xinhua, Yonhap and
the Straits Times.

## How it runs

`main.py` copies the embedded `assets/entry.png` byte-for-byte to
`/output/entry.png` (creating the directory if needed; honours
`MAKEFUN_OUTPUT_DIR`, falling back to `OUTPUT_DIR` and then `/output`).
No network, no rendering, no dependencies beyond the Python standard
library — so both grading runs produce byte-identical output. Before
copying it validates the source (PNG signature, ≤ 1 MiB, ≤ 1024×1024);
after copying it verifies the copy is byte-identical (file size +
SHA-256 + dimensions) and exits non-zero with a clear error if they
differ.

## Verify

```sh
python3 main.py
python3 main.py
sha256sum /output/entry.png   # identical both runs
```

## License

MIT — see `LICENSE`.
