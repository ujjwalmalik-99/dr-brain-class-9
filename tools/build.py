"""Checks everything in this repository and makes the small files that the app reads.

    python tools/build.py          checks and writes live/ (GitHub does the same after every change, see .github/workflows)
    python tools/build.py --check  only checks

Nothing is written when one check fails: the app then keeps the last good state. Every fault says in which file it is and what to do.
How subjects, points, questions and books are written stands in README.md. Only Python itself is needed.
"""
import hashlib, html, json, os, re, shutil, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "live")
FORMAT = 1                      # grows only when an older app could not read the files any more
ICONS = "book pen voice leaf flask globe bolt star board bell clock music camera pin shield flame crown key smile game school".split()
ARTS = "bubble pencil book planet".split()
PICTURES = (".webp", ".png", ".jpg", ".jpeg", ".svg")
HEAVY = 200 * 1024              # a picture is not larger than this
STATES = {"AP": "Andhra Pradesh", "AR": "Arunachal Pradesh", "AS": "Assam", "BR": "Bihar", "CG": "Chhattisgarh", "GA": "Goa", "GJ": "Gujarat", "HR": "Haryana", "HP": "Himachal Pradesh", "JH": "Jharkhand", "KA": "Karnataka", "KL": "Kerala",
          "MP": "Madhya Pradesh", "MH": "Maharashtra", "MN": "Manipur", "ML": "Meghalaya", "MZ": "Mizoram", "NL": "Nagaland", "OD": "Odisha", "PB": "Punjab", "RJ": "Rajasthan", "SK": "Sikkim", "TN": "Tamil Nadu", "TS": "Telangana", "TR": "Tripura", "UP": "Uttar Pradesh", "UK": "Uttarakhand", "WB": "West Bengal",
          "AN": "Andaman and Nicobar", "CH": "Chandigarh", "DH": "Dadra, Nagar Haveli, Daman, Diu", "DL": "Delhi", "JK": "Jammu and Kashmir", "LA": "Ladakh", "LD": "Lakshadweep", "PY": "Puducherry"}
GAP = "____"
faults, hints = [], []
sys.stdout.reconfigure(encoding="utf-8")

def name(path): return os.path.relpath(path, ROOT).replace("\\", "/")
def fault(path, what): faults.append(f"{name(path)}: {what}")
def hint(path, what): hints.append(f"{name(path)}: {what}")
def sha(data): return hashlib.sha256(data if isinstance(data, bytes) else data.encode("utf-8")).hexdigest()[:10]
def small(o): return json.dumps(o, ensure_ascii=False, separators=(",", ":"))

def load(path, kind):
    """A JSON file, or None and a fault that says in which line the mistake is."""
    if not os.path.isfile(path): fault(path, "is missing"); return None
    try:
        with open(path, encoding="utf-8-sig") as f: o = json.load(f)
    except UnicodeDecodeError: fault(path, "is not saved as UTF-8"); return None
    except json.JSONDecodeError as e: fault(path, f"line {e.lineno}, letter {e.colno}: this is no valid JSON ({e.msg}). Often a comma or a quotation mark is missing or too much"); return None
    if not isinstance(o, kind): fault(path, "must be a list [ ]" if kind is list else "must be an object { }"); return None
    return o

def keys(path, o, must, may, where=""):
    """Unknown names are faults, because they are nearly always typing mistakes."""
    for k in must:
        if k not in o: fault(path, f"{where}\"{k}\" is missing")
    for k in o:
        if k not in must and k not in may: fault(path, f"{where}\"{k}\" is not known here. Known are: {', '.join(list(must) + list(may))}")
    return all(k in o for k in must)
def text(path, v, what, most, empty=False):
    if not isinstance(v, str): fault(path, f"{what} must be a text in quotation marks"); return ""
    if not empty and not v.strip(): fault(path, f"{what} is empty")
    if v != v.strip(): fault(path, f"{what} has a space at its beginning or end")
    if len(v) > most: fault(path, f"{what} has {len(v)} letters, at most {most} fit on the page")
    return v
