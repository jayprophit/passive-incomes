# Product quality, editorial refinement and commercial acceptance

This implementation guide supplements the [canonical portfolio-wide refinement and verification standard](../quality/README.md); that lifecycle remains authoritative, including independent review and version-bound release gates.

Every opportunity uses its existing permanent ID. Every published artifact has its own immutable digest, qualification evidence and explicit limitations. Refinement is a substantive improvement process, not an attempt to disguise authorship or bypass AI detection. AI assistance disclosures and attribution remain intact.

## Quality gates for each product

| Gate | Required result |
|---|---|
| Purpose and relevance | Identify one real user task, inputs, outputs, boundaries and first-use instructions. Remove generic introduction, empty promises, and decorative filler. |
| Editorial refinement (de-slop/de-fluff) | Use precise, natural wording; remove needless repetition, jargon, generic hype and redundant headings. Preserve necessary warnings, attribution and meaningful common instructions. |
| Deduplication and de-bloating | Reuse canonical implementations and source data, validate identifiers, avoid duplicate products and unnecessary features. A bundle or delivery edition does not create a new product ID. |
| Grounding and fact-checking | Trace material factual claims, prices, calculations, licences and compatibility claims to verifiable source evidence. Record unknowns. No invented clients, endorsements, credentials, metrics, or financial results. |
| Usability and accessibility | Concrete first-use workflow and synthetic or user-authorised examples with expected results; test actual target environment, keyboard and relevant accessibility. Distinguish a test kernel from UI behavior. |
| Functional and security assurance | Run positive, negative, boundary and regression tests; inspect permissions, private data handling, dependency and archive safety. Preserve prior bytes and evidence when repackaging. |
| Commercial delivery | Actual rights and permitted distribution, accurate offer, real buyer evidence, authorised checkout/fulfilment, support and refund path, operating costs and evidence of release. A synthetic receipt is not a payment. |
| Independent acceptance | Record the candidate revision, applicable reviewer, actual results and remaining defects. Never mark a product commercially released merely because lint, static review or local tests pass. |

## How to apply the standard

- [Quality register](../registry/product-quality-register.csv): one record per catalogue ID, including unbuilt ideas and canonical asset specs. Existing product entries link their exact reviewed artifact and first-use guide.
- [Batch 006 bounded audit](../products/evidence/batch-006-quality-audit.json): actual file/member counts, ZIP and workbook inspection, syntax, structural and narrowly defined wording flags. Zero flags does not mean absence of every quality issue, false claim or security defect.
- [Delivery editions](../products/evidence/batch-006-delivery-editions.json): full MIT licence and cell-by-cell synthetic examples packaged alongside eight unchanged original workbooks and two original component bundles. No new opportunity IDs or proprietary rights claimed. The native spreadsheet acceptance instructions are not evidence that Microsoft Excel ran.
- [Commercial release checklist](../commercial/release-checklist.md): real evidence and separate approval before release.

Rebuild and verify the quality register, landing guides and delivery editions locally:
```sh
python scripts/build_quality_delivery.py
python scripts/build_product_quality.py
python -m unittest discover -s tests -v
```

The generators require actual artifact content and test evidence. For a new standalone artifact type, add a specific first-use review rather than inventing a generic example. When a prior artifact changes, publish a separately versioned candidate and preserve historical files/manifests. These automated checks supplement, never replace, an independent factual, design, accessibility, security or commercial review.

## Current qualification boundary

Batch 006 reviews all 82 existing public prototypes, covers all 795 opportunities in its quality register, and fixes the self-contained distribution-packaging gap for the ten spreadsheet-related entries. The original 72 other packages already contain the exact repository MIT licence. The two canonical assets remain specification work; the 711 remaining ideas have planned gates, not performed checks. Actual customer and native-target validation, applicable rights, sale and payment evidence remain outstanding. No investment or business transaction has been performed.
