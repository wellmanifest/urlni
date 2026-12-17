---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "addressing",
  "kind": "information",
  "version": 1,
  "title": "URLNI addressing contract",
  "status": "proposed",
  "owner": "wellmanifest/urlni",
  "scope": "repository",
  "updated": "2026-12-17",
  "source_revision": "02464909e6992714428cc0f2c40374d78a81bf8a",
  "evidence": [
    "https://github.com/wellmanifest/scope/blob/02464909e6992714428cc0f2c40374d78a81bf8a/docs/SPEC.md",
    "https://www.rfc-editor.org/rfc/rfc3986.html",
    "https://www.rfc-editor.org/rfc/rfc8141.html"
  ],
  "created": "2026-12-17",
  "review_after": "2027-03-17",
  "affected_repositories": [
    "wellmanifest/urlni"
  ]
}
---

# URLNI addressing contract

<!-- docs:section purpose -->
## Purpose

URLNI v1 is a WellManifest descriptor profile for services. RFC 3986 uses URI as the general identifier category. URLNI uses the field name `uri` for the action role. [RFC 3986 §1.1.3](https://www.rfc-editor.org/rfc/rfc3986.html#section-1.1.3)

<!-- docs:section scope -->
## Scope

The v1 profile covers descriptions of scoped service actions and their resources.

<!-- docs:section evidence -->
## Evidence

The profile uses the URI and URN semantics from the RFCs listed above and the WellManifest scope hierarchy.

<!-- docs:section content -->
## Contract

| Field | Role | Example |
| --- | --- | --- |
| `scope` | Project, workspace, or user context | `scope://example.org/acme/inference/lab/anna` |
| `url` | HTTP(S) transport origin | `https://api.example.org` |
| `urn` | Resource name assigned by its namespace owner | `urn:example:model:qwen3.5%3A4b` |
| `uri` | Concrete action in an operation registry | `proc://device/node-01/llm/chat/v1` |

A descriptor declares `schema: wellmanifest.urlni/address/v1`. It includes all four fields as strings. Unknown fields require a new version of the contract.

- **Scope.** Use WellManifest's `domain/org/project[/workspace[/user]]` order. An org groups projects. The shortest scope names a project. Copy the scope from the verified binding when consuming a service. [WellManifest Scope](https://github.com/wellmanifest/scope/blob/main/docs/SPEC.md)
- **Host URL.** Use an origin with a DNS name or IP address and optional port. Omit credentials, paths, query strings, and fragments. The registry binding supplies the endpoint path. Require HTTPS for remote production routes. A deployment policy may authorize HTTP on loopback or a private network.
- **Resource URN.** Emit a lowercase scheme and namespace identifier, with uppercase percent escapes. Preserve the case and encoding of the namespace-specific name. Use the namespace's equivalence rules for equality. Keep the name stable across host moves. Use `(scope, urn)` as the lookup key for scope-local aliases. [RFC 8141 §3](https://www.rfc-editor.org/rfc/rfc8141.html#section-3)
- **Action URI.** Use an allowlisted action identifier with an explicit scheme and authority. Pass inputs in the typed operation payload. The v1 descriptor uses parameter-free identifiers and exact registry keys. [WellManifest Action URI / Resource URN](https://github.com/wellmanifest/nl-uri-dsl-llm#readme)

<!-- docs:section next_actions -->
## Verification

Run the offline validator on a descriptor. It checks shape and addressing syntax. The resolver verifies the namespace assignment, registry entry, routing policy, and caller authorization when using the descriptor.

<!-- docs:section limitations -->
## Compatibility

Use `urn:example:` in documentation. Treat internal namespace names as internal until their registration is established. Resolve legacy names through an explicit alias under the original scope. [IANA URN Namespaces](https://www.iana.org/assignments/urn-namespaces/)
