# Pocket MBA Academy: Team Study Guide

An interactive study guide built from the *Pocket MBA*. It has seven chapters, each with key takeaways, hover-and-click vocabulary, knowledge checks, the book's review questions with explanations, a formula lab, diagrams, Nucor business examples, and YouTube videos placed right where each concept is explained. It supports dark and light themes.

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
| `data/ch1.js` … `data/ch7.js` | Chapter content: reading, takeaways, quizzes, examples and video placements |
| `data/glossary.js` | Glossary terms and definitions |
| `data/videos.js` | Video links and descriptions |
| `data/capstone.js` | The capstone case: scenario text, numbers, decisions and the model answer |
| `assets/` | JH logo and the book's figures |

## Good to know

- Progress (completed lessons, quiz answers) is saved in each person's browser only.
- Every lesson has its own link. Use **🔗 Copy link** at the top of a lesson to send a teammate straight to it.
- The capstone, *The rush plate order* (`#capstone`), puts Chapters 1, 2 and 4 to work on one decision. Its numbers are illustrative, not Nucor data, prices or policy, so have someone in sales or operations sanity-check the model answer before relying on it.
- Equations render with KaTeX, loaded from cdnjs. Everything else ships with the site.
- Video titles come from YouTube search results, so skim a video before sharing it widely.
- The page asks search engines not to index it (`noindex`). Anyone with the link can still open it.

## Credits

The source text, figures, glossary and review questions come from the *Pocket MBA*. The study aids (takeaways, quick checks, Nucor examples, formulas and diagrams) were added for this guide. Numbers in the examples are illustrative and are not Nucor data.
