# Changelog — SAT PoC v1 R1 pilot

**From:** v2.2 (sealed 2026-12-04) · **To:** v2.3
**Reason:** developers chose .NET 10 for the Hub backend; the external screenshot tool is recorded as a .NET 10 Windows tool shipped as one API dll plus one app exe; Hub toolchain moves to dotnet with docx and hashing lib picks left to the receiving team. No scope, route, error, table, or cap change.
**Approved by:** user seal instruction 2026-12-04; formal delivery acceptor still open, see 06 § Open, O12

| ID | Change | Rationale | Impact |
|---|---|---|---|
| O13 | added — .NET password hashing lib picked by the team | hashing lib stays open after the Node argon2 pin is removed | WP-1.1.5 and WP-1.1.6 use neutral wording |
| O8 | revised — .NET docx lib picked by the team | Hub moves to .NET 10, npm docx entry retired | WP-1.5.1 start, decision 3 in 00 |
| D3 | revised — ASP.NET Core internals | Hub moves from Fastify to ASP.NET Core | wire contract unchanged |
| WP-1.1.1 | revised acceptance — dotnet restore, build, test | toolchain moves to .NET 10 | P1 exit unchanged |
| WP-1.1.3 | revised acceptance — dotnet test filter schema | same toolchain move | none |
| WP-1.1.5 | revised — neutral password hashing wording | lib open as O13 | R1, R2, R3, R4 unchanged |
| WP-1.1.6 | revised — neutral password hashing wording | lib open as O13 | R81, R70, R84 unchanged |
| PROOF-1 | revised — dotnet restore, build, test | same toolchain move | none |
| — | external tool noted as .NET 10 dll plus exe | user-supplied fact about the out-of-scope tool | 01 Constraints and 03 Components; contracts unchanged |

**Phases affected:** none. P1 exits as before; only toolchain commands and lib defaults changed.
**Files touched:** 00, 01, 02, 03, 05, 06.
