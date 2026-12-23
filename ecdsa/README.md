# ECDSA Benches

<!-- bench-info -->
<!-- /bench-info -->

[results.json](results.json) has the confidence interval of each result.
[bench_report.py](../scripts/bench_report.py) writes that file and the tables.

## Curve secp-256k1

Comparison between:
- [rust-crypto-k256](https://crates.io/crates/k256) (0.13.3)
- [libsecp256k1](https://crates.io/crates/libsecp256k1) (0.7.1)
- [secp256k1](https://crates.io/crates/secp256k1) (0.28.2)

### Sign and Verify Pre-Hashed

<!-- bench-table
rows: case
groups: k256-sign k256-verify
cases: secp256k1 rust-crypto libsecp256k1
ratio: default
-->
<!-- /bench-table -->

### Verify Pre-Hashed Recoverable

<!-- bench-table
rows: case
groups: k256-verify
cases: "secp256k1 (rec)" "rust-crypto (rec)"
ratio: default
-->
<!-- /bench-table -->
