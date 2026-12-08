import ast
import os
import pathlib
import tempfile
import tkinter
import unittest
from typing import Any

# Extract pure functions without starting the original GUI.
source = pathlib.Path(__file__).resolve().parents[1] / 'VideOCR.py'
tree = ast.parse(source.read_text(encoding='utf-8'))
selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in {'scan_video_folder', 'dropped_video_paths'}]
ns = dict(os=os, pathlib=pathlib, Any=Any)
exec(compile(ast.Module(body=selected, type_ignores=[]), str(source), 'exec'), ns)

class QueueTests(unittest.TestCase):
    def test_drop_multiple_and_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            a = pathlib.Path(d, 'phim 01.mp4'); a.touch()
            b = pathlib.Path(d, 'phim 02.mkv'); b.touch()
            c = pathlib.Path(d, 'notes.txt'); c.touch()
            split = tkinter.Tcl().splitlist
            drop = '{' + str(a) + '} {' + str(b) + '} {' + str(a) + '} {' + str(c) + '}'
            self.assertEqual(ns['dropped_video_paths'](drop, split), [str(a), str(b)])
            self.assertEqual(ns['dropped_video_paths']([str(a), d], split), [str(a), str(b)])
            self.assertEqual(ns['dropped_video_paths'](str(a), split), [str(a)])
    def test_empty(self):
        self.assertEqual(ns['dropped_video_paths'](None, lambda _: []), [])

if __name__ == '__main__':
    unittest.main()
