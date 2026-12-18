"""Offline checks for the Windows launcher. No real pip commands or UI."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import start_bot


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(start_bot, "ROOT", self.root))
        (self.root / "web" / "dist").mkdir(parents=True)
        for name in ("gui_tool.py", "requirements.txt", "web/dist/index.html"):
            (self.root / name).touch()
        self.python = self.root / ".venv" / "Scripts" / "python.exe"
        self.python.parent.mkdir(parents=True)
        self.python.touch()
        self.python.with_name("pythonw.exe").touch()
        self.run = self.enterContext(patch.object(start_bot, "run"))

    def test_ready_offline(self):
        self.run.return_value = Mock(returncode=0)
        self.assertEqual(start_bot.prepare(self.root), self.python)
        self.assertEqual(self.run.call_count, 1)

    def test_install_does_not_launch_gui(self):
        self.run.return_value = Mock(returncode=0)
        with patch.object(start_bot, "prepare", return_value=self.python) as install, \
                patch.object(start_bot.subprocess, "Popen") as launch:
            self.assertEqual(start_bot.main(["--install"]), 0)
            install.assert_called_once()
            launch.assert_not_called()

    def test_run_never_installs(self):
        self.run.return_value = Mock(returncode=0)
        with patch.object(start_bot, "prepare") as install, \
                patch.object(start_bot.subprocess, "Popen") as launch:
            self.assertEqual(start_bot.main(["--run"]), 0)
            install.assert_not_called()
            launch.assert_called_once()
            self.assertIn("gui_tool.py", launch.call_args.args[0])

    def test_check_missing_dependency_does_not_repair_or_launch(self):
        self.run.return_value = Mock(returncode=1, stdout="missing")
        with patch.object(start_bot, "prepare") as install, \
                patch.object(start_bot.subprocess, "Popen") as launch, patch("sys.stderr"):
            self.assertEqual(start_bot.main(["--check"]), 1)
            install.assert_not_called()
            launch.assert_not_called()

    def test_new_environment_and_missing_pip(self):
        self.python.unlink()
        self.run.side_effect = [Mock(returncode=i) for i in (0,1,1,0,0,0)]
        start_bot.prepare(self.root)
        calls = [c.args[1:] for c in self.run.call_args_list]
        self.assertIn("venv", calls[0])
        self.assertIn("ensurepip", calls[3])
        self.assertIn("install", calls[4])
        self.assertIn("-c", calls[-1])

    def test_failed_install_stops(self):
        self.run.side_effect = [Mock(returncode=i,stdout="offline") for i in (1,0,1)]
        with self.assertRaises(RuntimeError):
            start_bot.prepare(self.root)
        self.assertEqual(self.run.call_count,3)

    def test_rechecks_import_after_install(self):
        self.run.side_effect = [Mock(returncode=i,stdout="DLL error") for i in (1,0,0,1)]
        with self.assertRaises(RuntimeError):
            start_bot.prepare(self.root)
        self.assertEqual(self.run.call_count,4)
