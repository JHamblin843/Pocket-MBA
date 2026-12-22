# BA-TAG: Business Acumen 30-Day Program

An interactive study guide in the Nucor Team Academy's format (the same engine as BA101 and BA201), built from The Aldridge Group's Business Acumen 30-Day Program.

**Live site:** BA-TAG is part of the Nucor Team Academy page, next to BA101 and BA201: https://jhamblin843.github.io/Pocket-MBA/#tag/home

## What's in it

- **8 chapters, one per area of the program:** Finance & Accounting (Days 1–5 and bonus Day 31), Economics (Days 6–9), Operations (Days 10–13), Statistics, Data & Analytics (Days 14–17), Commercial (Days 18–21), Business Law (Days 22–25), Mergers & Acquisitions (Days 26–29) and Capstone Review (Day 30).
- **31 lessons, one per day.** Each keeps the program's lesson text, scenario challenge and quiz word for word. The scenario is the first question of each day's quick check.
- **Added for this course:** takeaways, highlighted vocabulary with definitions, answer explanations, study notes where the program's text needs a correction or a nuance, formulas, diagrams, tables, a Nucor note on every day, inline YouTube videos and links to the matching BA101 and BA201 lessons.
- **Answer options are shuffled.** The program puts the right answer first for every scenario and second for almost every quiz question; `build.py` shuffles each question's options the same way on every build, so position gives nothing away.
- The review plan and final assessment work across all eight chapters.

## Change it

You need Python 3 and Node.js.

1. Edit the content in `_build/content/` (`ch1.py` to `ch8.py`, `glossary.py`, `videos.py`, `diagrams.py`, `course.py`).
2. Run `python3 _build/build.py`. It checks every answer, video, diagram, key term and link to the other courses, then writes `data/*.js`. Links to BA101 and BA201 are checked against `../ba101/data` and `../data` (or `../mba-academy/data`).
3. In the Pocket-MBA repository, copy this folder to `batag/` and run `python3 _academy/make_academy.py` so the academy page picks up the change.

`build.py` typesets formulas with the copy of KaTeX 0.16.9 in `_build/vendor/` (MIT license), so the site loads nothing from outside websites.

## About the content

The lesson text, scenarios and quizzes belong to The Aldridge Group, and Day 31 quotes Nucor's internal working-capital targets and analysis as the program presents them. Both are published here at the course owner's direction. The page asks search engines not to index it (`noindex`), but anyone with the link can open it, and the files in this repository are public.

Videos: 101 inline YouTube videos, each checked with YouTube's oEmbed lookup when it was added. Most come from established educators and official sources; the Nucor clips come from Nucor's own channels.
