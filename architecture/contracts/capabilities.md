# Capabilities

> Normative contract. R2, `/me` and WP-1.1.5 are tested against this file. One role, one capability map, one `requireCapability(user, cap)` call per route.

Status: decided for v1.1, 26 November 2026. Change path: plan amendment.

## Principals

| Principal | Authenticated by | Capabilities |
|---|---|---|
| `anonymous` | nothing | `auth.login` |
| `engineer` | session cookie from `POST /auth/login` | the engineer set below |
| `service:capture_tool` | bearer token in `Authorization` | `screenshot.post` |
| `signer` | outside the app, in ACC or on paper | none |

`role` is stored on `user` and is `engineer` in v1. The column exists so v2 adds rows, not schema. No handler reads `role` directly (R2).

## Engineer capabilities

| Capability | Allows |
|---|---|
| `app.read` | load the app shell and the sign-in screen |
| `grid.read` | `GET /sat/{satId}/grid` |
| `form.read` | `GET /forms/{formId}`, `GET /sat/{satId}/forms`, edition and amendment reads |
| `step.claim` | `POST /steps/{stepId}/claim` |
| `step.renew` | `POST /steps/{stepId}/renew` |
| `step.release` | `POST /steps/{stepId}/release` |
| `step.write` | `PUT /steps/{stepId}` |
| `step.submit` | `POST /steps/{stepId}/submit` |
| `evidence.upload` | `POST /evidence` |
| `evidence.read` | `HEAD /evidence/{sha256}`, `GET /evidence/{sha256}` |
| `screenshot.request` | `POST /requests/screenshot`, `GET /requests/{requestId}` |
| `form.seal` | `POST /forms/{formId}/seal` |
| `amendment.open` | `POST /amendments` |
| `amendment.drop` | `POST /amendments/{amendmentId}/drop` |
| `compile.run` | `POST /compile`, `GET /compile/{jobId}` |
| `bundle.read` | `GET /bundle/{satId}` |
| `summary.read` | `GET /summary/daily` |

`step.write` is not enough on its own: the handler also checks the lease and the form state, as `04-design.md` requires. Capability is the first gate, not the only one.

## Route map

| Route | Capability |
|---|---|
| `POST /auth/login` | `auth.login` (anonymous) |
| `POST /auth/logout` | `app.read` |
| `GET /me` | `app.read` |
| `GET /sat/{satId}/grid` | `grid.read` |
| `GET /sat/{satId}/forms` | `form.read` |
| `GET /forms/{formId}` | `form.read` |
| `GET /forms/{formId}/editions` | `form.read` |
| `GET /forms/{formId}/amendments` | `form.read` |
| `POST /steps/{stepId}/claim` | `step.claim` |
| `POST /steps/{stepId}/renew` | `step.renew` |
| `POST /steps/{stepId}/release` | `step.release` |
| `POST /steps/{stepId}/submit` | `step.submit` |
| `PUT /steps/{stepId}` | `step.write` |
| `POST /evidence` | `evidence.upload` |
| `HEAD /evidence/{sha256}` | `evidence.read` |
| `GET /evidence/{sha256}` | `evidence.read` |
| `POST /forms/{formId}/seal` | `form.seal` |
| `POST /amendments` | `amendment.open` |
| `POST /amendments/{amendmentId}/drop` | `amendment.drop` |
| `POST /requests/screenshot` | `screenshot.request` |
| `GET /requests/{requestId}` | `screenshot.request` |
| `POST /evidence/screenshot` | `screenshot.post` (service principal) |
| `POST /compile` | `compile.run` |
| `GET /compile/{jobId}` | `compile.run` |
| `GET /bundle/{satId}` | `bundle.read` |
| `GET /summary/daily` | `summary.read` |

Twenty-six routes. Every route in this table has exactly one capability. A route not in the table does not exist.

## `/me` payload

`GET /me` is how the client discovers the SAT id, the role and what it may do. It is the only discovery route; there is no separate `/sat` list in v1.

```json
{
  "user": { "id": "us_0193...", "username": "kai.xin", "display_name": "Kai Xin" },
  "role": "engineer",
  "sat_id": "sat_poc_01",
  "capabilities": ["app.read", "grid.read", "form.read", "step.claim", "..."],
  "server_time": "2026-12-01T09:14:00Z"
}
```

## Rules

1. **Capability strings are stable.** Renaming one is a plan amendment.
2. **The map is static.** It is a constant in the auth module, not a database table. v2 may move it; v1 does not.
3. **The service principal has one capability.** It cannot read the grid, a form or evidence.
4. **A missing capability returns 403 `forbidden`**, not 404. The route exists; the caller may not use it.
5. **`/me` never returns a password hash, token or session id.**
