# Team 11: Outcome Language and Appellate Classification

NYU Machine Learning final project: a controlled investigation of New York
private-property slip/trip-and-fall appellate opinions. We classify the **current
published appeal** as affirmed (0) or reversed/vacated (1), not future judgments.

## Teaching team: start here

- **[Reproduction guide](experiments/feedback_controls/README.md)** — fresh setup, verification, independent reruns and optional encoder extraction.
- **[Executed final notebook](experiments/feedback_controls/Team_11_Feedback_Experiments.ipynb)** — methodology, controls, results, error analysis and limitations; 16 executed code cells.
- **[Final test metrics](experiments/feedback_controls/final/results/metrics.csv)** and **[development metrics](experiments/feedback_controls/results/metrics.csv)**.
- **[Frozen final protocol](experiments/feedback_controls/final/inputs/protocol.json)** and **[reviewed manifest](experiments/feedback_controls/final/inputs/reviewed_manifest.jsonl)**.

The final results are merged into `main`. The submitted experiment snapshot is
commit `55b6ed7c0ecd1ef459f8e8b3d4d569b17af92f64`; later documentation and helpers
do not replace those results. The PDF report and video are submitted separately.

## Completed study

We annotated 506 candidates in batches A/B/C. Batches are **not** evaluation splits.
The final release has **278 training (2010–2020), 42 validation (2021–2022), and
50 test records (2023–2024)**. Original matched development fits used 279 training
records; the final fit removes one approved duplicate. The 54 disputed B/C
eligibility cases remain excluded. Review confirmation is recorded for Yinkui Yu,
November 19, 2026; this is not a new blinded inter-human agreement study.

Models: majority prediction, TF-IDF logistic regression, linear SVM, and frozen
LEGAL-BERT with a linear classifier. Experiments include FULL/MASKED comparisons,
five-seed matched random removal for LR and LEGAL-BERT, fixed-C checks, masking and
chunk ablations, learning curves, and passage audits. We report accuracy, balanced
accuracy, macro F1, confusion matrices, class counts and paired family-bootstrap intervals.

All masked models reach 70% test accuracy versus the majority baseline's 68%, but
their class recalls differ. Masked LEGAL-BERT has 74.63% balanced accuracy and 0.694
macro F1; LR has 66.36% and 0.661. Their ranking reverses on validation. Matched
removal supports a targeted-removal penalty for LR on test, while LEGAL-BERT's
test contrast is uncertain. Masking can remove reasoning as well as outcome cues.

## Quick reproduction

After cloning and activating a Python environment following the guide:

```text
python -m pip install -r experiments/feedback_controls/requirements-reproduce.txt
python -X utf8 experiments/feedback_controls/reproduce.py --output ../team11-reproduction
```

The runner rebuilds preprocessing and classifier experiments using included frozen
embeddings, recomputes uncertainty, executes the notebook, and compares predictions
with the submission. It uses a **new sibling directory**, preserving this checkout's
scientific artifacts. No CourtListener token, GPU or model download is required.
Replaying the fixed test protocol is reproduction, not a new independent evaluation
or permission to tune on that test set.

## Historical work

Earlier provisional and MVP materials remain for provenance. Their pending-review
notes describe earlier checkpoints, not the final release.

- [Batch A MVP](experiments/mvp_a/README.md)
- [Annotation workflow and codebook](annotation/README.md)
- [Batch A candidates](annotation/downloads/batch_A.zip), [B](annotation/downloads/batch_B.zip), [C](annotation/downloads/batch_C.zip)
- [Earlier repository overview](https://github.com/rweng18/legal-judgment/blob/55b6ed7c0ecd1ef459f8e8b3d4d569b17af92f64/README.md)
