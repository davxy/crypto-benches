# Misc Benches

<!-- bench-info -->
<!-- /bench-info -->

[results.json](results.json) has the confidence interval of each result.
[bench_report.py](../scripts/bench_report.py) writes that file and the tables.

## Base64 codecs

Comparison between:
- [base64](https://crates.io/crates/base64) (0.21.7)

<!-- bench-table
rows: case
groups: base64-encode base64-decode
cases: base64-crate
-->
<!-- /bench-table -->

## Base58 codecs

Comparison between:
- [base58](https://crates.io/crates/base58) (0.2.0)
- [bs58](https://crates.io/crates/bs58) (0.5.1)

<!-- bench-table
rows: case
groups: base58-encode base58-decode
cases: base58-crate bs58-crate
ratio: default
-->
<!-- /bench-table -->

## Twisted Edwards to short Weierstrass map

Map of 2048 Bandersnatch points, from
[arkworks-rs/algebra#804](https://github.com/arkworks-rs/algebra/pull/804).

<!-- bench-table
rows: case
groups: ed-te-map
cases: tw-to-sw-2048 tw-to-sw-opt-2048 tw-to-sw-opt-par-2048
ratio: default
-->
<!-- /bench-table -->
