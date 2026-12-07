# Honest ATS check: a free resume checker that never asks you to cheat

You have real experience, and you want it to be *read*: by software that pulls text out of your CV, and by the person who searches it. **honest-ats-check** is a small offline tool (no AI, no upload, no account) that finds what makes a true CV hard to read and shows which requirements of a job post your CV visibly covers.

![How a CV is read](docs/how-a-cv-is-read.svg)

## What you get

- Layout and text-layer problems: tables, columns, odd bullets, missing standard headings, missing email or phone, scanned image PDFs.
- Honest warnings: invisible characters, hidden text and "instructions for the AI" are flagged so you can delete them.
- A requirement table: each line of the job post next to the closest line of your CV, marked shown / partly / not shown.
- A rule for gaps: *is it true, and did I just word it differently?* If not true, leave it out.

It does **not** give a score, add keywords for you, or promise a pass, a reply or an interview. No tool can honestly do that.

## Try it (Python 3.9+, standard library only)

```bash
git clone https://github.com/cvsteps/honest-ats-check && cd honest-ats-check
python3 -m honest_ats_check check examples/cv_messy.txt --job examples/job.txt
```

Reads .txt, .md, .docx and .pdf (PDF needs `pdftotext` from poppler). Example output on the invented messy CV in `examples/`:

```text
## What software and people see in the text layer

- [LOOK] No plain 'Experience' heading on its own line. Software often looks for these names.
- [LOOK] No plain 'Education' heading on its own line. Software often looks for these names.
- [LOOK] No plain 'Skills' heading on its own line. Software often looks for these names.
- [FIX] Table or box characters in several lines. Tables and text boxes often read out of order; use plain lines.
- [FIX] Many lines have wide gaps or tabs: a sign of columns. Columns can be read across instead of down.
- [LOOK] Unusual bullet symbols. A plain hyphen or round bullet is read safely everywhere.
- [LOOK] 'customer' appears 9 times. Repeating a word to be found reads as stuffing; say it where it is true, once or twice.
```

## Questions people ask

**Does an ATS auto-reject resumes?** Sources disagree on the details. In a 2026 survey of 25 US recruiters, 23 said their systems do not auto-reject for formatting or design ([Enhancv](https://enhancv.com/blog/does-ats-reject-resumes/)). Knockout questions and recruiter keyword searches are where filtering mostly happens ([Metaintro](https://www.metaintro.com/blog/do-ats-auto-reject-resumes)).

**Does hidden white text work?** The text layer is extracted as plain text, so anyone reading it sees it. Duke researchers found about 1% of roughly 200,000 resumes carried hidden prompt injections ([Duke Pratt](https://pratt.duke.edu/news/thwarting-prompt-injection/)), and employers are adding detection. Don't.

**How many keywords?** There is no universal number. Say each true thing once or twice, in the plain words the post uses, where it happened.

## For recruiters

The mirror tool, [fair-resume-screen](https://github.com/cvsteps/fair-resume-screen), shows evidence per requirement and flags hidden text without scoring anyone. For agent skills that write the true CV in the first place, see [honest-cv-skills](https://github.com/cvsteps/honest-cv-skills).

## About

Built by [Vlad Yasinski](https://www.linkedin.com/in/vlad-yasinski-ua5er/) ([Telegram](https://t.me/ua5er), support@cvsteps.com) beside [CV Steps](https://cvsteps.com), which writes a CV only from your own answers and finds live posts from open job boards. Code: MIT. Docs: CC BY 4.0. The CV Steps name and logo are not MIT. See [CONTRIBUTING](CONTRIBUTING.md).
