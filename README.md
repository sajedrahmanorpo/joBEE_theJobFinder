<p align="center">
  <img src="assets/jobee-avatar.svg" alt="joBEE" width="160">
</p>

<h1 align="center">joBEE</h1>

<p align="center">
  <strong>IT government job alerts for a CSE student in Bangladesh</strong><br>
  Verified circulars · Professional Bangla email · Twice a week
</p>

<p align="center">
  <a href="docs/GUIDE-BN.md">Bangla Guide</a> ·
  <a href="docs/HOW-IT-WORKS.md">How It Works</a> ·
  <a href="agent/INSTRUCTIONS.md">Agent Instructions</a> ·
  <a href="examples/sample-email.txt">Sample Email</a>
</p>

---

**joBEE** is a twice-weekly AI job-alert agent for a CSE student in Bangladesh. It finds IT-related government job circulars from verified sources, identifies which posts the student can apply for, suggests only the posts starting around **৳40,000–50,000+**, and emails everything else as one-liners with links — in professional, minimal Bangla, with no emojis.

## What joBEE does

- Checks **Bdjobs (government category)**, **Teletalk Alljobs**, **BPSC**, **Bangladesh Bank eRecruitment**, **Bangladesh Computer Council**, and official `.gov.bd` / Teletalk portals.
- Identifies IT-related posts: Programmer, Assistant Programmer, Software/Android Developer, IT/ICT Officer, Computer Operator, Data Entry Operator, ICT Instructor, Network/System/Database Admin, Web Developer, Sub-Assistant Engineer (Computer), and posts requiring a CSE/IT/ICT degree or diploma.
- Labels every post for a CSE student:
  - `এখনই আবেদনযোগ্য` — can apply now
  - `ডিগ্রি শেষ হলে আবেদনযোগ্য` — can apply after graduation
  - `যোগ্যতা যাচাই প্রয়োজন` — eligibility must be checked in the circular
- Suggests in detail only posts with starting salary around **৳40,000+** (verified from grade/pay scale; salary is never invented).
- Lists every other applicable post as **one line, with the official link below it**.
- Sends mail **twice a week** (Sunday and Wednesday morning, Asia/Dhaka), only when there is something new. No spam.
- Deduplicates previously sent jobs and re-alerts once when a deadline is within 3 days.

## How it was built

joBEE is not a traditional codebase. It is a **scheduled AI agent** built inside Muse:

1. A scheduled task runs Sunday and Wednesday mornings (Asia/Dhaka).
2. The agent follows the instructions in [`agent/INSTRUCTIONS.md`](agent/INSTRUCTIONS.md).
3. It verifies every circular on Bdjobs, a Teletalk portal, or an official government site before emailing. Aggregators are used only for discovery.
4. It keeps deduplication state in a local `seen-jobs.json` file (not committed to this repo).
5. It sends one email through a connected Gmail account. In the original setup, the sender account carries the joBEE avatar as its profile picture, so the recipient recognises joBEE mail instantly in the inbox.

See [`docs/GUIDE-BN.md`](docs/GUIDE-BN.md) for the full step-by-step guide in Bangla, and [`docs/HOW-IT-WORKS.md`](docs/HOW-IT-WORKS.md) for the design decisions.

## Email format

Subject: `joBEE: IT সরকারি চাকরি — <N>টি বিজ্ঞপ্তি (<তারিখ>)`

- Short Bangla summary
- `প্রস্তাবিত (শুরুর বেতন ৳৪০,০০০+)` — detailed suggested posts
- `অন্যান্য আবেদনযোগ্য পদ` — one-liners, link below each
- 2-line advice, sources checked, official-circular warning
- Signed `— joBEE`

A real sample is in [`examples/sample-email.txt`](examples/sample-email.txt).

## Tech stack

- **Python** — core rules in [`src/jobee.py`](src/jobee.py): ৳40k+ suggestion rule, eligibility labels, deduplication keys, and the minimal Bangla email formatter. Tests in [`tests/test_jobee.py`](tests/test_jobee.py).
- **Scheduled AI agent** — the live twice-weekly run follows [`agent/INSTRUCTIONS.md`](agent/INSTRUCTIONS.md) and verifies circulars on official sources.
- **Gmail** — one minimal Bangla email per run, only when there is something new.
- **Markdown / JSON / SVG** — documentation, configuration, and the joBEE avatar.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## Configuration

Copy [`config/jobee.example.json`](config/jobee.example.json) and fill in your own sender/recipient emails, schedule, and salary threshold. **Never commit real credentials, tokens, or private email state to this repo.**

## Limitations

- Gmail sending from a scheduled task may require an approval card; joBEE is not claimed to be fully automatic while that approval step can ask.
- Some official sites (e.g. Bangladesh Bank eRecruitment) are sometimes unreachable; joBEE reports that in the email instead of inventing jobs.
- Eligibility is never promised. Always read the official circular PDF before applying or paying any fee.

## Author

Built for **Sajed Rahman**, CSE student and Android developer from Rangpur, Bangladesh.
