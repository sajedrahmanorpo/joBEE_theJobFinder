"""joBEE core rules.

The live joBEE agent runs as a scheduled AI task (see agent/INSTRUCTIONS.md).
This module encodes its deterministic rules in Python so they can be tested:
salary-based suggestion, CSE-student eligibility labels, deduplication keys,
and the professional minimal Bangla email format.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

SUGGESTED_SALARY_MIN_BDT = 40_000

ELIGIBILITY_LABELS = {
    "now": "এখনই আবেদনযোগ্য",
    "after_degree": "ডিগ্রি শেষ হলে আবেদনযোগ্য",
    "check": "যোগ্যতা যাচাই প্রয়োজন",
}


@dataclass(frozen=True)
class Job:
    post: str
    organisation: str
    deadline: str
    link: str
    eligibility: str = "check"
    starting_salary_bdt: int | None = None
    grade: str | None = None
    qualification: str | None = None
    fee: str | None = None
    why: str | None = None

    def __post_init__(self) -> None:
        if self.eligibility not in ELIGIBILITY_LABELS:
            raise ValueError(f"unknown eligibility: {self.eligibility!r}")

    @property
    def is_suggested(self) -> bool:
        """Only verified 40k+ starting-salary posts are suggested in detail."""
        return (
            self.starting_salary_bdt is not None
            and self.starting_salary_bdt >= SUGGESTED_SALARY_MIN_BDT
        )

    @property
    def dedupe_key(self) -> str:
        return "|".join(
            part.strip().lower()
            for part in (self.organisation, self.post, self.deadline, self.link)
        )


def split_jobs(jobs: list[Job]) -> tuple[list[Job], list[Job]]:
    suggested = [job for job in jobs if job.is_suggested]
    others = [job for job in jobs if not job.is_suggested]
    return suggested, others


def format_email(jobs: list[Job], date_label: str, sources_note: str) -> str:
    suggested, others = split_jobs(jobs)
    lines = [
        "আসসালামু আলাইকুম সাজেদ,",
        "",
        f"যাচাই করা IT সরকারি চাকরির {len(jobs)}টি বিজ্ঞপ্তি সাজিয়ে দিলাম।",
        "",
        "প্রস্তাবিত (শুরুর বেতন ৳৪০,০০০+)",
        "",
    ]
    for index, job in enumerate(suggested, start=1):
        lines.append(f"{index}. {job.post} — {job.organisation}")
        if job.grade:
            lines.append(f"বেতন: গ্রেড {job.grade}।")
        if job.qualification:
            lines.append(f"যোগ্যতা: {job.qualification}")
        lines.append(f"আবেদনযোগ্যতা: {ELIGIBILITY_LABELS[job.eligibility]}।")
        if job.why:
            lines.append(f"কেন প্রস্তাব করছি: {job.why}")
        fee = f" ফি: {job.fee}।" if job.fee else ""
        lines.append(f"শেষ তারিখ: {job.deadline}।{fee}")
        lines.append(f"লিংক: {job.link}")
        lines.append("")
    lines += ["অন্যান্য আবেদনযোগ্য পদ", ""]
    for job in others:
        lines.append(
            f"- {job.post} — {job.organisation} | শেষ তারিখ: {job.deadline} "
            f"| {ELIGIBILITY_LABELS[job.eligibility]}"
        )
        lines.append(f"  লিংক: {job.link}")
    lines += [
        "",
        sources_note,
        "আবেদন বা ফি দেওয়ার আগে অফিসিয়াল বিজ্ঞপ্তি পড়ে নিন।",
        "",
        "— joBEE",
    ]
    return "\n".join(lines)


def load_config(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))
