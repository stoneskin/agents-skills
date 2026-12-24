import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("agents_skills_install",
                                              ROOT / "install.py")
install = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install)


class RemoveTargetTests(unittest.TestCase):
    def test_removes_directory_symlink_without_touching_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "SKILL.md").write_text("keep\n", encoding="utf-8")
            target = root / "target"
            target.symlink_to(source, target_is_directory=True)

            install.remove_target(target)

            self.assertFalse(target.exists())
            self.assertEqual((source / "SKILL.md").read_text(encoding="utf-8"),
                             "keep\n")

    def test_removes_broken_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "target"
            target.symlink_to(Path(tmp) / "missing",
                              target_is_directory=True)

            install.remove_target(target)

            self.assertFalse(target.is_symlink())

    def test_removes_real_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "target"
            target.mkdir()
            (target / "SKILL.md").write_text("old\n", encoding="utf-8")

            install.remove_target(target)

            self.assertFalse(target.exists())

    def test_junction_falls_back_to_rmdir_when_unlink_fails(self):
        target = mock.Mock(spec=Path)
        target.is_symlink.return_value = False
        target.is_junction.return_value = True
        target.unlink.side_effect = PermissionError("directory link")

        with mock.patch.object(install.os, "rmdir") as rmdir:
            install.remove_target(target)

        rmdir.assert_called_once_with(target)


if __name__ == "__main__":
    unittest.main()
