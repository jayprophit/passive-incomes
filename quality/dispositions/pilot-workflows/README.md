# Specific pilot workflow checks: OP-006, OP-768 and OP-784

Source revision: `5359aaeec389e2f36ee65f44c952fb53ac6c6b1a`. Pinned original package hashes are validated against `commercial/offer-previews/offers.json` before reading or executing any fixture. All three workflow tests passed locally using Python 3.12.16; repeat:

```bash
python3 -m unittest discover -s tests -p test_pilot_workflows.py -v
```

## OP-006 — AI engineering prompt pack

A contextual editorial check found twelve distinct work instructions and one intentionally shared evidence-and-handoff return contract. Keep that repeated contract: it is how the templates consistently distinguish proposed work, actual results, risks, and required permission. The three common context placeholders are present exactly once in each prompt.

Example use: select the defect-reproduction prompt for a reported failed download; supply the exact candidate revision, expected artifact hash, actual mismatch, authorised local test and zero spending. Use the separate functional/adversarial test prompt to specify the regression. Do not blindly combine every prompt or claim that the model has verified the result. No provider calls or actual model-behaviour tests were performed.

## OP-768 — creator editorial and production kit

A synthetic manual record workflow successfully populated and round-tripped one row using each exact blank CSV schema. Use Content_ID `DEMO-01` in the editorial calendar, asset register and performance table. The sample asset has ID `DEMO-ASSET-01`, an original synthetic diagram, and explicit no-publication permission boundary. Fictional performance inputs: 100 impressions, 20 views, 5 clicks, 1 conversion, £0 attributed revenue. This is example data, not customer, publication or analytics evidence. The matching Content_ID enables a manual join. The template does not implement an automatic data validator, analytics connector or publisher.

## OP-784 — local CMS plugin starter

The actual shipped local Python CLI was executed on a temporary source containing extra spaces and literal script markup. The allowed tidy plugin normalised whitespace; HTML escaping kept markup inert; a disallowed plugin and same-path source overwrite were rejected, existing bytes remained unchanged, and the no-plugin mode retained ordinary spaces. No source or output outside the temporary directory was used.

This is a local allowlisted text transformation example, not compatibility evidence for WordPress or an arbitrary third-party plugin sandbox. Further integration, user feedback, licensing of any new additions, real buyer fit, independent review and commercial release remain separate gates.
