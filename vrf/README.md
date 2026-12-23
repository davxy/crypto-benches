# VRFs Benches

Comparison between:

- [ark-vrf](https://crates.io/crates/ark-vrf) (0.7.0)
- [schnorrkel](https://crates.io/crates/schnorrkel) (0.11.5)

<!-- bench-info -->

Measured on 2026-12-23 at commit 5f0d292 with rustc 1.98.1 on AMD Ryzen
Threadripper 3970X 32-Core Processor. Features: serial `full,asm`, parallel
`full,parallel,asm`.

<!-- /bench-info -->

The bench profile builds the crate in one codegen unit. With the default
partitioning a result depends on the other code in the same bench binary.

[results.json](results.json) has the confidence interval of each result.
[bench_report.py](../scripts/bench_report.py) writes that file and the tables.

## Single VRF

A single VRF operation is too small for `parallel` to pay off. The rayon
overhead dominates, and verify costs about four times as much. schnorrkel does
not use these features. Its serial and parallel results show the spread between
two runs of the same code.

<!-- bench-table
rows: case
groups: prove verify
cases: schnorrkel ark-vrf-ed25519 ark-vrf-bandersnatch-sha512-ed ark-vrf-bandersnatch-sha512-ws ark-vrf-bandersnatch-blake2-ed
ratio: serial
-->

| Implementation | Prove serial | vs fastest | Verify serial | vs fastest | Prove parallel | Verify parallel |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `schnorrkel` | 88.8 µs | 1.00× | 86.0 µs | 1.00× | 95.2 µs | 84.1 µs |
| `ark-vrf-ed25519` | 113 µs | 1.27× | 102 µs | 1.19× | 103 µs | 420 µs |
| `ark-vrf-bandersnatch-sha512-ed` | 120 µs | 1.35× | 110 µs | 1.28× | 125 µs | 446 µs |
| `ark-vrf-bandersnatch-blake2-ed` | 150 µs | 1.69× | 138 µs | 1.61× | 145 µs | 478 µs |
| `ark-vrf-bandersnatch-sha512-ws` | 156 µs | 1.75× | 138 µs | 1.61× | 167 µs | 485 µs |

<!-- /bench-table -->

## Ring VRF

ark-vrf with the Bandersnatch suites in twisted Edwards (`ed`) and short
Weierstrass (`ws`) form. The ring size is 1023 and the domain size is 2048.

`parallel` gives a large gain on the key and proof construction. It still
costs time on the small operations.

<!-- bench-table
rows: group
groups: make-prover-key make-prover prove make-verifier-key make-verifier make-verifier-and-context verify
cases: ark-vrf-bandersnatch-ed ark-vrf-bandersnatch-ws
-->

| Operation | ed serial | ed parallel | ws serial | ws parallel |
| --- | ---: | ---: | ---: | ---: |
| Make prover key | 106 ms | 29.5 ms | 129 ms | 50.1 ms |
| Make prover | 109 ms | 30.5 ms | 125 ms | 51.7 ms |
| Prove | 374 ms | 122 ms | 372 ms | 123 ms |
| Make verifier key | 108 ms | 29.7 ms | 132 ms | 50.4 ms |
| Make verifier | 251 µs | 241 µs | 240 µs | 241 µs |
| Make verifier and context | 3.97 ms | 6.46 ms | 3.98 ms | 6.50 ms |
| Verify | 2.99 ms | 4.24 ms | 3.13 ms | 4.38 ms |

<!-- /bench-table -->

`Make verifier and context` also builds the ring context.

Deserialization of the ring setup, for the `ed` suite only:

<!-- bench-table
rows: group
groups: deserialize-params
cases: ark-vrf-bandersnatch-ed-uncompressed ark-vrf-bandersnatch-ed-compressed
-->

| Operation | uncompressed serial | uncompressed parallel | compressed serial | compressed parallel |
| --- | ---: | ---: | ---: | ---: |
| Deserialize params | 5.10 ms | 7.22 ms | 147 ms | 188 ms |

<!-- /bench-table -->
