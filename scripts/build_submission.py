"""Build and verify a local course-review archive from the experiment files."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


REQUIRED = [
    "README.md", "README-ru.md", "requirements.txt", "run.py", "run_agent.py",
    "output/pdf/alfarra24a.pdf", "output/pdf/cub_paper.pdf",
    "data/papers/pmlr-v235-alfarra24a.json", "data/papers/arxiv-2505.16518v3.json",
    "data/robustness/papers/pmlr-v235-alfarra24a.json",
    "data/robustness-cub/papers/arxiv-2505.16518v3.json",
    "data/submission/inputs.jsonl", "data/submission/paper_sources.jsonl",
    "data/frozen/qwen-2026/alfarra_inputs.jsonl",
    "data/submission/llm_raw_cub.jsonl", "data/submission/agent_raw_cub.jsonl",
    "data/submission/llm_corrected_cub.jsonl", "data/submission/agent_corrected_cub.jsonl",
    "data/robustness-cub/original_inputs.jsonl", "data/robustness-cub/variant_inputs.jsonl",
    "data/robustness-cub/manifest.jsonl", "data/robustness-cub/baseline_raw.jsonl",
    "data/robustness-cub/agent_raw.jsonl",
    "data/submission/llm_raw.jsonl", "data/submission/agent_raw.jsonl",
    "data/robustness/inputs.jsonl", "data/robustness/manifest.jsonl",
    "data/robustness/predictions.jsonl", "data/robustness/original_predictions.jsonl",
    "reports/report.md", "reports/report-ru.md", "reports/contributions.md", "reports/contributions-ru.md",
    "reports/review-guide-ru.md", "reports/robustness-packaging.md", "reports/repository-layout-ru.md",
    "data/papers/SYNTH_P01.json",
    "reports/team_metrics.json", "reports/prediction-review.md", "reports/cross-review.md",
    "reports/cross-review-ru.md", "reports/cub-report-section.md", "reports/cub-llm-review-notes.md",
    "reports/cub-manual-verification.md", "reports/submission-checklist-ru.md",
    "data/review/source_audit.jsonl", "scripts/run_baseline.md",
    "data/review/tta_student_review.jsonl",
    "data/review/tta_model_correction_proposals.jsonl",
    "data/review/tta_student_model_corrections.jsonl",
    "reports/final-check-ru.md", "scripts/build_submission.py",
    "reports/agreed-results.json", "reports/cub-control-evaluation-ru.md",
    "reports/submission-validation-ru.md", "scripts/materialize_confirmed.py",
    "data/review/cub_danis_cross_review.jsonl",
    "data/review/cub_teammate_model_corrections.json",
    "data/review/cub_teammate_original_manual.json",
    "data/review/tta_student_manual_attestation.json", "data/review/tta_teammate_cross_review_time.json",
    "data/submission/human_time_summary.json",
    "scripts/prepare_alfarra.py", "scripts/run_cub_agent.py", "scripts/run_cub_baseline.py",
    "scripts/cub_paths.py", "scripts/validate.py", "scripts/check_submission.py", "scripts/score.py",
    "output/submission/SciAudit-report-ru.pdf", "output/submission/SciAudit-defense-ru.pptx",
]
DIRECTORIES = [
    "schemas", "logs/baseline-local-02", "logs/agent-local-01",
    "data/submission/llm_raw_cub", "data/submission/agent_raw_cub",
    "data/robustness-cub/agent_raw", "data/robustness-cub/baseline_raw",
]
HUMAN_FILES = (
    "manual.jsonl", "llm_corrected.jsonl", "agent_corrected.jsonl",
    "reviews.jsonl", "final_annotations.jsonl",
)


def tta_robustness_logs():
    """Select TTA logs from the historical run, never the ResNet cases."""
    for folder, filename in (
        ("robustness-original-02", "original_inputs.jsonl"),
        ("robustness-agent-03", "variant_inputs.jsonl"),
    ):
        index = (Path("data/robustness") / filename).read_text(encoding="utf-8").splitlines()
        for number, line in enumerate((line for line in index if line.strip()), 1):
            if json.loads(line)["paper_id"] != "pmlr-v235-alfarra24a":
                continue
            for suffix in (
                "search.jsonl", "draft-request.jsonl", "draft-response.json",
                "verify-request.jsonl", "verify-response.json",
            ):
                yield Path("logs") / folder / f"{number:03d}-{suffix}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--final", action="store_true", help="Require a complete human-reviewed dataset.")
    args = parser.parse_args()
    submission = Path("data/submission")
    if args.final:
        import subprocess
        import sys
        subprocess.run(
            [sys.executable, "scripts/check_submission.py", "--data-dir", str(submission)], check=True
        )
    files = {Path(name) for name in REQUIRED}
    files.update(tta_robustness_logs())
    files.update(submission / name for name in HUMAN_FILES if (submission / name).is_file())
    for name in DIRECTORIES:
        directory = Path(name)
        if not directory.is_dir():
            raise FileNotFoundError(directory)
        files.update(path for path in directory.rglob("*")
                     if path.is_file() and "__pycache__" not in path.parts)
    target = Path("output/SciAudit-course-review.zip")
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(".zip.tmp")
    with ZipFile(temporary, "w", compression=ZIP_DEFLATED) as bundle:
        for path in sorted(files):
            bundle.write(path, path.as_posix())
    with ZipFile(temporary) as bundle:
        assert bundle.testzip() is None
        assert set(bundle.namelist()) == {path.as_posix() for path in files}
        for path in files:
            assert sha256(bundle.read(path.as_posix())).digest() == sha256(path.read_bytes()).digest()
    temporary.replace(target)
    mode = "schema-complete team" if args.final else "review draft (not final)"
    print(f"Verified {len(files)} archived files in {target}: {mode}.")


if __name__ == "__main__":
    main()
