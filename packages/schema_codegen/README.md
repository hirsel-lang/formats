# Schema codegen

Pure zero-authority generator of Hirsel type declarations and `desk@1` schema
token functions from `std.codec.Schema` descriptions.

- `schema_codegen.source(schemas)` emits one `Module { package, module, text }`
  per package and module path for every non-`std` definition, oldest first.
  Single-schema output preserves field/variant order and tombstones so the
  recompiled codec keeps the same fingerprint. Across multiple schemas of the
  same path, fields absent or removed in some schema become `Option[T]` and
  entries live in none become `removed` tombstones. `via` types emit identity
  `to_<snake>` and `from_<snake>` functions.
- `schema_codegen.type_text(schema, bytes, at, package, module, mut out)`
  formats a single type expression with module qualification relative to
  `(package, module)`.
- `schema_codegen.identifiers(names)` lowers catalog names into collision-free
  lower-case snake ASCII function names while preserving already-plain names
  and escaping Hirsel keywords (via `std.ident.is_keyword`). A repeated name keeps
  its first use and takes a free suffix after that: `orders`, `orders_2`.
- `schema_codegen.tokens(tokens, package, module)` emits `desk.Table` and
  `desk.Index` accessor functions with escaped catalog string literals.
