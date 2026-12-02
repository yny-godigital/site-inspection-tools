# `content_sha` canonical form

> Normative contract. R20 and WP-1.2.7 are tested against this file. Where the interface spec or `04-design.md` describes `content_sha` loosely, this file wins.

Status: decided for v1.1, 26 November 2026. Change path: plan amendment.

## What is hashed

`content_sha` is the SHA-256 of one **canonical JSON envelope** describing a form at the moment of sealing. It is not a hash of the workbook bytes and not a hash of the SQLite file. Two seals of the same record content must produce the same 64-character lowercase hex string; any change to a value, a revision, a submission, or the evidence set must produce a different one.

The envelope has exactly these keys. No other key may be added.

```json
{
  "v": 1,
  "sat_id": "sat_poc_01",
  "form_id": "cx2-instrument-v1",
  "schema_id": "cx2-instrument-v1@2026-11-24.1",
  "steps": [
    {
      "step_id": "st_01930000-0000-7000-8000-000000000001",
      "step_no": 1,
      "tag": "PT-1001",
      "section_id": "inst",
      "revision": 1,
      "submitted_at": "2026-12-01T09:15:02Z",
      "submitted_by": "kai.xin",
      "values": { "reading": "4.02", "result": "pass", "unit": "bar" },
      "evidence": []
    }
  ]
}
```

### Included

| Field | Rule |
|---|---|
| `v` | integer `1`. Bumped only by a plan amendment that changes this envelope. |
| `sat_id`, `form_id`, `schema_id` | the form's pinned values at seal. |
| `steps[].step_id`, `step_no`, `tag`, `section_id` | the step identity and position. `tag` and `section_id` are `null` when absent. |
| `steps[].revision` | the revision that is sealed, not the revision at the start of the amendment. |
| `steps[].submitted_at`, `submitted_by` | the submission that the seal relies on. Normalised as below. |
| `steps[].values` | the JSON values keyed by schema column id, exactly as stored. |
| `steps[].evidence[]` | one entry per slot, resolved at seal from the step's last accepted write. |

Each evidence entry has exactly: `slot_id`, `sha256`, `kind`, `bytes`, `mime`, `width`, `height`, `captured_at`, `captured_by`. `width` and `height` are `null` when unknown. `sha256` is 64 lowercase hex characters.

### Excluded

These are write mechanics, not the sealed record. Including them would make an identical record hash differently after a lease or a retry.

- `edition_id`, `edition_number`, `sealed_at`, `sealed_by`, `superseded`
- `claimed_by`, `claimed_at`, `claimed_until`
- `device_id`, `client_seq`
- `updated_at`, `updated_by`
- `received_at`, `stored_at`, `server_time`
- the workbook bytes, the manifest, the bundle, and the zip

## Canonicalisation

The canonical byte string is produced by these rules, in this order.

