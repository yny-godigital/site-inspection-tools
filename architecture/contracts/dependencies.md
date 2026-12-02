# Dependency set

> Normative for WP-1.1.1 and WP-1.1.7. The offline Windows install is the constraint: every package below must be present in the vendored `node_modules` and must install without a network call.

Status: decided for v1.1, 26 November 2026. Change path: plan amendment. Versions are major-level; `package-lock.json` pins the exact version and is committed.

## Runtime

| Package | Version | Purpose | Native | Offline note |
|---|---|---|---|---|
| Node.js | 22 LTS | runtime | — | vendored Windows x64 build |
| TypeScript | 5.x | language and build | — | dev dependency |
| Fastify | 5.x | HTTP server | — | pure JS |
| `@fastify/cookie` | 10.x | session cookie parsing | — | pure JS |
| `@fastify/multipart` | 9.x | evidence upload | — | pure JS |
| `@fastify/static` | 8.x | serve the built client | — | pure JS |
| `ajv` | 8.x | schema and value validation; Fastify's default | — | pure JS |
| `better-sqlite3` | 12.x | SQLite driver | **yes** | Windows x64 prebuilt binary; if absent, build with MSVC Build Tools on the build machine, never on site |
| `argon2` | 0.44.x | password hashing | **yes** | Windows x64 prebuilt; same build rule |
| `sharp` | 0.34.x | orientation, 1000 px derivative, JPEG/PNG re-encode | **yes** (libvips) | Windows x64 prebuilt; HEIC is **not** required because the client converts before upload |
| `exceljs` | 4.4.x | workbook generation and xlsx import | — | pure JS |
| `archiver` | 7.x | bundle zip | — | pure JS |
| `csv-parse` | 5.x | instrument-list CSV import | — | pure JS |
| `hash-wasm` | 4.x | browser SHA-256 on plain HTTP | — | pure JS/WASM; used because `crypto.subtle` needs a secure context |
| `canonicalize` | 2.x | RFC 8785 JSON canonicalisation for `content_sha` | — | pure JS |
| `pino` | 9.x | structured logs; Fastify default | — | pure JS |
| `vite` | 6.x | client build | — | dev dependency |
| `vitest` | 3.x | test runner | — | dev dependency |
| `eslint` | 9.x | lint | — | dev dependency |
| `typescript-eslint` | 8.x | TS lint rules | — | dev dependency |
| `prettier` | 3.x | formatting | — | dev dependency |
| NSSM | 2.24 | Windows service wrapper | — | vendored `.exe`, one file |

## Why these, and not others

- **`hash-wasm` is load-bearing.** D14 makes TLS optional and v1 runs plain HTTP on the LAN. `crypto.subtle.digest` is undefined outside a secure context, so the client cannot declare a SHA-256 with WebCrypto. `hash-wasm` gives the same SHA-256 in a normal page. The server uses `node:crypto`; the two must agree, and WP-1.3.1 tests that with the same file.
- **`canonicalize` is the JCS implementation.** `content_sha` must match the vectors in `content-sha.md`. A hand-rolled `JSON.stringify` with sorted keys is not enough for numbers and escaping.
- **No ORM.** SQLite is behind the repository module (D18). An ORM would add a second place where SQL lives.
- **No HEIC decoder on the server.** The client converts HEIC to JPEG with `createImageBitmap` + canvas, or refuses with a readable message. `sharp` therefore only handles JPEG and PNG. This avoids the libvips HEIF/patent build risk on Windows.
- **No cloud SDK, no AI SDK, no telemetry.** The runtime has no internet path.

## Build and offline install

1. Build on a Windows x64 machine with the same Node major as the target. `npm ci` once, with the network.
2. Commit `package-lock.json`. Do not commit `node_modules`.
3. Produce the install folder with the built server, the built client, `node_modules`, migrations, fixtures, `install.ps1` and the NSSM binary.
4. On a clean Windows machine with no network, `install.ps1` copies the folder, registers the service, writes the config, runs migrations and starts the service.
5. A test on that clean machine runs `GET /me` over HTTP and then disconnects the network cable and repeats it.

## Prohibited in the v1 runtime

- A package that phones home, checks a licence online, or downloads a model at start.
- A second SQLite driver or a second HTTP framework.
- `crypto.subtle` as the only hash path.
- A native module built only for Linux in the install folder.
- A dependency that is not in this table without a plan amendment.
