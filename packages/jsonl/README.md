# JSON Lines

Use `jsonl.decode(input, jsonl.defaults())` for a byte buffer or pass arbitrary
byte chunks to `jsonl.feed(mut decoder, chunk, mut values)` and call
`jsonl.finish(mut decoder, mut values)` once at EOF. Create the decoder with
`jsonl.decoder(options)`. Drain the output list between chunks as needed.
A failure closes the decoder and leaves previously completed records available.

LF and CRLF delimit records. A final unterminated record is valid. Bare CR
is an error. Empty or space/tab-only records fail unless `skip_blank` is true.
Errors count physical lines starting at one, including skipped lines.
`line_bytes` excludes delimiters and defaults to 1 MiB. `depth` counts nested
arrays and objects up to the JSON parser ceiling of 128. Zero permits scalars.

`jsonl.write(mut out, value, options, line)` appends a single compact record
and LF to a byte buffer. `jsonl.encode(values, options)` writes a list.
Values use [json_value](../json_value/) and preserve numeric spelling.

## Laws

`suite.hirsel` reads the [JSONTestSuite](../json_value/fixtures/json_test_suite/README.md) inputs
as records at every chunk split. From the repository root:

```sh
hirsel test packages/jsonl --all --grant Fs --fixture suite=packages/json_value/fixtures/json_test_suite
```
