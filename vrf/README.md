# VRFs Benches

Comparison between:

- [ark-vrf](https://crates.io/crates/ark-vrf) (0.7.0)
- [schnorrkel](https://crates.io/crates/schnorrkel) (0.11.5)

The bench profile builds the crate in one codegen unit. With the default
partitioning a result depends on the other code in the same bench binary.

Serial results use the `full` and `asm` features. Parallel results add
`parallel`.

A single VRF operation is too small for `parallel` to pay off. The rayon
overhead dominates, and verify costs about four times as much. schnorrkel does
not use these features. Its two rows show the spread between the two runs.

## VRF Prove

**Serial**
```
prove/schnorrkel                       time:   [88.413 µs 88.835 µs 89.353 µs]
prove/ark-vrf-ed25519                  time:   [111.96 µs 112.89 µs 113.65 µs]
prove/ark-vrf-bandersnatch-sha512-ed   time:   [119.79 µs 119.83 µs 119.88 µs]
prove/ark-vrf-bandersnatch-blake2-ed   time:   [148.30 µs 150.34 µs 152.54 µs]
prove/ark-vrf-bandersnatch-sha512-ws   time:   [155.35 µs 155.58 µs 155.87 µs]
```

**Parallel**
```
prove/schnorrkel                       time:   [93.913 µs 95.226 µs 96.590 µs]
prove/ark-vrf-ed25519                  time:   [103.33 µs 103.39 µs 103.47 µs]
prove/ark-vrf-bandersnatch-sha512-ed   time:   [123.25 µs 124.73 µs 126.43 µs]
prove/ark-vrf-bandersnatch-blake2-ed   time:   [144.70 µs 144.81 µs 144.94 µs]
prove/ark-vrf-bandersnatch-sha512-ws   time:   [164.79 µs 166.96 µs 169.07 µs]
```

## VRF Verify

**Serial**
```
verify/schnorrkel                       time:   [84.836 µs 86.000 µs 86.967 µs]
verify/ark-vrf-ed25519                  time:   [101.89 µs 101.92 µs 101.95 µs]
verify/ark-vrf-bandersnatch-sha512-ed   time:   [110.39 µs 110.44 µs 110.49 µs]
verify/ark-vrf-bandersnatch-blake2-ed   time:   [136.52 µs 138.06 µs 139.97 µs]
verify/ark-vrf-bandersnatch-sha512-ws   time:   [137.57 µs 138.20 µs 139.29 µs]
```

**Parallel**
```
verify/schnorrkel                       time:   [82.868 µs 84.100 µs 85.179 µs]
verify/ark-vrf-ed25519                  time:   [415.28 µs 419.72 µs 424.17 µs]
verify/ark-vrf-bandersnatch-sha512-ed   time:   [441.64 µs 446.26 µs 450.67 µs]
verify/ark-vrf-bandersnatch-blake2-ed   time:   [472.49 µs 477.72 µs 483.15 µs]
verify/ark-vrf-bandersnatch-sha512-ws   time:   [479.03 µs 484.81 µs 490.44 µs]
```

# Ring-VRFs Benches (ring size: 1023; domain size: 2048)

- [ark-vrf](https://crates.io/crates/ark-vrf) (0.7.0)

Serial results use the `full` and `asm` features. Parallel results add
`parallel`.

`parallel` gives a large gain on the key and proof construction. It still
costs time on the small operations.

## Params Deserialization

**Serial**
```
deserialize-params/ark-vrf-bandersnatch-ed-uncompressed   time:   [5.0501 ms 5.1017 ms 5.1524 ms]
deserialize-params/ark-vrf-bandersnatch-ed-compressed     time:   [146.07 ms 147.30 ms 148.61 ms]
```

**Parallel**
```
deserialize-params/ark-vrf-bandersnatch-ed-uncompressed   time:   [7.1707 ms 7.2218 ms 7.2723 ms]
deserialize-params/ark-vrf-bandersnatch-ed-compressed     time:   [186.86 ms 187.69 ms 188.43 ms]
```

## Prover Key Construction

**Serial**
```
make-prover-key/ark-vrf-bandersnatch-ed   time:   [105.41 ms 106.23 ms 107.13 ms]
make-prover-key/ark-vrf-bandersnatch-ws   time:   [128.19 ms 129.49 ms 130.78 ms]
```

**Parallel**
```
make-prover-key/ark-vrf-bandersnatch-ed   time:   [29.341 ms 29.535 ms 29.724 ms]
make-prover-key/ark-vrf-bandersnatch-ws   time:   [49.829 ms 50.105 ms 50.387 ms]
```

## Prover Construction

**Serial**
```
make-prover/ark-vrf-bandersnatch-ed   time:   [107.71 ms 108.76 ms 109.84 ms]
make-prover/ark-vrf-bandersnatch-ws   time:   [123.97 ms 124.95 ms 126.01 ms]
```

**Parallel**
```
make-prover/ark-vrf-bandersnatch-ed   time:   [30.363 ms 30.524 ms 30.693 ms]
make-prover/ark-vrf-bandersnatch-ws   time:   [51.461 ms 51.710 ms 51.958 ms]
```

## Prove

**Serial**
```
prove/ark-vrf-bandersnatch-ws   time:   [368.92 ms 372.21 ms 375.58 ms]
prove/ark-vrf-bandersnatch-ed   time:   [370.20 ms 373.65 ms 377.14 ms]
```

**Parallel**
```
prove/ark-vrf-bandersnatch-ed   time:   [121.59 ms 122.20 ms 122.83 ms]
prove/ark-vrf-bandersnatch-ws   time:   [122.81 ms 123.36 ms 123.90 ms]
```

## Verifier Key Construction

**Serial**
```
make-verifier-key/ark-vrf-bandersnatch-ed   time:   [106.88 ms 107.96 ms 109.06 ms]
make-verifier-key/ark-vrf-bandersnatch-ws   time:   [130.75 ms 131.89 ms 132.96 ms]
```

**Parallel**
```
make-verifier-key/ark-vrf-bandersnatch-ed   time:   [29.482 ms 29.666 ms 29.846 ms]
make-verifier-key/ark-vrf-bandersnatch-ws   time:   [50.149 ms 50.445 ms 50.758 ms]
```

## Verifier Construction

**Serial**
```
make-verifier/ark-vrf-bandersnatch-ws   time:   [239.59 µs 239.88 µs 240.28 µs]
make-verifier/ark-vrf-bandersnatch-ed   time:   [247.87 µs 251.21 µs 254.48 µs]
```

**Parallel**
```
make-verifier/ark-vrf-bandersnatch-ws   time:   [241.16 µs 241.45 µs 241.97 µs]
make-verifier/ark-vrf-bandersnatch-ed   time:   [241.29 µs 241.49 µs 241.76 µs]
```

## Verifier Construction (ring context included)

**Serial**
```
make-verifier-and-context/ark-vrf-bandersnatch-ed   time:   [3.9343 ms 3.9708 ms 4.0067 ms]
make-verifier-and-context/ark-vrf-bandersnatch-ws   time:   [3.9436 ms 3.9816 ms 4.0179 ms]
```

**Parallel**
```
make-verifier-and-context/ark-vrf-bandersnatch-ed   time:   [6.4192 ms 6.4581 ms 6.4953 ms]
make-verifier-and-context/ark-vrf-bandersnatch-ws   time:   [6.4605 ms 6.4974 ms 6.5361 ms]
```

## Verify

**Serial**
```
verify/ark-vrf-bandersnatch-ed   time:   [2.9587 ms 2.9894 ms 3.0189 ms]
verify/ark-vrf-bandersnatch-ws   time:   [3.0993 ms 3.1327 ms 3.1657 ms]
```

**Parallel**
```
verify/ark-vrf-bandersnatch-ed   time:   [4.2264 ms 4.2389 ms 4.2518 ms]
verify/ark-vrf-bandersnatch-ws   time:   [4.3704 ms 4.3828 ms 4.3950 ms]
```

