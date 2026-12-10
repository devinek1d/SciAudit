"""Build and verify a local course-review archive from the experiment files."""

from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


REQUIRED = [
    "README.md", "README-ru.md", "requirements.txt", "run.py", "run_agent.py", "baseline_frozen.py",
    "output/pdf/alfarra24a.pdf", "output/pdf/1512.03385v1.pdf",
    "output/pdf/cub_paper.pdf",
    "data/submission/inputs.jsonl", "data/submission/llm_raw.jsonl",
    "data/submission/agent_raw.jsonl", "data/holdout/agent_raw.jsonl", "data/holdout/llm_raw.jsonl",
    "data/robustness/original_agent_raw.jsonl", "data/robustness/agent_raw.jsonl", "reports/report.md",
    "reports/contributions.md", "reports/evaluation_results.json", "reports/team_metrics.json",
    "output/submission/SciAudit-report-ru.pdf", "output/submission/SciAudit-defense-ru.pptx",
    "data/submission/manual.jsonl", "data/submission/llm_corrected.jsonl",
    "data/submission/agent_corrected.jsonl", "data/submission/reviews.jsonl",
    "data/submission/final_annotations.jsonl", "data/submission/human_time_summary.json",
    "data/review/paraphrase_reviews.jsonl", "reports/agreed_qwen_metrics.json",
]
DIRECTORIES = [
    "scripts", "schemas", "data", "reports", "archive/resnet",
    "logs/baseline-local-01", "logs/baseline-local-02", "logs/agent-local-01",
    "logs/holdout-baseline-01", "logs/holdout-agent-01",
    "logs/robustness-agent-01", "logs/robustness-original-02", "logs/robustness-agent-03",
    "logs/cub-qwen-original-baseline", "logs/cub-qwen-original-agent", "logs/cub-qwen-variant-agent",
]


def main():
    files = {Path(name) for name in REQUIRED}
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
    print(f"Verified {len(files)} archived files in {target}.")


if __name__ == "__main__":
    main()
