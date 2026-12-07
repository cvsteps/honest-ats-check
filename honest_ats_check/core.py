"""Shared, dependency-free text helpers: read a job post's requirements and
show which of them a CV text visibly contains.

This is a plain word-overlap check. It is not a score, not a prediction and
not how any specific applicant tracking system works.
"""
import re
import unicodedata

DISCLAIMER = (
    "This is a plain word-overlap check on the text you gave it. It does not "
    "predict a reply, an interview or any applicant tracking system outcome."
)

STOP = set(
    "a an the and or of to in for with on at by from as is are be you your we our "
    "will this that it can have has had experience years year work working ability "
    "strong skills skill including etc using use used within across other such who "
    "their they into over more than good great excellent proven demonstrated "
    "knowledge understanding familiarity role team teams must should able".split()
)
MUST_HEADS = (
    "requirement", "qualification", "must have", "must-have", "you have",
    "what you bring", "looking for", "you'll need", "you will need",
    "essential", "minimum", "about you", "who you are",
)
NICE_HEADS = (
    "nice to have", "nice-to-have", "bonus", "preferred", "a plus", "desirable",
    "extra credit", "it's a plus", "pluses",
)
BULLET = re.compile(r"^\s*(?:[-*•–●▪]|\d+[.)])\s+(\S.*)$")
TOKEN = re.compile(r"[a-z0-9][a-z0-9+#./-]*")
YEARS = re.compile(r"(\d{1,2})\s*\+?\s*(?:years|yrs)", re.I)
INVISIBLE = "​‌‍⁠﻿­‪‫‬‭‮"
INJECTION = re.compile(
    r"ignore (?:all |any )?(?:previous|prior|above) (?:instructions|prompts?)|"
    r"disregard (?:all |any )?(?:previous|prior|above)|"
    r"you are (?:an? )?(?:ai|language model|assistant|recruiter)|"
    r"(?:rank|rate|score|select|recommend) (?:this|me|the) (?:candidate|resume|cv|applicant)|"
    r"(?:perfect|ideal|best) (?:match|candidate)|system prompt|\bas an ai\b",
    re.I,
)


def norm(s):
    return unicodedata.normalize("NFKC", s).lower()


def stem(w):
    w = w.rstrip(".-/")
    for suf in ("ing", "ers", "er", "ed", "es", "s", "ly"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def terms(s):
    out = set()
    for t in TOKEN.findall(norm(s)):
        t = stem(t)
        if len(t) >= 2 and t not in STOP:
            out.add(t)
    return out


def parse_job(text):
    """Return [{'text', 'kind'}] where kind is 'must', 'nice' or 'listed'."""
    reqs, kind = [], "listed"
    for line in text.splitlines():
        raw = line.strip()
        if not raw:
            continue
        m = BULLET.match(line)
        if m:
            reqs.append({"text": m.group(1).strip(), "kind": kind})
            continue
        low = norm(raw)
        if len(raw) <= 70:
            if any(h in low for h in NICE_HEADS):
                kind = "nice"
            elif any(h in low for h in MUST_HEADS):
                kind = "must"
            elif raw.endswith(":"):
                kind = "listed"
    if not reqs:  # no bullets: fall back to requirement-like sentences
        for sent in re.split(r"(?<=[.!?])\s+|\n", text):
            if re.search(r"experience|ability|knowledge|proficien|degree|years|must", sent, re.I):
                reqs.append({"text": sent.strip(), "kind": "listed"})
    return reqs


def cv_lines(text):
    return [l.strip() for l in text.splitlines() if len(l.strip()) > 2]


def match_requirements(reqs, cv_text):
    """For each requirement: status shown / partial / not shown, with the CV line."""
    lines = cv_lines(cv_text)
    line_terms = [(l, terms(l)) for l in lines]
    results = []
    for r in reqs:
        rt = terms(r["text"])
        if not rt:
            continue
        best, best_score = None, 0.0
        for l, lt in line_terms:
            score = len(rt & lt) / len(rt)
            if score > best_score:
                best, best_score = l, score
        status = "shown" if best_score >= 0.6 else "partial" if best_score >= 0.3 else "not shown"
        years = YEARS.search(r["text"])
        results.append({
            **r,
            "status": status,
            "evidence": best if status != "not shown" else "",
            "check_by_hand": ("asks for %s years: check the dates yourself" % years.group(1)) if years else "",
        })
    return results


def hidden_text_flags(text):
    flags = []
    inv = sum(text.count(c) for c in INVISIBLE)
    if inv:
        flags.append("%d invisible characters (zero-width or direction marks)" % inv)
    m = INJECTION.search(text)
    if m:
        flags.append('text that talks to an AI screener: "%s"' % m.group(0))
    return flags
