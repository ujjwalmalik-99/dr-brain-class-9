# Dr Brain School, class 9, Uttar Pradesh

This file is written for an AI that adds or changes content. Read it completely before you change anything. People may read it too.

Everything a child of class 9 learns in the app "Dr Brain School" lies in this repository: subjects, points, questions, answers and the pages of the books. The app brings nothing of its own. **What lies here is what the child sees**, without a new version of the app. The other classes have repositories of their own.

## The way from here to the phone

1. You change files in the branch `main`.
2. GitHub runs `tools/build.py`. It checks everything: valid files, numbers without a gap, books that match the questions.
3. Only when nothing is wrong, the finished files go into the branch `live`. **Never touch `live` by hand.** When something is wrong, the children keep the last good state, and the tab *Actions* says in which file and line the mistake is.
4. At every start the app asks for one tiny file (`check.json`). Only when something changed it fetches the new files, one after the other, and only of points that are open for this child. They stay on the phone and work without internet.

**Before you say that you are done, run `python tools/build.py --check`.** It needs only Python. Repair every line with `FAULT`. A `note` is advice.

**You have only GitHub and can not run Python?** Then GitHub does it for you: after your commit open the tab *Actions* and wait about a minute. Green: the children get it. Red: open the run, the summary says file, place and what to do. Repair it with the next commit and look again. Nothing broken ever reaches a child, so a red run is no harm, but your change is not in the app until it is green. **Never say "done" while it is red or still running.**

## What is changed where

| The wish | Change |
|---|---|
| More, better or other questions | `questions.json` of the point |
| The book of one point | `book.html` of the point |
| The look of all books of this class | `style/book.css` |
| A picture in a book | `<img src="...">` with a file in `img/` or a link |
| New points | the next free number in the subject |
| A new subject; name, colour or icon of a subject | `subject.json` |
| Words for Word Meaning War | the files of the subject `words` |

**Not here, but in the app itself:** how the page of a test looks, the seconds for an answer, stars, ranks and medals, the 3D book with its buttons, the games, the colours of a school, sign-in, settings. When somebody asks you for one of these, say that this repository can not do it. Do not invent new fields: the app ignores what this file does not name, and the check refuses it.

## The tree

```
class.json                          {"class": 9, "state": "UP"}  only for another state, see below
subjects/
  01-english/                       one folder for each subject, 01, 02, 03 ... is the order in the app
    subject.json                    name, colour and icon of the subject
    001-names-of-people-places/     one folder for each point, 001, 002, 003 ... is the way the child goes
      point.json                    title and chapter
      questions.json                all questions of the point
      book.html                     the book of the point: one file for the whole book
      img/                          pictures of the book, only when there are any
  02-words/                         the only subject of the kind "words": a.json, b.json ... instead of points
style/book.css                      optional: how all books of this class look
tools/build.py                      the check. Do not change it
```

Only the number at the beginning of a folder counts, the words after it are for the reader: small English letters, digits and `-`.

## Which state

Every state of India has a syllabus of its own. **This repository is the syllabus of Uttar Pradesh**, `"state": "UP"` in `class.json`. The app shows a child the lessons of the state in which its school lies.

The lessons of another state get a repository of their own:

1. Copy this repository and name it `dr-brain-class-9-` and the two small letters of the state: `dr-brain-class-9-rj` for Rajasthan, `dr-brain-class-9-mh` for Maharashtra.
2. Write the state into `class.json`: `{"class": 9, "state": "RJ"}`, and into the first lines of this file.
3. Change the lessons. When the points of a subject are not the same any more, give it another number in `"series"` of its `subject.json`, for example `"english98"`: a child that moves from one state to the other then begins this subject anew instead of mixing both.

The letters: `AP AR AS BR CG GA GJ HR HP JH KA KL MP MH MN ML MZ NL OD PB RJ SK TN TS TR UP UK WB AN CH DH DL JK LA LD PY`. As long as a state has no repository for a class, its children get the lessons of Uttar Pradesh.

## The three rules of the numbers

The app remembers a child's work by numbers: "point 7 of English, question 112 was wrong".

