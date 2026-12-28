# Brotli

Pure-Hirsel RFC 7932 Brotli codec with whole-buffer and resumable streaming APIs.

| Call | Use |
| --- | --- |
| `decode` | Decode one complete stream into `out`, bounded by `max_output`. |
| `decoder`, `decode_step`, `decode_step_bounded` | Resumable streaming decoder over caller-sized input slices and output capacity. |
| `checked_quality`, `quality_value` | Validate a compression quality in `0..=9` (`None()` for `10..=255`; Zopfli qualities 10 and 11 are not supported). |
| `encode` | Encode one complete stream (`lgwin = 22`, generic mode) directly into `out`. |
| `encoder`, `encode_step`, `flush_step`, `finish_step` | Resumable streaming encoder with byte-aligned sync flushes over caller-sized input slices and output capacity. |

`decode` and `encode` append directly into the caller's buffer (reusing its preallocated capacity without extra output copies).
On any decode error, `decode` restores `out` to its entry length.
Trailing bytes after the end of a stream return `TrailingData(offset)`.
Large-window (RFC-extension) streams return `UnsupportedWindow`.
`decode_step` stops at the end of the stream with exact `consumed` byte count and leaves any trailing bytes untouched.

Static dictionary and encoder design follow RFC 7932 and Google's MIT-licensed reference implementation (`google/brotli`).
