# How joBEE works — design decisions

## Problem

Government IT job circulars in Bangladesh are scattered across Bdjobs, Teletalk portals, BPSC, Bangladesh Bank, BCC, and dozens of `.gov.bd` sites. Checking them manually is slow, and aggregator/Facebook posts are often unverified, expired, or missing salary and qualification details.

## Design

| Decision | Why |
|---|---|
| Scheduled AI agent, not a scraper script | Circulars are unstructured PDFs and portal pages; an agent can read, judge IT relevance, and explain eligibility in Bangla. |
| Twice a week (Sun + Wed morning) | Enough to catch new circulars and deadlines without daily spam. |
| Verified sources only | A job is emailed only after verification on Bdjobs, Teletalk, or an official site. Aggregators are discovery-only. |
| CSE-student labelling | Degree-required posts are not hidden, but clearly marked `ডিগ্রি শেষ হলে আবেদনযোগ্য` instead of falsely promising eligibility. |
| ৳40k+ suggestion rule | Only higher-paying posts get detailed recommendations; everything else is a one-liner with a link, keeping the email scannable. |
| Professional minimal Bangla, no emojis | The recipient asked for a clean, professional email after seeing an emoji-heavy demo. |
| Separate sender account with joBEE DP | The recipient instantly recognises joBEE mail in the inbox. |
| Deduplication state file | Prevents repeat alerts; one closing-soon reminder within 3 days of a deadline. |
| No email when nothing is new | No spam. |

## Flow

```text
Schedule (Sun/Wed morning, Asia/Dhaka)
  -> Check verified sources
  -> Identify IT-related posts
  -> Label CSE-student eligibility
  -> Split by starting salary (40k+ suggested / rest one-liner)
  -> Deduplicate against seen-jobs.json
  -> Send one minimal Bangla email (Gmail approval may be required)
  -> Save state + email copy
```

## Failure behaviour

- If a source is unreachable, the email says so; jobs from it are not invented.
- If Gmail sending is not approved or fails, jobs are **not** marked as seen, so they are retried next run without duplicates.
- Salary, vacancies, deadlines, fees and qualifications are copied from the circular; unstated items are marked `বিজ্ঞপ্তিতে উল্লেখ নেই`.