1. **A number never gets another meaning.** Do not renumber, do not sort anew, do not put anything in between. New points and new questions get the next free number at the end.
2. **Never delete a question or a point.** A question that shall not come any more gets `"off": true` and stays in its place. A point can be rewritten in its folder when the topic stays the same.
3. **No gaps**: 1, 2, 3 ... up to the last one.

Correcting a typing mistake, a better explanation, better wrong answers: always allowed, the number stays.

If all points of a subject are replaced by completely different ones, change `"series"` in its `subject.json` to the id with the number of the class, for example `"english9"`, after that `"english91"`. Then the children of this class begin the subject anew. As long as `"series"` is the same as in the repository of another class, a child who moves up keeps its stars.

## A new subject

Make the folder `subjects/07-computer/` with `subject.json` and at least one point. It appears in the app at the next start.

```json
{
  "id": "computer",
  "title": "Computer",
  "hindi": "कंप्यूटर",
  "about": "Parts, internet, safety",
  "icon": "board",
  "colour": "#1F6F8B"
}
```

| Name | Needed | Meaning |
|---|---|---|
| `id` | yes | 2 to 12 small English letters. **Never change it afterwards** |
| `title` | yes | the name in the app, at most 28 letters |
| `icon` | yes | `book pen voice leaf flask globe bolt star board bell clock music camera pin shield flame crown key smile game school` |
| `colour` | yes | a dark, strong colour: white writing must be readable on it |
| `hindi`, `about` | no | name in Hindi; a short line below the title |
| `after` | no | id of another subject: this one opens when the other one is finished |
| `exact` | no | `true` for languages: in written answers "the" and "a" count |
| `names` | no | `true` when nearly all answers are names, numbers or formulas: written answers then need no help |
| `series` | no | see the rules of the numbers |

## A point

`point.json`

```json
{ "title": "States, work and food of India", "chapter": "India" }
```

One point is one topic that a child can learn in one or two days. `title` at most 70 letters, simple words. Points that belong together have exactly the same `chapter`.

`questions.json`: a list, **one question in every line**.

```json
[
{"n": 1, "q": "What is the capital of Assam?", "right": "Dispur", "wrong": ["Guwahati", "Shillong", "Kohima"], "why": "Dispur is a part of the city of Guwahati and the seat of the government.", "mistakes": {"Guwahati": "Guwahati is the largest city, but the government sits in Dispur.", "Shillong": "Shillong is the capital of Meghalaya."}, "idea": "capital-assam", "level": 1},
{"n": 2, "q": "Of which state is Dispur the capital?", "right": "Assam", "wrong": ["Manipur", "Tripura", "Nagaland"], "why": "Dispur is the capital of Assam.", "idea": "capital-assam", "level": 2},
{"n": 3, "q": "These ____ my books.", "right": "are", "wrong": ["is", "am", "be"], "why": "\"These\" means more than one, so we use \"are\".", "level": 1}
]
```

| Name | Needed | Meaning |
|---|---|---|
| `n` | yes | the number, see above |
| `q` | yes | the question, at most 320 letters. A gap is written with four lines: `____` |
| `right` | yes | the one right answer, at most 120 letters |
| `wrong` | yes | three wrong answers. The app mixes them |
| `why` | please | why the right answer is right, one or two short sentences. The child sees it after the answer and in the book |
| `mistakes` | please | for a wrong answer: why exactly this one is wrong |
| `idea` | please | the piece of knowledge behind the question |
| `level` | please | 1 easy, 2 normal, 3 hard |
| `off` | no | `true`: is not asked any more |

### The tags, and what the app does with them

The tags make the difference between asking and teaching. Give them to every new question, and add them to old ones when you work on a point.

- **`idea`**: small English letters, digits and `-`, for example `capital-assam`, `photosynthesis-gas`. All questions that need the same piece of knowledge have the same idea, whatever their words are. The app never asks one idea twice in a row, and what a child did not know comes again with **another** question of the same idea, so that it learns the fact and not the sentence. Best are 2 to 4 questions for every idea.
- **`level`**: the first star of a point takes the easier questions, the second star the harder ones. Rule: 1 = can be answered right after reading the book. 2 = needs a second thought or the other direction. 3 = two facts together, or an exception. About half of them 1, a third 2, the rest 3.
- **`mistakes`**: is shown to the child who chose this wrong answer. Name the mix-up in one kind sentence. Two of the three are enough when the third is easy to see.

