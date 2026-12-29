# OP-089 — task status false-positive disposition

Artifact: `products/OP-089/OP-089_Business_Project_Import_Templates.zip`, SHA-256 `bc9f726a80ec25941ab214afdceab8f9c1cdaad37cfbe9af2463bfb5a2fb658e`. Downloaded from the tested merged source and matched the reported digest.

The broad placeholder detector flagged two archive members. Inspection established:

- `schema.json`: field `State` on the task table permits `enum:todo|doing|done`. The token is part of a real schema.
- `example/tasks.csv`: a synthetic task has state `todo`. This is valid example data, not a developer placeholder.

Disposition: **retain both**. Do not change the state enum or erase the demo solely to silence a text heuristic. Preserve the raw screening signal and this version-bound explanation rather than blanket-suppressing TODO warnings.

## Actual content and product-specific refinement

Import the project CSV before the task CSV. Relate tasks to projects using Project_ID. The downloadable package contains two blank templates, two synthetic examples, a machine-readable schema, a local Python validator and usage instructions. It is a neutral data import starter, not a native hosted workspace or automatic integration. Use text-safe import settings; never include private client information. Offer paid workspace-specific adaptation only after qualifying the actual target application and customer needs.

Executed the shipped validator directly with seven synthetic cases using the pinned package. [Recorded results](validator-rehearsal.json): valid todo accepted; unknown state, unresolved project, invalid date, missing required task text, wrong row width and duplicate task ID rejected. No code or original artifact was changed.

Outstanding: supported target workspace import and relation mapping, user documentation/compatibility, duplicate/deduplicated workflow comparison, date-order requirements, permission/data-handling checks, customer validation and separate verification. These seven checks and the narrow signal disposition do not constitute a complete product review or independent acceptance. Retain prototype stage.
