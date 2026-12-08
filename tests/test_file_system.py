import unittest
from fs3d.models.ubuntu import create_ubuntu


class TestFileSystem(unittest.TestCase):
    def test_list_home_directory(self):
        file_system = create_ubuntu()
        children = file_system.list_directory(("home",))
        names = [name for name, _entry in children]
        self.assertEqual(names, ["student"])

    def test_list_student_directory(self):
        file_system = create_ubuntu()
        children = file_system.list_directory(("home", "student"))
        names = [name for name, _entry in children]
        self.assertEqual(names, ["Documents", "Downloads"])

    def test_nonexistent_directory_raises_error(self):
        file_system = create_ubuntu()
        with self.assertRaises(ValueError):
            file_system.list_directory(("fake",))



    def test_resolve_absolute_path_starts_at_root(self):
        file_system = create_ubuntu()

        result = file_system.resolve(("home", "student"), "/etc")

        self.assertEqual(("etc",), result)

    def test_resolve_relative_path_starts_at_cwd(self):
        file_system = create_ubuntu()

        result = file_system.resolve(("home",), "student/Documents")

        self.assertEqual(("home", "student", "Documents"), result)

    def test_resolve_dot_and_parent_segments(self):
        file_system = create_ubuntu()

        result = file_system.resolve(("home", "student"), "./Downloads/../Documents")

        self.assertEqual(("home", "student", "Documents"), result)

    def test_resolve_parent_at_root_stays_at_root(self):
        file_system = create_ubuntu()

        self.assertEqual((), file_system.resolve((), ".."))

    def test_resolve_missing_entry_raises_error(self):
        file_system = create_ubuntu()

        with self.assertRaises(ValueError):
            file_system.resolve(("home",), "student/missing")

    def test_resolve_can_end_at_a_file(self):
        file_system = create_ubuntu()
        documents = ("home", "student", "Documents")

        self.assertEqual((*documents, "notes.txt"), file_system.resolve(documents, "notes.txt"))

    def test_resolve_rejects_walking_through_a_file(self):
        file_system = create_ubuntu()
        documents = ("home", "student", "Documents")

        with self.assertRaises(ValueError):
            file_system.resolve(documents, "notes.txt/child")


if __name__ == "__main__":
    unittest.main()