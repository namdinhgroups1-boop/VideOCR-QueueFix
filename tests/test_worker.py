import ast
import pathlib
import os
import queue
import unittest
from types import SimpleNamespace
from typing import Any

source = pathlib.Path(__file__).resolve().parents[1] / 'VideOCR.py'
node = next(n for n in ast.parse(source.read_text(encoding='utf-8')).body if isinstance(n, ast.FunctionDef) and n.name == 'run_batch_thread')

def job(name):
    return {'status': 'Pending', 'args': {'video_path': name, 'output': name + '.srt', 'send_notification': False}}

class WorkerTests(unittest.TestCase):
    def run_worker(self, jobs, callback, window):
        events = queue.Queue()
        ns = dict(sg=SimpleNamespace(Window=object), Any=Any, os=os, LANG={}, gui_queue=events, run_videocr=callback, time=SimpleNamespace(sleep=lambda _: None))
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), 'exec'), ns)
        ns['run_batch_thread'](window, jobs)
        self.assertIn(('-BATCH-FINISHED-', None), list(events.queue))
    def test_append_during_run_and_error(self):
        jobs = [job('one'), job('two')]
        seen = []
        def callback(args, window):
            seen.append(args['video_path'])
            if args['video_path'] == 'one':
                jobs.append(job('three'))
                raise RuntimeError('simulated failure')
            return True
        self.run_worker(jobs, callback, SimpleNamespace(cancelled_by_user=False))
        self.assertEqual(seen, ['one', 'two', 'three'])
        self.assertEqual([j['status'] for j in jobs], ['Error', 'Completed', 'Completed'])
    def test_cancel_keeps_pending(self):
        jobs = [job('one'), job('two')]
        def callback(args, window):
            window.cancelled_by_user = True
            return False
        self.run_worker(jobs, callback, SimpleNamespace(cancelled_by_user=False))
        self.assertEqual([j['status'] for j in jobs], ['Cancelled', 'Pending'])
