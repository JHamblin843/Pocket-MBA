# Nucor Team Academy: BA101 Business Acumen, BA201 Pocket MBA, BA-TAG and IQ Brain Puzzles

**One page, three study guides:** https://jhamblin843.github.io/Pocket-MBA/

The left ribbon holds the courses. Click **BA101 Sheet Mill**, **BA101 Bar Mill**, **BA201** or **BA-TAG** to go to that course: everything in it (its dashboard, chapters, review plan, final assessment, glossary and videos, plus a capstone in both BA101 editions and BA201) opens underneath, and the other courses fold away. Click the course you're in to minimize its list, or to show it again.

All three courses are built the same way: chapters with key takeaways, hover-and-click vocabulary, knowledge checks, diagrams, Nucor examples and YouTube videos placed right where each concept is explained, plus a review plan and a final assessment. Both BA101 editions and BA201 end with a capstone case. Dark and light themes.

**BA101 comes in two editions with the same lessons.** The Sheet Mill edition teaches with Nucor Steel Decatur's numbers; the Bar Mill edition teaches the same lesson numbers with Nucor Steel–Texas's. A **You're studying BA101: Sheet Mill | Bar Mill** switch at the top of every BA101 page jumps to the same lesson in the other edition. Each edition saves its own progress.

| Course | Opens at | Content lives in |
| --- | --- | --- |
| **BA101 Business Acumen, Sheet Mill edition**: the entry-level course for supervisors and managers, built on Nucor Steel Decatur | https://jhamblin843.github.io/Pocket-MBA/#101/home | `ba101/` (see `ba101/README.md`) |
| **BA101 Business Acumen, Bar Mill edition**: the same course built on Nucor Steel–Texas | https://jhamblin843.github.io/Pocket-MBA/#bar/home | `ba101bar/data/` (built from a private source folder) |
| **BA201 Pocket MBA** | https://jhamblin843.github.io/Pocket-MBA/#201/home | `data/` and `assets/` |
| **BA-TAG**: The Aldridge Group's Business Acumen 30-Day Program, one lesson per day | https://jhamblin843.github.io/Pocket-MBA/#tag/home | `batag/` (see `batag/README.md`) |

## IQ Brain Puzzles

