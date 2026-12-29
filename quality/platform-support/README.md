# Cross-platform, cross-device and complete product architecture

Every one of the existing and future permanent opportunity IDs has a target and delivery planning route. The [generated matrix](../../registry/platform-stack-matrix.csv) references the [20 delivery profiles and 22 target groups](profiles.json). A profile is a proposal, not proof of compatibility or implemented functionality. Title/division-derived routes for ideas must be checked against the actual requirements before building.

## Target strategy

- Target Windows (x64/ARM64), macOS (Apple silicon/Intel), Linux (x64/ARM64), ChromeOS, Android phones/tablets, iPhones and iPad. Where appropriate, include BSD, embedded/IoT, TV, wearable, AR/VR, automotive, consoles and future architectures. Record exact OS version, device, architecture, input method, display dimensions, application/engine/runtime and supported file formats.
- Prefer one shared domain model and independently usable local/offline-first implementations. For broad user-facing applications, use responsive accessible web interfaces/PWAs as one delivery option; qualify actual Chromium, Firefox and WebKit separately. Native clients, adapters and OS packages are additional choices when required. A browser test at a phone viewport is not a real iOS/Android hardware qualification.
- Test keyboard, mouse, touch, screen reader, responsive behaviour, zoom, file access/import/export, offline or poor-network operation, permissions, storage/backup/restore, upgrade and failure recovery as applicable. Check operating-system and architectural-specific dependencies, memory, compute limits and licensing. Do not silently claim all OS versions, every device or every host works.
- For a platform-specific native product, document exactly what is supported, the alternative portable route, and justified unsupported/irrelevant targets. Never weaken device security or create unsafe vehicle/medical/industrial interfaces to satisfy a target.
- Offer more than one useful distribution format when appropriate. Editable source and open interchange/accessible viewing formats are primary. Conversions require their own actual import, rendering, recalculation and compatibility evidence; an extension alone proves nothing.

## Full-stack completion by product type

| Stack layer | Required outcome |
|---|---|
| Presentation/frontend | Real intended workflow; responsive and accessible UI, editable files, native host surface, drawing/diagram, teaching material or usable design as appropriate. |
| Backend/domain logic | Actual calculations, business rules, validated code, real APIs and integrations where needed. For self-contained static assets, the source and deliverable are the product; an unnecessary server is not a quality improvement. |
| Storage and data | Real persistent data and migrations for recordkeeping applications, export and backup; a versioned file/source model suffices for static content or stateless tools when justified. |
| Integrations and identity | Real provider/host contracts, authorisation, isolation, error handling and privacy only where relevant. No mock counted as production functionality. |
| Security and rights | Threat/privacy/licence review, dependency and data handling, protected secrets, original/authorised content. |
| Deployment and operation | Reproducible installation, distribution/updates, hosting where appropriate, monitoring/recovery, support and documentation. |
| Engineering/design assets | Editable CAD/schematic/drawing source, BOM, tolerances, constraints, simulation, dimensional/manufacturing and physical verification where required. Mark concept or nonfabrication assets clearly. |
| Commercial delivery | Actual eligible offer, rights, tested download or fulfilment, customer approval, support/refund path and commercial release gates. |

Choose the smallest complete architecture per product. A local-first tool can be complete without a hosted backend; a transactional multi-user application cannot substitute a demo or stub for its data and server layers. Record each relevant stack layer and justify truly inapplicable layers. No duplicate repositories or gratuitous server/integration work.

## Multiple format choices, including design and creative assets

See the [creative asset production range](creative-asset-range.md) for existing OP IDs, original candidate packs, multiple formats and suggested monetisation. The source template, blueprint, schematic, design, model, audio or video remains editable wherever appropriate; exported derived files and packaging link to the original exact revision.

## Enforced review and reproducibility

```bash
python3 scripts/build_platform_stack_register.py
python3 scripts/build_platform_stack_register.py --check --output /tmp/platform-stack-report.json
python3 -m unittest discover -s tests -p test_platform_stack_register.py -v
```

The generated CSV is an indexed planning view of the existing register, not a second authority for build status. All IDs have a route and profile choices. A `built` or `released` product fails the gate without a [version-bound platform/stack record](records/README.md) covering every target and stack layer, evidence for supported targets and alternative/exception evidence for narrower scope. The core quality, licensing, independent acceptance and commercial gates remain separate. CI uploads the expanded matrix; structure and hashes cannot alone establish the truth of claims.

The actual initial qualification evidence includes eight workbooks and ten licensed editions (140 cell checks in LibreOfficeDev Calc) and 39 hosted Chrome interaction/download checks. This supports narrow tested scenarios only, not blanket support for Windows, macOS, stable LibreOffice, Microsoft Excel, WebKit, Firefox or mobile hardware. The matrix intentionally does not promote their platform or complete-stack status yet.
