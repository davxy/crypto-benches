# Hash Benches

Incremental hash of three 4K buffers.

<!-- bench-info -->
<!-- /bench-info -->

[results.json](results.json) has the confidence interval of each result.
[bench_report.py](../scripts/bench_report.py) writes that file and the tables.

## SHA-256

Comparison between:
- [rust-crypto](https://crates.io/crates/sha2) (0.10.8)
- [ring](https://crates.io/crates/ring) (0.17.8)

<!-- bench-table
rows: case
groups: sha256
cases: rust-crypto ring
ratio: default
-->
<!-- /bench-table -->

## Blake2

Comparison between:
- [rust-crypto](https://crates.io/crates/blake2) (0.10.6)
- [blake2-rfc](https://crates.io/crates/blake2-rfc) (0.2.18)

<!-- bench-table
rows: case
groups: blake2-256 blake2-512
cases: rust-crypto blake2-rfc
ratio: default
-->
<!-- /bench-table -->

## Blake3

Comparison between:
- [blake3](https://crates.io/crates/blake3) (1.5.1)

<!-- bench-table
rows: case
groups: blake3-256 blake3-512
cases: blake3
-->
<!-- /bench-table -->
