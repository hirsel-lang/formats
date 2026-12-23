# hirsel.ai/scan_files

Use `stream(format, max_input, max_output, max_window)` for a sequence of
gzip members or zstd frames. All limits are inclusive byte counts. The
input and output budgets span the whole sequence. Gzip requires 32768
bytes of history. Zstd checks each frame's declared window. Decoding
needs no grants.

Pass each chunk to `decode(mut s, mut out, input, eof)`. The decoder
appends to the spare capacity of `out` and reports the bytes consumed and
produced in that call. Set `eof` only on the final chunk, which may be
empty.

- On `NeedInput`, supply the next chunk.
- On `NeedOutput`, drain the output, make room and pass the unconsumed
  suffix again with the same `eof`, even when the suffix is empty.
- Only `Done` confirms all frame trailers at EOF. Treat all output as
  provisional until then. Empty input and unfinished frames give
  `Truncated`. Any failure or `Done` closes the stream.

## Discovery

`discover(root)` walks a Dir in preorder with bytewise sibling order.
`next(mut d)` returns relative UTF-8 paths of regular files, skips links
and special files, and reports a listing error once before continuing
with siblings. The walk buffers siblings without keeping a directory
handle at each depth. The tree can change during a walk.

`open_regular(parent, name)` pins one direct child for reading. Supply its
parent Dir and a single name. A link substituted since discovery is
refused. The caller owns the returned file and can use `std.file.close`
to observe close errors.

`replay(take entries)` consumes a recording of the entries and errors from
`std.dir.next` in walk order. It uses the same file selection without
accessing the filesystem.

Run `hirsel test packages/scan_files --all --frozen` for the stream and
recorded laws. From the workspace root, `hirsel run tools/scan_walk --frozen`
also checks live links, replacement at open time and replay after deleting
the temporary tree.
