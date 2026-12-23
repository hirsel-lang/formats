# hirsel.ai/scan

Compile a list of byte strings once and search any number of byte slices.
The package uses only std and needs no grants.

```hirsel
let set = result.unwrap(scan.compile([b"bc", b"abcd", b"ab"], 3, 8))
let hit = result.unwrap(scan.first(set, b"_abcd", 0, 5))
assert(hit == Some(scan.Hit(pattern: 1, start: 1, end: 5)))
let hits = result.unwrap(scan.all(set, b"_abcd", 0, 5, 3))
assert(hits[0].pattern == 1 && hits[1].pattern == 2 && hits[2].pattern == 0)
```

Pattern IDs are zero-based input indices. A hit covers the half-open byte
range `[start, end)` in the input, even when searching from a nonzero offset.
Every operation orders hits by start, then pattern ID. `first` returns the
first such hit without allocation. `all` returns the entire ordered list,
including overlapping occurrences and distinct IDs for identical literals.

`first_where` also takes a function that accepts or refuses a hit, and
returns the first accepted one without allocation. After a refusal it offers
the next pattern at the same start, and the next start only when every
pattern there is refused:

```hirsel
let words = result.unwrap(scan.compile([b"foo", b"foobar"], 2, 9))
let line = b"a foobar"
let word = scan.first_where(
    words,
    line,
    0,
    8,
    scoped fn(hit: scan.Hit) -> bool {
        hit.end == list.len(line) || line[hit.end] == b' '
    },
)
assert(word == Ok(Some(scan.Hit(pattern: 1, start: 2, end: 8))))
```

Each start and pattern is offered at most once, and identical literals only
under their first ID. Accepting everything gives the result of `first`. To
filter hits, prefer it to calling `first` again after each refusal, which
offers one pattern per start and reads long near matches again.

An empty list never matches. Each empty literal matches once at every byte
boundary from `from` through the input length inclusive, even on empty input.
A start past the end yields no matches. To advance past an empty hit, resume
at its start plus one. No encoding or character boundary rules apply.

Limits are inclusive. Compilation checks the pattern count and the sum of
their lengths, counting duplicates separately. Every search checks the
entire suffix length against `max_input_bytes` before matching. If another hit
would exceed `max_hits`, `all` returns `Error(HitLimit)` with no partial list.

Compilation picks a filter from a small table of how common each byte is in
source text and executables. One literal, or a set whose literals share
bytes at the same offsets, is searched by its rarest byte and the rarest
different one. Two to four literals each get such a pair. Where that would
cost more, and for larger sets, two offsets among the first 16 are tested
for all literals at once. A filter rejects a start only when no literal can
stand there, so input unlike the table costs time and never a hit. Empty
literals disable the filter.

Each start that passes is verified, by comparison for one literal and in a
byte trie for several, which also resolves ties. If near matches make that
cost more than a fixed multiple of the bytes passed, the search reads each
byte once for a stretch in proportion to that cost, then goes back to the
filter. A compiled set knows which literals stand inside a near match that
breaks off, so nothing is read again for them. Every search is therefore
linear in the input, besides a fixed amount for each hit that `first_where`
offers or `all` returns.

`first` stops when no active prefix can improve the result. Resume at the
next record to search successive lines without scanning the suffix once per
literal. `all` adds duplicate IDs and sorts the bounded result by start and
pattern ID when it was not found in that order.

## Streaming records

Create a scanner with `records(policy, limits)`. `Raw` splits on LF and
preserves every other byte, including CR, BOM and NUL. `Text` strips one
UTF-8 BOM at stream offset zero, recognizes LF and CRLF, and rejects NUL
and malformed UTF-8. A lone CR is payload. Empty lines produce records.
Empty input, a BOM alone in text mode, and the position after a final LF
produce no additional record.

`RecordLimits` sets five inclusive limits. `input_bytes` counts all source
bytes. `record_bytes` bounds one payload. The scanner starts with an empty
buffer and grows it as needed, up to the smallest of `scratch_bytes`,
`record_bytes` and `input_bytes`. It reuses that buffer across records
and keeps fixed state for a possible BOM and CR. `output_bytes` bounds
the sum of delivered payload lengths and `records` counts delivered lines, including
empty ones. Terminators and a stripped BOM only count toward input.

1. Pass any chunk to `feed(mut s, chunk)`. `NeedInput` consumes it all.
   On `Line(used, row)`, read the payload with `record_bytes(s)` and pass
   the suffix beginning at `used` to the next call.
2. After feeding all bytes, call `finish(mut s, Ok(()))` if the source
   completed successfully. Pass `Error(())` on cancellation or upstream
   failure, including a failed trailer check. A successful finish returns
   `Some(row)` for a final unterminated line or `None` at a boundary.
3. Treat every match as provisional until finish succeeds. Any failure
   seals the scanner, as does a successful finish. Dropping the scanner
   early discards the search.

Each `Record` spans `[start, end)` in the original stream. Its byte view is
valid until the next call to feed or finish. Pass the view to `first` or
`all` and add `row.start` to both ends of a hit for stream offsets.

## Searching records

Use `feed_first(mut s, set, chunk)` to return only matching lines. `None`
consumes the chunk. For `Some((used, row, hit))`, read `record_bytes(s)`
and feed the suffix starting at `used`. The hit is relative to that payload.
`finish_first(mut s, set, upstream)` checks the source and returns
`Some((row, hit))` for a matching final unterminated line. Either API can
continue a scanner started by the other. The call completing a line decides
whether to filter it.

Only delivered lines consume `records` and `output_bytes`. Every line must
fit both payload and scratch limits and pass the policy checks. A set with
an empty literal matches even empty lines. An empty set still validates
the stream. A set containing LF, or CR in text mode, searches individual
payloads. Other sets can search across the chunk in one pass. The scanner
borrows skipped lines and stores split lines and delivered payloads in its
reusable buffer.
