import unittest

from fs3d.directory_tree import build_directory_tree
from fs3d.models.ubuntu import create_ubuntu


class TestDirectoryTree(unittest.TestCase):
    def test_etc_keeps_root_siblings_at_the_same_depth(self):
        file_system = create_ubuntu()
        view = ("etc",)
        tree = build_directory_tree(file_system, view, file_system.list_directory(view))
        nodes = {node["path"]: node for node in tree}

        for name in ("/bin", "/media", "/sbin"):
            with self.subTest(name=name):
                self.assertEqual("/", nodes[name]["parentPath"])
                self.assertEqual(1, nodes[name]["depth"])
                self.assertEqual("sibling", nodes[name]["role"])

        self.assertEqual("active", nodes["/etc"]["role"])
        self.assertEqual("/etc", nodes["/etc/apt"]["parentPath"])
        self.assertEqual(2, nodes["/etc/apt"]["depth"])
        self.assertEqual("child", nodes["/etc/apt"]["role"])