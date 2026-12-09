import unittest
from fs3d.commands import CommandSession, build_command_registry
from fs3d.lab.session import GuidedLab
from fs3d.models.ubuntu import create_ubuntu


class TestGuidedLab(unittest.TestCase):
    def test_completes_six_steps_without_touching_free_files(self):
        lab = GuidedLab()
        free = CommandSession(create_ubuntu(), build_command_registry())
        docs = "/home/student/Documents"
        commands = (
            "pwd", "ls /", f"cd {docs}", "touch practice.txt",
            "mv ./practice.txt ../Downloads", "rm ../Downloads/practice.txt",
        )

        for completed, line in enumerate(commands, start=1):
            with self.subTest(line=line):
                result = lab.execute(line)
                self.assertFalse(result.error, result.output)
                self.assertEqual(completed, lab.progress()["completed"])
                if completed == 4:
                    listing = free.execute(f"ls {docs}")
                    self.assertNotIn("practice.txt", listing.output.splitlines())

        self.assertEqual("Lab complete", lab.progress()["title"])

    def test_empty_and_invalid_commands_leave_progress_unchanged(self):
        lab = GuidedLab()
        self.assertFalse(lab.execute("").error)
        self.assertTrue(lab.execute("cd missing").error)
        self.assertEqual(0, lab.progress()["completed"])

    def test_touch_existing_file_checks_the_exact_target(self):
        lab = GuidedLab()
        for line in ("pwd", "ls /", "cd /home/student/Documents"):
            self.assertFalse(lab.execute(line).error)
        lab.execute("touch ./practice.txt")
        self.assertEqual(4, lab.completed)

        # Build a separate run where the file already exists at the touch step.
        lab = GuidedLab()
        lab.execute("touch /home/student/Documents/practice.txt")
        for line in ("pwd", "ls /", "cd /home/student/Documents"):
            lab.execute(line)
        lab.execute("touch other.txt")
        self.assertEqual(3, lab.completed)
        lab.execute("touch ./practice.txt")
        self.assertEqual(4, lab.completed)

    def test_retry_restores_the_expected_file_without_losing_credit(self):
        lab = GuidedLab()
        for line in ("pwd", "ls /", "cd /home/student/Documents",
                     "touch practice.txt", "mv practice.txt ../Downloads/"):
            self.assertFalse(lab.execute(line).error)
        lab.execute("rm -r ../Downloads")
        self.assertEqual(5, lab.completed)

        lab.retry_step()
        self.assertEqual(5, lab.completed)
        self.assertFalse(lab.execute("rm ../Downloads/practice.txt").error)
        self.assertEqual(6, lab.completed)