# INI

Pure zero-authority INI parser, ordered document model, typed accessors, and
deterministic formatter operating solely on `String` and `Bytes`.

## Parsing

`ini.parse(text)` and `ini.parse_bytes(bytes)` return a `Document` preserving
section and key order under `ini.defaults()` limits (`byte_limit`,
`max_sections`, `max_entries`). Use `parse_with` or `parse_bytes_with` for
custom limits.

- Leading UTF-8 BOM is stripped; LF, CRLF, and bare CR line endings are
  accepted.
- Keys before the first `[section]` header belong to the global default
  section `""`.
- Both `key = value` and `key : value` delimiters are supported.
- Both `#` and `;` start full-line and inline comments outside quotes.
- Double-quoted strings expand `\n`, `\r`, `\t`, `\"`, `\'`, `\\`, `\#`, `\;`,
  and `\0`; single-quoted strings are literal.
- Repeated `[section]` headers merge into the existing section at its original
  position; repeated keys within a section update in place.

## Accessors and formatting

- `ini.get(doc, section, key)` returns `Option[View[String]]`.
- `ini.get_bool(doc, section, key)` accepts `true`/`false`, `yes`/`no`,
  `on`/`off`, and `1`/`0` (ASCII case-insensitive), returning `Ok(None)` if
  absent or `Error(InvalidBool)` if malformed.
- `ini.get_int(doc, section, key)` parses signed base-10 64-bit integers with
  optional `+` or `-`, returning `Ok(None)` if absent or `Error(InvalidInt)`
  if malformed or out of range.
- `ini.set`, `ini.remove`, `ini.sections`, `ini.section`, `ini.has_section`,
  and `ini.has_key` inspect and mutate documents. `ini.set` keeps the position of
  an existing key and appends a new one.
- A `Document` holds its sections in a `Map` and each section is a `Map` from key
  to value, so both iterate in file order and finding a key does not scan the others.
- `ini.format(doc)` and `ini.format_bytes(doc)` validate section names and
  keys and emit canonical INI text that round-trips cleanly.
