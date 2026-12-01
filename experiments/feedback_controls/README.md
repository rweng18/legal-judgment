# Team 11: feedback experiments and reviewed final evaluation

Experiments finalized November 20, 2026; reproduction guide updated November 30.
Start with **[the executed notebook](Team_11_Feedback_Experiments.ipynb)**. The report
is submitted separately. All notebook figures are included under `results/figures/`.

## Teaching-team quick start

Use Git and Python **3.11–3.13** (validated with 3.13.3 on Windows). Clone the **whole
repository with history**, not just this folder, a shallow clone or GitHub's Download
ZIP: preprocessing reads canonical Git objects and imports historical shared modules.

```text
git clone https://github.com/rweng18/legal-judgment.git
cd legal-judgment
```

Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r experiments/feedback_controls/requirements-reproduce.txt
python -m pip check
```

If activation is restricted, use `.\.venv\Scripts\python.exe` instead of `python`
below; no execution-policy change is needed. Substitute `py -3.12` if appropriate.

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r experiments/feedback_controls/requirements-reproduce.txt
python -m pip check
```

Check `python --version` first. Use a supported interpreter so the pinned libraries
have compatible wheels. Run all following commands **from the repository root**.
Core numerical versions match the original experiment; resolved runtime versions
are recorded in the independent run. Allow several GB for the repository copy and
environment. The default path needs **no CourtListener token, GPU, PyTorch or model
download**; it uses the included frozen encoder arrays.

### A. Verify the saved submission

```text
python -X utf8 experiments/feedback_controls/verify_all.py
```

Expected: `All saved experiment contracts passed`, with **126 development conditions
/ 5,292 predictions**, **21 final conditions / 1,050 predictions**, 370 reviewed
records and 9,880 word-budget checks. Verification recomputes metrics from saved
predictions and checks hashes, embeddings and splits. It writes only
`results/complete_verification.json`; it does not refit models or change frozen data.
Do not use Python `-O`, which disables scientific validation assertions.

### B. Reproduce all classifier experiments (recommended)

```text
python -X utf8 experiments/feedback_controls/reproduce.py --output ../team11-reproduction
```

The destination must be a **new directory outside this repository**. The runner
clones the current committed `HEAD` locally (not unstaged edits), preserves the
copied reference outputs, then performs these steps:

1. Verify the submitted artifacts and rebuild development masks, random controls,
   and revised masks; compare regenerated text and removal-log hashes.
2. Refit the lexical and LEGAL-BERT linear classifiers, using included frozen
   embeddings: all 126 development conditions, including fixed-C, same-fitted
   diagnostics, mask components, deduplication, chunk ablations and learning curves.
3. Recompute bootstrap intervals and passage audits; replay all 21 fixed final-test
   conditions using the accepted 278-training/50-test protocol.
4. Compare new class predictions, metrics and confidence-interval endpoints with
   the submission; regenerate figures from new metrics and execute all 16 notebook cells.

Accepted review decisions and the final protocol are reused, not re-adjudicated.
The runner does **not** call `final_test.py freeze`. Original code-hash and overwrite
guards stay intact: only the copied run has a fresh result destination. This is
replication of an already evaluated test, **not** a new independent test or tuning.
The source checkout's scientific files remain unchanged.

The default path should take minutes on a typical laptop; runtime depends on the
machine. Use `--skip-notebook` only to omit notebook execution. Outputs:

```text
../team11-reproduction/
  reproduction.json                    # status, software, source commit, timing
  comparison.json                      # case-level changes and numerical differences
  logs/                                # one log per stage
  reference/                           # submitted inputs and outputs from copied clone
  worktree/experiments/feedback_controls/
    results/                           # regenerated development outputs
    final/results/                     # replayed final-test outputs
    Team_11_Feedback_Experiments.ipynb  # re-executed notebook
```

Success is `status: "passed"`, `source_artifacts_unchanged: true`, zero changed class
predictions and metric/interval differences below `1e-10`. Decision-score differences
are reported separately. Timestamps, runtime, figure pixels and JSON byte hashes
need not match. Exit code **2** means the run completed with numerical or prediction
differences; inspect `comparison.json`. Other nonzero exits identify a failed stage
in `logs/` and `reproduction.json`. Do not tune settings to conceal discrepancies.

### Verified reproduction

On November 30, 2026, the default workflow passed in a newly created **Windows / Python
3.13.3** environment installed from `requirements-reproduce.txt`. All **6,342 class
predictions**, reported metrics, decision scores and bootstrap interval endpoints
matched exactly across 126 development and 21 test conditions. All **16 code cells**
executed, and source scientific artifacts remained unchanged. The isolated rerun took
about **one minute** on the validation machine, excluding environment installation.
The existing-output and invalid-destination guards were also checked.

