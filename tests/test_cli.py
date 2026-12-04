import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from interval_lens.cli import main


class CommandLineTests(unittest.TestCase):
    def test_cli_prints_json_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "schedule.csv"
            csv_path.write_text(
                "name,start,end\nalpha,2,6\nbeta,4,8\n",
                encoding="utf-8",
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = main([str(csv_path), "--horizon-start", "0", "--horizon-end", "10"])

        self.assertEqual(status, 0)
        report = json.loads(output.getvalue())
        self.assertEqual(report["peak_concurrency"], {"count": 2, "at": 4})
        self.assertEqual(report["free_windows"], [{"start": 0, "end": 2}, {"start": 8, "end": 10}])
        self.assertEqual(report["conflicts"][0]["start"], 4)

    def test_bad_csv_returns_error_status(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "bad.csv"
            csv_path.write_text("name,start,end\nmissing,not-a-number,5\n", encoding="utf-8")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                status = main([str(csv_path), "--horizon-start", "0", "--horizon-end", "10"])

        self.assertEqual(status, 2)
        self.assertIn("invalid row", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
