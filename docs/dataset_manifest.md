# Dataset manifest

This manifest is the shared record for datasets considered or used by the project. **No datasets have been downloaded or selected as part of this scaffold.** Add a separate entry only after verifying its license, provenance, scope, and suitability. Do not commit credentials, private telemetry, or large raw datasets.

## Dataset record template

| Field | Required information |
|---|---|
| Dataset name | Official name; use `TBD` until selected |
| Source | Publisher and canonical URL/reference; record access date |
| Version | Publisher's version/date or checksum for the approved local copy |
| Purpose | Intended experiment or detection task; avoid claims beyond the labels |
| Owner | Team member responsible for provenance, access, and updates |
| License / terms | License and any use, redistribution, or attribution restrictions |
| Data handling | Whether public, synthetic, anonymized, or sensitive; storage location |
| Preprocessing | Reproducible transformations, filtering, label handling, and split strategy |
| Dataset split details | Training, validation, and testing proportions or strategy; random seed if applicable; whether the split is stratified, chronological, or another documented method; precautions taken to prevent data leakage. The split strategy must be selected according to the dataset and detection task, rather than assuming one fixed percentage for every dataset. |
| Known limitations | Coverage, class imbalance, label quality, temporal leakage, and domain gaps |
| Validation | How data integrity and preprocessing were checked |

## Current inventory

| Dataset name | Source | Version | Purpose | Owner | Preprocessing |
|---|---|---|---|---|---|
| None selected | Not applicable | Not applicable | No dataset work has been performed | Developer 1 (proposed owner) | Not applicable |

Do not treat synthetic examples in `alert_format.json` as a dataset or model evaluation.