def numbered(path, l, what):
    """1, 2, 3 ... without a gap: the numbers are what the app remembers of a child."""
    have = [x.get("n") if isinstance(x, dict) else None for x in l]
    if have != list(range(1, len(l) + 1)):
        first = next((i for i, n in enumerate(have) if n != i + 1), 0); fault(path, f"the numbers of the {what} must be 1, 2, 3 ... without a gap. At place {first + 1} stands n = {have[first]}"); return False
    return True
def folders(path, digits, what):
    """Folders like 001-first-point. The number is the place, the rest is only for reading."""
    out = {}
    for d in sorted(os.listdir(path)):
        p = os.path.join(path, d)
        if not os.path.isdir(p) or d == "img": continue
        m = re.fullmatch(r"(\d{%d})-([a-z0-9-]+)" % digits, d)
        if not m: fault(p, f"the name of the folder must look like {'1'.zfill(digits)}-some-name (small English letters, digits and -)"); continue
        n = int(m[1])
        if n in out: fault(p, f"the number {n} is there twice")
        out[n] = p
    return out

# ---------------------------------------------------------------- pictures
images = {}                     # name in live/ -> content
def picture(path, folder, file):
    """Checks a picture and gives the name under which the app fetches it."""
    p = os.path.join(folder, "img", file) if isinstance(file, str) else folder
    if not isinstance(file, str) or not re.fullmatch(r"[a-z0-9_-]+\.[a-z]+", file) or not file.endswith(PICTURES): fault(path, f"picture {file!r}: a name has small letters, digits, - and _ and ends with {' '.join(PICTURES)}"); return ""
    if not os.path.isfile(p): fault(path, f"the picture img/{file} is not there"); return ""
    data = open(p, "rb").read()
    if len(data) > HEAVY: fault(p, f"has {len(data) // 1024} KB, at most {HEAVY // 1024} KB")
    if file.endswith(".svg") and re.search(rb"<script|https?://(?!www\.w3\.org)", data, re.I): fault(p, "an SVG must not hold scripts or links")
    n = sha(data) + os.path.splitext(file)[1]; images[n] = data; return n

# ---------------------------------------------------------------- the book
VOID = {"br", "img", "hr", "col", "wbr"}
ALLOWED = set("h1 h2 h3 p div span b i u em strong small sub sup br hr ul ol li table thead tbody tr th td colgroup col img ans figure figcaption mark section style wbr svg path circle rect line polyline polygon ellipse g text tspan defs lineargradient radialgradient stop".split())
class Book(HTMLParser):
    def __init__(self, path): super().__init__(convert_charrefs=True); self.path = path; self.open = []; self.seen = {}; self.pictures = []; self.answers = 0
    def fault(self, what): fault(self.path, f"line {self.getpos()[0]}: {what}")
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in ALLOWED: self.fault(f"<{tag}> is not allowed in a book")
        for k, v in a.items():
            if k.startswith("on"): self.fault(f"{k} is not allowed: a book has no scripts")
            if v and re.search(r"(https?:)?//|javascript:|url\(", v) and k != "xmlns": self.fault("a link to the internet does not work in the app. Put pictures into img/")
        if tag == "img":
            self.pictures.append((a.get("src", ""), self.getpos()[0]))
            if not a.get("src", "").startswith("img/"): self.fault("a picture is written <img src=\"img/name.webp\">")
        q = None
        if "q" in a:
            q = [int(x) if x.isdigit() else 0 for x in (a["q"] or "").split()]
            if not q: self.fault("q=\"\" is empty")
            for n in q:
                if n in self.seen: self.fault(f"question {n} stands in the book a second time (first in line {self.seen[n]})")
                self.seen[n] = self.getpos()[0]
            if any(o[1] for o in self.open): self.fault("a block with q=... lies inside another one")
        if tag == "ans":
            self.answers += 1
            for o in self.open: o[2] += 1
        if tag not in VOID: self.open.append([tag, q, 0, self.getpos()[0]])
    def handle_startendtag(self, tag, attrs): self.handle_starttag(tag, attrs); tag in VOID or self.open.pop()
    def handle_endtag(self, tag):
        if tag in VOID: return
        if not self.open or self.open[-1][0] != tag: self.fault(f"</{tag}> closes nothing" + (f", <{self.open[-1][0]}> from line {self.open[-1][3]} is still open" if self.open else "")); return
        t, q, n, line = self.open.pop()
        if q and not n: self.fault(f"the block with question {' '.join(map(str, q))} has no <ans>...</ans>: the app would not know what to hide")
