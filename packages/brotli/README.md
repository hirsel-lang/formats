# Brotli

Pure-Hirsel RFC 7932 Brotli codec with whole-buffer and resumable streaming APIs.

| Call | Use |
| --- | --- |
| `decode` | Decode one complete stream into `out`, bounded by `max_output`. |
| `decoder`, `decode_step`, `decode_step_bounded` | Resumable streaming decoder over caller-sized input slices and output capacity. |

`decode` appends into the caller's buffer and restores its entry length on any error.
Trailing bytes after the end of a stream return `TrailingData(offset)`.
Large-window (RFC-extension) streams return `UnsupportedWindow`.
`decode_step` stops at the end of the stream with exact `consumed` byte count and leaves any trailing bytes untouched.
