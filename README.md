# Pocket MBA Academy: Team Study Guide

An interactive study guide built from the *Pocket MBA*. It has seven chapters, each with key takeaways, hover-and-click vocabulary, knowledge checks, the book's review questions with explanations, a formula lab, diagrams, Nucor business examples, and YouTube videos placed right where each concept is explained. A review plan, a final assessment and a capstone case help people check and apply what they learned. It supports dark and light themes.

**Live site:** https://jhamblin843.github.io/Pocket-MBA/ (once GitHub Pages is turned on; see below)

## One-time publish checklist

1. Confirm we have the rights to share the *Pocket MBA* content publicly. The site includes the book's text, figures, glossary and review questions.
2. **Settings → General → Danger Zone → Change visibility → Public.** On GitHub Free, Pages is only available for public repositories.
3. **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main`, folder: `/ (root)` → Save.**
4. Wait about a minute, then open https://jhamblin843.github.io/Pocket-MBA/

## Updating the guide

Edit the files and push to `main`. GitHub Pages redeploys automatically in about a minute.

| File | What it holds |
| --- | --- |
| `index.html` | Layout, styles and app logic |
| `data/ch1.js` … `data/ch7.js` | Chapter content: reading, takeaways, quizzes, examples and video placements. Each book review question also lists the lesson(s) that teach its concept, which the review plan links to. |
| `data/glossary.js` | Glossary terms and definitions |
| `data/videos.js` | Video links and descriptions |
| `data/capstone.js` | The capstone case: scenario text, numbers, decisions and the model answer |
| `assets/` | JH logo, the book's figures, and the math display styles and fonts in `assets/katex/` (KaTeX, MIT license). Formulas are pre-rendered, so the site needs no outside scripts. |

## Good to know

- Progress (completed lessons, quiz answers, final assessment scores) is saved in each person's browser only.
- Every lesson has its own link. Use **🔗 Copy link** at the top of a lesson to send a teammate straight to it.
- The **review plan** (`#review`) collects every question a learner has missed, in the reading or the final assessment, grouped by the lesson that teaches it. Each group shows the key terms and a link to re-read the lesson. Retries hide the earlier answer and shuffle the options; a correct retry takes the question off the plan.
- The **final assessment** (`#final`) is a mixed test from all seven chapters: a 14-question quick mix or a 35-question full final, drawn from the quick checks and the book's review questions. Each attempt favors questions the learner hasn't answered yet. 80% is mastery. Results show the score by chapter, and misses flow into the review plan.
- The capstone, *The rush plate order* (`#capstone`), puts Chapters 1, 2 and 4 to work on one decision. Its numbers are illustrative, not Nucor data, prices or policy, so have someone in sales or operations sanity-check the model answer before relying on it.
- Equations render with KaTeX, loaded from cdnjs. Everything else ships with the site.
- Video titles come from YouTube search results, so skim a video before sharing it widely.
- The page asks search engines not to index it (`noindex`). Anyone with the link can still open it.

## Credits

The source text, figures, glossary and review questions come from the *Pocket MBA*. The study aids (takeaways, quick checks, Nucor examples, formulas and diagrams) were added for this guide. Numbers in the examples are illustrative and are not Nucor data.
