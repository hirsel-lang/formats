# Raw Snappy

`snappy.encode(data)` and `snappy.encode_into(data, mut out)` encode one raw
Snappy block (up to 2^32 - 1 bytes). `snappy.max_encoded_len(input_len)` gives
the upper bound on the encoded block size.

`snappy.decode(data, max_output)` decodes exactly one raw block. It checks
the unsigned 32-bit length against the caller's byte limit before reserving
output, and reserves at most 64 bytes for every 3 bytes of input, plus 64.
Pass the remaining budget when decoding multiple blocks. Handle framing and
checksums outside this package.

`snappy.decode_into(data, max_output, mut out)` appends one block. The
limit applies to the new bytes. Copy offsets stay inside that block, and
a fault restores the original contents of `out`.

`snappy.declared_length(data)` reads just the prefix. Use it to compare
a container's exact size before decoding. A valid prefix alone says nothing
about the body.

The laws cover the raw decoder tables, invalid varints, wide offsets and
length/offset/suffix matrix from [Snappy-Go](../../NOTICES.md), plus proper
prefixes and hard limits. Appends are checked against a byte-at-a-time
decoder with a nonempty destination. Encoder and framed stream tests
are outside this API.

Run the imported decoder from the repository root with a raw block on
standard input. The output is the complete uncompressed byte stream.
The workload limits compressed input to 32 MiB and output to 64 MiB.

```sh
hirsel run tools/snappy_decode --frozen --package-store vendor < block.rawsnappy > plain
```
