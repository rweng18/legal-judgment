"""Download only the pinned public encoder files and verify original checksums."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    from huggingface_hub import snapshot_download
    here = Path(__file__).resolve().parent
    settings = json.loads((here / 'results/embeddings/index.json').read_text())['settings']
    encoder = settings['encoder']
    destination = args.output.expanduser().resolve()
    snapshot_download(
        repo_id=encoder['encoder'], revision=encoder['revision'], local_dir=destination,
        allow_patterns=['config.json', 'vocab.txt', 'pytorch_model.bin',
                        'tokenizer_config.json', 'special_tokens_map.json'],
    )
    for name, expected in settings['checkpoint_sha256'].items():
        actual = hashlib.sha256((destination / name).read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f'Checkpoint checksum mismatch: {name}')
    print(f'Verified pinned checkpoint: {destination}')


if __name__ == '__main__':
    main()