See [the machine-readable validation record](reproduction_validation.json), including
the exact tested commit and dependency versions. This validates the cached-feature
path; it is not a claim that optional full encoder extraction was rerun or that every
operating system has been tested. The optional checkpoint downloader was separately
checked against the public pinned revision, and all three original SHA-256 values
matched; full encoder extraction was not repeated for this documentation update.

### C. Optional: regenerate LEGAL-BERT features too

Path B refits every reported classifier condition. This additional path also
reproduces encoder extraction, which is substantially slower (original development
extraction recorded about 28 minutes). Install CPU PyTorch and the encoder dependencies:

```text
python -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r experiments/feedback_controls/requirements-encoder.txt
python -X utf8 experiments/feedback_controls/download_checkpoint.py --output ../team11-legal-bert
python -X utf8 experiments/feedback_controls/reproduce.py --output ../team11-reencoded --reencode --snapshot ../team11-legal-bert
```

The public checkpoint is `nlpaueb/legal-bert-base-uncased`, revision
`15b570cbf88259610b082a167dacc190124f60f6`. The downloader verifies original SHA-256
values for `config.json`, `vocab.txt` and `pytorch_model.bin`; no model token is
required. Allow roughly 440 MB for weights plus PyTorch and cache space. Extraction
then runs offline with slow `BertTokenizer`, 510 content tokens per chunk, no overlap,
and a frozen encoder in evaluation mode. Content-token-weighted pooling excludes
special tokens and padding; first-chunk arrays are also rebuilt. No fine-tuning occurs.
Hardware-dependent floating-point differences are possible and will be reported.

If the CPU index lacks a wheel for your platform, install that platform's official
PyTorch **2.9.1** wheel instead. The cached-feature path avoids this dependency.

### Troubleshooting and reproduction scope

- **Missing imports:** check `python -c "import sys; print(sys.executable)"` and install
  requirements in that interpreter's environment.
- **Missing Git objects/shared files:** use a full clone. For a shallow clone, run
  `git fetch --unshallow origin` before rerunning.
- **Checksum failures:** do not reformat frozen JSON, scripts or opinions. The runner
  disables line-ending conversion in its copy. Try a clean full clone if an editor
  or archive changed the submitted bytes.
- **Protocol already frozen / test already evaluated:** intentional guards. Use
  `reproduce.py`; do not delete outputs in the original checkout.
- **Destination exists:** choose a new `--output` name. Failed runs are kept for diagnosis.
- **Notebook kernel denied:** local Jupyter requires processes and local sockets.
  `--skip-notebook` still reproduces classifiers but does not check notebook execution.
- **Download unavailable:** path B works without encoder weights.
- **Historical pending/provisional notes:** old protocols retain their historical
  wording. The accepted status is in `final/inputs/`; do not rewrite review records.

This workflow reproduces the **accepted dataset and fixed experiments**. It does not
redo CourtListener retrieval, request LLM annotations, or conduct a new legal review.
Training-family hyperparameter selection preceded this final study; the runner holds
the selected C values fixed as the reported comparisons did. Original selection
records are in `experiments/provisional_abc/runs/abc_complete_provisional_v1/selection.json`.
Executing the notebook alone only refits one development LR example and checks saved
outputs; it is not a full experiment rerun. New masks, labels or model selection
would require new held-out data for independent evaluation.

## What is complete

All planned experiments are executed: expanded FULL/MASKED replication, fixed-C=1 sensitivity, five-seed matched random removal for **both LR and LEGAL-BERT**, the 2×2 masking-component ablation, first-chunk versus all-chunk features, separate deduplication/masking sensitivities, nested family learning curves, and prediction changes linked to the eight-case passage audit. A separate diagnostic holds the fitted FULL classifier fixed.

After Yinkui Yu's review confirmation (review date **November 19, 2026**), the final release and protocol were frozen and the reserved test was evaluated once. The final fit uses **278 training cases**, with **42 development-validation cases** kept out of fitting and **50 test cases** (34 affirmed, 16 reversed/vacated). No additional duplicate/related-appeal corrections were supplied. The approved Mann duplicate NY-6112018 is removed, retaining NY-4306359. The 54 disputed B/C eligibility cases remain excluded.

Review confirmation is recorded in `final/inputs/human_review_confirmation.json`, with the user's exact statement, the scope interpretation stated in chat, and the source revisions supporting the accepted labels. It is user-confirmed review, not a new blinded inter-human annotation experiment. The original draft annotations and provisional releases remain historical artifacts. Older templates under `review/` are not outstanding requests: the confirmation and frozen manifest supersede them for this release.

## Main findings

| Balanced accuracy | LR | LEGAL-BERT |
|---|---:|---:|
| Validation FULL | 82.12% | 88.12% |
| Validation MASKED | 53.65% | 50.35% |
| Validation random-removal mean | 74.28% | 75.62% |
| Test FULL | 81.80% | 89.52% |
| Test MASKED | 66.36% | 74.63% |
| Test random-removal mean | 76.88% | 80.37% |

