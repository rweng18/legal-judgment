"""Replay the fixed study in a new local clone; preserve submitted artifacts."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REL = Path('experiments/feedback_controls')
FROZEN = '55b6ed7c0ecd1ef459f8e8b3d4d569b17af92f64'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hashes(path):
    return {p.relative_to(path).as_posix(): sha(p) for p in path.rglob('*') if p.is_file()}


def run(command, cwd, log):
    print('Running:', ' '.join(map(str, command)), flush=True)
    env = dict(os.environ, PYTHONUTF8='1', MPLBACKEND='Agg')
    with log.open('w', encoding='utf-8') as stream:
        result = subprocess.run(list(map(str, command)), cwd=cwd, env=env,
                                stdout=stream, stderr=subprocess.STDOUT)
    if result.returncode:
        print(log.read_text(encoding='utf-8', errors='replace')[-6000:])
        raise RuntimeError(f'Command failed ({result.returncode}); see {log}')


def compare(expected, actual):
    """Compare class predictions exactly, scores with numerical tolerance, and CIs."""
    import numpy as np
    old = {m['run_id']: m for m in read(expected / 'metrics.json')}
    new = {m['run_id']: m for m in read(actual / 'metrics.json')}
    if old.keys() != new.keys():
        raise ValueError('Reproduced condition IDs differ from the submitted experiment.')
    numeric = ['accuracy', 'balanced_accuracy', 'macro_f1', 'recall_0', 'recall_1']
    deltas = {key: max(abs(old[k][key] - new[k][key]) for k in old) for key in numeric}
    def predictions(path):
        rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
        keyed = {(r['run_id'], r['case_id']): r for r in rows}
        if len(keyed) != len(rows):
            raise ValueError('Duplicate prediction key')
        return keyed
    a = predictions(expected / 'predictions.jsonl')
    b = predictions(actual / 'predictions.jsonl')
    if a.keys() != b.keys() or any(a[k]['label'] != b[k]['label'] for k in a):
        raise ValueError('Case/label coverage changed')
    changes = [{'run_id': k[0], 'case_id': k[1], 'submitted': a[k]['prediction'],
                'reproduced': b[k]['prediction']} for k in a
               if a[k]['prediction'] != b[k]['prediction']]
    scores = [abs(a[k]['decision_score'] - b[k]['decision_score']) for k in a
              if a[k]['decision_score'] is not None]
    intervals = {}
    for name in ['paired_intervals.json', 'intervals.json']:
        if not (expected / name).exists():
            continue
        left, right = read(expected / name), read(actual / name)
        if len(left) != len(right):
            raise ValueError('Interval coverage changed')
        keys = ['model', 'run_id', 'comparison', 'metric']
        index = lambda r: tuple(r.get(k) for k in keys)
        left, right = {index(r): r for r in left}, {index(r): r for r in right}
        if left.keys() != right.keys():
            raise ValueError('Interval identifiers changed')
        intervals[name] = max(abs(left[k][v] - right[k][v]) for k in left
                              for v in ['lower', 'upper'])
    return dict(conditions=len(old), prediction_rows=len(a), changed_predictions=changes,
                max_metric_absolute_difference=deltas,
                max_decision_score_absolute_difference=max(scores, default=0),
                max_interval_endpoint_difference=intervals,
                matches_submitted_predictions_and_metrics=(not changes and
                    all(np.isclose(v, 0, atol=1e-10, rtol=0) for v in deltas.values()) and
                    all(np.isclose(v, 0, atol=1e-10, rtol=0) for v in intervals.values())))


def figures(exp):
    """Recreate notebook figures from this run, never copy historical plots."""
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    dev, test = read(exp / 'results/metrics.json'), read(exp / 'final/results/metrics.json')
    target = exp / 'results/figures'
    target.mkdir()
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.3), sharey=True)
    for ax, model, title in zip(axes, ['TFIDF_LR', 'LEGAL_BERT_LR'], ['TF-IDF LR', 'LEGAL-BERT']):
        for x, data in enumerate([dev, test]):
            selected = {r['variant']: r for r in data if r['model'] == model and r.get('experiment', 'primary') == 'primary'}
            values = [100 * selected[f'RANDOM_{s}']['balanced_accuracy'] for s in [11, 23, 37, 51, 71]]
            ax.scatter(x + np.linspace(-.13, .13, 5), values, color='teal', label='Random seeds' if x == 0 else None)
            for name, color in [('FULL', 'navy'), ('MASKED', 'tomato')]:
                ax.hlines(100 * selected[name]['balanced_accuracy'], x-.17, x+.17,
                          color=color, label=name if x == 0 else None)
        ax.set(title=title, xticks=[0, 1], xticklabels=['Validation', 'Test'], ylim=(35, 100))
        ax.grid(axis='y', alpha=.2)
    axes[0].set_ylabel('Balanced accuracy (%)')
    axes[1].legend(fontsize=8, loc='lower right')
    fig.tight_layout()
    for ext in ['png', 'pdf']:
        fig.savefig(target / f'controls.{ext}', dpi=160)
    plt.close(fig)
    fig, axes = plt.subplots(1, 3, figsize=(10, 3))
    for ax, model in zip(axes, ['TFIDF_LR', 'TFIDF_SVM', 'LEGAL_BERT_LR']):
        m = next(r for r in test if r['model'] == model and r['variant'] == 'MASKED')
        cm = np.array(m['confusion_matrix'])
        ax.imshow(cm, cmap='Blues', vmin=0, vmax=34)
        for i in range(2):
            for j in range(2):
                ax.text(j, i, str(cm[i, j]), ha='center', va='center', color='white' if cm[i,j]>17 else 'black')
        ax.set(title=model, xlabel='Predicted label', ylabel='True label', xticks=[0, 1], yticks=[0, 1])
    fig.tight_layout()
    fig.savefig(target / 'test_confusions.png', dpi=160)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', required=True, type=Path, help='New directory outside the source repository')
    ap.add_argument('--reencode', action='store_true', help='Recompute frozen embeddings instead of using submitted arrays')
    ap.add_argument('--snapshot', type=Path, help='Verified pinned checkpoint; required with --reencode')
    ap.add_argument('--skip-notebook', action='store_true')
    args = ap.parse_args()
    out = args.output.expanduser().resolve()
    if out.exists() or out == ROOT or ROOT in out.parents:
        ap.error('--output must be a NEW directory outside the source repository; existing paths are never overwritten.')
    snapshot = args.snapshot.expanduser().resolve() if args.snapshot else None
    if args.reencode and (snapshot is None or not snapshot.is_dir()):
        ap.error('--reencode requires --snapshot pointing to the downloaded checkpoint directory.')
    if sys.flags.optimize:
        ap.error('Run without -O: scientific validation uses Python assertions.')
    # Use an immutable source commit, not unstaged local changes.
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    subprocess.run(['git', 'cat-file', '-e', FROZEN+'^{commit}'], cwd=ROOT, check=True)
    out.mkdir(parents=True)
    logs = out / 'logs'; logs.mkdir()
    work = out / 'worktree'
    before = {n: tree_hashes(HERE / n) for n in ['inputs', 'results', 'final']}
    start = time.perf_counter()
    manifest = dict(status='running', source_commit=source, frozen_results_commit=FROZEN,
                    mode='reencoded' if args.reencode else 'cached_embeddings',
                    evaluation='Replication of an already evaluated test; not a new independent test or tuning.',
                    python=sys.version, software={n: importlib.metadata.version(n) for n in
                    ['numpy','scipy','scikit-learn','pandas','matplotlib','nbformat','nbclient']})
    write(out / 'reproduction.json', manifest)
    try:
        run(['git', 'clone', '--no-hardlinks', '--no-checkout', ROOT, work], ROOT, logs/'00-clone.log')
        run(['git', '-c', 'core.autocrlf=false', 'checkout', '--detach', source], work, logs/'01-checkout.log')
        exp = work / REL
        # All moves are within a newly created owned run directory, never the source repo.
        reference = out / 'reference'; reference.mkdir()
        run([sys.executable, '-X', 'utf8', exp/'verify_all.py'], work, logs/'02-verify-submitted.log')
        for original, saved in [('inputs','inputs'), ('results','development_results'), ('final/results','final_results')]:
            (exp / original).rename(reference / saved)
        def stage(script, *options):
            run([sys.executable, '-X', 'utf8', exp/script, *options], work, logs/(script.replace('.py','')+'.log'))
        stage('prepare_controls.py')
        stage('quality.py')
        for relative in ['variants.jsonl','removal_logs.jsonl','quality_v1/variants.jsonl','quality_v1/removal_logs.jsonl']:
            if sha(exp/'inputs'/relative) != sha(reference/'inputs'/relative):
                raise ValueError(f'Regenerated preprocessing differs: {relative}')
        if args.reencode:
            (exp/'final/embeddings').rename(reference/'final_embeddings')
            stage('extract.py', '--snapshot', snapshot)
            stage('extract_final.py', '--snapshot', snapshot)
        else:
            shutil.copytree(reference/'development_results/embeddings', exp/'results/embeddings')
        stage('run_experiments.py', '--stage', 'lexical')
        # Separate log names for the two stages.
        (logs/'run_experiments.log').rename(logs/'run_lexical.log')
        stage('run_experiments.py', '--stage', 'bert')
        (logs/'run_experiments.log').rename(logs/'run_bert.log')
        stage('analyze.py')
        stage('audit_masks.py')
        # Do not call freeze(): preserve accepted labels, choices and code hashes.
        stage('final_test.py', 'evaluate')
        stage('verify_all.py')
        comparison = {'development': compare(reference/'development_results', exp/'results'),
                      'test': compare(reference/'final_results', exp/'final/results')}
        write(out/'comparison.json', comparison)
        figures(exp)
        # This file describes the original study's completion/review, not a new adjudication.
        shutil.copy2(reference/'development_results/completion_status.json', exp/'results/completion_status.json')
        if not args.skip_notebook:
            stage('build_notebook.py')
            stage('execute_notebook.py')
        unchanged = before == {n: tree_hashes(HERE / n) for n in ['inputs','results','final']}
        if not unchanged:
            raise RuntimeError('Source artifacts changed during reproduction.')
        same = all(v['matches_submitted_predictions_and_metrics'] for v in comparison.values())
        manifest.update(status='passed' if same else 'completed_with_differences',
                        source_artifacts_unchanged=unchanged, elapsed_seconds=time.perf_counter()-start,
                        notebook_executed=not args.skip_notebook)
        write(out/'reproduction.json', manifest)
        print(json.dumps(manifest, indent=2))
        print('Comparison:', out/'comparison.json')
        if not same:
            raise SystemExit(2)
    except Exception as exc:
        manifest.update(status='failed', error=str(exc), elapsed_seconds=time.perf_counter()-start)
        write(out/'reproduction.json', manifest)
        raise


if __name__ == '__main__':
    main()
