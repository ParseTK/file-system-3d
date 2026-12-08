import unittest

from fs3d.commands import CommandSession, build_command_registry
from fs3d.models.catalog import MODEL_FACTORIES


def make_session(model):
    return CommandSession(MODEL_FACTORIES[model](), build_command_registry())


class TestOsModels(unittest.TestCase):
    def test_windows_preserves_backslashes_and_resolves_case(self):
        session = make_session("windows")
        result = session.execute(r'cd "c:\program files"')
        self.assertFalse(result.error, result.output)
        self.assertEqual(("Program Files",), result.cwd)
        self.assertEqual(r"C:\Program Files", session.execute("pwd").output)

        result = session.execute(r"cd C:\Users")
        self.assertFalse(result.error, result.output)
        self.assertEqual(("Users",), result.cwd)

    def test_windows_touch_reuses_case_equivalent_file(self):
        session = make_session("windows")
        self.assertFalse(session.execute("touch Practice.txt").error)
        result = session.execute("touch PRACTICE.TXT")
        self.assertFalse(result.error, result.output)
        self.assertIn("Practice.txt", [name for name, _ in result.entries])
        self.assertNotIn("PRACTICE.TXT", [name for name, _ in result.entries])

    def test_macos_has_applications_and_its_own_files(self):
        macos = make_session("macos")
        ubuntu = make_session("ubuntu")
        self.assertFalse(macos.execute("cd /Applications").error)
        self.assertFalse(macos.execute("touch practice.txt").error)
        self.assertEqual("/Applications", macos.execute("pwd").output)
        self.assertEqual("/", ubuntu.execute("pwd").output)
        self.assertTrue(ubuntu.execute("ls /Applications").error)