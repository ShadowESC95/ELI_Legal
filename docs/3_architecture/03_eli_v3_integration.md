# Opening ELI Legal from ELI v3

ELI Legal is a separate application. ELI v3 opens it as a **bundle**, in place of its own window or
beside it: from the start-up question (ELI v3 or a bundle), `eli --bundle legal`, `eli --bundles`,
or the Bundles menu. The contract is ELI v3's `eli/bundles` (its `docs/BUNDLES.md`); ELI VR and
ELI Creation Station use the same one. Nothing is installed into ELI v3.

## How ELI v3 finds it

| How ELI Legal is installed | How ELI v3 finds it | Runs |
|---|---|---|
| In ELI v3's Python environment (`pip install`) | the `eli.bundles` entry point (`eli_legal.bundle:describe`) | inside ELI v3's process, with ELI v3's loaded model unless another is chosen |
| On its own (AppImage, installer) | `legal.json` in ELI v3's `bundles` folder: written by the `.run` and Windows installers, and by every installed copy when it starts and the record names no copy, a removed one or an older version; `eli-legal bundle register` writes it by hand | as its own program, with its own model |
| Downloaded, never started | ELI v3 looks in Desktop, Downloads and Applications for the files its own `eli/editions/legal/manifest.json` names | as its own program, with its own model |

**Which copy ELI v3 opens.** ELI v3 looks afresh each time it starts and opens one copy: the
installed package, else the registered copy, else one found by looking. Each gives way to a
strictly newer version, so an old copy never hides a new release. Looking skips setup programs and
takes the highest version. A copy registers itself only when it is newer than the one registered,
so two copies of the same version never take turns, and an uninstaller removes the record only if
it names its own copy. Installing a release does not install it into ELI v3's Python environment:
a package installed there stays at its version until it is upgraded with pip.

`eli-legal edition verify --eli-root <checkout>` checks all this against an ELI v3 checkout: that
it opens products as bundles, that its own manifest names ELI Legal's files, and that it has the
host modules ELI Legal uses. It writes nothing, and fails if a check does.

## What ELI v3 is given

- **Its own data stays its own.** Store, vault, audit ledger, access control, users and workflow
  runner are ELI Legal's, in its own folder, never ELI v3's. People sign in to ELI Legal as
  always; every control it has on its own holds.
- **Preferences only, and only if switched on.** An administrator may let ELI v3 have the working
  preferences of this installation (Settings → System → ELI v3): see
  [Data protection](../5_legal_and_compliance/03_data_protection.md#what-eli-v3-is-given).
- **Four host modules, no more.** Inside ELI v3's process ELI Legal uses
  `eli.cognition.gguf_inference` (the raw model call, which does not pass through the assistant's
  conversation or memory), `eli.core.netguard`, `eli.tools.registry.capability_registry` and
  `eli.bundles.shared_memory`. A test fails if any other `eli.*` import appears.
- **Both network gates must open.** A legal source is reached only inside ELI Legal's per-host
  window and ELI v3's own gate; ELI v3's toggles alone never open one.

## Licensing

An ELI Legal key, or an ELI v3 key that includes ELI Legal, opens it, whichever way it is started.

## The edition pack

`src/eli_legal/edition` is the earlier contract, for an ELI whose edition registry calls a policy
module: a manifest, `system_prompt_addendum()`, `output_disclaimer()`, `blocked_actions()`, and ten
`LEGAL_*` actions behind `register(host, entitled=...)`. Today's ELI v3 calls none of it and
registers none of the actions, and `eli-legal edition install` refuses there. Where a host does use
it: every host action except conversation, clock and machine status is on the refused list, which the
host enforces; no hold, approval or release can be made through an assistant; the actions return
status, counts, identifiers and file paths, never the content of a matter; and the acting user must
exist in ELI Legal's own register.
