# Roadmap

**Done.** The whole lifecycle; three profiles; eight jurisdiction packs; local-corpus source;
optional local model; tamper-evident audit with completeness; evidence pack; proven identity,
lock-out, second factor and step-up for decisions; desktop application, secure server and
browser application, command line; installers for Linux, Windows and macOS; opening from ELI v3 as
a bundle; live EU and UK legal databases; training on the organisation's own approved work;
registers checked against code.

**Next, in order of what most limits real use.**

1. A case-law citator: a source that says how later decisions treated a judgment, for one
   jurisdiction, with its terms reviewed. The live EU and UK databases carry the status of
   legislation and none for judgments, so a judgment goes to a person.
2. Real evaluation matters with thresholds set in advance, per jurisdiction and profile.
3. Validation of the jurisdiction packs by qualified lawyers; then make validation mandatory.
4. Single sign-on with an organisation's identity provider, and hardware security keys.
5. ~~Encryption at rest for the vault and stores; OCR on ingestion~~ (0.8.16: the databases with
   SQLCipher, case files and archives with AES-256-GCM, each kind under its own key; OCR of scans
   and images with Tesseract). Next: keys held by the operating system's keychain on macOS and
   Linux, as the Windows Data Protection API already holds the database key there.
6. ~~Semantic retrieval alongside keyword search~~ (0.8: searching and linking by meaning, measured
   on the research and linking benchmarks). Next: a reranker, and the benchmarks on real matters.
7. Fact selection beyond dated and monetary statements when no model is configured.

**Before anyone else runs it.**

- Have counsel review the licence and agree written terms with the first customer.
- Sign the installers, and have a person use the Windows and macOS builds.
- The EU AI Act provider work: classification decision, quality management system, Annex IV
  documentation, conformity assessment. See `docs/5_legal_and_compliance/02_eu_ai_act.md`.
- An independent penetration test of the server, and an accessibility audit of both interfaces.
- A declared support period (reports of weaknesses go through `SECURITY.md`).

**Deliberately not planned.** Drafting decisions or awards; contacting parties; training on
matter data by default or without the organisation's own policy (D-38); exposing decisions
through a conversational assistant.
