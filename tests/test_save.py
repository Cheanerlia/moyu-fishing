"""存档读写的单元测试。"""
import copy
import os
import tempfile
import unittest

from moyu import save as save_mod


class SaveTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "save.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_roundtrip(self):
        store = save_mod.load(self.path)  # 不存在 -> 默认存档
        self.assertEqual(store["coins"], 0)
        store["coins"] = 123
        store["dex"]["koi"] = {"n": 1, "max": 66.6}
        save_mod.save(store, self.path)
        loaded = save_mod.load(self.path)
        self.assertEqual(loaded["coins"], 123)
        self.assertEqual(loaded["dex"]["koi"]["max"], 66.6)
        self.assertFalse(os.path.exists(self.path + ".tmp"))  # 临时文件已原子替换

    def test_corrupt_file_falls_back_to_default(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{ 这不是合法 JSON")
        store = save_mod.load(self.path)
        self.assertEqual(store, save_mod.DEFAULT)
        self.assertIsNot(store, save_mod.DEFAULT)  # 是副本，改它不会污染默认值

    def test_old_save_gets_build_fields(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write('{"coins": 88, "stats": {"caught": 2}}')
        store = save_mod.load(self.path)
        self.assertEqual(store["coins"], 88)
        self.assertEqual(store["stats"]["caught"], 2)
        self.assertEqual(store["performance"], 0)
        self.assertEqual(store["effects"]["lucky_casts"], 0)
        self.assertEqual(store["build_stats"]["succeeded"], 0)

    def test_default_isolation(self):
        a = save_mod.load(self.path)
        a["coins"] = 999
        b = save_mod.load(self.path)
        self.assertEqual(b["coins"], 0)


if __name__ == "__main__":
    unittest.main()