def esc(t): return html.escape(t, quote=False).replace("\n", "<br>")
def entry(x):
    """A question that nobody has written into the book yet."""
    q = esc(x["q"]).replace(GAP, f"<ans>{esc(x['right'])}</ans>") if GAP in x["q"] else f"<b>{esc(x['q'])}</b><p><ans>{esc(x['right'])}</ans></p>"
    return f"<div q=\"{x['n']}\">{q}{'<small>' + esc(x['why']) + '</small>' if x.get('why') else ''}</div>"
def book(folder, point, asks):
    path = os.path.join(folder, "book.html"); seen = {}
    if os.path.isfile(path):
        try: t = open(path, encoding="utf-8-sig").read()
        except UnicodeDecodeError: fault(path, "is not saved as UTF-8"); return ""
        b = Book(path)
        try: b.feed(t); b.close()
        except Exception as e: fault(path, f"cannot be read ({e})"); return ""
        for o in b.open: fault(path, f"<{o[0]}> from line {o[3]} is never closed")
        for n, line in b.seen.items():
            if not 1 <= n <= len(asks): fault(path, f"line {line}: there is no question {n or '(no number)'}")
        for src, line in b.pictures:
            if src.startswith("img/"): new = picture(path, folder, src[4:]); t = t.replace(f"\"{src}\"", f"\"img/{new}\"") if new else t
        t = re.sub(r"<!--.*?-->", "", t, flags=re.S); seen = b.seen
    else: t = f"<p class=\"chapter\">{esc(point['chapter'])}</p>\n<h1>{esc(point['title'])}</h1>\n"
    # nothing that is asked in the test may be missing in the book
    rest = [x for x in asks if x["n"] not in seen and not x.get("off")]
    if rest: t = t.rstrip() + ("\n<h2>More to know</h2>\n" if seen else "\n") + "\n".join(entry(x) for x in rest) + "\n"
    if rest and seen: hint(path, f"{len(rest)} questions are not in the book yet, the app shows them at its end under \"More to know\": {', '.join(str(x['n']) for x in rest[:12])}{' ...' if len(rest) > 12 else ''}")
    return re.sub(r"\n\s*", "\n", t).strip()

# ---------------------------------------------------------------- class 7 to 12
def rule(path, o):
    """A point, or a subject for all its points, may say itself how many right answers give a star. Faults here, the numbers are fitted to the point later."""
    s = o.get("stars")
    if s is not None and (not isinstance(s, dict) or set(s) - {"need", "ask"} or not all(type(v) is int for v in s.values()) or s.get("need", 0) < 5):
        fault(path, "\"stars\" looks like {\"need\": 100} or {\"need\": 100, \"ask\": 150}, \"need\" is at least 5")
    a = o.get("all")
    if a is not None and (type(a) is not int or a < 5): fault(path, "\"all\" is the number of right answers for the third star, at least 5")
def tags(path, x, where):
    if "idea" in x and not re.fullmatch(r"[a-z0-9-]{2,40}", str(x["idea"])): fault(path, f"{where}\"idea\" has small English letters, digits and -, for example \"capital-assam\"")
    if "level" in x and x["level"] not in (1, 2, 3): fault(path, f"{where}\"level\" is 1 (easy), 2 or 3 (hard), without quotation marks")
    if "off" in x and x["off"] is not True: fault(path, f"{where}\"off\" is only written as true")
