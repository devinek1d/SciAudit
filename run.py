"""Run either SciAudit method with the shared local Qwen configuration."""

import argparse
import sys
from pathlib import Path

from baseline_frozen import SCHEMA_PATH, SYSTEM, predict, prepare, write_jsonl


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--method', choices=('baseline', 'agent'), required=True)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--logs', type=Path)
    parser.add_argument('--model', default='qwen3.5-0.8b-q4-k-m')
    parser.add_argument('--endpoint', default='http://127.0.0.1:8791/v1/chat/completions')
    parser.add_argument('--prepare-only', action='store_true', help='Save baseline requests without calling the model.')
    parser.add_argument('--constrain-json', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    logs = args.logs or Path('logs') / args.output.stem
    command = ['--input', str(args.input), '--output', str(args.output), '--logs', str(logs),
               '--model', args.model, '--endpoint', args.endpoint]
    if args.method == 'baseline':
        from baseline_frozen import main as run
        command += ['--method', 'baseline', '--constrain-json']
        if args.prepare_only:
            command.append('--prepare-only')
    else:
        if args.prepare_only:
            parser.error('--prepare-only is available for the baseline.')
        from run_agent import main as run
    saved = sys.argv
    try:
        sys.argv = [saved[0], *command]
        run()
    finally:
        sys.argv = saved


if __name__ == '__main__':
    main()
