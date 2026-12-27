# Raw LZ4 blocks

`lz4.compress_default` and `lz4.compress_hc` emit raw LZ4 blocks and accept
all byte inputs, including the empty block. The `*_into` variants append to a
caller-owned reusable `Bytes` buffer.

`lz4.decompress_safe` and `lz4.decompress_into` enforce a maximum output size,
restore the destination on refusal, and reject truncated literals, invalid
zero or out-of-range offsets, and match overruns. `lz4.stream_decoder` keeps a
64 KiB rolling dictionary. Pass one complete raw block to `lz4.stream_decode`
for each local column or blob block.
