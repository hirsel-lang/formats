# hirsel.ai/csv

`hirsel.ai/csv` reads and writes RFC 4180 comma-separated values. The reader copies nothing. It
finds one record at a time in a byte buffer the caller owns and reports each field as a span
of that buffer, so a field is copied only when the caller asks. It can resume, so a file is
read in chunks. A second reader copies: it puts every value of a text in one `Table`, whose cells
are views, and the same scan can fill flat columns the caller owns. The writer appends quoted fields to a
caller-owned String, or whole flat columns to a byte buffer. Reading and writing are strict.
Any input that RFC 4180 does not give a meaning, and on which Go and Python disagree, is an
error with a byte offset, not a guess. A record is a list of fields. Checking the field
count, headers and types is the caller's job.

The package is `hirsel.ai/csv@2`: pure Hirsel, `authority: []`, and it depends on
`std@1` only.

## Usage

`rows` reads a complete text. A table holds all its values in one text, so a cell is a view and
neither a cell nor a row allocates:

```hirsel
let d = csv.Dialect(delimiter: 44, crlf: false)
let t = csv.rows(b"name,qty\nbolt,4\n", d, csv.default_limits())?
for row in 1u64 .. csv.row_count(t) {
    let name = csv.cell(t, row, 0) // View[String] in t
    // csv.column_count(t, row) is the number of cells in this row
}
```

For a text that arrives in chunks, feed a `Reader` and clear the table between chunks. `clear`
drops the complete rows, keeps the record that is still open, and keeps the storage:

```hirsel
let mut r = csv.reader(d, csv.default_limits())
let mut t = csv.table()
loop {
    // chunk = the next bytes, of any length, or break at the end
    csv.feed(mut r, chunk, mut t)?
    // ... use the rows of t
    csv.clear(mut t)
}
csv.finish(mut r, mut t)?
// ... use the last row, if the text had no final line end
```

To read records without copying, scan the buffer with `record`:

```hirsel
let d = csv.Dialect(delimiter: 44, crlf: false)
let mut fields: List[csv.Field] = list.new()
let mut at = 0u64
loop {
    match csv.record(buf, at, d, true, mut fields)? {
        Record(next) => {
            let mut name = string.new()
            csv.field_text(buf, fields[0], mut name)?
            // ...
            at = next
        },
        End => break,
        Need => break, // with eof = false: append input, then retry at `at`
    }
}

let mut out = string.new()
let mut w = csv.writer(d)
csv.field(mut w, mut out, "a,b")
csv.field(mut w, mut out, "c")
csv.end(mut w, mut out) // "\"a,b\",c\n"
```

To fill columns of bytes that you own, feed chunks of any size to the flat reader. `ends` holds the length of
`text` after each field, and `rows` the length of `ends` after each record. `flat_write` writes
the same columns back:

```hirsel
let mut r = csv.flat_reader(44)
let mut text: Bytes = []
let mut ends: List[u64] = []
let mut rows: List[u64] = []
csv.flat_feed(mut r, b"a,\"b\"\"", mut text, mut ends, mut rows)?
csv.flat_feed(mut r, b"c\"\n", mut text, mut ends, mut rows)?
csv.flat_finish(mut r, text, mut ends, mut rows)?
// text is `ab"c`, ends is [1, 4] and rows is [2]
let mut out: Bytes = []
csv.flat_write(d, text, ends, rows, mut out)
```

## Types

```
pub type Dialect: key { delimiter: u8, crlf: bool }
pub type Field: key { span: http1.Span, quoted: bool }
pub type Next: key = Record(u64) | End | Need
pub type Error = Invalid(u64) | NotUtf8(u64)
pub opaque type Writer
pub opaque type FlatReader
pub type Limits: key { max_rows: u64, max_columns: u64, max_field_bytes: u64, max_total_bytes: u64 }
pub type ReadError: key = Parse(Error) | RowLimit(u64) | ColumnLimit(u64) | FieldBytesLimit(u64)
    | TotalBytesLimit(u64) | Finished
pub opaque type Table: key
pub opaque type Reader
```

- `Dialect.delimiter` is one ASCII byte other than `"`, CR and LF, such as `,` `;` `\t` or
  `|`. An invalid delimiter causes Fail. `crlf` chooses the writer's line end. The reader
  accepts LF and CRLF in either mode. Plain CSV is `Dialect(delimiter: 44, crlf: false)`.
- `Field.span` indexes the caller's buffer, using the same `Span` type as `std.http1`. For a
  quoted field the span covers the bytes between the quotes, with each `""` still doubled,
  and `quoted` is true. `field_text` undoubles them.
- `Record(next)` gives the offset just past the record's line end, or the buffer's length
  at the end of the text. `End` means no record starts at `at` and the text is over. `Need`
  means the record that starts at `at` may continue past the buffer.
