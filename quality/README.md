# Product refinement and verification standard

Applies to every current and future catalogue entry, individual deliverable, bundle component, product description, design, documentation, source code, integration, data set and commercial offer. Apply the same standard to internally authored, AI-generated and externally sourced work. Preserve permanent IDs, source history, licensing, authentic voice and necessary repeated safety information.

## Required lifecycle

Generate → Deslop → Deduplicate → Ground → Fact-check → Refine → Validate → Verify → Publish

| Stage | Work and evidence |
|---|---|
| Generate | Identify the customer, task, constraints, existing canonical assets and acceptance criteria. Record provenance, version, inputs, rights and original scope. |
| Deslop | Humanise and naturalise prose; de-AI, de-fluff, de-jargonise, de-genericise and de-bloat. Replace vague claims with specific inputs, outputs, examples and limitations. Remove unjustified code, features and abstraction only with regression evidence. Do not conceal AI origin or remove appropriate attribution. |
| Deduplicate | Review repeated wording, overlapping features, boilerplate, data, packages and code. Consolidate genuinely equivalent functionality; retain useful shared standards, independent tests, accessibility and safety instructions. Preserve redirects, IDs and provenance. |
| Ground | Link each material claim, estimate, formula, requirement and design decision to authoritative evidence, actual artifact or clearly labelled assumption. Record scope, source/version, date and uncertainty. |
| Fact-check | De-hallucinate claims: verify facts, calculations, citations, licence obligations and actual feature availability against reliable sources and runtime evidence. Remove unsupported claims or label hypotheses. Refer regulated, scientific and safety matters to suitable qualified review. |
| Refine | Align voice and meaning to the audience; improve precision, structure, examples, usability and visual design. Refactor, decompose, eliminate dead code, reduce overengineering, harden and replace mocks with real qualified integrations only when required. Measure regressions and preserve intended behaviour. |
| Validate | Reproduce specific user workflows, edge cases, compatibility, accessibility, security, performance and failure behaviour as applicable. Record tools, inputs, exact outputs, environment and failures. Distinguish static analysis, synthetic tests, simulation and actual execution. |
| Verify | Separate reviewer reproduces material tests, compares claims with evidence, and checks scope and missing work. Report conflicts, limits and unresolved issues. Separate account names in JSON are not proof of independence. |
| Publish | Record authorised, version-pinned publication/release readiness and evidence of actual publication where appropriate; do not invent releases, sales, dates or approvals. A built product need not be a commercially released product. |

## Product-specific application

- **Spreadsheets and administration:** check formula results with ordinary, blank and boundary inputs; distinguish estimated gross pay from payroll/net pay; test supported actual spreadsheet applications, error handling, clear inputs and instructions.
- **Software, plugins, AI and automation:** inspect real code and dependencies, remove truly dead code, compare before/after behaviour, verify real interfaces and isolation, test adverse paths. No mock integration counted as production operation; no generated test count treated as functional acceptance by itself.
- **Digital templates, creative assets and education:** edit copy for the actual learner/customer and use case; check layout, navigation, accessibility, editable formats, examples, rights and accuracy. Only distribute rights-cleared original assets or permitted material.
- **Science, research, engineering and physical designs:** evidence, citations, dimensional accuracy, independent technical review, safe scope and actual prototype/simulation distinction.
- **Financial, property, trading and investment tools:** independently check inputs, calculations and assumptions; distinguish neutral education/recordkeeping from advice, guarantees, execution or capital-dependent returns. No financial execution.
- **Commercial pages, marketing, services and bundles:** disclose exact free/paid differences, actual components and compatibility; check price hypotheses, claims, rights, real demand and delivery. No imaginary customer feedback or revenue.
- **Canonical external assets:** audit the exact source repo, path, revision and licence. Reuse instead of forking duplicate implementations; apply the same evidence requirements in the source project.

## Automated portfolio screening

