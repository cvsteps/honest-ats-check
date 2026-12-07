"""honest-ats-check: make a TRUE CV easy for software and people to read. Offline, no AI."""
import argparse
import re
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

from .core import DISCLAIMER, INVISIBLE, hidden_text_flags, match_requirements, parse_job, terms

HEADINGS = {
    "experience": ("experience", "employment", "work history"),
    "education": ("education", "qualifications", "training"),
    "skills": ("skills", "tools", "technologies"),
    "summary": ("summary", "profile", "about"),
}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")
DATE = re.compile(r"\b(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?(?:19|20)\d{2}\b", re.I)
ODD_BULLET = re.compile(r"^[\s]*[❖➤✔✦►★☆■□→]")
TABLEISH = re.compile(r"[|│┃║┌┐└┘]")


def read_cv(path):
    s = path.suffix.lower()
    if s == ".pdf":
        try:
            return subprocess.run(["pdftotext", "-layout", str(path), "-"],
                                  capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            sys.exit("PDF needs the pdftotext tool (poppler). Or pass .txt/.md/.docx.")
    if s == ".docx":
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf8", "replace")
        xml = re.sub(r"</w:p>", "\n", xml)
        return re.sub(r"<[^>]+>", "", xml)
    return path.read_text(encoding="utf-8", errors="replace")


def lint(text):
    """Return list of (level, message). level: fix / look / ok."""
    out, lines = [], [l for l in text.splitlines()]
    body = [l for l in lines if l.strip()]
    low = text.lower()
    for key, names in HEADINGS.items():
        found = any(re.match(r"^\s*(?:%s)\s*:?\s*$" % "|".join(names), l, re.I) for l in body)
        if not found and key in ("experience", "education", "skills"):
            out.append(("look", "No plain '%s' heading on its own line. Software often looks for these names." % key.title()))
    if not EMAIL.search(text):
        out.append(("fix", "No email address found in the text layer."))
    if not PHONE.search(text):
        out.append(("look", "No phone number found in the text layer."))
    if sum(1 for l in body if TABLEISH.search(l)) >= 3:
        out.append(("fix", "Table or box characters in several lines. Tables and text boxes often read out of order; use plain lines."))
    wide = sum(1 for l in body if re.search(r"\S {4,}\S|\t", l))
    if wide >= max(4, len(body) // 6):
        out.append(("fix", "Many lines have wide gaps or tabs: a sign of columns. Columns can be read across instead of down."))
    if sum(1 for l in body if ODD_BULLET.match(l)):
        out.append(("look", "Unusual bullet symbols. A plain hyphen or round bullet is read safely everywhere."))
    inv = sum(text.count(c) for c in INVISIBLE)
    if inv:
        out.append(("fix", "%d invisible characters. They are read as text by software and look like hiding something. Delete them." % inv))
    for f in hidden_text_flags(text):
        if "invisible" not in f:
            out.append(("fix", "Remove it: " + f + ". Screeners and people treat this as manipulation."))
    dates = DATE.findall(text)
    if len(body) > 8 and len(dates) < 2:
        out.append(("look", "Few dates found. Each job and study should show a start and end."))
    words = re.findall(r"[a-z][a-z+#.-]{3,}", low)
    if words:
        top, n = Counter(w for w in words if w not in {"with", "that", "this", "from", "have", "were", "team", "work"}).most_common(1)[0]
        if n >= 8 and n / len(words) > 0.04:
            out.append(("look", "'%s' appears %d times. Repeating a word to be found reads as stuffing; say it where it is true, once or twice." % (top, n)))
    if len(body) < 8:
        out.append(("look", "Very little text was extracted. If this is a PDF made from an image, software cannot read it."))
    if not out:
        out.append(("ok", "No layout or text-layer problems found by these checks."))
    return out


def cmd_check(a):
    text = read_cv(Path(a.cv))
    print("# Legibility check: %s\n" % Path(a.cv).name)
    print("_%s_\n" % DISCLAIMER)
    print("## What software and people see in the text layer\n")
    for lvl, msg in lint(text):
        print("- [%s] %s" % ({"fix": "FIX", "look": "LOOK", "ok": "OK"}[lvl], msg))
    if a.job:
        reqs = parse_job(Path(a.job).read_text(encoding="utf-8"))
        res = match_requirements(reqs, text)
        print("\n## Requirements from the post, as your CV text shows them\n")
        print("| Requirement | Kind | In your CV text? | Your closest line |\n|---|---|---|---|")
        for r in res:
            print("| %s | %s | %s | %s |" % (r["text"].replace("|", "/"), r["kind"], r["status"], r["evidence"].replace("|", "/")))
        gaps = [r for r in res if r["status"] != "shown"]
        if gaps:
            print("\n## What to do with the gaps\n")
            print("For each 'partial' or 'not shown' row, ask one question: **is it true, and did I just word it differently?** "
                  "If yes, say it in the post's own plain words, in the place where it happened. If no, leave it out. "
                  "Never add a skill you do not have: it is checked at the interview and is the quickest way to lose the offer.")
            for r in gaps:
                print("- %s: %s" % (r["status"], r["text"]))
    print("\nWhat this does not do: guess a score, promise a pass, or add words for you.")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="honest-ats-check", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="lint a CV file (txt, md, docx, pdf) and compare with a job post")
    c.add_argument("cv")
    c.add_argument("--job", help="job post as a text file")
    c.set_defaults(fn=cmd_check)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
