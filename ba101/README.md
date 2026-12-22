# BA101 Business Acumen: study guide

An interactive study guide for Nucor supervisors and managers, in the same format as BA201 (Pocket MBA). It is built from Nucor's internal Business Acumen training: BA I–V, the participant's guide, the glossaries and the division decks.

**Live site:** BA101 is part of the Nucor Team Academy page, next to BA201 (the Pocket MBA): https://jhamblin843.github.io/Pocket-MBA/#101/home. The address https://jhamblin843.github.io/Pocket-MBA/ba101/ sends visitors there, on the same lesson.

**About the content:** it uses internal Nucor training material, including dated division numbers, and is published here with the course owner's approval. The page asks search engines not to index it (`noindex`), but anyone with the link can open it, and the files in this repository are public.

## What's in it

- **Start here** (3 lessons), **Chapter 1: Nucor's story and culture** (5 lessons plus 1 optional "go deeper" lesson), **Chapter 2: How we make money** (7 lessons plus 1 "go deeper"), **Chapter 3: Full vs not full, the value of time** (5 lessons plus 1 "go deeper"), **Chapter 4: Keeping score, the OA** (6 lessons plus 1 "go deeper"), **Chapter 5: Spending wisely** (6 lessons plus 1 "go deeper"), **Chapter 6: Selling and getting paid, order to cash** (6 lessons plus 1 "go deeper"), **Chapter 7: The financial statements** (6 lessons plus 1 "go deeper") and **Chapter 8: Returns and growth** (5 lessons plus 2 "go deeper")
- 58 lessons (9 of them optional "go deeper"), 170 quick checks, 85 inline videos, 36 diagrams, 14 try-it tools (cost sorter, breakeven line, order picker, value of a minute, "does it count this month?", cost over standard, "should we buy it?", a penny a ton, the real cost of an early-payment discount, DSO, "operating, investing or financing?", profit vs cash, ROA levers, and payback, NPV and IRR), 196 formulas and a 209-term glossary
- The review plan and final assessment work across all nine chapters.
- **Capstone: Run the mill for a month.** The learner chairs four weekly meetings at Riverbend Steel, a made-up sheet mill, and makes six calls: which orders to book, Customer F's credit terms, which scrap to buy, a caster alarm, a spare motor and a $10 million capital request. Seven "work it out first" questions come with answers. Results show DC, ROA, DSO, safety and the capital project's NPV, with a DC build-up, the model decision and links to the lessons behind each step. All its numbers are illustrative, not Nucor data.

## Open it

- **Online:** https://jhamblin843.github.io/Pocket-MBA/#101/home, in the academy page with BA201
- **Single file:** `dist/BA101-pilot.html` opens on its own, offline. Progress is saved in that browser only.
- **On your computer:** serve this folder (for example `python3 -m http.server`) and open `index.html`.

## Change it

You need Python 3 and Node.js.

1. Edit the lesson content in `_build/content/` (`ch0.py` to `ch8.py`, `capstone.py`, `glossary.py`, `videos.py`, `course.py`).
2. Run `python3 _build/build.py`. It checks every quiz answer, video, tool and key term, then writes `data/*.js`.
3. Run `python3 _build/bundle.py` to refresh the single-file version in `dist/`.
4. If you changed `index.html` (the engine), rerun `python3 _academy/make_academy.py` from the Pocket-MBA repository root, so the academy page picks up the change.
5. Commit and push to `main`. GitHub Pages updates the live site in about a minute.

`build.py` typesets formulas with the copy of KaTeX 0.16.9 in `_build/vendor/` (MIT license), so the site loads nothing from outside websites.

## Capstone check

`_build/capstone_check.py` holds an independent copy of the capstone's numbers and math, written separately from the page. It runs the page's own code on all 7,776 possible plans (through `_build/capstone_check.js`, which needs Node) and confirms the two agree and that the model answer is still the best safe plan. If you change a number in `content/capstone.py`, change it in `capstone_check.py` too, rebuild, then run `python3 _build/capstone_check.py`. The figures quoted in the model answer, alternatives and traps also need updating by hand.

## Definitions

The working log of definitions BA101 uses where its sources disagree, and the source errors it corrects, is kept in the course owner's private copy, not in this repository.