### How good questions look

- **250 questions for a point** are best, at least 120, never less than 20. The five stars are: 120 questions, 120 others, all of them, and then all of them written by hand.
- The right answer must be **certainly right and the only right one**. Check facts that change (offices, records, numbers of states). When you are not sure, leave the question out.
- Wrong answers are of the same kind and about the same length as the right one, and something a child of class 9 could really mix up. Never "all of these", "none of these" or jokes. Never a second right answer.
- Written answers: for star 4 and 5 the child **types** `right`. So it is short, without brackets and without a full stop, except when it is a whole sentence.
- Simple English for a child of about 14 or 15 years whose mother tongue is Hindi. Short sentences. Hindi words are written in Devanagari.
- Ask the same fact in different ways: the other direction, a gap, an example, "which one does not belong".
- Nothing that hurts: no religion against another, no politics of today, no violence, no names of private people. Nothing copied from schoolbooks or websites: write it in your own words.

## The book

`book.html` is the whole book of the point: the middle of the pages, everything between the buttons. The app cuts it into pages, turns them in 3D and puts its own buttons around it (Tired, Hide answers, Close, page number). You write simple HTML, no `<html>`, `<head>` or `<body>`, no scripts, no links except to pictures.

```html
<p class="chapter">India</p>
<h1>States, work and food of India</h1>
<div class="rule"><p>India has 28 states and 8 union territories.</p><p>हर राज्य के साथ उसकी राजधानी भी याद करो।</p></div>

<h2>States and capitals</h2>
<table>
  <tr><th>State</th><th>Capital</th></tr>
  <tr q="1 2"><td>Assam</td><td><ans>Dispur</ans><small>A part of the city of Guwahati.</small></td></tr>
</table>

<h2>Fill the gap</h2>
<div q="3">These <ans>are</ans> my books.<small>"These" means more than one.</small></div>
```

**Two things connect the book with the questions:**

- **`<ans>...</ans>` around every answer.** When the child touches *Hide answers*, exactly this turns into blurred X and O, and a touch shows it again. Put only the answer into it, nothing else. Write `<ans>` also in tables that no question asks for, when something is to be learned by heart.
- **`q="1 2"` on the block that teaches the questions 1 and 2**: on `<tr>`, `<div>`, `<li>` or `<p>`. It makes the block something the child can pin, open and hear. One fact stands in the book **once**, and carries the numbers of all questions that ask for it. Every number stands in the book at most once. Blocks with `q` do not lie inside each other, and each has at least one `<ans>`.

Questions that stand nowhere in the book are put at its end by the app under "More to know", so nothing that is asked is ever missing. That is only a help in need: work them into the text.

What has a finished look:

| Write | For |
|---|---|
| `<p class="chapter">` | the small line above the title |
| `<h1>`, `<h2>`, `<h3>` | title, part, small part |
| `<div class="rule">` | the most important rule, in a coloured box |
| `<table>` with `<th>` in the first row | states and capitals, forms of a verb, word and meaning. 2 or 3 columns fit on the phone |
| `<ul>`, `<ol>` | lists, steps |
| `<p class="yes">`, `<p class="no">` | a right and a wrong sentence |
| `<small>` | an explanation below a line |
| `<b>`, `<i>`, `<u>`, `<sub>`, `<sup>`, `<mark>` | in the line, H<sub>2</sub>O |
| `<h2 class="secret">` | a title that tells the answer: it is hidden together with the answers |
| `<img src="img/heart.webp">` | a picture out of `img/` of this point, at most 200 KB. Also `<img src="https://...">`, see "Pictures", and drawings as `<svg>` right in the text |
| `<section style="page-break-before: always">` | begins on a new page |

