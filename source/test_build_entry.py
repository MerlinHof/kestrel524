"""Check orchestration separately from the numerical and CAD modules."""
import contextlib
import importlib.util
import io
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('build_entry', Path(__file__).resolve().parents[1] / 'build.py')
entry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(entry)


class BuildEntryTest(unittest.TestCase):
    def test_modes_and_order(self):
        for options, commands in [
            ([], entry.BUILD),
            (['--analysis'], entry.BUILD + entry.ANALYSIS),
            (['--test'], entry.BUILD + entry.TESTS),
            (['--all'], entry.BUILD + entry.ANALYSIS + entry.TESTS),
        ]:
            with self.subTest(options=options), patch.object(entry.subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(entry.main(options), 0)
                self.assertEqual([tuple(c.args[0][1:]) for c in run.call_args_list], [c for _, c in commands])
                for call in run.call_args_list:
                    self.assertEqual(call.kwargs['cwd'], entry.ROOT)
                    self.assertTrue(call.kwargs['check'])

    def test_dry_run(self):
        with patch.object(entry.subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(entry.main(['--all', '--dry-run']), 0)
            run.assert_not_called()

    def test_failure_stops_pipeline(self):
        with patch.object(entry.subprocess, 'run', side_effect=subprocess.CalledProcessError(5, 'test')) as run, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(entry.main(['--all']), 5)
            self.assertEqual(run.call_count, 1)


if __name__ == '__main__':
    unittest.main()
