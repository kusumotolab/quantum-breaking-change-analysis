# Precision pass (locator.json -> locator2.json)

Only two patterns carry `?` (untraced receiver) and both are kept:

- `write pennylane.Device#analytic?` (BC 13)
- `write pennylane.QubitDevice#analytic?` (BC 13)

Reason to keep: `analytic` is a device-API name, and devices are normally created
through the `qml.device(...)` factory, so the per-file resolver loses the receiver's
provenance. Removing `?` would hide the writes that matter. The cost is possible
low-confidence matches on unrelated client `analytic` attributes; the repair step
must review them.

All other patterns have no `?`, so no edits were made. locator2.json is therefore
identical to locator.json (58 patterns, same changelogIds).
