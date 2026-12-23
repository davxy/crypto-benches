# Ciphers Benches

<!-- bench-info -->
<!-- /bench-info -->

[results.json](results.json) has the confidence interval of each result.
[bench_report.py](../scripts/bench_report.py) writes that file and the tables.

## AES

Comparison between:
- [rust-crypto-aes](https://crates.io/crates/aes) (0.8.4)

<!-- bench-table
rows: case
groups: aes-128-encrypt aes-128-decrypt
cases: rust-crypto
-->
<!-- /bench-table -->

## DES

Comparison between:
- [rust-crypto-des](https://crates.io/crates/des) (0.8.1)

<!-- bench-table
rows: case
groups: des-encrypt des-decrypt
cases: rust-crypto
-->
<!-- /bench-table -->
