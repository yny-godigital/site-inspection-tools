# Dependencies

Normative pin list. Node 22 LTS on Windows. No commercial licence, no cloud service, no queue or compile dependency.

## Runtime

| Package | Purpose | Note |
|---|---|---|
| `fastify` | HTTP framework, multipart support | behind `@fastify/multipart` |
| `better-sqlite3` | SQLite driver | native build on Windows; WAL + busy timeout |
| `argon2` | password hashing | native build on Windows |
| `docx` | docx generation for the A4 report | pure JS; no Office install needed |
| `nanoid` / built-in `crypto.randomUUID` | id generation | UUIDv7 via a small helper if needed |
| built-in `fetch` | the capture trigger calls to the external tool (`architecture/contracts/capture-trigger.md`) | Node 22 global; no HTTP client package; token from the config module, never logged |

## Client (bundled, served by the Hub)

| Package | Purpose | Note |
|---|---|---|
| any light framework (decision DD-6) | screens | the wire contract is pinned, not the framework |
| `heic2any` (or equivalent, O-09) | HEIC → JPEG client-side conversion | test one real HEIC photo before P3 ends |
| `hash-wasm` | client-side sha256 for the filename suffix | HTTP on the developer machine means no secure context, so no `crypto.subtle`; if the pilot uses HTTPS (O-11), `crypto.subtle` is also available |
| browser `getDisplayMedia` / `MediaRecorder` | in-tool SCADA screenshot and screen recording | built in, no package; requires a secure context (O-11) |

## Build and toolchain

| Package | Purpose |
|---|---|
| `typescript` | language |
| `vitest` or equivalent (DD-2) | tests |
| `esbuild` or the framework's bundler | client build |
| ajv (or the schema validator of the framework) | `template.schema.json` validation on save |

## Native builds on Windows

`better-sqlite3` and `argon2` need prebuilt binaries or a toolchain on the build machine. The install package (WP-1.1.7) ships the built artifacts so the site machine needs no compiler.

## Removed from the v1.1 pin list

`exceljs`, `sharp`, the queue and compile dependencies, and the screenshot tooling are gone with the bundle/seal architecture. If the docx build needs image handling, it still does not embed images (D-12), so no image library is required at run time.
