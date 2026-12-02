import os
import tempfile
import time
import unittest
from pathlib import Path

import tidy


def make(folder: Path, name: str, age: float = 60) -> Path:
    f = folder / name
    f.write_text(name)
    old = time.time() - age
    os.utime(f, (old, old))
    return f


class TidyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_sorts_by_type_and_skips_unsafe(self):
        make(self.d, "photo.JPG")
        make(self.d, "weird.xyz")
        make(self.d, "big.zip.crdownload")
        make(self.d, "fresh.pdf", age=0)  # may still be downloading
        make(self.d, "~$lock.docx")
        (self.d / "MyFolder").mkdir()
        tidy.sort_folder(self.d)
        self.assertTrue((self.d / "Images" / "photo.JPG").exists())
        self.assertTrue((self.d / "Other" / "weird.xyz").exists())
        self.assertTrue((self.d / "big.zip.crdownload").exists())
        self.assertTrue((self.d / "fresh.pdf").exists())
        self.assertTrue((self.d / "~$lock.docx").exists())
        self.assertTrue((self.d / "MyFolder").is_dir())

    def test_never_overwrites(self):
        (self.d / "Documents").mkdir()
        (self.d / "Documents" / "a.pdf").write_text("old")
        make(self.d, "a.pdf")
        tidy.sort_folder(self.d)
        self.assertEqual((self.d / "Documents" / "a.pdf").read_text(), "old")
        self.assertEqual((self.d / "Documents" / "a (1).pdf").read_text(), "a.pdf")

    def test_undo_restores_last_sort(self):
        make(self.d, "song.mp3")
        tidy.sort_folder(self.d)
        make(self.d, "doc.pdf")
        tidy.sort_folder(self.d)
        tidy.undo(self.d)
        self.assertTrue((self.d / "doc.pdf").exists())
        self.assertFalse((self.d / "Documents").exists())  # empty folder removed
        self.assertTrue((self.d / "Audio" / "song.mp3").exists())  # earlier sort untouched
        tidy.undo(self.d)
        self.assertTrue((self.d / "song.mp3").exists())
        self.assertEqual(tidy.undo(self.d), 0)


if __name__ == "__main__":
    unittest.main()