def question(path, x):
    where = f"question {x.get('n')}: "
    if not keys(path, x, ("n", "q", "right", "wrong"), ("why", "mistakes", "idea", "level", "off", "seconds"), where): return None
    q = text(path, x["q"], where + "\"q\"", 320); right = text(path, x["right"], where + "\"right\"", 120); wrong = x["wrong"]; text(path, x.get("why", ""), where + "\"why\"", 400, True); tags(path, x, where)
    if not isinstance(wrong, list) or len(wrong) not in (2, 3): fault(path, where + "\"wrong\" must have 3 answers (2 when a third one makes no sense)"); return None
    for w in wrong: text(path, w, where + "a wrong answer", 120)
    if len({str(w).strip() for w in wrong + [right]}) != len(wrong) + 1: fault(path, where + "two of the answers are the same")
    m = x.get("mistakes", {})
    if not isinstance(m, dict): fault(path, where + "\"mistakes\" is an object: a wrong answer and why it is wrong"); m = {}
    for w, t in m.items():
        if w not in wrong: fault(path, where + f"\"mistakes\" speaks of {w!r}, which is none of the wrong answers")
        text(path, t, where + "a text in \"mistakes\"", 300)
    out = {"q": q, "a": [right] + wrong}
    if "seconds" in x:
        if type(x["seconds"]) is not int or not 5 <= x["seconds"] <= 120: fault(path, where + "\"seconds\" is a number from 5 to 120, without quotation marks")
        out["s"] = x["seconds"]
    if x.get("why"): out["w"] = x["why"]
    if m: out["m"] = [m.get(w, "") for w in wrong]
    for k, s in (("idea", "i"), ("level", "l")):
        if k in x: out[s] = x[k]
    return {} if x.get("off") else out
def points(path, subject):
    """All points of a subject of class 7 to 12."""
    out = []; have = folders(path, 3, "point")
    if not have: fault(path, "a subject needs at least one point, for example the folder 001-first-point")
    for want, n in enumerate(sorted(have), 1):
        if n != want: fault(path, f"point {want} is missing: the numbers of the folders must be 001, 002, 003 ... without a gap"); break
    for n in sorted(have):
        folder = have[n]; f = os.path.join(folder, "point.json"); p = load(f, dict); g = os.path.join(folder, "questions.json"); l = load(g, list)
        if p is None or l is None or not keys(f, p, ("title", "chapter"), ("stars", "all")): continue
        rule(f, p)
        text(f, p["title"], "\"title\"", 70); text(f, p["chapter"], "\"chapter\"", 40)
        if not l: fault(g, "there is no question in it"); continue
        if not numbered(g, l, "questions"): continue

        asks = [question(g, x) for x in l]; seen = {}; live = sum(not x.get("off") for x in l)
        for x in l:
            k = (str(x.get("q", "")).lower(), str(x.get("right", "")).lower())
            if k in seen and not x.get("off"): fault(g, f"question {x['n']} is the same as question {seen[k]}. Write another one, or give it \"off\": true")
            seen.setdefault(k, x["n"])
        if None in asks: continue
        if live < 20: fault(g, f"has {live} questions, a point needs at least 20. 250 are best: the five stars are made for them"); continue
        if live < 120: hint(g, f"has {live} questions, 250 are best")
        t = small({"v": FORMAT, "t": p["title"], "c": p["chapter"], "q": asks, "book": book(folder, p, l)}); row = [p["title"], p["chapter"], live, sha(t)]
        # the stars of this point: its own word counts, else that of the subject
        stars = p.get("stars", subject.get("stars")); third = p.get("all", subject.get("all"))
        if isinstance(stars, dict) or type(third) is int:
            stars = stars if isinstance(stars, dict) else {}; need = stars.get("need", 0); ask = stars.get("ask", 0); third = third if type(third) is int else 0
            if "stars" in p and need > live: fault(f, f"\"stars\": {need} right answers can not be had from {live} questions")
            if "all" in p and third > live: fault(f, f"\"all\": {third} right answers can not be had from {live} questions")
            if need > live // 2: hint(f, f"the second star needs {need} right answers again: with {live} questions some of the first star come back")
            row += [0, [min(need, live), min(max(ask, need), live) if ask else 0, min(third, live)]]
        out.append((n, row, t))
    return out
