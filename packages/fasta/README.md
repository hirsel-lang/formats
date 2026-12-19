# hirsel.ai/fasta

Read and write FASTA in arbitrary byte chunks with empty authority.

Create `reader(max_record_bytes)`. For each chunk, call `next(mut r, chunk)`
with the same bytes until it returns `Ok(NeedInput)`.

- `Header` starts a record. Borrow its name with `header(r)` before advancing.
- `Sequence(lo, hi)` identifies a nonempty half-open range of the current
  chunk. Concatenate the ranges for the sequence or process them in place.
- After the last chunk, call `finish_read(mut r)` once. A true result delivers
  a final header without a terminating newline.

Only the header is buffered. The bound includes the header and sequence
bytes, excluding the initial marker and LF or CRLF endings. Blank lines are
ignored. Empty names and sequences are allowed. A marker inside a line is
data. There is no whitespace trimming, text decoding or alphabet conversion.
An error closes the reader. A caller that needs atomic records should commit
a record only at the next header or successful end of input.

Use `writer()` for 60 columns or `with_width(width)?` for a positive width.
Call `begin(mut w, mut dst, name)?` per record, `write(mut w, mut dst, data)?`
per sequence chunk and `finish(mut w, mut dst)` at EOF. Output uses LF.
The caller can flush and clear `dst` between calls. Embedded line endings
and sequence markers that would start a line are refused atomically.