- `Invalid(i)` is the byte offset of the first byte the grammar refuses. `NotUtf8(i)` is the
  offset, in the buffer, of the first byte that does not start a UTF-8 scalar.
- `flat_feed` and `flat_finish` report `Invalid(i)` for the same byte `record` does, with `i`
  counted from the start of the text. The columns then hold every record that ended before it.
  They never report `NotUtf8`: the bytes in `text` are not checked.
- `Table` rows and columns count from zero, and an empty line is a row with no cells.
  `row_offset(t, row)` is where the row starts in the whole text. `record` at that offset gives
  the span of each cell and whether it was quoted.
- `feed`, `finish` and `rows` check UTF-8 and `Limits`, and their error offsets count from the
  start of the text. The chunk sizes change neither the rows nor the error, except that
  `TotalBytesLimit` refuses the whole chunk that passes the limit. After an error the
  table holds the rows before it, and the reader gives `Finished` from then on.

## Grammar

This is RFC 4180 §2, with the reader's rulings where the RFC is silent.

- A record is fields separated by the delimiter and ended by LF, CRLF or the end of the text.
  The final line end is optional.
- An **unquoted field** is any run of bytes other than the delimiter, `"`, CR and LF. A `"`
  inside it is `Invalid` (Go `ErrBareQuote`). A CR that is not followed by LF is `Invalid`.
- A **quoted field** starts with `"` as its first byte and runs to the next `"` that is not
  doubled. Inside it, every byte stands for itself, including the delimiter, CR, LF and CRLF.
  Only `""` is special. After the closing quote, the next byte must be the delimiter, a line
  end or the end of the text. Anything else is `Invalid` at that byte. An unclosed quote at the
  end of the text is `Invalid` at the opening quote.
- An **empty line** is a record with zero fields. It is not skipped.
- The reader does not strip a byte-order mark, trim space, or treat `#` as a comment. A BOM
  is part of the first field's bytes, so a caller that expects one strips it from the buffer
  first.

Round trip: for any list of records of Strings, writing them and reading the result back
gives the same records. This holds for empty records, empty fields, and fields holding the
delimiter, quotes, CR, LF and CRLF.

## Decisions

- **Spans, not copies; ADAPTED from Goose `csv.each_record`** (Goose
  `stdlib/csv.goose:19-57`), which hands each record's fields to a block as slices of the
  text, leaves quotes doubled, and stops at the first malformed record. Hirsel has no block
  argument for a slice of borrowed views, so the record is a `List[Field]` of spans and the
  caller drives the loop. Goose skips nothing and treats a blank line as one empty field.
  Here it is zero fields, so the writer can tell `""` apart from an empty line. Goose's
  `format_field` (`csv.goose:60-71`) quotes on the same four bytes as this writer (ADOPTED).
- **Spans in the public API.** HTTP keeps `http1.Span` offsets internal for the
  handler-facing `Request`. A CSV record cannot use borrowed views: a record is a list of
  fields, and a view cannot be a collection element. Also, the caller appends
  to the buffer after `Need`, which a live view's frozen anchor would forbid. HTTP handlers
  still see views.
- **Resumable windows; ADAPTED from csv-core** (csv-core 0.1.13 `src/reader.rs`), which is a
  push parser over input chunks with no allocation. csv-core keeps a DFA state between
  chunks. Here the caller of `record` re-offers the same `at`, so no hidden state crosses calls.
  `FlatReader` does keep state, because it is done with a chunk when `flat_feed` returns.
- **Go `encoding/csv` semantics where they are strict** (go 46b62495
  `src/encoding/csv/reader.go:297-460`): a bare quote is an error, a stray byte after a
  closing quote is an error, and so is an unterminated quote. These are ADOPTED. Where Go
  is lenient or lossy, this design REPLACES it, and each case is a deviation the tests list:
  - Go skips empty lines (`reader.go:302-313`). Here an empty line is a zero-field record, as in
    Python `csv.reader`.
  - Go turns CRLF inside a quoted field into LF (`readLine`, `reader.go:275`, test
    `CRLFInQuotedField`). Here the bytes are kept, as Python and RFC 4180 §2.6 do.
  - Go keeps a lone CR in an unquoted field as data (test `BareCR`). Python ends the line
    there. RFC 4180 allows CR only before LF or inside quotes. The two readers disagree, so
    this is `Invalid`.
  - Go drops a trailing CR at the end of the text (`reader.go:268`, test `TrailingCR`). That is the same lone
    CR, so it is also `Invalid`.
  - Go's CRLF writer inserts CR before embedded LF and drops embedded CR
    (`writer.go:86-112`). Here the record ending alone changes, so field data round trips.
  - Go writes a sole empty field as an empty line (`writer.go:150-161`). Here it is
    quoted to distinguish it from a zero-field record.
  - Go's writer quotes `\.` (for Postgres) and fields that start with a space
    (`writer.go:160-184`). Python does neither, and neither is needed for a round trip.
    These are NOT TAKEN.
  - Go's `Comment`, `LazyQuotes`, `TrimLeadingSpace` and `FieldsPerRecord` options are NOT
    TAKEN. Each one makes a second dialect of the same bytes.