1. **Build the envelope** from `edition_step` rows, one per step, plus the form's `sat_id`, `form_id` and `schema_id`.
2. **Sort steps** by `(step_no, step_id)`, ascending. `step_no` is an integer; `step_id` is compared as a UTF-8 string.
3. **Sort evidence** within each step by `(slot_id, sha256)`, ascending.
4. **Sort object keys** recursively by Unicode code point. Arrays keep the order given by rules 2 and 3.
5. **Serialise** with no whitespace: `{"key":value,...}` and `[value,...]`.
6. **Strings** use JSON escaping with only `"`, `\`, and the control characters `U+0000`–`U+001F` escaped. Non-ASCII characters are emitted as UTF-8, not as `\u` escapes.
7. **Integers** use base 10 with no leading zeros, no `+`, and `-0` normalised to `0`.
8. **Other numbers** use ECMAScript `Number.prototype.toString()`. `NaN` and `Infinity` are rejected at value validation, so they never reach the envelope.
9. **Booleans and null** are the literals `true`, `false`, `null`.
10. **Timestamps** are normalised to UTC with second precision: `YYYY-MM-DDTHH:MM:SSZ`. Fractional seconds are truncated. A timestamp without an offset is rejected.
11. **UTF-8** encode the serialised string with no BOM and no trailing newline.
12. **SHA-256** the bytes and emit 64 lowercase hex characters, with no `sha256:` prefix.

Rules 4–9 are the JSON Canonicalization Scheme (RFC 8785) restricted to the value types this envelope allows. Use a JCS implementation, or implement exactly these rules; do not use a pretty-printer or a database `json()` function.

## Reference vectors

These are the acceptance vectors for WP-1.2.7. A conforming implementation must produce these strings and hashes.

### Vector 1 — one step, no evidence

Envelope:

```json
{"form_id":"cx2-instrument-v1","sat_id":"sat_poc_01","schema_id":"cx2-instrument-v1@2026-11-24.1","steps":[{"evidence":[],"revision":1,"section_id":"inst","step_id":"st_01930000-0000-7000-8000-000000000001","step_no":1,"submitted_at":"2026-12-01T09:15:02Z","submitted_by":"kai.xin","tag":"PT-1001","values":{"reading":"4.02","result":"pass","unit":"bar"}}],"v":1}
```

`content_sha`:

```
b8af3b2362fb906a83a3d191d208575b1a8d1f4b9e4555b2cf908cc43e6d2c7e
```

### Vector 2 — two steps, one evidence, input order deliberately reversed

The two steps are supplied in the order step 2 then step 1; canonicalisation sorts them. Envelope after sorting:

```json
{"form_id":"cx2-instrument-v1","sat_id":"sat_poc_01","schema_id":"cx2-instrument-v1@2026-11-24.1","steps":[{"evidence":[],"revision":1,"section_id":"inst","step_id":"st_01930000-0000-7000-8000-000000000001","step_no":1,"submitted_at":"2026-12-01T09:15:02Z","submitted_by":"kai.xin","tag":"PT-1001","values":{"reading":"4.02","result":"pass","unit":"bar"}},{"evidence":[{"bytes":1284311,"captured_at":"2026-12-01T09:18:41Z","captured_by":"kai.xin","height":2000,"kind":"site_photo","mime":"image/jpeg","sha256":"b3d1e0a4c2f19b7d8e6f5a4c3b2a1908f7e6d5c4b3a29180f7e6d5c4b3a29180","slot_id":"photo_1","width":3000}],"revision":2,"section_id":"inst","step_id":"st_01930000-0000-7000-8000-000000000002","step_no":2,"submitted_at":"2026-12-01T09:20:00Z","submitted_by":"kai.xin","tag":"PT-1002","values":{"reading":"12.5","result":"pass","unit":"bar"}}],"v":1}
```

`content_sha`:

```
4667db4027c1b381d9ad8da61ff9754f58539e84d0f655e80bd88ef767417598
```

### Vector 3 — vector 2 with one reading changed

Change `12.5` to `12.6` in step 2. Everything else is identical.

`content_sha`:

```
fe2fa153e4ffc5b1ed5c8a0b2ba0f9645c0c53bca9cbe09192fc530d3dba76de
```

Vectors 2 and 3 differ, which is R20's second half. Vector 2 sealed twice returns the same edition and therefore the same hash, which is R20's first half.

## Implementation notes

- **Server only.** `content_sha` is computed on the Hub with `node:crypto`. The client never computes it and never sends it.
- **Seal transaction.** Read the form's steps, build `edition_step` rows, compute the hash, insert `edition` and `edition_step`, mark the previous edition superseded, write the audit row — all in one SQLite transaction. If the transaction rolls back, no edition exists.
- **Repeat seal.** A seal when an unsuperseded edition already exists returns `200` with that edition. It does not recompute and does not create a second row. A seal after an amendment computes a new hash from the amended revisions.
- **Do not reuse the hash for the bundle.** `bundle_sha` is the SHA-256 of the finished zip, computed separately.
