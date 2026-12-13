import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jobee import Job, format_email, split_jobs


class JoBeeRulesTest(unittest.TestCase):
    def test_only_40k_plus_is_suggested(self):
        high = Job("Assistant Programmer", "BPC", "19 Dec 2026",
                   "https://bpc.teletalk.com.bd/", "after_degree", 45000)
        low = Job("Computer Operator", "Taxes Dhaka", "14 Dec 2026",
                  "https://example.gov.bd/", "check", 22000)
        unknown = Job("Data Entry Operator", "ACC", "31 Dec 2026",
                      "https://acc.teletalk.com.bd/", "check", None)
        suggested, others = split_jobs([high, low, unknown])
        self.assertEqual(suggested, [high])
        self.assertEqual(others, [low, unknown])

    def test_email_is_minimal_bangla_without_emoji(self):
        job = Job("Assistant Programmer", "BPC", "19 Dec 2026",
                  "https://bpc.teletalk.com.bd/", "after_degree", 45000,
                  grade="৯", fee="৳২২৩")
        email = format_email([job], "১৩ ডিসেম্বর ২০২৬", "যাচাই: Teletalk Alljobs।")
        self.assertIn("প্রস্তাবিত (শুরুর বেতন ৳৪০,০০০+)", email)
        self.assertIn("ডিগ্রি শেষ হলে আবেদনযোগ্য", email)
        self.assertTrue(email.rstrip().endswith("— joBEE"))

    def test_dedupe_key_is_stable(self):
        job = Job("Computer Operator", "ACC", "31 Dec 2026", "https://acc.teletalk.com.bd/")
        self.assertEqual(
            job.dedupe_key,
            "acc|computer operator|31 dec 2026|https://acc.teletalk.com.bd/",
        )


if __name__ == "__main__":
    unittest.main()
