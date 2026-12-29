# Raw LZ4 blocks

Pure Hirsel, no foreign code. Blocks carry no length or checksum: keep both
sizes beside them.

| Call | Use |
| --- | --- |
| `compress_default`, `compress_default_to` | Fast encoding. |
| `compress_hc`, `compress_hc_to` | Level 12 encoding. `hc_state` holds its reusable tables. |
| `decompress_safe`, `decompress_safe_to`, `decompress_into` | One block, to a fresh list, a caller-sized buffer, or the end of a list. |
| `stream_encoder`, `stream_encode` | Dependent blocks, each of which may refer to the 64 KiB before it. |
| `decompress_next_to` | The next dependent block, in place behind the output so far. |
| `stream_decoder`, `stream_next`, `stream_decode` | The same with a window of its own, for output that you drain. `stream_next` returns a view, `stream_decode` appends. |

The `_to` calls write into a buffer that you size and reuse. An encoder never
needs more than `compress_bound(n)` bytes.

`stream_encode(s, data, start, out)` encodes `data[start ..]` and finds matches in
`data[.. start]`: keep the last 64 KiB of the stream there, or all of a shorter
one. `decompress_next_to(data, out, start, max_output)` does the same with `out`.

All three encoders emit the bytes that liblz4 1.10.0 emits for
`LZ4_compress_default`, `LZ4_compress_HC` at level 12 and
`LZ4_compress_fast_continue`. The decoder accepts what `LZ4_decompress_safe`
accepts, except that it refuses a match distance of zero. `decompress_into`
restores the list when it refuses. A stream that refuses a block stays closed
until `stream_reset`.
