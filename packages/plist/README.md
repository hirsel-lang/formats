# Apple property lists

`plist.decode(input, plist.defaults())` recognizes the eight-byte
`bplist00` header and otherwise reads XML. `decode_binary` and `decode_xml`
select a format explicitly. `encode_binary` and `encode_xml` return bytes.
Both writers sort dictionary keys. Duplicate keys are errors.

`Integer` covers signed 64-bit values. Larger nonnegative integers decode
as `Unsigned` through the 64-bit unsigned maximum. Binary dates store
floating-point seconds from 2001-01-01 UTC and convert to `std.time.Timestamp`
at nanosecond resolution, subject to binary64 rounding. XML dates use RFC 3339.
XML serialization refuses nonfinite reals and `Uid` values. UIDs are native
to binary keyed archives. A dictionary with a CF$UID key stays a dictionary.

The defaults allow 1 MiB of input, 65,536 objects including dictionary keys,
and depth 96 with the root at zero. The hard depth ceiling is 128.
Binary decoding also charges repeated references for each expanded object
and the wire bytes of each expanded string or data value. It checks offset
and reference widths, object boundaries and cycles on the active path.
XML uses the [XML reader](../xml/) with its default step and name limits.
The UTF-8 prolog may hold the Apple plist 1.0 DOCTYPE with either of its public
names, `-//Apple//DTD PLIST 1.0//EN` or the older
`-//Apple Computer//DTD PLIST 1.0//EN`. Any other DOCTYPE is refused.
External resources are never loaded.
