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
`next(mut d)` returns a directory or regular file as a `std.dir.Entry`
with a relative UTF-8 name. It omits links and special files. Call
`skip(mut d)` immediately after a directory to exclude its entire subtree
before opening its listing. A listing error is reported once, and the next
call continues with siblings. The walk buffers siblings without keeping
directory handles at each depth.

`replay(take entries)` consumes the entries and errors from `std.dir.next`
in walk order. Skipping a directory also suppresses its recorded listing
error. A sibling with the same name prefix remains visible.

`open_regular(root, path)` pins each parent in turn and opens a regular
leaf for reading. A link substituted at any depth is refused. The caller
owns the returned file and can use `std.file.close` to observe close errors.

**Descriptor limit.** `run` is not ready for large nested trees until the
runtime provides `open_regular_at`. Each call to `dir.narrow_component`
retains a descriptor until process exit, even for a previously visited
parent. For files under `a/b/c/`, that costs three descriptors per file,
in addition to the temporary descriptor for the leaf. With one worker,
standard input, output and error, one root Dir and a 1,024-descriptor
limit, **339 files succeed and file 340 fails**. Opening leaf number
`n` needs `4 + 3 × n + 1` descriptors. The three parents of file 340
alone bring the total to 1,024. Other open descriptors and concurrent
reads can cause earlier failures. `open_files` limits regular files only.

## Parallel literal search

`run(root, tasks, cores, set, limits, descend, emit)` searches raw file
bytes. Compile patterns in priority order with your pattern count and byte
limits, then share the compiled set across workers and repeated scans.

```hirsel
let set = shared.new(result.unwrap(scan.compile([b"aba", b"bab"], 2, 6)))
```

Each worker reads
chunks up to `chunk_bytes`, buffers at most `input_bytes` of file content,
closes the file and applies `scan.all` with the per-file `hits` limit.
Hits use zero-based pattern indices and half-open byte offsets. Duplicate
patterns, empty patterns and overlaps follow the [scan contract](../scan/).
Compressed streams above are an independent opt-in operation.

`descend(path)` decides whether to list a directory. `emit(path, outcome)`
receives every file result and listing refusal in walk order. A successful
file may have no hits. Errors distinguish listing, file I/O and search
failures. An error replaces the entire file's result. Returning false
stops delivery, cancels and joins outstanding workers, and returns
`Ok(Stopped)`. `Ok(Complete)` means the walk ended, including any refusals
already delivered. A driver refusal or failed worker returns `Error`.

At most the smaller of `workers` and `open_files` files run concurrently.
Each task reserves `worker_bytes` for its path, buffers and result.
Whenever a task finishes, its worker slot can start the next file even if
an earlier file is still running. If a spawn lacks a core or reservation,
the driver waits for a running task to finish before retrying. It delivers
all earlier files before a directory decision or listing error.

`queued_bytes` is the logical budget for pending paths and outcomes.
Each slot reserves the String and Outcome headers plus the charge-v1
sequence charges for its path bytes and the maximum hit list. The driver
holds this reservation until delivery, even for an early result. If the
next file cannot fit, admission waits for ordered delivery to free space.
The oldest file already has room to finish. A slot too large even alone
gives `QueueLimit`. Task reservations, the shared pattern
table, traversal state and scheduler bookkeeping are separate. Worker
count, open file count, chunk size and worker byte budget must be positive.

## Simulation

`simulate(take entries, files, set, limits, descend, emit)` uses the
same discovery decisions, queue reservations and literal search without
filesystem or task grants. Map each path to a `Recording` of byte chunks,
an optional final I/O error and a completion rank. A missing file gives
`Read(NotFound)`. The running file with the smallest rank finishes
next. Ties follow walk order. Replay models file results and scheduling, not host task
allocation failures. The report records the finish reason, peak reserved
file slots and bytes, out-of-order completions and remaining slots
discarded at consumer stop. Discarded slots include completed results
still waiting for delivery.

Run `hirsel test packages/scan_files --all --frozen` for the stream and
recorded laws. From the workspace root, `hirsel run tools/scan_walk --frozen`
also checks live skips, links at multiple depths, ordered parallel hits,
core refunds on stop and replay after deleting the temporary tree.

## Custom file readers

`run_with` and `simulate_with` share the scheduler with literal search.
A reader returns `FileOutcome[E]`, either a list of hits or a
`FileFailure[E]` distinguishing listing, read and search errors. Use a
fixed-size search error and return a list whose capacity fits `hits` so
the queued result fits its reservation.

`run_with` calls `prepare()` for each spawn attempt, including retries.
The worker receives the root, path, prepared input and limits. It owns
opening the file, enforcing read and hit budgets, and checking completion.
`simulate_with` gives the replay reader a recorded file when it completes.
Missing paths produce `Read(NotFound)` without calling that reader.
