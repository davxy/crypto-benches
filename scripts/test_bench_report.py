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
        variants = [*self.variants, ["parallel", "asm,parallel", self.directory]]
        report = ENVIRONMENT | bench_report.collect(variants, bench_report.parse_tables(README))
        rendered = bench_report.render(README, report)
        self.assertIn(
            "| Implementation | Sign serial | vs fastest | Sign parallel |\n"
            "| --- | ---: | ---: | ---: |\n"
            "| `lib-fast` | 100 µs | 1.00× | 100 µs |\n"
            "| `lib-slow` | 250 µs | 2.50× | 250 µs |\n",
            rendered,
        )
        self.assertIn("| Operation | slow serial | slow parallel | fast serial | fast parallel |\n", rendered)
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

    def test_one_build_needs_no_variant_name(self):
        """A suite with one build must not show a variant or features that do not exist."""
        report = {
            "date": "2026-01-01",
            "variants": {"default": ""},
            "results": [
                {"group": "sign", "case": case, "variant": "default", "estimate_ns": 100_000}
                for case in ("lib-slow", "lib-fast")
            ],
        }
        rendered = bench_report.render(README, ENVIRONMENT | report)
        self.assertIn("| Implementation | Sign |\n", rendered)
        self.assertIn("| Operation | slow | fast |\n", rendered)
        self.assertNotIn("default", rendered)
        self.assertNotIn("Features", rendered)

    def test_case_names_can_have_spaces(self):
        """The ecdsa suite has cases such as "rust-crypto (rec)"."""
        table = bench_report.parse_table('groups: k256-verify\ncases: secp256k1 "rust-crypto (rec)"')
        self.assertEqual(table["cases"], ["secp256k1", "rust-crypto (rec)"])

    def test_names_lose_only_a_shared_prefix(self):
        """The section title has the shared part. A name that is alone must stay complete."""
        for names, expected in [
            (["k256-sign", "k256-verify"], ["sign", "verify"]),
            (["rsa_pkcs1_v15_sign", "rsa_pkcs1_v15_verify"], ["sign", "verify"]),
            (["prove", "verify"], ["prove", "verify"]),
            (["rust-crypto"], ["rust-crypto"]),
        ]:
            self.assertEqual(list(bench_report.short_names(names).values()), expected)


if __name__ == "__main__":
    unittest.main()