The targeted mask hurts more than quantity-matched random removal in development. On test, LEGAL-BERT's random-minus-mask difference is much smaller: **5.74 points, paired 95% interval −7.06 to 19.31**. LR's corresponding test difference is **10.51 points, interval 2.76 to 20.24**. This supports a cautious account of information loss, not a pure measurement of outcome leakage or a definitive model ranking.

All three masked models have **70% test accuracy**, versus a 68% majority baseline, but different class recalls. Report accuracy, balanced accuracy, macro F1, confusion matrices and class counts together. The notebook includes every requested metric.

## Evidence map

- `inputs/protocol.json`: original frozen development protocol, 279/42 cases. Its provisional status is historical and intentionally preserved.
- `inputs/quality_v1/`: approved, uniform rule corrections and matched controls, frozen separately.
- `results/metrics.json`, `predictions.jsonl`: **126 development conditions, 5,292 predictions**. Some conditions intentionally reuse a fitted model to isolate one factor; this is not 126 independent studies.
- `results/seed_summaries.json`, `paired_intervals.json`: all seeds and 5,000 paired validation-family resamples. Development intervals are descriptive because validation was repeatedly used.
- `results/audit_prediction_links.json`: 22 verified evidence quotations across eight preselected cases, five random seeds, and both fitting modes.
- `results/two_class_mask_audit.json`: two examples per class in training and validation; includes remaining masking failures.
- `results/chunk_length_groups.json`, `length_statistics.json`: length/chunk groups with class counts and performance.
- `final/inputs/protocol.json`: decisions frozen before test predictions; previously selected C values, seeds and primary/secondary comparisons.
- `final/inputs/reviewed_manifest.jsonl`: accepted 370 train/validation/test records and review provenance.
- `final/results/`: **21 final conditions, 1,050 predictions**, per-model intervals and paired family-bootstrap differences.
- `results/complete_verification.json`: metric recomputation, exact word budgets, reviewed manifest, no known family/period overlap, no cross-period exact FULL duplicates, embedding hashes/shapes, and frozen final-output checks.

## Historical execution sequence (provenance, not the fresh-clone entry point)

Use Python with the recorded versions in the run/embedding metadata. Run commands from the repository root; `-X utf8` is important on Windows. No API token is needed. The encoder requires the locally cached pinned checkpoint `nlpaueb/legal-bert-base-uncased`, revision `15b570cbf88259610b082a167dacc190124f60f6`. Its three file checksums are verified before extraction. It is never fine-tuned.

Preparation scripts refuse to overwrite frozen protocols. The final evaluator refuses to replace existing final metrics. For reproduction, use the independent runner above. To inspect the submitted notebook directly, the following commands verify saved outputs and execute its demonstration cells:

```powershell
python -X utf8 experiments/feedback_controls/verify_all.py
python -X utf8 experiments/feedback_controls/execute_notebook.py
```

The notebook refits one development LR example as a demonstration and checks saved outputs. It **never reruns the final test**. Its execution counts and outputs are real.

The completed execution sequence was:

```text
prepare_controls.py          # canonical Git-blob inputs; freeze original controls
quality.py                   # freeze revised rules and word-matched controls
extract.py --snapshot PATH   # resumable frozen development embeddings
run_experiments.py --stage lexical
run_experiments.py --stage bert
analyze.py                   # metrics, bootstrap, case/passage linkage
audit_masks.py               # two-class training/validation checks
final_test.py freeze         # user review, consensus-label checks, fixed protocol
extract_final.py --snapshot PATH
final_test.py evaluate       # one reserved-test evaluation; overwrite guard
verify_all.py
build_notebook.py            # unexecuted notebook source using included results/figures
execute_notebook.py          # execute generated notebook, verify all cells
```

`build_notebook.py` replaces the notebook with its source, so always execute it afterward before publishing. The notebook does not require the separate local report directory.

## Interpretation and next steps

Keep the original matched comparison separate from the 278-row deduplicated fit. Primary MASKED uses inherited policies by batch; secondary REVISED is a uniform policy. The boundary-only change improves retention without changing LR validation predictions. The matcher-only change yields identical text on this corpus. Refined masking is not uniformly more accurate, and residual direct cues remain. The final mask was not changed after seeing test performance.

Known family grouping prevents the identified relatives from crossing splits. It does not establish complete deduplication or independence of every record. Removing the one approved Mann duplicate is a sensitivity check, not proof that all publication aliases are gone. Human review and bootstrap intervals also do not eliminate selection bias, label uncertainty or possible encoder pretraining overlap.

The reserved test is now consumed. Future work should investigate the differing validation/test findings on additional data. New model selection or mask revisions need new held-out evaluation data; do not optimize against the saved test results.
