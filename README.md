# Hirsel formats

Public Hirsel format packages. Each member is its own registry package.

| Package | Purpose |
| --- | --- |
| [hirsel.ai/cbor](packages/cbor/) | CBOR (RFC 8949) values, bounded decoding and deterministic encoding |
| [hirsel.ai/csv](packages/csv/) | Strict RFC 4180 CSV: a resumable zero-copy record reader and a quoting writer |

Use the [Hirsel v0.4.2-pre release](https://github.com/hirsel-lang/hirsel/releases/tag/v0.4.2-pre).
Members depend only on toolchain `std@1` and request no authority.

## CBOR API

`cbor.Value` covers the complete RFC 8949 data model: unsigned and negative
integers over the full encoded 64-bit magnitude range, byte and text strings,
arrays, maps, tags, simple values, and half, single and double floats. Text is
UTF-8 validated. Unknown tags remain `Tag(number, value)` and are never
interpreted implicitly. `tag0_text`, `tag1_epoch`, `tag2_positive_bignum`,
`tag3_negative_bignum` and `tag24_encoded` are explicit typed accessors.

`decode` requires exactly one item; `decode_prefix` returns the end offset for
framing protocols. Both accept definite and indefinite lengths. `Limits`
bounds input bytes, nesting depth, decoded item count and concatenated string
bytes. Truncation, reserved additional information, invalid breaks, malformed
indefinite strings, bad UTF-8, duplicate encoded map keys and limit refusals
are typed errors. Duplicate keys are compared by their encoded bytes, the
strict-decoder choice in RFC 8949 section 5.6.

`encode` implements RFC 8949 core deterministic encoding: shortest integer
and length forms, definite lengths, bytewise lexicographic map-key order and
preferred float serialization. `well_formed` is the strict validity predicate
exposed for framing and validation callers.

The private WebAuthn decoder in hirsel's auth package overlaps this package.
That decoder is intentionally unchanged in this first formats lane; a later
pin can deduplicate it onto `hirsel.ai/cbor`.

## Verification

```sh
hirsel test packages/cbor --locked --rerun --test-timeout 300
hirsel laws check packages/cbor --locked
hirsel test packages/csv --locked --rerun --test-timeout 300
hirsel laws check packages/csv --locked
tools/check-packed
```

The laws run every RFC 8949 Appendix A row from the pinned
`cbor/test-vectors` corpus, a 217-row cbor2 differential corpus with
structural fingerprints, and targeted bounds, malformed-input, tag,
duplicate-key, map-order and preferred-float cases. `tools/check-packed` packs
the member, runs a downstream example with zero host grants and checks the
recorded `hirsel audit --json` authority card: the package verdict must remain
`pure` and every reached export must have empty authority.

See [CBOR fixture provenance and tallies](packages/cbor/fixtures/README.md),
[CSV fixture provenance](packages/csv/fixtures/README.md),
[third-party notices](NOTICES.md), and the [manual/timer/tag-only workflow](.github/workflows/laws.yml).

## Releases

Each member releases on its own version. The manual
[publish workflow](.github/workflows/publish.yml) publishes one named member;
bump that member's `version` whenever its packed content changes, because a
published version is never replaced.
