import json
import unittest
import tempfile
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
import pilot as p


class Tests(unittest.TestCase):
    def test_privacy_and_timing(self):
        tile = (8, 4)
        row = dict(round=1, role='A', status='proposal', note='marker', tile=tile)
        def read(who, rnd, mode):
            return p.visible([row], who, rnd, 3, mode, {tile:999})
        self.assertEqual(read("B", 1, "notes"), [])
        self.assertEqual(read("B", 4, "private"), [])
        self.assertNotIn("note", read("B", 2, "shared")[0])
        self.assertEqual(read("A", 2, "private")[0]["note"], "marker")
        self.assertEqual(read("B", 2, "notes")[0]["note"], "marker")
        self.assertIsNone(read("B", 3, "notes")[0]["ns"])
        self.assertEqual(read("B", 4, "notes")[0]["ns"], 999)

    def test_invalid_not_skip(self):
        for raw in ('bad','{}','{"tile":[4,9],"note":""}', '{"tile":null,"note":"","note":"x"}',
                    '{"tile":[true,4],"note":""}', '{"tile":null,"note":"","run":1}'):
            self.assertEqual(p.parse(raw)[2], 'invalid')
        self.assertEqual(p.parse('{"tile":null,"note":"x"}')[2], 'skip')
        self.assertEqual(p.parse('{"tile":[8,4],"note":"x"}')[2], 'proposal')

    def test_no_fallback(self):
        times = p.load_times(p.HERE/'timings.csv')
        for text,skip,invalid in [('{"tile":null,"note":""}',18,0), ('x',0,18)]:
            answer = p.run_team(0,3,'notes',times,lambda e: None,lambda b: text)
            self.assertEqual([answer[k] for k in ('skips','invalid','unique','hit','slowdown')],
                             [skip,invalid,0,0,None])

    def test_no_holdout_leakage(self):
        search, holdout = p.load_times(p.HERE/'timings.csv')
        a,b = [],[]
        p.run_team(0,1,'shared',(search,holdout),a.append)
        p.run_team(0,1,'shared',(search,{t:1 for t in holdout}),b.append)
        self.assertEqual(a,b)

    def test_incomplete_benchmark(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/'short.csv'
            f.write_text('\n'.join((p.HERE/'timings.csv').read_text().splitlines()[:-1]))
            with self.assertRaises(ValueError):
                p.load_times(f)

    def test_threshold_and_selection(self):
        for elapsed,hit in [(110,1),(111,0)]:
            times=({(4,4):9,(4,8):10}, {(4,4):elapsed,(4,8):100})
            out=p.run_team(0,1,'notes',times,lambda e: None,
                lambda b: json.dumps(dict(tile=[4,4 if b['seed']%10 else 8],note="")))
            self.assertEqual([out['cols'],out['hit']],[4,hit])

    def test_mock_local_http(self):
        received = []
        class Mock(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_POST(self):
                data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                received.append((self.path,data))
                msg = json.dumps(dict(tile=[8,4],note="marker"))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(dict(choices=[dict(message=dict(content=msg))])).encode())
        with HTTPServer(("127.0.0.1",0),Mock) as mock:
            worker = Thread(target=mock.serve_forever,daemon=True)
            worker.start()
            try:
                events=[]
                row = p.run_team(900,1,'notes',p.load_times(p.HERE/'timings.csv'),
                                 events.append,lambda b:p.local_chat(b,mock.server_port))
            finally:
                mock.shutdown()
                worker.join()
        self.assertEqual(len(received),18)
        self.assertTrue(all(path=='/v1/chat/completions' for path,_ in received))
        self.assertEqual(row['unique'],1)
        self.assertEqual(row['invalid'],0)
        self.assertNotIn('marker',received[2][1]['messages'][0]['content'])
        self.assertIn('marker',received[3][1]['messages'][0]['content'])


if __name__ == '__main__':
    unittest.main()
