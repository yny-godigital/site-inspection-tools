# Capabilities

Normative for principals and the route map (R3, D-17).

## Principals

| Principal | Credential | Routes |
|---|---|---|
| `engineer` (the only user role) | local account, session cookie (`HttpOnly`, `SameSite=Lax`) | every route except the inbox POST |
| `capture` (external tool) | bearer token, stored hashed in `service_principal` | `POST /inbox/capture` only |

One capability check per route; no handler reads a role directly. The token never appears in a log or an error body.

## Route map

| Route | engineer | capture |
|---|---|---|
| `POST /auth/login`, `POST /auth/logout`, `GET /me` | login/logout open; `/me` needs a session | — |
| `GET /templates`, `POST /templates`, `GET /templates/{id}`, `GET /templates/{id}/versions`, `POST /templates/preview` | yes | — |
| `GET /reports`, `POST /reports`, `GET /reports/{id}`, `POST /reports/{id}/template/impact`, `POST /reports/{id}/template/apply`, `GET /reports/{id}/version`, `GET /reports/{id}/activity`, `GET /reports/{id}/docx` | yes | — |
| `GET /reports/{id}/sections/{sectionId}`, `GET /forms/{formId}`, `GET /subforms/{subFormId}`, `GET /items/{itemId}`, `GET /reports/{id}/items/search` | yes | — |
| `PUT /items/{itemId}/values`, `PUT /items/{itemId}`, `POST /forms/{formId}/items`, `DELETE /items/{itemId}` | yes | — |
| `POST /evidence`, `GET /evidence/{id}/file`, `DELETE /evidence/{id}` | yes | — |
| `POST /forms/{formId}/complete`, `POST /forms/{formId}/reopen` | yes | — |
| `POST /inbox/capture` | no (401 with a session cookie; the token is required) | yes |
| `GET /inbox`, `POST /inbox/{id}/attach`, `DELETE /inbox/{id}` | yes | — |
| `POST /capture-requests` | yes | — (this route calls out to the tool using the tool-issued token stored at setup; the engineer session never reaches the tool directly) |

No admin UI and no admin role in R1. Accounts are seeded by the setup command.