def words(path):
    """The words from A to Z: one file for each letter."""
    out = []
    for f in sorted(x for x in os.listdir(path) if x.endswith(".json") and x != "subject.json"):
        p = os.path.join(path, f); l = load(p, list)
        if not re.fullmatch(r"[a-z]\.json", f): fault(p, "the file of a letter is called a.json, b.json ..."); continue
        if l is None or not numbered(p, l, "words"): continue
        if len(l) < 10: fault(p, "a letter needs at least 10 words")
        for x in l:
            where = f"word {x['n']}: "
            if not keys(p, x, ("n", "word", "means", "wrong"), ("title",), where): continue
            text(p, x["word"], where + "\"word\"", 40); text(p, x["means"], where + "\"means\"", 80)
            if not isinstance(x["wrong"], list) or len(x["wrong"]) < 3 or len({str(w) for w in x["wrong"] + [x["means"]]}) != len(x["wrong"]) + 1: fault(p, where + "\"wrong\" needs at least 3 different meanings that are wrong")
        t = small({"v": FORMAT, "w": [[x.get("word"), x.get("means"), *(x.get("wrong") or [])] for x in l]}); out.append((f[0], ["X Y Z" if f[0] == "x" and any(str(x.get("word", ""))[:1] in "yz" for x in l) else f[0].upper(), "", len(l), sha(t)], t))
    if not out: fault(path, "there is no letter in it, for example a.json")
    return out

# ---------------------------------------------------------------- class 1 to 6
ROLES = ("do", "big", "mean", "text", "say")
def two(path, v, what, most):
    if isinstance(v, list):
        if len(v) != 2: fault(path, f"{what} has two texts: [Hindi, English]"); return
        for t in v: text(path, t, what, most)
    else: text(path, v, what, most)
def parts(path, l, what, big):
    """A lesson, an explanation or a question: parts, and between them how long the voice is silent (thousandths of a second)."""
    if not isinstance(l, list) or not l: fault(path, f"{what} must be a list of parts"); return
    n = 0
    for x in l:
        if isinstance(x, (int, float)) and not isinstance(x, bool):
            if not 100 <= x <= 5000: fault(path, f"{what}: a pause is between 100 and 5000")
            continue
        r = [k for k in ROLES if isinstance(x, dict) and k in x]
        if len(r) != 1 or len(x) != 1: fault(path, f"{what}: a part has exactly one of {', '.join(ROLES)}, but here stands {small(x)[:60]}"); continue
        two(path, x[r[0]], f"{what}, \"{r[0]}\"", 260); n += r[0] == "big"
    if big and n != 1: fault(path, f"{what} needs exactly one part \"big\", but has {n}")
