---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "addressing-workflow",
  "kind": "information",
  "version": 1,
  "title": "Working with URLNI descriptors",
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

# Working with URLNI descriptors

<!-- docs:section purpose -->
## Purpose

A producer registers a resource under a scope. A consumer resolves and authorizes an action on that resource before dispatch. The same model name can be served through different origins.

<!-- docs:section scope -->
## Scope

The workflow applies when a team introduces, consumes, or migrates a URLNI descriptor.

<!-- docs:section evidence -->
## Evidence

The contract defines the descriptor consumed by this workflow. [Addressing contract](addressing.md)

<!-- docs:section content -->
## Workflow

1. **Assign scope and name.** Use the project's WellManifest scope. Add workspace and user segments for narrower bindings. Assign the URN from a namespace you control. Keep the logical model identity distinct from an artifact revision or digest.
2. **Register the action.** Publish the action identifier, input schema, effect, and supported resource types in the owning operation registry. Keep the origin and endpoint mapping in a separate binding. Use a new action version for incompatible input or effect changes.
3. **Resolve and authorize.** Resolve the exact scope, URN and action. Verify the grant's subject, scope, resource, action and expiry. Select an origin from the deployment allowlist. Resolve the specific endpoint from the trusted binding and recheck any redirect under the same policy.
4. **Record evidence.** Log the scope, URN, action URI, approved origin, registry revision and correlation ID. Retrieve credentials at dispatch using opaque references. Keep credentials and model inputs out of published descriptors and logs.
5. **Migrate deliberately.** A host move updates the origin binding. A different logical resource receives a new URN. Keep legacy aliases explicit and scoped while consumers migrate. Retire aliases after usage ends.

```json
{
  "schema": "wellmanifest.urlni/address/v1",
  "scope": "scope://example.org/acme/inference/lab",
  "url": "https://api.example.org",
  "urn": "urn:example:model:qwen3.5%3A4b",
  "uri": "proc://device/node-01/llm/chat/v1"
}
```

<!-- docs:section next_actions -->
## Verification

Save the example as a JSON descriptor and pass its path to `python3 operations/validate.py`. Run `python3 -m unittest discover -s operations -v` for the syntax suite. At deployment, use an authorized test request to prove the exact registry action and binding.

<!-- docs:section limitations -->
## Failure handling

Stop resolution when a scope, name, or action is unknown or ambiguous. Return a diagnostic for the failing field. An origin supplied by an untrusted caller requires the same allowlist and route checks as any other proposed destination.
