# Nucor team academy: BA101 Business Acumen and BA201 Pocket MBA

Two interactive study guides on one site, built the same way: chapters with key takeaways, hover-and-click vocabulary, knowledge checks, diagrams, Nucor examples and YouTube videos placed right where each concept is explained. Each course also has a review plan, a final assessment and a capstone case, and supports dark and light themes. Each dashboard links to the other course.

| Course | Live site | Where it lives |
| --- | --- | --- |
| **BA101 Business Acumen**: the entry-level course for supervisors and managers | https://jhamblin843.github.io/Pocket-MBA/ba101/ | `ba101/` (see `ba101/README.md`) |
| **BA201 Pocket MBA** | https://jhamblin843.github.io/Pocket-MBA/ | the repository root |

## Publishing

GitHub Pages serves the `main` branch from the repository root, so the `ba101/` folder is served at `/ba101/`. Push to `main` and both sites update in about a minute.

## Updating BA201

| File | What it holds |
| --- | --- |
| `index.html` | Layout, styles and app logic |
| `data/ch1.js` … `data/ch7.js` | Chapter content: reading, takeaways, quizzes, examples and video placements. Each book review question also lists the lesson(s) that teach its concept, which the review plan links to. |
| `data/glossary.js` | Glossary terms and definitions |
| `data/videos.js` | Video links and descriptions |
| `data/capstone.js` | The capstone case: scenario text, numbers, decisions and the model answer |
| `assets/` | JH logo, the book's figures, and the math display styles and fonts in `assets/katex/` (KaTeX, MIT license). Formulas are pre-rendered, so the site needs no outside scripts. |

## Updating BA101

BA101 is generated from the content files in `ba101/_build/content/`. Edit them, run the build, then push. `ba101/README.md` has the steps.

## Good to know

- Progress (completed lessons, quiz answers, final assessment scores, capstone attempts) is saved in each person's browser only. The two courses keep separate progress.
- Every lesson has its own link. Use **🔗 Copy link** at the top of a lesson to send a teammate straight to it.
- The **review plan** (`#review`) collects every question a learner has missed, in the reading or the final assessment, grouped by the lesson that teaches it. Each group shows the key terms and a link to re-read the lesson. Retries hide the earlier answer and shuffle the options; a correct retry takes the question off the plan.
- The **final assessment** (`#final`) is a mixed test from every chapter, drawn from the quick checks (and, in BA201, the book's review questions). Each attempt favors questions the learner hasn't answered yet. 80% is mastery. Results show the score by chapter, and misses flow into the review plan.
- **Capstones** (`#capstone`): BA201's *The rush plate order* puts Chapters 1, 2 and 4 to work on one decision. BA101's *Run the mill for a month* asks for six calls across four weekly meetings and scores the month on DC, ROA, DSO, safety and capital NPV. Both use illustrative numbers, not Nucor data, prices or policy, so have someone in sales or operations sanity-check the model answers before relying on them.
- Formulas are pre-rendered with a local copy of KaTeX, so neither site loads scripts from other websites.
- Videos were checked with YouTube's official lookup (each one plays and shows its channel), but not watched in full, so skim a video before sharing it widely.
- Both pages ask search engines not to index them (`noindex`). Anyone with the link can still open them, and the files in this repository are public.

## Credits

- **BA201:** the source text, figures, glossary and review questions come from the *Pocket MBA*. The study aids (takeaways, quick checks, Nucor examples, formulas and diagrams) were added for this guide. Numbers in the examples are illustrative and are not Nucor data.
- **BA101:** built from Nucor's internal Business Acumen training material and published with the course owner's approval. Division numbers are dated teaching examples, labelled with their year; the capstone's numbers are illustrative.
