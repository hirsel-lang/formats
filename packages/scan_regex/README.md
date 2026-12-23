# hirsel.ai/scan_regex

Search one complete record at a time. Each matching line contributes its
first match, including a zero-width match. A match cannot cross a record
boundary. All spans are half-open byte offsets.

The release examples linked about 2.56 MB for records and 2.67 MB for files.
The regex engine accounts for most of the record example. Literal-only
`scan` and `scan_files` programs link zero bytes of regex.

Compile once and share the pattern across streams and workers.

```hirsel
let pattern: scan_regex.Pattern = Unicode(shared.new(result.unwrap(regex.new("[0-9]+"))))
let limits = scan_regex.Limits(
    policy: Text,
    records: scan.RecordLimits(
        input_bytes: 1048576,
        record_bytes: 4096,
        scratch_bytes: 4096,
        output_bytes: 65536,
        records: 100,
    ),
    cache_bytes: 65536,
)
let mut s = result.unwrap(scan_regex.records(pattern, limits))
assert(scan_regex.feed_first(mut s, b"ab12") == Ok(None))
assert(scan_regex.finish_first(mut s, Ok(())) ==
    Ok(Some((scan.Record(start: 0, end: 4), regex.Match(start: 2, end: 4)))))
```

`Unicode` uses `regex.find_bytes`. Use `Binary` with a shared
`regex.ByteRegex` for `regex.byte_find`. Each stream owns one search
cache. `CacheLimit` refuses a budget below the minimum Unicode cache
or the fixed byte cache size before allocation.

## Streaming

Use the [record policy and limits](../scan/) independently of the pattern.
`Raw` splits on LF. `Text` checks UTF-8, rejects NUL, strips one initial
BOM and recognizes CRLF. Only matching lines consume `records` and
`output_bytes`. Every line must fit the input, payload and scratch limits.

- Feed chunks to `feed_first(mut s, chunk)`. `None` consumes the chunk.
  `Some((used, row, hit))` consumes a prefix. Read `record_bytes(s)`
  before the next call, then feed the suffix starting at `used`.
  Both `feed_first` and `finish_first` return `regex.Match` offsets relative
  to the record. Add `row.start` for absolute stream positions.
- Call `finish_first(mut s, upstream)` even at a line boundary. Success
  commits earlier matches and may deliver one unterminated matching line.
  Pass `Error(())` after cancellation or a failed source check, including
  a failed compressed trailer. Any error or finish seals the stream.
- A chunk boundary never ends a match. With a four-byte record limit,
  `a+` on `aaaa` waits for a terminator or EOF. A fifth `a` gives
  `Record(RecordLimit)` without delivering a shortened match.

## Files and replay

`run` uses [scan_files](../scan_files/) discovery, no-follow opening,
rolling admission, reservations, walk order and cancellation. The same
nested-directory descriptor limitation applies. Workers read raw files
in chunks. Each worker needs space for its chunk, pattern cache, record
scratch, path and hits. The smaller of the two input limits applies per
file. Each hit has pattern index zero and absolute file offsets.
`Search(HitLimit)` means the file exceeded `files.hits`. Its result is
incomplete. Never interpret this as “no match”. Any file error replaces
the entire result. Returning false from `emit` stops delivery and joins workers.

`simulate` takes walk entries and a map of recorded chunks, read errors and
completion ranks. It needs no live filesystem. Only `run` takes `Dir`,
`Tasks` and `Cores`. Allow those capabilities on the package dependency
in the manifest. Record-only programs need none of them at runtime.