You are free to use your own `style="..."` or a `<style>` in the book: columns, colours, frames. Use the colours of the paper, because the child can choose white, yellow or dark paper: `var(--ink)` writing, `var(--hue)` the subject, `var(--tint)` light area, `var(--soft)` small writing, `var(--line)` lines, `var(--paper)` paper. Sizes only in `em` or `%`. For all books of the class at once: `style/book.css`.

A good book teaches first and lists afterwards: what is it, why, an example, then the table. Say hard things in simple Hindi as well. Whoever has read the book can answer every question of the point.

### Pictures

There are two ways, both work:

1. **A file**: put it into `img/` of the point and write `<img src="img/heart.webp">` (`webp`, `png`, `jpg` or `svg`, at most 200 KB).
2. **A link**: `<img src="https://example.org/heart.jpg">`. GitHub fetches the picture **once**, makes it smaller when it is heavy (up to 8 MB), and packs it into this class. The phones of the children never ask the other site, and the picture stays when the other site is gone. To take a new version of the picture, change the link, for example by `?2` at its end.

The link must be the address **of the picture itself**. Test: opened in the browser, it shows nothing but the picture. Links to a page with a picture, to Google search, Google Drive, Instagram or Pinterest open a web page, and the check says so. SVG is best: it is only text, sharp on every phone, and an AI can write it itself.

Use only pictures that everybody may use (own drawings, public domain, CC0). A picture from a search is somebody's property. Pictures stand in the book; a question of a test has only text.

## Words

`subjects/02-words/` (`"id": "words"`, `"kind": "words"`, once in a class) has one file for each letter, one word in every line:

```json
{"n": 12, "word": "brave", "means": "बहादुर, निडर", "wrong": ["डरपोक", "धीमा", "गहरा", "पुराना", "ज़ोर से"]}
```

At least 3 wrong meanings, 5 are better. The same rules of the numbers: new words go to the end of their letter, never in between. X, Y and Z lie together in `x.json`.

## Safety: what must never be removed, and what must never come in

**Never remove or change**

| What | What would happen |
|---|---|
| the numbers `n`, `001-` and what they stand for | the memory of every child points to them: stars, weak questions, the place in the book. **The check sees gaps, but it can not see that a number got another meaning** |
| a question or a point that is there | the same. `"off": true` ends a question, everything else is improved in its place |
| `id` and `series` in `subject.json` | all children of this class begin the subject anew, and their stars and rank score in it are gone |
| `right`, `wrong` | without them there is no question. The check refuses it |
| `<ans>` and `q="..."` in a book | without `<ans>` *Hide answers* hides nothing, without `q` the block can not be pinned and the question comes a second time at the end |
| `kind`, `id` of the subject `words` | Word Meaning War loses its words |
| `class.json` | the app no longer knows which class and state this is |
| `tools/build.py` and `.github/` | then nothing is checked any more, or nothing reaches the phones |
| the branch `live` | it is made by GitHub. What you write there is gone after the next change |

**Never put in**

- Names, photos, phone numbers or addresses of children, teachers or schools. This repository can be read by everybody.
- Passwords, keys, links that collect data.
- Scripts, `onclick`, `<iframe>`, `<video>`, `<a>`, and links to websites. The only link that is allowed is one to a picture.
- Fixed colours for writing in a book (`color: black`): on dark paper nobody could read it. Use the colours of the paper.
- Sizes in `px` or `vh` for writing in a book: the child chooses the size of the letters itself.
- Pictures or texts that belong to somebody else.
- Hundreds of changed files in one commit when a few would do: every changed point is loaded again by every phone.

Something went wrong all the same? In GitHub open the last commit and choose *Revert*. After the green run the children have the old state again. Never repair by deleting.

## Working in steps

1. Read `subject.json` of the subject and the last two points, so that yours fits to them.
2. Write `point.json`, then the facts of the point as a list of ideas, then the questions for every idea, then the book.
3. `python tools/build.py --check`, repair, repeat until it says "Everything is right".
4. Read ten questions like a child of class 9: is there only one right answer? Is it said in the book?
5. One change, one commit, with a sentence that says what is new.
