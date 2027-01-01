# Test matrix

`pytest` runs everything; no network, model or ELI installation is needed.

| Area | File | What it establishes |
|---|---|---|
| Gates | `tests/unit/test_gates.py` | one passing check never verifies; failures hold; dependents hold; human results and overrides |
| Citations, dates | `tests/unit/test_citations_and_dates.py` | every pack recognises its own examples; no pack claims validation |
| Parsers, ingestion | `tests/unit/test_parsers_and_ingestion.py` | each format; unreadable files refused; originals immutable |
| Current law | `tests/unit/test_current_law.py` | overruled, stale, unknown, versions of legislation, civil-law policy |
| Policy, boundaries | `tests/unit/test_policy_and_boundaries.py` | prohibited actions; core controls cannot be disabled; outcome wording; injection patterns |
| Audit | `tests/security/test_audit.py` | missing key, tamper, removal, truncation, anchor forgery, rollback, minimisation |
| Access | `tests/security/test_access.py` | role + membership + profile; denials recorded; cross-matter; humans only; closure |
| Network, injection | `tests/security/test_network_and_injection.py` | egress refused; per-host windows; flagged file never reaches a model |
| Lifecycle | `tests/integration/test_lifecycle.py` | ingest to release; report integrity; restart; tampering blocks approval |
| Gold matter | `tests/evaluation/test_gold_matter.py` | each planted defect caught for the stated reason; scorecard |
| Model mode | `tests/evaluation/test_model_mode.py` | a misbehaving model contributes nothing unverified |
| Edition | `tests/edition/test_edition_contract.py` | ELI v3 contract; refused actions; no decisions or content via the host |
| Authentication | `tests/security/test_authentication.py` | a name alone is refused; no acting as someone else; decisions need step-up; sessions; the CLI with no harness |
| Chat, agents, sign-in | `tests/integration/test_chat_agents_signin.py` | grounded chat; agent mandates; passphrases; governed model change |
| Desktop application | `tests/gui/test_gui.py` | the window driven headlessly as a signed-in person |
| Registers | `tests/governance/test_registers.py` | registers match code and tests |
| Documents | `tests/governance/test_documents.py` | every test and organisation action is listed; every link leads somewhere |
| Server, rules | `tests/api/test_api.py` | same rules as other front ends; no route without credentials; the whole lifecycle over HTTP |
| Server, protection | `tests/api/test_server_security.py` | cookie and CSRF; host, origin, size and rate checks; headers; lock-out; second factor; TLS rules; no path or network disclosure |
| Browser application | `tests/web/test_web_app.py` | a real browser engine against a real TLS server: sign-in, every screen, a decision with step-up |
| Roles on a matter, redaction | `tests/security/test_matter_roles_and_redaction.py` | a role on a matter narrows and never widens; only the lead manages the team; withheld material in lists, passages, findings, chat and the evidence pack; masking; oversight without content; drafted arguments scoped to what they rest on |
| Compliance, routine checks | `tests/governance/test_compliance_and_checks.py` | every requirement met, waiting or due, never partial; forms from the templates; step-up; review dates; training; retention enforced; the evaluation; drafted documents; an overruled authority after approval and an altered original each open an incident; results never show a matter to someone not on it; incident deadlines |
| Guidance | `tests/integration/test_guidance.py` | each stage of a matter points to the next thing to do, for the right person |
| Plain words | `tests/unit/test_plain_words.py` | every state, hold reason, check, action and role a person is shown has words, and a tone |
| Guidance over the server | `tests/api/test_guidance_api.py` | words, guide, team roles, compliance with step-up, checks and oversight over HTTP |
| Command line, guidance | `tests/integration/test_cli_guidance.py` | status, roles, compliance and checks as real invocations |
| Images read by OCR | `tests/integration/test_ocr_images.py` | an image file known by its bytes; read and marked (OCR) with its confidence; low confidence or nothing read holds; never guessed; an image left unread earlier is read again |
| Notifications | `tests/integration/test_notifications.py` | only those who can act are told; they follow the work and go when it is done; nobody marks another's; two people on the server each see their own; a closed matter asks nothing |
| Laws and standards | `tests/integration/test_frameworks.py` | packages chosen per matter, told to the model, enforced, confirmed and reported |
| Human stages | `tests/integration/test_human_stages.py` | review, release preparation, recipient approval and delivery each recorded when a person does it; work held or reliance suspended until a decision-maker lifts it |
| Stopping a run | `tests/integration/test_stopping.py` | the step at work ends at its next answer, document or issue; nothing saved afterwards undoes the stop |
| Parties | `tests/integration/test_parties.py` | each party's people see what is served on all and what their own side filed, and never the tribunal's analysis |
| Released reports | `tests/integration/test_released.py` | only named recipients read and copy them; a suspended or altered report stops it |
| New authorities in the report | `tests/integration/test_report_fair_procedure.py` | an authority no party cited is said to be new to the dispute |
| Scanned pages | `tests/integration/test_ocr_pages.py` | a page that is only an image is read and marked, or holds the run |
| Training a model | `tests/integration/test_training.py` | off by default; each decision by the person the law expects; an erased matter stops the models trained on it |
| Holds | `tests/governance/test_hold_review.py` | the person sees the words or the original that caused a hold |
| Real matters | `tests/governance/test_deployment_gate.py` | none starts, is approved or leaves without an authorisation in force, signed by two different leads |
| Reliance | `tests/governance/test_reliance_blocks.py` | an approved report stops leaving when its law fails, until a named reviewer ends that |
| Incident deadlines | `tests/governance/test_incident_clocks.py` | counted from awareness, with an owner and a stand-in |
| Preservation | `tests/governance/test_preservation.py` | nothing under a hold is deleted; every disposal leaves a receipt |
| Retention, reviewers | `tests/governance/test_retention_and_reviewers.py` | each matter's own period enforced; nobody reviews their own work |
| Closed matters | `tests/governance/test_archive_and_reopen.py` | archived encrypted, restored exactly, or destroyed by key |
| Evidence of each control | `tests/governance/test_control_evidence.py` | each run's pack carries every field the five controls must leave |
| Encryption at rest | `tests/security/test_database_encryption.py` | nothing of a case readable in the database files; a wrong key refused; an older plain database converted |
| Files and erasure | `tests/security/test_private_files_and_erasure.py` | files private to the person running it; deleted text gone from the files too |
| Hard offline | `tests/security/test_hard_offline.py` | the kernel refuses network access, child processes included |
| Every route, every person | `tests/security/test_route_sweep.py` | no response carries material the caller is not cleared for; nobody acts beyond their role |
| Server from the desktop | `tests/api/test_hosted_server.py` | started and stopped only by an administrator or a judge, with the passphrase again |
| What ELI v3 is given | `tests/edition/test_shared_preferences.py` | working preferences only, when switched on; nothing about a person or a matter |
| Live legal databases | `tests/unit/test_live_sources.py` | the EU and UK services' answers, as recorded; no live service is contacted |
| Searching by meaning | `tests/unit/test_semantic_search.py` | what meaning may change and what it may not; the benchmarks |
| Models and ELI v3 | `tests/unit/test_gguf_and_bundle.py` | a GGUF file run in process; ELI Legal found and opened by ELI v3 |
| Placing a model | `tests/unit/test_model_placement.py` | sized to the card and memory free now; a card tested before it is used |
| Processor, memory, graphics | `tests/unit/test_usage.py` | read on every system and every maker's card |
| Reports as files | `tests/unit/test_renditions.py` | what the Word and PDF copies hold; never a blank PDF |
| Licence | `tests/unit/test_licensing.py` | the trial, an ELI Legal key and an ELI v3 key that includes it |
| Which data is served | `tests/unit/test_serving_the_right_data.py` | test data is not served where an installed copy's data exists |
| Daily checks, release audit | `tests/unit/test_system_timer_and_supply_chain.py` | the checks run with nothing open; a release needs a clean audit and carries a bill of materials |
| Dependencies | `tests/unit/test_lock.py` | every dependency at an exact version on every system |
| Linux libraries | `tests/unit/test_system_libraries.py` | every missing one named at once, with the command that adds them |
| Linux build | `tests/unit/test_check_bundle.py` | a build carrying half of a library pair is refused |

Set `ELI_V3_ROOT` to a real ELI v3 checkout to add a contract check against its own loader.
