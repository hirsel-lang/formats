# Dotenv

Pure zero-authority `.env` parser, variable expander, and deterministic
formatter operating solely on `String` and `Bytes`.

## Parsing

`dotenv.parse(text)` and `dotenv.parse_bytes(bytes)` return a `List[Entry]`
preserving source order, quote style, `export` flag, and 1-based physical line
numbers. `parse_with` and `parse_bytes_with` accept custom `Limits`
(`byte_limit`, `max_entries`, `max_depth`).

- Leading UTF-8 BOM is stripped.
- LF, CRLF, and bare CR line endings are accepted.
- Optional `export KEY=VALUE` prefix is supported while `export=VALUE` stays
  the literal key `export`.
- Single-quoted (`'...'`) and backtick-quoted (`` `...` ``) strings are
  literal and may span multiple lines.
- Double-quoted (`"..."`) strings may span multiple lines and expand `\n`, `\r`,
  `\t`, `\"`, `\\`, and `\'`. A run of backslashes before a dollar is kept for
  `expand`.
- Inline `#` comments are stripped outside quotes.
- `dotenv.get(entries, key)` and `dotenv.to_map(entries)` apply standard
  last-definition-wins precedence.

## Expansion and formatting

`dotenv.expand(entries, lookup)` performs pure variable interpolation over
`$VAR`, `${VAR}`, `${VAR:-default}`, and `${VAR-default}` in unquoted and
double-quoted entries (leaving single-quoted and backtick-quoted entries
untouched). As in a shell, each pair of backslashes directly before a dollar is
one backslash and an odd one makes the dollar literal: `\$X` is `$X`, and
`\\$X` is a backslash and the value of `X`. Variables resolve against `entries`
first and fall back to `lookup`, with explicit cycle detection
(`Cycle(name)`) and depth/size bounds.

`dotenv.format(entries)`, `dotenv.format_bytes(entries)`, and
`dotenv.format_map(values)` validate keys and deterministically quote values
so `parse(format(entries)?)` round-trips cleanly.
