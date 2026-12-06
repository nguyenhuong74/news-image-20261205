# The World in One Day — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/competitions/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/nguyenhuong74/news-image-20261205/rank.svg)](https://make.fun/competitions/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/nguyenhuong74/news-image-20261205/reward.svg)](https://make.fun/competitions/news-image-20261205)

A program that draws one 1024×1024 newspaper front page summing up the
world news of Saturday 5 December 2026, written to `entry.png`.

Stories shown:

- **Ukraine** — a Russian drone hits a crowd by the Christmas tree in
  Zaporizhzhia, hurting 5 people including 2 children; Russian strikes
  kill 8 and wound 59 across Ukraine in a day.
- **Pakistan** — the Reko Diq mine siege ends: 8 hostages killed, more
  than 1,000 workers freed.
- **China** — a tunnel fire in Fujian kills 26, a bus trapped behind a
  burning truck.
- **United States** — Fort Hood shooter Nidal Hasan is executed by firing
  squad, the first US military execution since 1961.
- **The Gambia** — voters choose a president; Adama Barrow seeks a third
  term and Isatou Touray is the first woman to run.
- **Sport (England)** — Chelsea beat Liverpool 3–0; Manchester United
  beat Coventry City 3–1 after a protest delayed kick-off.

## Run

Python 3.13, standard library only, no network:

```sh
OUTPUT_DIR=out python3 main.py   # writes out/entry.png
python3 main.py                  # writes /output/entry.png
```

The image is drawn from scratch in code (own canvas, stroke lettering,
shape illustrations and PNG encoder), so two runs write identical bytes.