def topics(path):
    """All topics of a subject of class 1 to 6, each with up to 16 main points."""
    out = []; have = folders(path, 3, "topic")
    if not have: fault(path, "a subject needs at least one topic, for example the folder 001-first-topic")
    for want, n in enumerate(sorted(have), 1):
        if n != want: fault(path, f"topic {want} is missing: the numbers of the folders must be 001, 002, 003 ... without a gap"); break
    for n in sorted(have):
        folder = have[n]; f = os.path.join(folder, "topic.json"); p = load(f, dict)
        if p is None or not keys(f, p, ("title", "hindi"), ()): continue
        text(f, p["title"], "\"title\"", 60); text(f, p["hindi"], "\"hindi\"", 60); files = sorted(x for x in os.listdir(folder) if x.endswith(".json") and x != "topic.json"); made = []; count = 0
        if files != [f"{i:02d}.json" for i in range(1, len(files) + 1)] or not 1 <= len(files) <= 16: fault(folder, "the main points are the files 01.json, 02.json ... without a gap, at most 16"); continue
        for x in files:
            g = os.path.join(folder, x); m = load(g, dict)
            if m is None or not keys(g, m, ("learn", "more", "q"), ("img",)): continue
            parts(g, m["learn"], "\"learn\"", True); parts(g, m["more"], "\"more\"", False); l = m["q"]
            if not isinstance(l, list) or not 5 <= len(l) <= 11: fault(g, "a main point has 5 to 11 questions"); continue
            if not numbered(g, l, "questions"): continue
            q = []
            for y in l:
                where = f"question {y['n']}: "
                if not keys(g, y, ("n", "ask", "yes", "no"), ("tiles", "img", "layout", "level"), where): continue
                parts(g, y["ask"], where + "\"ask\"", True); two(g, y["yes"], where + "\"yes\"", 120); tags(g, y, where)
                cards = y.get("tiles"); plain = lambda s: re.sub(r"[^\w' ]", " ", str(s)).lower().split()
                if cards is not None and (not isinstance(cards, list) or not all(isinstance(x, str) and x.strip() for x in cards)): fault(g, where + "\"tiles\" is a list of words"); continue
                if cards:
                    lie = plain(" ".join(cards)); need = plain(y["yes"][1] if isinstance(y["yes"], list) else y["yes"])
                    for w in set(need):
                        if lie.count(w) < need.count(w): fault(g, where + f"the word {w!r} of the sentence is missing in \"tiles\"")
                if not isinstance(y["no"], list) or not (0 if cards else 1) <= len(y["no"]) <= 3: fault(g, where + "\"no\" has 1 to 3 wrong answers (it is empty only together with \"tiles\")"); continue
                for w in y["no"]: two(g, w, where + "a wrong answer", 120)
                if len({small(w).lower() for w in y["no"] + [y["yes"]]}) != len(y["no"]) + 1: fault(g, where + "two answers are the same")
                z = {"ask": y["ask"], "yes": y["yes"], "no": y["no"]}
                if y.get("tiles"): z["tiles"] = y["tiles"]
                if "img" in y: z["img"] = picture(g, folder, y["img"])
                if "layout" in y:
                    z["layout"] = y["layout"]
                    if not os.path.isfile(os.path.join(ROOT, "layouts", f"{y['layout']}.html")): fault(g, where + f"there is no layout layouts/{y['layout']}.html")
                if "level" in y: z["level"] = y["level"]
                q.append(z)
            t = {"v": FORMAT, "learn": m["learn"], "more": m["more"], "q": q}
            if "img" in m: t["img"] = picture(g, folder, m["img"])
            made.append((x, t)); count += len(q)
        if made:
            # every file says to which state of its topic it belongs: so the app never mixes old and new ones
            h = sha("".join(small(t) for _, t in made)); out.append((n, [p["title"], p["hindi"], count, h, len(made)], [(x, small({"of": h, **t})) for x, t in made]))
    return out

# ---------------------------------------------------------------- everything
def page(path):
    """A layout or a style: plain text without anything from the internet."""
    t = open(path, encoding="utf-8-sig").read()
    if re.search(r"(src|href)\s*=\s*[\"']?(https?:)?//|@import|url\(\s*[\"']?(https?:)?//|fetch\(|XMLHttpRequest|WebSocket", t, re.I): fault(path, "nothing may be fetched from the internet here")
    if re.search(r"<script|<[^>]+\son\w+\s*=", t, re.I): fault(path, "scripts are not allowed here. What the page may ask of the app stands in README.md")
    if len(t) > 100_000: fault(path, "is larger than 100 KB")
    return t
