#!/usr/bin/env python3
"""Write the bench results of a suite into its results.json and its README.md.

Measure each variant into its own Criterion directory, then give the name, the features and
the directory of each one:

    CRITERION_HOME=/tmp/parallel cargo bench -p vrf
    # remove "parallel" from the ark-vrf features in vrf/Cargo.toml
    CRITERION_HOME=/tmp/serial cargo bench -p vrf
    # restore vrf/Cargo.toml and Cargo.lock
    scripts/bench_report.py vrf \\
        --variant serial full,asm /tmp/serial \\
        --variant parallel full,parallel,asm /tmp/parallel

A suite with only one build has one variant without features:

    CRITERION_HOME=/tmp/hash cargo bench -p hash
    scripts/bench_report.py hash --variant default "" /tmp/hash

Without --variant, the README is written again from results.json.

The README selects the results with markers. The text between the markers is replaced:

    <!-- bench-info -->
    <!-- /bench-info -->

    <!-- bench-table
    rows: case (one row for each implementation) or group (one row for each operation)
    groups: Criterion groups
    cases: Criterion functions, in quotes if the name has a space
    ratio: optional, the variant that also shows the ratio to the fastest case
    -->
    <!-- /bench-table -->
"""

import argparse
import json
import os
import re
import shlex
import subprocess
import textwrap
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INFO = re.compile(r"(<!-- bench-info -->\n).*?(<!-- /bench-info -->)", re.DOTALL)
TABLE = re.compile(r"(<!-- bench-table\n(.*?)-->\n).*?(<!-- /bench-table -->)", re.DOTALL)
UNITS = [(1e9, "s"), (1e6, "ms"), (1e3, "µs"), (1, "ns")]


def format_time(nanoseconds):
    rounded = float(f"{nanoseconds:.3g}")
    scale, unit = next((entry for entry in UNITS if rounded >= entry[0]), UNITS[-1])
    value = rounded / scale
    decimals = 3 if value < 1 else 2 if value < 10 else 1 if value < 100 else 0
    return f"{value:.{decimals}f} {unit}"


def parse_table(markers):
    table = dict(line.split(": ", 1) for line in markers.splitlines())
    return table | {"groups": table["groups"].split(), "cases": shlex.split(table["cases"])}


def parse_tables(readme):
    return [parse_table(match[2]) for match in TABLE.finditer(readme)]


def read_criterion(directory):
    results = {}
    for path in Path(directory).glob("*/*/new/benchmark.json"):
        benchmark = json.loads(path.read_text())
        results[benchmark["group_id"], benchmark["function_id"]] = path.with_name("estimates.json")
    return results


def collect(variants, tables):
    selected = {
        (group, case): None for table in tables for group in table["groups"] for case in table["cases"]
    }
    results, days = [], set()
    for variant, _, directory in variants:
        available = read_criterion(directory)
        missing = ["/".join(key) for key in selected if key not in available]
        if missing:
            raise SystemExit(f"{variant}: no result for {', '.join(missing)}")
        for group, case in selected:
            path = available[group, case]
            estimates = json.loads(path.read_text())
            estimate = estimates["slope"] or estimates["mean"]
            days.add(date.fromtimestamp(path.stat().st_mtime).isoformat())
            results.append({
                "group": group,
                "case": case,
                "variant": variant,
                "low_ns": round(estimate["confidence_interval"]["lower_bound"], 3),
                "estimate_ns": round(estimate["point_estimate"], 3),
                "high_ns": round(estimate["confidence_interval"]["upper_bound"], 3),
            })
    return {
        "date": " to ".join(sorted({min(days), max(days)})),
        "variants": {variant: features for variant, features, _ in variants},
        "results": results,
    }


def environment(suite):
    def run(*command):
        return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True).stdout

    code = [suite, "utils", "Cargo.toml", "Cargo.lock", ":!*.md", ":!*/results.json"]
    commit = run("git", "log", "-1", "--format=%h", "--", *code).strip()
    if run("git", "status", "--porcelain", "--", *code):
        commit += " with local changes"
    cpu = re.search(r"^model name\s*: (.*)$", Path("/proc/cpuinfo").read_text(), re.MULTILINE)
    return {"commit": commit, "rustc": run("rustc", "--version").split()[1], "cpu": cpu[1]}


