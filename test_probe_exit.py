"""A failed subprocess is not a successful probe."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import core


class ProbeExitTest(unittest.TestCase):
    def test_probe_outcomes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'task.md').write_text('fixture', encoding='utf-8')
            with (
                patch.object(core, 'resolve_tree', return_value=root),
                patch.object(core, 'task_dir', return_value=root),
                patch.object(core, 'materialize_profile'),
                patch.object(core, '_profile_dirs', return_value=root),
                patch.object(core, '_hermes_exe', return_value='hermes'),
                patch.object(subprocess, 'run', side_effect=[
                    subprocess.CompletedProcess([], 7),
                    subprocess.CompletedProcess([], 0),
                    subprocess.TimeoutExpired('hermes', 1),
                ]),
            ):
                for code, timeout in [(7, False), (0, False), (-1, True)]:
                    with self.subTest(code=code):
                        result = core.run_probe('sample', 'base', 'p', 1, 'tool')
                        self.assertEqual(result['exit_code'], code)
                        self.assertEqual(result['timed_out'], timeout)