The fourth tab in the ribbon, **IQ Brain Puzzles** (https://jhamblin843.github.io/Pocket-MBA/#iq/home), holds 22 tests of 15 original visual puzzles. **11 of every 15 are “Which one doesn’t belong?”**: five figures (A–E), four of which follow the same rule. The other 4 keep a mix of the earlier kinds: the dot in the shapes, what comes next, complete the grid, analogies and mirror images (four choices each). The ribbon and the tests page group them by tier: **Warm-up** (tests 1–7), **Moderate** (8–14), **Hard** (15–20) and **Extreme** (21–22).

The “Which one doesn’t belong?” puzzles come in 12 rule families that get harder by tier: a dot inside its shape, the same number of sides, as many black circles as white, a small shape that copies the big one, as many dots as sides, the same dot count, mirror images among turned copies, arrows that all turn the same way, a line of symmetry (3×3, then 4×4), an arrow aimed at the dot, corners that add up to the same total, and pairs of arrows turning opposite ways.

The two Extreme tests use harder kinds modeled on the toughest classic test items: two dots that must both match, odd-one-out figures with two markers, sequences whose steps grow or zigzag, grids where lines that appear twice cancel out, analogies with two changes at once, reflect-then-turn figures, and counting every triangle in a divided figure.

- Every puzzle has a **💡 Hint** button. As soon as you pick an answer, the page says whether it's right, marks the right choice and explains why; the answer then locks in. Finishing a test shows the score and every puzzle again with its answer and explanation.
- Each test always holds the same 15 puzzles (they're generated from fixed seeds), but every attempt **shuffles the puzzle order and the answer choices**. **🎲 Random test** picks a test you haven't taken yet.
- Scores are saved in each person's browser (key `nucor-iq-v1`), like the courses' progress. When the puzzles change, bump `VERSION` in `iq/puzzles.js`: saved scores are then labeled "New puzzles since you took it", their old answer keys are dropped, and the next attempt replaces them.
- Files: `iq/puzzles.js` makes and draws the puzzles; `_academy/iq.js` and `_academy/iq.css` are the tab's screens, added to the page by `_academy/make_academy.py`.
- `node iq/check.js` re-checks all 330 puzzles with separately written geometry and logic: exactly one right answer per puzzle, no two choices alike, and every dot well clear of the lines. For “Which one doesn’t belong?” it re-derives each figure's rule and its other features (shape, count, color mix and so on) and checks that only the answer stands out. Run it after any change to `iq/puzzles.js`.
- These are practice puzzles in the style of IQ tests; they don't measure IQ.

## Links

- Every address names its course: `#101/chapter-3/3.2` is BA101 lesson 3.2 in the Sheet Mill edition, `#bar/chapter-3/3.2` is the same lesson in the Bar Mill edition, `#201/glossary` is BA201's glossary, and `#tag/chapter-3/3.1` is BA-TAG's Day 10. **🔗 Copy link** at the top of a lesson gives that address.
- Older Pocket MBA links from before BA101 joined, like `#chapter-3/3.2`, still open BA201.
- The BA101 address `/ba101/` sends visitors to BA101 inside the academy, on the same lesson.

## Progress

Progress (completed lessons, quiz answers, final assessment scores, capstone attempts) is saved in each person's browser only. Each course keeps its own progress under the browser key it always used, so nobody lost progress when the courses moved onto one page. The theme and which course groups are open are saved for the academy as a whole.

## How the page is built

`index.html` is generated. `python3 _academy/make_academy.py` builds it from:

| File | What it adds |
| --- | --- |
| `ba101/index.html` | The page engine. BA101's engine already handles everything BA201's content needs. |
| `_academy/courses.js` | The three courses, the browser key each saves progress under, and the few words that differ between them |
| `_academy/ba201_capstone.js` and `.css` | BA201's capstone, *The rush plate order*, and its chart |
| `_academy/academy.css` | The academy home, the folding course groups in the ribbon and the edition switch |
| `_academy/bartools.js` | The Bar Mill edition's try-it tools, built on NSTX's class examples |
| `_academy/capbar.js` | The Bar Mill capstone, *Run the bar mill for a month* |

Rerun it after changing BA101's engine. Every edit it makes has to match exactly, so it stops with an error rather than writing a broken page.

## Updating content

Push to `main` and GitHub Pages updates the site in about a minute.

**BA201**

| File | What it holds |
| --- | --- |
| `data/ch1.js` … `data/ch7.js` | Chapter content: reading, takeaways, quizzes, examples and video placements. Each book review question also lists the lesson(s) that teach its concept, which the review plan links to. |
| `data/glossary.js` | Glossary terms and definitions |
| `data/videos.js` | Video links and descriptions |
| `data/capstone.js` | The capstone case: scenario text, numbers, decisions and the model answer |
| `assets/` | JH logo, the book's figures, and the math display styles and fonts in `assets/katex/` (KaTeX, MIT license) |

**BA101** is generated from the content files in `ba101/_build/content/`. Edit them and run the build (`ba101/README.md` has the steps). If you changed `ba101/index.html`, rerun `_academy/make_academy.py` too.

**BA101 Bar Mill edition** data (`ba101bar/data/`) is generated from a private source folder that holds the NSTX fact sheet and content files; rerun `_academy/make_academy.py` after replacing the data files.

**BA-TAG** is generated the same way, from `batag/_build/content/` (`batag/README.md` has the steps). Rerun `_academy/make_academy.py` afterwards, because the academy page lists BA-TAG's data files.

## Good to know

- Every lesson has its own link. Use **🔗 Copy link** at the top of a lesson to send a teammate straight to it.
- The **review plan** collects every question a learner has missed in that course, in the reading or the final assessment, grouped by the lesson that teaches it. Each group shows the key terms and a link to re-read the lesson. Retries hide the earlier answer and shuffle the options; a correct retry takes the question off the plan.
- The **final assessment** is a mixed test from every chapter of the course, drawn from the quick checks (and, in BA201, the book's review questions). Each attempt favors questions the learner hasn't answered yet. 80% is mastery. Results show the score by chapter, and misses flow into the review plan.
- **Capstones:** BA201's *The rush plate order* puts Chapters 1, 2 and 4 to work on one decision. BA101's *Run the mill for a month* (Sheet Mill) and *Run the bar mill for a month* (Bar Mill) each ask for six calls across four weekly meetings and score the month on DC, ROA, DSO, safety and capital NPV. The Sheet Mill and BA201 capstones use illustrative numbers; the Bar Mill capstone uses NSTX's fixed costs and Profit Cube margins with made-up orders and events. Have someone in sales or operations sanity-check the model answers before relying on them.
- Search covers every course, with results grouped by course.
- BA-TAG lessons end with links to the matching BA101 and BA201 lessons.
- Formulas are pre-rendered with a local copy of KaTeX, so the page loads no scripts from other websites.
- Videos were checked with YouTube's official lookup (each one plays and shows its channel), but not watched in full, so skim a video before sharing it widely.
- The page asks search engines not to index it (`noindex`). Anyone with the link can still open it, and the files in this repository are public.
- BA101 also works on its own: `ba101/dist/BA101-pilot.html` is a single file that opens offline.

## Credits

- **BA201:** the source text, figures, glossary and review questions come from the *Pocket MBA*. The study aids (takeaways, quick checks, Nucor examples, formulas and diagrams) were added for this guide. Numbers in the examples are illustrative and are not Nucor data.
- **BA101 Sheet Mill edition:** built from Nucor's internal Business Acumen training material and published with the course owner's approval. Division numbers are dated teaching examples, labelled with their year; the capstone's numbers are illustrative.
- **BA101 Bar Mill edition:** built from Nucor Steel–Texas's Business Acumen class and one-page summary. Texas numbers are the class's own examples, shown without their year; customer, competitor and people's names are left out.
