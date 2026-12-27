# Raw LZ4 blocks

Pure Hirsel, no foreign code. Blocks carry no length or checksum: keep both
sizes beside them.

| Call | Use |
| --- | --- |
| `compress_default`, `compress_default_to` | Fast encoding. |
| `compress_hc`, `compress_hc_to` | Level 12 encoding. `hc_state` holds its reusable tables. |
| `decompress_safe`, `decompress_safe_to`, `decompress_into` | One block, to a fresh list, a caller-sized buffer, or the end of a list. |
| `stream_encoder`, `stream_encode` | Dependent blocks, each of which may refer to the 64 KiB before it. |
| `stream_decoder`, `stream_next`, `stream_decode` | The inverse. `stream_next` returns a view, `stream_decode` appends. |

The `_to` calls write into a buffer that you size and reuse. An encoder never
needs more than `compress_bound(n)` bytes.

All three encoders emit the bytes that liblz4 1.10.0 emits for
`LZ4_compress_default`, `LZ4_compress_HC` at level 12 and
`LZ4_compress_fast_continue`. The decoder accepts what `LZ4_decompress_safe`
accepts, except that it refuses a match distance of zero. `decompress_into`
restores the list when it refuses. A stream that refuses a block stays closed
until `stream_reset`.
