# Nucor Team Academy: BA101 Business Acumen and BA201 Pocket MBA

**One page, two study guides:** https://jhamblin843.github.io/Pocket-MBA/

The left ribbon holds both courses. Click **BA101** or **BA201** to open everything in that course (its dashboard, chapters, review plan, final assessment, capstone, glossary and videos) or to fold it away. When you move from one course to the other, the one you left folds automatically; you can open both at once whenever you like.

Both courses are built the same way: chapters with key takeaways, hover-and-click vocabulary, knowledge checks, diagrams, Nucor examples and YouTube videos placed right where each concept is explained, plus a review plan, a final assessment and a capstone case. Dark and light themes.

| Course | Opens at | Content lives in |
| --- | --- | --- |
| **BA101 Business Acumen**: the entry-level course for supervisors and managers | https://jhamblin843.github.io/Pocket-MBA/#101/home | `ba101/` (see `ba101/README.md`) |
| **BA201 Pocket MBA** | https://jhamblin843.github.io/Pocket-MBA/#201/home | `data/` and `assets/` |

## Links

- Every address names its course: `#101/chapter-3/3.2` is BA101 lesson 3.2, and `#201/glossary` is BA201's glossary. **🔗 Copy link** at the top of a lesson gives that address.
- Older Pocket MBA links from before BA101 joined, like `#chapter-3/3.2`, still open BA201.
- The BA101 address `/ba101/` sends visitors to BA101 inside the academy, on the same lesson.

## Progress

Progress (completed lessons, quiz answers, final assessment scores, capstone attempts) is saved in each person's browser only. Each course keeps its own progress under the browser key it always used, so nobody lost progress when the courses moved onto one page. The theme and which course groups are open are saved for the academy as a whole.

## How the page is built

`index.html` is generated. `python3 _academy/make_academy.py` builds it from:

| File | What it adds |
| --- | --- |
| `ba101/index.html` | The page engine. BA101's engine already handles everything BA201's content needs. |
| `_academy/courses.js` | The two courses, the browser key each saves progress under, and the few words that differ between them |
| `_academy/ba201_capstone.js` and `.css` | BA201's capstone, *The rush plate order*, and its chart |
| `_academy/academy.css` | The academy home and the folding course groups in the ribbon |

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

## Good to know

- Every lesson has its own link. Use **🔗 Copy link** at the top of a lesson to send a teammate straight to it.
- The **review plan** collects every question a learner has missed in that course, in the reading or the final assessment, grouped by the lesson that teaches it. Each group shows the key terms and a link to re-read the lesson. Retries hide the earlier answer and shuffle the options; a correct retry takes the question off the plan.
- The **final assessment** is a mixed test from every chapter of the course, drawn from the quick checks (and, in BA201, the book's review questions). Each attempt favors questions the learner hasn't answered yet. 80% is mastery. Results show the score by chapter, and misses flow into the review plan.
- **Capstones:** BA201's *The rush plate order* puts Chapters 1, 2 and 4 to work on one decision. BA101's *Run the mill for a month* asks for six calls across four weekly meetings and scores the month on DC, ROA, DSO, safety and capital NPV. Both use illustrative numbers, not Nucor data, prices or policy, so have someone in sales or operations sanity-check the model answers before relying on them.
- Search covers both courses, with results grouped by course.
- Formulas are pre-rendered with a local copy of KaTeX, so the page loads no scripts from other websites.
- Videos were checked with YouTube's official lookup (each one plays and shows its channel), but not watched in full, so skim a video before sharing it widely.
- The page asks search engines not to index it (`noindex`). Anyone with the link can still open it, and the files in this repository are public.
- BA101 also works on its own: `ba101/dist/BA101-pilot.html` is a single file that opens offline.

## Credits

- **BA201:** the source text, figures, glossary and review questions come from the *Pocket MBA*. The study aids (takeaways, quick checks, Nucor examples, formulas and diagrams) were added for this guide. Numbers in the examples are illustrative and are not Nucor data.
- **BA101:** built from Nucor's internal Business Acumen training material and published with the course owner's approval. Division numbers are dated teaching examples, labelled with their year; the capstone's numbers are illustrative.
