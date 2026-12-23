# Raw Snappy

`snappy.decode(data, max_output)` decodes exactly one raw block. It checks
the unsigned 32-bit length against the caller's byte limit before reserving
output. Pass the remaining budget when decoding multiple blocks. Handle
framing and checksums outside this package.

`snappy.declared_length(data)` reads just the prefix. Use it to compare
a container's exact size before decoding. A valid prefix alone says nothing
about the body.

The laws cover the raw decoder tables, invalid varints, wide offsets and
length/offset/suffix matrix from [Snappy-Go](../../NOTICES.md), plus proper
prefixes and hard limits. Go's caller-owned destination sentinel check
doesn't apply to owned results. Encoder and framed stream tests are outside
this API.

Run the imported decoder from the repository root with a raw block on
standard input. The output is the complete uncompressed byte stream.
The workload limits compressed input to 32 MiB and output to 64 MiB.

```sh
hirsel run tools/snappy_decode --frozen --package-store vendor < block.rawsnappy > plain
```