Run after catalog generation from the repository root:

```bash
python3 scripts/audit_product_quality.py --output /tmp/product-quality-report.json
python3 -m unittest discover -s tests -v
```

The report enumerates every current opportunity ID, linked offer and every registered local prototype package; flags exact normalized recurring fields, possible duplicate titles, evidence-sensitive claims, unfinished markers and missing information; inspects pinned package bytes, bounded ZIP members, workbook XML, Python AST and JSON. Flags are review leads, **not** findings that prose is AI-generated or facts are false. Shared requirements may be intentional. It does not execute packaged source, recalculate spreadsheet formulas, verify full visual/accessibility fidelity, independently fact-check prose, discover all code duplication or verify externally hosted implementations. No automated bulk rewrite or removal.

The CI check fails on structural defects; heuristic flags create review work. The full per-ID report is emitted by CI as a downloadable run artifact. Technical stages remain authoritative in `registry/built-products.csv`. Existing prototypes and specifications remain in those stages rather than being dishonestly promoted or demoted. All new promotions to built/released require a completed, version-bound quality record; mere presence of fields does not establish factual truth or reviewer identity.

## Review queue and prioritisation

1. Repair structural/security or rights defects first. Then qualify eight pilot offers for actual customer workflows, specifically OP-001, OP-010 and OP-011 where applicable.
2. Process remaining prototypes in registry priority order. Review both prose and deliverables, use source evidence, reproduce functionality, and record outstanding native-app, integration and independent-review gates.
3. Audit canonical specifications against actual pinned source. For ideas without artifacts, refine the requirements and market rationale before building, not by pretending a package exists.
4. Repeat as artifacts, requirements or evidence change. Update the pinned quality record; do not carry stale verification to a different artifact.
5. For commercial launch, also complete the [commercial release checklist](../commercial/release-checklist.md). No expenditure, public commercial listing or live payment is authorised by these records.

Use the [review template](review-template.json.example) and [review record instructions](reviews/README.md).

## Reusable engineering handoff

Genesis, Ergynth, Aetherius ONE, Aetherius OS, Hive Mind, Agent-Bridge, Agent-Bridge-Comm and MAT can apply this same nine-stage contract through their own independent local orchestrators and federated collaboration interfaces: generate a scoped working candidate, refine without destroying provenance, attach content/code-specific checks, collect evidence keyed to exact source revisions, delegate independent verification and publish only under appropriate approval. Reuse existing local security, budget and acceptance systems; do not create a mandatory central authority. This policy is portable; it is not evidence of implementation in another repository.

## Initial evidence baseline

The [29 December 2026 audit and persistent per-ID queue](baselines/2026-12-29/README.md) record the first full hosted screening result and the subsequent OP-089 flag disposition. Use fresh reports for new changes.
 
## Batch 006 implementation

See the [quality implementation guide](../docs/product-quality-standard.md), [per-ID quality register](../registry/product-quality-register.csv), [bounded audit](../products/evidence/batch-006-quality-audit.json), and [licensed edition manifest](../products/evidence/batch-006-delivery-editions.json). These are partial, reproducible screening and editorial/package improvements, not completed independent review records.

## Native and pilot workflow evidence

[Native spreadsheet and workflow qualification](dispositions/spreadsheet-native/README.md) records actual Calc recalculation against the pinned licensed delivery editions, separate from native Microsoft Excel and independent acceptance. See also [pilot browser verification](dispositions/pilot-browser/README.md) and [prompt, creator and local CMS workflow checks](dispositions/pilot-workflows/README.md).

## Cross-platform and full-stack evidence gate

The [platform and full-stack standard](platform-support/README.md) applies to all current and future opportunities. The [generated per-ID matrix](../registry/platform-stack-matrix.csv) is a planning index; passing structural checks does not prove compatibility or completed functionality. See the [original creative asset range](platform-support/creative-asset-range.md) for multi-format candidate products.
