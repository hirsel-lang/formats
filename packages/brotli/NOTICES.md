# Third-Party Notices

This package (`hirsel.ai/brotli`) is licensed under the MIT license and
incorporates tables and encoder algorithms adapted from the following
third-party software.

## Brotli (`google/brotli` v1.2.1)

- **Upstream:** https://github.com/google/brotli/tree/db24a98aed38a16de78cc05ca15cdd8dc2a0d92d (`db24a98aed38a16de78cc05ca15cdd8dc2a0d92d`, v1.2.1)
- **Files:** `dict.hirsel`, `tables.hirsel`, `enc_tables.hirsel`, `enc_fragment.hirsel`, `enc_match.hirsel`
- **Changes:** Ported RFC 7932 static dictionary, transform and context lookup tables, encoder tables, two-pass coder, and match scoring to Hirsel.
- **License:** MIT

```text
Copyright (c) 2009, 2010, 2013-2016 by the Brotli Authors.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.  IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```
