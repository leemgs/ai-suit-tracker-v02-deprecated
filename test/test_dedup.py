import unittest

from src.dedup import apply_deduplication, parse_table


class DedupTests(unittest.TestCase):
    def test_docket_only_case_table_can_deduplicate(self):
        report = (
            "## ⚖️ Cases (Courtlistener+RECAP)\n"
            "| No. | 도켓번호 |\n|---|---|\n| 1 | test-docket |\n"
        )
        result = apply_deduplication(report, [{"body": report}])
        self.assertIn("Cases 1 (Baseline): 1 (Dup)", result)
        self.assertNotIn("| 1 | test-docket |", result)

    def test_case_dedup_preserves_following_details_and_tables(self):
        heading = "## ⚖️ Cases (Courtlistener+RECAP)\n"
        table = "| No. | 도켓번호 | 케이스명 |\n|---|---|---|\n| 1 | synthetic | Example |\n"
        details = "\n<details>\n<summary>documents</summary>\n\n| No. | File | Title |\n|---|---|---|\n| 1 | test.pdf | Example |\n</details>\n"
        report = heading + table + details
        result = apply_deduplication(report, [{"body": heading + table}])
        self.assertIn("Cases 1 (Baseline): 1 (Dup)", result)
        self.assertIn(details, result)
        self.assertNotIn("| 1 | synthetic | Example |", result)
        self.assertEqual(len(parse_table(table + details)[1]), 1)


if __name__ == "__main__":
    unittest.main()