- **No delimiter detection or `Sniffer`** (Python). The caller states the dialect.

## Left out

Comments, lazy quotes, space trimming, field-count enforcement, header maps, typed decoding
(parse each field with `int.parse` or `std.time`), BOM handling, non-ASCII delimiters,
`QUOTE_ALL` and other quoting styles, and escape characters other than `""`.

## Verification laws

Each law below is a `@test` in `laws/csv_laws.hirsel`.

- **Round trip.** For about 40 hand-written records, `field`/`end` then `record` reading
  gives the same records. The records cover zero fields, one empty field, `["", ""]`, a field
  of only `"`, a field with CRLF, the delimiter `;` and `\t`, and a 1 KiB field. Oracle: the
  invariant. Bug caught: the writer writes a sole empty field as nothing, so it reads back as
  a zero-field record.
- **Python reader agreement.** For each input in a table of about 30 texts that contain no
  bare quote and no lone CR, `record` reading, with `field_text` applied, gives exactly what
  Python 3.12 `list(csv.reader(io.StringIO(t, newline=""), strict=True))` gives. That
  includes `[]` for empty lines and errors where Python raises `csv.Error`. The expected
  rows record output from Python 3.12's `csv` module and live directly in the test.
  Oracle: CPython's `_csv`. Bug caught:
  an empty line skipped (Go's rule), or CRLF inside quotes normalized to LF.
- **Python writer agreement.** For the same records as the round-trip table, the writer's output equals
  Python `csv.writer(f, lineterminator="\n")` (and `"\r\n"` with `crlf`). Includes
  `[[""]] -> "\"\"\n"`, `[[]] -> "\n"`, and `[["a b", " a", "\\."]]` written unquoted.
  Oracle: CPython 3.12's `csv` module. Bug caught: quoting a leading space or `\.` (Go's
  rule), or quoting every empty field.
- **Go reader table.** Go `readTests` (`reader_test.go:40`, 68 rows) that set no option
  other than `Comma`. Input `§` and `¶` markers are Go's position markers, stripped before use.
  Each row whose Go output differs because of a deviation above (`BlankLine`, `BareCR`,
  `TrailingCR`, `CRLFInQuotedField`, `FieldCR*`, `MultipleCRLF`) is kept with this page's
  answer and a comment naming the deviation. Go's line and column errors become byte offsets,
  derived by hand. Oracle: Go's table and the grammar above. Bug caught: `""` at the end of a
  quoted field read as a close followed by a bare quote (`EvenQuotes`), or `"a"b` accepted.
- **Go writer table.** Go `writeTests` (`writer_test.go:14`) with this writer's output,
  with the deviations listed above. Rows with non-UTF-8 fields are outside the String API.
  Oracle: Go's table. Bug caught: a field containing only CR left unquoted.
- **Resumption.** For every split point k of a 200-byte text that has quoted CRLF, an
  empty line and a final record with no line end, feeding `text[0..k]` with `eof = false` and
  then the full text with `eof = true` gives the same records as one call with all of it.
  Oracle: the one-buffer read. Bug caught: a record ending in CR at the buffer's end
  reported as `Invalid` (a lone CR) before the LF arrives.
- **Flat columns.** For random tables, some truncated and some with a byte replaced, `flat_feed`
  in chunks of up to 2 to 20,000 bytes gives the values, field ends, record ends and `Invalid`
  offset that `record` gives, and `flat_write` gives the bytes `field` and `end` give. Oracle:
  `record` with each span undoubled byte by byte, and `field`. Bug caught: a quote, CR or doubled
  quote lost where a 64-byte block or a chunk ends.
- **Atomic `field_text`.** `field_text` of a quoted field holding `"é"` doubled, with a
  `0xff` byte after it, leaves `out` unchanged and gives `NotUtf8` at the `0xff`. Oracle: the
  contract. Bug caught: undoubling into `out` before validating.

## Example

[Run the coordinate example](../../examples/csv.hirsel) from the repository root with
`hirsel run examples --locked --grant Stdout`. It reads numeric columns from CSV records
and prints the mean point.

## License

MIT. The laws embed csv-spectrum (BSD-2-Clause) rows. See
[NOTICES.md](../../NOTICES.md) and [fixture provenance](fixtures/README.md).
