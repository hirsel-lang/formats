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
Both operations order hits by start, then pattern ID. `first` returns the
first such hit without allocation. `all` returns the entire ordered list,
including overlapping occurrences and distinct IDs for identical literals.

An empty list never matches. Each empty literal matches once at every byte
boundary from `from` through the input length inclusive, even on empty input.
A start past the end yields no matches. To advance past an empty hit, resume
at its start plus one. No encoding or character boundary rules apply.

Limits are inclusive. Compilation checks the pattern count and the sum of
their lengths, counting duplicates separately. Both searches check the
entire suffix length against `max_input_bytes` before matching. If another hit
would exceed `max_hits`, `all` returns `Error(HitLimit)` with no partial list.

For several literals, compilation builds a byte trie with failure links.
The search follows shared prefixes once, then resumes at the longest viable
suffix on a mismatch. At the root, a block filter checks possible starts
using the first two bytes. A one-byte literal permits any successor, and
the last byte is checked separately. Neither filtering nor suffix traversal
discards a possible earlier start.

`first` scans in linear time for a set of two or more literals. It stops
when no active prefix can improve the result. Resume at the next record
boundary to search successive lines without scanning the suffix once per
literal. `all` follows terminal suffixes and duplicate IDs, then sorts the
bounded result by start and pattern ID.
