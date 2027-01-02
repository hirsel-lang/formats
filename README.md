# Hirsel formats

Public Hirsel format packages. Each member is its own package.
`scan`, `scan_files` and `scan_regex` are not published to the registry.

| Package | Purpose |
| --- | --- |
| [hirsel.ai/brotli](packages/brotli/) | Pure-Hirsel RFC 7932 Brotli codec with whole-buffer and streaming APIs |
| [hirsel.ai/cbor](packages/cbor/) | CBOR (RFC 8949) values, bounded decoding and deterministic encoding |
| [hirsel.ai/csv](packages/csv/) | Strict RFC 4180 CSV: a table reader whose cells are views, a resumable zero-copy record reader, a flat column reader, and quoting writers |
| [hirsel.ai/dotenv](packages/dotenv/) | Pure `.env` parser, variable expander with cycle detection and deterministic formatter |
| [hirsel.ai/fasta](packages/fasta/) | Bounded streaming FASTA reader and wrapped sequence writer |
| [hirsel.ai/ids](packages/ids/) | RFC 9562 UUID v4 and v7, monotonic ULID and Crockford Base32 |
| [hirsel.ai/ini](packages/ini/) | Pure INI parser, ordered document model, typed accessors and deterministic formatter |
| [hirsel.ai/json_value](packages/json_value/) | Owned JSON values with preserved number spellings and deterministic rendering |
| [hirsel.ai/jsonl](packages/jsonl/) | Streaming JSON Lines with physical line numbers and bounded records |
| [hirsel.ai/lz4](packages/lz4/) | Raw LZ4 blocks and dependent block streams in pure Hirsel, byte for byte as liblz4 emits them |
| [hirsel.ai/plist](packages/plist/) | Apple XML and binary property lists |
| [hirsel.ai/rrule](packages/rrule/) | Bounded RFC 5545 all-day recurrence sets with weekday filters and exceptions |
| [hirsel.ai/scan](packages/scan/) | Bounded literal search over bytes with leftmost-first and overlapping matches |
| [hirsel.ai/scan_files](packages/scan_files/) | Bounded gzip, zstd and LZ4 block streams, ordered parallel file scans and replay |
| [hirsel.ai/scan_regex](packages/scan_regex/) | Bounded regular expression search over records, streams and files |
| [hirsel.ai/schema_codegen](packages/schema_codegen/) | Hirsel declaration and `desk@1` token generator from `std.codec.Schema` descriptions |
| [hirsel.ai/snappy](packages/snappy/) | Bounded raw Snappy block decoder |
| [hirsel.ai/toml](packages/toml/) | TOML 1.0 parser and writer |
| [hirsel.ai/tz](packages/tz/) | IANA time zone data, TZif parsing and instant/local-time conversion |
| [hirsel.ai/xml](packages/xml/) | Streaming and tree XML 1.0 parser and UTF-8 serializer |
| [hirsel.ai/yaml](packages/yaml/) | YAML 1.2 Core Schema reader and block-style writer |

Each package declares its minimum Hirsel version in `hirsel.hdata`.
JSON Lines uses json_value and plist uses xml. The optional time zone file loader takes
an explicit directory capability. See the [time zone package](packages/tz/).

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

## Verification

```sh
for package in packages/*; do
  hirsel test "$package" --all --frozen --rerun --test-timeout 300 || exit
  hirsel audit "$package" --frozen || exit
done
```

The CBOR laws run every RFC 8949 Appendix A row from the pinned
`cbor/test-vectors` corpus, a 217-row cbor2 differential corpus with
structural fingerprints, and targeted bounds, malformed-input, tag,
duplicate-key, map-order and preferred-float cases. CI packs CBOR, dotenv,
FASTA, ids, ini, JSON Lines, plist and schema_codegen and builds
`examples/consumer` against the archives with zero host grants, using the
shared consumer check from `hirsel-lang/testing`. `hirsel audit` fails if any
of them reaches authority beyond its empty ceiling, and the check tool applies
each export's authority policy.

See [CBOR fixture provenance and tallies](packages/cbor/fixtures/README.md),
[CSV fixture provenance](packages/csv/fixtures/README.md),
[third-party notices](NOTICES.md), and the [package law workflow](.github/workflows/laws.yml).

## Releases

Each member releases on its own version. The manual
[publish workflow](.github/workflows/publish.yml) publishes one named member,
except `scan`, `scan_files` and `scan_regex`, which are not published;
bump that member's `version` whenever its packed content changes, because a
published version is never replaced.
