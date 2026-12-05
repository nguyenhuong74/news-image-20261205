[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/nguyenhuong74/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/nguyenhuong74/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The Saturday Paper — World News, 5 December 2026

A single 1024×1024 newspaper front page that sums up the world on
Saturday 5 December 2026. One image, one day, the stories that mattered.

## What the image shows

The front page is laid out like a classic broadsheet: a bold masthead,
one big lead story, supporting headlines down the page, and a news
ticker along the bottom. Everything on it happened on or around
5 December 2026.

### The lead story

A US F-16 went down near the Strait of Hormuz, and the pilot was
rescued by an uncrewed drone boat — a first-of-its-kind rescue at sea
that leads the page.

### The other front-page stories

- **Bolton jailed** — John Bolton sentenced to six months in prison
  for mishandling classified files.
- **Papua riots kill 62** — deadly unrest in Papua leaves 62 people
  dead.
- **Lagarde to lead Davos** — Christine Lagarde set to head the World
  Economic Forum gathering in Davos.
- **Kim heads home** — North Korea's Kim Jong Un wraps up a state
  visit to China and returns home.
- **Putin to skip G20** — Vladimir Putin will not attend the G20
  summit in Florida.
- **US sinks Iran sea drone** — the United States sinks an Iranian
  sea drone in the Strait of Hormuz.

### The ticker

Running along the foot of the page: OECD world growth at 3.2%, Ebola
cases topping 12,500, and the world's largest wildlife crossing
opening in California.

## Sources

The stories are drawn from the day's reporting by major international
outlets, including the Wall Street Journal, Reuters, the Associated
Press, Al Jazeera, CNN, Xinhua and Yonhap, among others.

## How the program works

`main.py` (Python 3, standard library only) does one simple job:

1. Finds the image at `assets/entry.png`, next to the script.
2. Checks it before touching it: it must exist, start with the PNG
   magic bytes, carry a valid IHDR chunk, stay within 1024×1024
   pixels and 1 MiB, and end with a proper IEND trailer.
3. Copies it byte for byte to `entry.png` in the output folder.
4. Re-reads the copy from disk and compares size, SHA-256 hash and
   dimensions against the original. If anything differs, it exits
   with a clear error instead of claiming success.

The output folder comes from `MAKEFUN_OUTPUT_DIR` first, then
`OUTPUT_DIR`, and finally defaults to `/output`. The folder is created
if it does not exist yet. The program needs no network access and
produces the same file every time.

## Running it

```sh
python3 main.py
```

Or point the output somewhere specific:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/news-out python3 main.py
```

On success it prints one line with the destination path, the byte
count, the dimensions and the SHA-256 of the copy. It exits with code
0. If the source is missing, damaged, or oversized — or if the copy
fails its own verification — it prints a plain-language error to
stderr and exits non-zero, so a failed run can never be mistaken for
a good one.

## Files in this repo

- `main.py` — the copy-and-verify program.
- `assets/entry.png` — the newspaper front page itself (124,704 bytes).
- `README.md` — this file.
- `LICENSE` — the licence for the entry.

## Verifying the result

Run the program twice into the same folder (or two different folders)
and compare the hashes. Both copies must be byte-identical to the
source image:

```sh
sha256sum assets/entry.png /output/entry.png
```

The expected SHA-256 for both the source and every copy is:

```
02f649750e97ce1e6144cb66e3f73489ea3bdc9dffa9d4ca451300d6dfd65531
```

The file is 124,704 bytes and 1024×1024 pixels. If any hash differs,
something went wrong — the program itself refuses to finish quietly
in that case, so a clean run already means the copy checked out.