def render_info(report):
    info = (
        f"Measured on {report['date']} at commit {report['commit']} with rustc {report['rustc']} "
        f"on {report['cpu']}."
    )
    features = [f"{variant} `{names}`" for variant, names in report["variants"].items() if names]
    if features:
        info += f" Features: {', '.join(features)}."
    return textwrap.fill(info, width=80, break_on_hyphens=False)


def short_names(names):
    if len(names) == 1:
        return {names[0]: names[0]}
    prefix = os.path.commonprefix(names)
    start = max(prefix.rfind("-"), prefix.rfind("_")) + 1
    return {name: name[start:] for name in names}


def group_titles(groups):
    return {
        group: re.sub("[-_]", " ", name).capitalize() for group, name in short_names(groups).items()
    }


def variant_suffixes(variants):
    return {variant: f" {variant}" if len(variants) > 1 else "" for variant in variants}


def markdown_table(header, rows):
    alignment = ["---"] + ["---:"] * (len(header) - 1)
    return "\n".join(f"| {' | '.join(row)} |" for row in [header, alignment, *rows])


def render_case_rows(table, variants, times):
    titles, suffixes = group_titles(table["groups"]), variant_suffixes(variants)
    header = ["Implementation"]
    rows = {case: [f"`{case}`"] for case in table["cases"]}
    for variant in variants:
        for group in table["groups"]:
            column = {case: times[group, case, variant] for case in rows}
            header.append(titles[group] + suffixes[variant])
            for case, time in column.items():
                rows[case].append(format_time(time))
            if variant == table.get("ratio"):
                header.append("vs fastest")
                for case, time in column.items():
                    rows[case].append(f"{time / min(column.values()):.2f}×")
    first_group, first_variant = table["groups"][0], next(iter(variants))
    fastest_first = sorted(rows, key=lambda case: times[first_group, case, first_variant])
    return markdown_table(header, [rows[case] for case in fastest_first])


def render_group_rows(table, variants, times):
    names, suffixes = short_names(table["cases"]), variant_suffixes(variants)
    columns = [(case, variant) for case in table["cases"] for variant in variants]
    header = ["Operation"] + [names[case] + suffixes[variant] for case, variant in columns]
    rows = [
        [title] + [format_time(times[group, case, variant]) for case, variant in columns]
        for group, title in group_titles(table["groups"]).items()
    ]
    return markdown_table(header, rows)


def render(readme, report):
    times = {
        (result["group"], result["case"], result["variant"]): result["estimate_ns"]
        for result in report["results"]
    }
    renderers = {"case": render_case_rows, "group": render_group_rows}

    def replace_table(match):
        table = parse_table(match[2])
        return f"{match[1]}\n{renderers[table['rows']](table, report['variants'], times)}\n\n{match[3]}"

    readme = INFO.sub(lambda match: f"{match[1]}\n{render_info(report)}\n\n{match[2]}", readme)
    return TABLE.sub(replace_table, readme)


def write_results(path, report):
    head = json.dumps(report | {"results": []}, indent=2, ensure_ascii=False)
    lines = ",\n".join(f"    {json.dumps(result)}" for result in report["results"])
    path.write_text(head.replace('"results": []', f'"results": [\n{lines}\n  ]') + "\n")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("suite")
    parser.add_argument(
        "--variant", nargs=3, action="append", metavar=("NAME", "FEATURES", "CRITERION_DIR")
    )
    arguments = parser.parse_args()

    readme_path = ROOT / arguments.suite / "README.md"
    results_path = ROOT / arguments.suite / "results.json"
    readme = readme_path.read_text()
    if arguments.variant:
        report = environment(arguments.suite) | collect(arguments.variant, parse_tables(readme))
        write_results(results_path, report)
    readme_path.write_text(render(readme, json.loads(results_path.read_text())))


if __name__ == "__main__":
    main()
