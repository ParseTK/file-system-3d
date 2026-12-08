import unittest

from fs3d.commands import CommandSession, build_command_registry
from fs3d.models.ubuntu import create_ubuntu


class TestCommandSession(unittest.TestCase):
    def setUp(self):
        self.session = CommandSession(
            create_ubuntu(),
            build_command_registry(),
        )

    def test_ls_changes_view_but_pwd_still_reports_cwd(self):
        result = self.session.execute("ls /etc")
        self.assertFalse(result.error)
        self.assertEqual(("etc",), result.view)
        self.assertEqual((), result.cwd)
        pwd = self.session.execute("pwd")
        self.assertEqual("/", pwd.output)
        self.assertEqual(("etc",), pwd.view)

    def test_cd_updates_working_directory_and_view(self):
        result = self.session.execute("cd /home/student")
        self.assertFalse(result.error)
        self.assertEqual(("home", "student"), result.cwd)
        self.assertEqual(result.cwd, result.view)
        self.assertEqual("/home/student", self.session.execute("pwd").output)

    def test_cd_to_a_file_preserves_both_paths(self):
        self.session.execute("cd /home/student/Documents")
        self.session.execute("ls /etc")
        result = self.session.execute("cd notes.txt")
        self.assertTrue(result.error)
        self.assertEqual(("home", "student", "Documents"), result.cwd)
        self.assertEqual(("etc",), result.view)

    def test_ls_lists_direct_children(self):
        result = self.session.execute("ls /home/student")
        self.assertEqual(["Documents", "Downloads"], result.output.splitlines())

    def test_help_lists_commands_and_bad_quotes_report_an_error(self):
        self.assertIn("pwd", self.session.execute("help").output)
        self.assertTrue(self.session.execute('cd "home').error)

