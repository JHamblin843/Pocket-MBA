/* Nucor Team Academy: the courses on this page, and the words that differ between them.
   Each course's content is loaded first into window.MBA101 / window.MBA201 (see make_academy.py).
   "store" is the browser key that course has always saved progress under, so nobody loses progress. */
(function(){
  const ch201=(window.MBA201&&window.MBA201.ch)||{};
  window.ACADEMY_COURSES={
    '101':{id:'101',code:'BA101',name:'Business Acumen',icon:'📘',store:'nucor-ba101-v1',data:window.MBA101||{},
      tag:'Entry level · for supervisors and managers',
      blurb:'How a Nucor division makes money: profit math, the value of time, the monthly OA, spending wisely, order to cash, the financial statements and returns.',
      text:{start:'Start here',beyond:'goes beyond our training',
        howto:[['1 · Set the stage','Read the takeaways at the top of each lesson so you know what to look for.'],
               ['2 · Read with the glossary','Hover (or tap) any highlighted term for its definition. Bold green terms are the crucial ones.'],
               ['3 · Try it, then test yourself','Work the try-it tools, then answer the quick checks. Anything you miss lands in your review plan.'],
               ['4 · Take it to your team','Each lesson ends with a 30-second talk track and a question for your next crew or shift meeting.']],
        reviewHint:'Answer the quick checks as you read. Anything you miss lands here with the right answer and the lesson to re-read.',
        finSrc:'Questions come from the lessons’ quick checks, mixed across every chapter. Go deeper questions are included only while go deeper mode is on.'}},
    '201':{id:'201',code:'BA201',name:'Pocket MBA',icon:'🎓',store:'nucor-pocket-mba-v1',data:window.MBA201||{},
      tag:'Strategy, management, marketing, law, economics, finance and IT',
      blurb:'The Pocket MBA, made practical: seven chapters from business strategy and operations to IT, with the book’s own review questions.',
      course:{eyebrow:'BA201 · Pocket MBA · Nucor team edition · built by JH',headline:'The Pocket MBA, made practical.',
        lede:'Seven chapters. Every lesson opens with what you will learn, highlights the vocabulary that matters, tests you as you go, and ties the ideas back to how Nucor does business.',
        footer:'Source: Pocket MBA (pp. 1–300 as supplied). Reading text, tables, figures, glossary definitions and review questions are reproduced from the supplied book; takeaways, Nucor lens examples, quick checks, equations and diagrams are added study aids. Illustrative numbers are not Nucor data.',
        chapters:Object.keys(ch201).map(Number).sort((a,b)=>a-b).map(n=>({n,badge:String(n),title:ch201[n].title,tagline:ch201[n].tagline||''}))},
      text:{start:'Start Chapter 1',beyond:'goes beyond the book',capNav:'Capstone: rush order',
        howto:[['1 · Set the stage','Read the takeaways at the top of each lesson so you know what to look for.'],
               ['2 · Read with the glossary','Hover (or tap) any highlighted term for its definition. Bold green terms are the crucial ones.'],
               ['3 · Test yourself','Knowledge checks sit inside every lesson, plus the textbook’s own review questions. Anything you miss lands in your review plan.'],
               ['4 · Watch and connect','Click the red ▶ video cards inside the reading when a concept needs another angle, and look for the green “Nucor lens” boxes.']],
        reviewHint:'Answer the quick checks and book review questions as you read. Anything you miss lands here with the right answer and the lesson to re-read.',
        finSrc:'Questions come from the lessons’ quick checks and the book’s own review questions, mixed across all seven chapters.'}}
  };
})();
