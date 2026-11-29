# CBOR fixture provenance and tally

## RFC 8949 Appendix A corpus

`rfc8949/appendix_a.json` is copied mechanically from
`github.com/cbor/test-vectors`, pinned at commit
`aba89b653e484bc8573c22f3ff35641d79dfd8c1` (cloned to `/tmp/ref-cbor-test-vectors`).
`appendix_rows.hirsel` is generated from that JSON and records only the upstream
hex row plus the corpus's independent roundtrip bit.

| Disposition | Rows |
| --- | ---: |
| Decoded by the law | 82 |
| Canonical rows also required to re-encode to identical bytes | 65 |
| Non-canonical rows decoded without identical-encoding requirement | 17 |
| Skipped | 0 |
| **Total upstream rows** | **82** |

No row is skipped. Rows whose `roundtrip` bit is false are valid non-canonical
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
