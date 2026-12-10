"""Regression tests for the standard CLI and validation commands."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread
import unittest


REPO = Path(__file__).resolve().parents[1]


def write_jsonl(path, records):
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")


class CLI(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.data = self.root / "submission"
        self.data.mkdir()
        self.inputs = self.data / "inputs.jsonl"
        (self.root / "paper.json").write_text(json.dumps({
            "paper_id": "test-paper", "title": "Synthetic test fixture",
            "blocks": [{"bid": "b01", "kind": "text", "text": "Test claim is supported."}],
        }), encoding="utf-8")
        write_jsonl(self.inputs, [{
            "instance_id": "test_01", "paper_id": "test-paper", "article_path": "paper.json",
            "claim": {"text": "Test claim", "source_location": "Page 1"},
        }])
        self.prediction = {
            "instance_id": "test_01", "verdict": "warranted", "confidence": 0.9,
            "predicted_eids": ["b01"], "issue_tags": [], "rationale_short": "Fixture evidence.",
        }

    def invoke(self, script, *args):
        env = {key: value for key, value in os.environ.items() if not key.startswith("SCIAUDIT_")}
        return subprocess.run([sys.executable, str(REPO / script), *map(str, args)],
                              cwd=self.root, env=env, capture_output=True, text=True, timeout=30)

    def test_validate_accepts_real_block(self):
        target = self.data / "out.jsonl"
        write_jsonl(target, [self.prediction])
        result = self.invoke("scripts/validate.py", "--kind", "prediction", "--path", target,
                             "--inputs", self.inputs, "--root", self.root)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_validate_rejects_nonexistent_block(self):
        target = self.data / "bad.jsonl"
        write_jsonl(target, [self.prediction | {"predicted_eids": ["not-a-real-bid"]}])
        result = self.invoke("scripts/validate.py", "--kind", "prediction", "--path", target,
                             "--inputs", self.inputs, "--root", self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("not-a-real-bid", result.stderr)

    def test_checker_lists_missing_human_files(self):
        result = self.invoke("scripts/check_submission.py", "--data-dir", self.data, "--root", self.root)
        self.assertEqual(result.returncode, 1)
        for name in ("manual.jsonl", "reviews.jsonl", "final_annotations.jsonl"):
            self.assertIn(name, result.stderr)

    def test_baseline_and_agent_with_default_logs(self):
        prediction = self.prediction
        requests = []

        class Endpoint(BaseHTTPRequestHandler):
            def do_POST(self):
                raw = self.rfile.read(int(self.headers["Content-Length"]))
                requests.append(json.loads(raw))
                reply = json.dumps({
                    "choices": [{"message": {"content": json.dumps(prediction)}}],
                }).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(reply)))
                self.end_headers()
                self.wfile.write(reply)

            def log_message(self, *_):
                pass

        mock_server = ThreadingHTTPServer(("127.0.0.1", 0), Endpoint)
        thread = Thread(target=mock_server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(mock_server.server_close)
        self.addCleanup(mock_server.shutdown)
        endpoint = f"http://127.0.0.1:{mock_server.server_port}/v1/chat/completions"
        for method in ("baseline", "agent"):
            output = self.root / f"{method}.jsonl"
            result = self.invoke("run.py", "--method", method, "--input", self.inputs,
                                 "--output", output, "--endpoint", endpoint)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(output.read_text()), prediction)
            self.assertTrue((self.root / f"{method}-logs").is_dir())
        self.assertEqual(len(requests), 3)  # 1 baseline, then agent draft and verification
        self.assertIn("draft_to_check", requests[-1]["messages"][1]["content"])


if __name__ == "__main__":
    unittest.main()
