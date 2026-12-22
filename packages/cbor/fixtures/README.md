# CBOR fixture provenance and tally

## RFC 8949 Appendix A corpus

`rfc8949/appendix_a.json` is copied mechanically from
`github.com/cbor/test-vectors`, pinned at commit
`aba89b653e484bc8573c22f3ff35641d79dfd8c1` (cloned to `/tmp/ref-cbor-test-vectors`).
`appendix_rows.hirsel` is generated from that JSON and records only the upstream
hex row plus the corpus's independent roundtrip bit.

| Disposition | Rows |
| --- | ---: |
| Decoded by the law | 81 |
| Canonical rows also required to re-encode to identical bytes | 64 |
| Non-canonical rows decoded without identical-encoding requirement | 17 |
| Required to be refused (`f818`, see below) | 1 |
| Skipped | 0 |
| **Total upstream rows** | **82** |

No row is skipped. The corpus keeps RFC 7049's `f818` (simple(24)) row; RFC 8949
section 3.3 makes a two-byte simple value below 32 not well-formed, so the law
requires `Malformed(at: 0)` for it. Rows whose `roundtrip` bit is false are valid non-canonical
or indefinite-length inputs; the law requires acceptance but does not require
byte-identical re-encoding. Canonical indefinite forms do not exist in this
corpus because deterministic encoding always emits definite lengths.

## cbor2 generated differential corpus

`cbor2_rows.hirsel` was produced under `/tmp` with Python cbor2 5.6.5. The
harness generated 63 directed boundary rows and 160 seeded random rows (seed
8949), then removed duplicate encoded forms. Each row records RFC 8949 core
deterministic bytes and an independent structural fingerprint of the cbor2
value. The law checks both the decoded shape and exact output bytes.

| Disposition | Rows |
| --- | ---: |
| Run | 217 |
| Skipped | 0 |
| **Total generated unique rows** | **217** |

Map keys in the harness are sorted by bytewise lexicographic encoded bytes,
not cbor2's `canonical=True` length-first ordering. cbor2 5.6.5 also emits
`fa477fe000` for the exact half value 65504.0, while RFC 8949 preferred
serialization and its own Appendix A row require `f97bff`; the harness applies
the RFC exact-roundtrip narrowing rule for floats instead of copying that
divergence. These are harness oracle rulings, not skipped rows.

## fxamacker/cbor well-formedness rows

`malformed_inputs_have_typed_errors` holds all 100 rows of `invalidCBORUnmarshalTestCases`
and the inputs of `TestLengthOverflowsInt`, `TestOutOfMem1` and `TestOutOfMem2` from
`decode_test.go` at `6cb148d7b87687034ea9381ef6af3d67effd299b`. Each row must return this
package's error of the same class with every size limit at 2^64-1, so a declared length up to
that size must not wrap or allocate. Three rows repeat a map key before the upstream defect
(`a2000000`, `bf01020102`, `bf000000ff`). The package reads keys first and returns
`DuplicateKey` for them. The other tests of that file cover Go struct decoding, decoder
options and diagnostic notation, which the package does not have.

`rfc8949_two_byte_simple_values_below_32_are_not_well_formed` and
`text_string_chunks_must_each_be_valid_utf8` restate rows of `decode_test.go`
(`f800`, `f801`, `f818`, `f81f`; `7f62e6b061b4ff` and the invalid second chunk)
from `fxamacker/cbor` at `6cb148d7b87687034ea9381ef6af3d67effd299b` with this
package's strict answers, plus their valid neighbours (`f0`, `f7`, `f820`, `f8ff`,
the same chunks as a byte string, and valid indefinite text).
