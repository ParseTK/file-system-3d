import unittest

from fs3d.commands import CommandSession, build_command_registry
from fs3d.models.ubuntu import create_ubuntu


class TestFileCommands(unittest.TestCase):
    def setUp(self):
        self.session = CommandSession(
            create_ubuntu(),
            build_command_registry(),
        )
        result = self.session.execute("cd /home/student/Documents")
        self.assertFalse(result.error, result.output)

    def test_read_first_and_last_lines(self):
        head = self.session.execute("head -n 2 notes.txt")
        self.assertFalse(head.error, head.output)
        self.assertEqual("Filesystem practice\nCheck your location.\n", head.output)

        tail = self.session.execute("tail -n 1 notes.txt")
        self.assertFalse(tail.error, tail.output)
        self.assertEqual("Remove the file.\n", tail.output)

        zero = self.session.execute("tail -n 0 notes.txt")
        self.assertFalse(zero.error, zero.output)
        self.assertEqual("", zero.output)

    def test_create_move_and_remove_file(self):
        created = self.session.execute("touch practice.txt")
        self.assertFalse(created.error, created.output)
        self.assertIn("practice.txt", [name for name, _entry in created.entries])

        moved = self.session.execute("mv practice.txt ../Downloads/")
        self.assertFalse(moved.error, moved.output)
        self.assertEqual(("home", "student", "Downloads"), moved.view)
        self.assertIn("practice.txt", [name for name, _entry in moved.entries])

        original = self.session.execute("cat practice.txt")
        self.assertTrue(original.error)

        removed = self.session.execute("rm ../Downloads/practice.txt")
        self.assertFalse(removed.error, removed.output)
        self.assertNotIn("practice.txt", [name for name, _entry in removed.entries])

    def test_mv_renames_file_in_current_directory(self):
        created = self.session.execute("touch sample.txt")
        self.assertFalse(created.error, created.output)

        renamed = self.session.execute("mv sample.txt renamed.txt")
        self.assertFalse(renamed.error, renamed.output)

        names = [name for name, _entry in renamed.entries]
        self.assertIn("renamed.txt", names)
        self.assertNotIn("sample.txt", names)


if __name__ == "__main__":
    unittest.main()