def main():
    c = load(os.path.join(ROOT, "class.json"), dict) or {}; grade = c.get("class")
    if grade not in range(1, 13): fault(os.path.join(ROOT, "class.json"), "\"class\" is a number from 1 to 12")
    state = c.get("state")
    if state not in STATES: fault(os.path.join(ROOT, "class.json"), "\"state\" is the state whose syllabus this is, one of: " + ", ".join(f"{k} {v}" for k, v in STATES.items()))
    young = isinstance(grade, int) and grade < 7; grade = grade or 0; files = {}; subjects = []; ids = {}; root = os.path.join(ROOT, "subjects")
    for n, folder in sorted(folders(root, 2, "subject").items()) if os.path.isdir(root) else []:
        f = os.path.join(folder, "subject.json"); s = load(f, dict)
        if s is None or not keys(f, s, ("id", "title", "icon", "colour"), ("hindi", "about", "kind", "after", "series", "exact", "names", "art", "stars", "all")): continue
        rule(f, s)
        i = s["id"]
        if not re.fullmatch(r"[a-z]{2,12}", str(i)): fault(f, "\"id\" has 2 to 12 small English letters"); continue
        if i in ids: fault(f, f"the id \"{i}\" already belongs to {ids[i]}"); continue
        ids[i] = name(folder); text(f, s["title"], "\"title\"", 28); text(f, s.get("about", ""), "\"about\"", 60, True); text(f, s.get("hindi", ""), "\"hindi\"", 40, True); kind = s.get("kind", "points")
        if s["icon"] not in ICONS: fault(f, f"\"icon\" is one of: {', '.join(ICONS)}")
        if s.get("art", ARTS[0]) not in ARTS: fault(f, f"\"art\" is one of: {', '.join(ARTS)}")
        if not re.fullmatch(re.escape(i) + r"\d{0,3}", str(s.get("series", i))): fault(f, f"\"series\" is the id and a number, for example \"{i}{grade}\"")
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(s["colour"])): fault(f, "\"colour\" looks like #1F55C4")
        if (kind == "words") != (i == "words") and kind in ("points", "words"): fault(f, "the id \"words\" and the kind \"words\" belong together, once in a class"); continue
        if kind not in ("points", "words") or kind == "words" and young: fault(f, "\"kind\" is \"points\"" + ("" if young else " or \"words\"")); continue
        o = {"id": i, "title": s["title"], "icon": s["icon"], "colour": str(s["colour"])[1:].upper(), "kind": kind}
        for k in ("hindi", "about", "after", "exact", "names", "art"):
            if s.get(k): o[k] = s[k]
        o["series"] = s.get("series", f"{i}{grade}"); l = topics(folder) if young else words(folder) if kind == "words" else points(folder, s); o["points"] = [x[1] for x in l]
        for x in l:
            if young:
                for f2, t in x[2]: files[f"{i}/{x[0]:03d}/{f2}"] = t
            else: files[f"{i}/{x[0]}.json" if kind == "words" else f"{i}/{x[0]:03d}.json"] = x[2]
        subjects.append(o)
    if not subjects: fault(root, "there is no subject, for example the folder 01-english")
    for s in subjects:
        if "after" in s and s["after"] not in ids: fault(root, f"\"after\" of {s['id']}: there is no subject with the id \"{s['after']}\"")
    extra = {}
    for d in ("layouts", "style"):
        p = os.path.join(ROOT, d)
        for f in sorted(os.listdir(p)) if os.path.isdir(p) else []:
            if f.endswith((".html", ".css")): t = page(os.path.join(p, f)); files[f"{d}/{f}"] = t; extra[f"{d}/{f}"] = sha(t)
    if young and "layouts/mcq.html" not in extra: fault(os.path.join(ROOT, "layouts", "mcq.html"), "is missing: it is the page on which every question stands")
    for h in hints[:40]: print("note   " + h)
    if len(hints) > 40: print(f"note   and {len(hints) - 40} more")
    if faults:
        print(); [print("FAULT  " + f) for f in faults[:80]]; print(f"\n{len(faults)} faults. Nothing was changed, the app keeps the last good state."); return 1
    total = sum(p[2] for s in subjects for p in s["points"]); index = {"v": FORMAT, "class": grade, "state": state, "subjects": subjects, "files": extra}; t = small(index)
    check = {"v": FORMAT, "class": grade, "state": state, "sum": sha(t), "subjects": len(subjects), "points": sum(len(s["points"]) for s in subjects), "questions": total}
    if "--check" not in sys.argv:
        if os.path.isdir(OUT): shutil.rmtree(OUT)
        for p, d in [*files.items(), ("index.json", t), ("check.json", small(check)), *((f"img/{n}", d) for n, d in images.items())]:
            p = os.path.join(OUT, *p.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f: f.write(d if isinstance(d, bytes) else d.encode("utf-8"))
    print(f"\nEverything is right. Class {grade}, {STATES[state]}: {check['subjects']} subjects, {check['points']} points, {total} questions, {len(images)} pictures.")
    for s in subjects: print(f"   {s['title']}: {len(s['points'])} {'letters' if s['kind'] == 'words' else 'topics' if young else 'points'}, {sum(p[2] for p in s['points'])} questions")
    return 0
if __name__ == "__main__": sys.exit(main())
