"""Run with: python3 scripts/test_bench_report.py"""

import json
import tempfile
import unittest
from pathlib import Path

import bench_report

README = """# Title

<!-- bench-info -->
<!-- /bench-info -->

<!-- bench-table
rows: case
groups: sign
cases: lib-slow lib-fast
ratio: serial
-->
old text
<!-- /bench-table -->

<!-- bench-table
rows: group
groups: sign
cases: lib-slow lib-fast
-->
<!-- /bench-table -->

Text that a human wrote.
"""


ENVIRONMENT = {"commit": "abc1234", "rustc": "1.0.0", "cpu": "Test CPU"}


def write_criterion_result(directory, group, case, mean, slope=None):
    def estimate(value):
        interval = {"lower_bound": value * 0.9, "upper_bound": value * 1.1}
        return {"point_estimate": value, "confidence_interval": interval}

    new = Path(directory) / group / case / "new"
    new.mkdir(parents=True)
    (new / "benchmark.json").write_text(json.dumps({"group_id": group, "function_id": case}))
    estimates = {"mean": estimate(mean), "slope": estimate(slope) if slope else None}
    (new / "estimates.json").write_text(json.dumps(estimates))


class BenchReport(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = temporary.name
        write_criterion_result(self.directory, "sign", "lib-slow", mean=9e9, slope=250_000)
        write_criterion_result(self.directory, "sign", "lib-fast", mean=100_000)
        self.variants = [["serial", "asm", self.directory]]

    def test_time_keeps_three_digits(self):
        """More digits than this change from run to run, so a table must not show them."""
        for nanoseconds, expected in [
            (0.98765, "0.988 ns"),
            (88_835.02, "88.8 µs"),
            (999_960, "1.00 ms"),
            (5_101_700, "5.10 ms"),
            (373_650_000, "374 ms"),
            (2_500_000_000, "2.50 s"),
        ]:
            self.assertEqual(bench_report.format_time(nanoseconds), expected)

    def test_uses_the_estimate_that_criterion_prints(self):
        """Criterion prints the slope, and the mean only for a bench without a slope."""
        tables = bench_report.parse_tables(README)
        results = bench_report.collect(self.variants, tables)["results"]
        estimates = {result["case"]: result["estimate_ns"] for result in results}
        self.assertEqual(estimates, {"lib-slow": 250_000, "lib-fast": 100_000})

    def test_table_compares_with_the_fastest(self):
        """The reader must see the order and the distance without a calculation."""
        report = ENVIRONMENT | bench_report.collect(self.variants, bench_report.parse_tables(README))
        rendered = bench_report.render(README, report)
        self.assertIn(
            "| Implementation | Sign serial | vs fastest |\n"
            "| --- | ---: | ---: |\n"
            "| `lib-fast` | 100 µs | 1.00× |\n"
            "| `lib-slow` | 250 µs | 2.50× |\n",
            rendered,
        )
        self.assertIn("| Operation | slow serial | fast serial |\n", rendered)
        self.assertNotIn("old text", rendered)
        self.assertIn("Text that a human wrote.", rendered)

    def test_render_is_stable(self):
        """The second run must find the markers again and change nothing."""
        report = ENVIRONMENT | bench_report.collect(self.variants, bench_report.parse_tables(README))
        rendered = bench_report.render(README, report)
        self.assertEqual(bench_report.render(rendered, report), rendered)

    def test_missing_result_stops_the_report(self):
        """A bench that did not run must not become a silent gap in the README."""
        tables = bench_report.parse_tables(README.replace("lib-fast", "lib-absent"))
        with self.assertRaisesRegex(SystemExit, "sign/lib-absent"):
            bench_report.collect(self.variants, tables)

    def test_ignores_results_that_no_table_names(self):
        """All the suites share one Criterion directory, and it keeps old results."""
        write_criterion_result(self.directory, "hash", "other-suite", mean=1)
        report = bench_report.collect(self.variants, bench_report.parse_tables(README))
        self.assertEqual({result["group"] for result in report["results"]}, {"sign"})


if __name__ == "__main__":
    unittest.main()
