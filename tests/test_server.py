import unittest
import json
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from fs3d.server import make_server

class TestServer(unittest.TestCase):
    def setUp(self):
        self.calls = []

        def run_command(line, model):
            self.calls.append((line, model))
            return {"output": "/"}

        self.server = make_server(
            0,
            "test-token",
            run_command,
            allowed_models={"ubuntu", "windows", "macos"},
        )

        self.url = f"http://127.0.0.1:{self.server.server_port}/command"
        self.worker = Thread(target=self.server.serve_forever)
        self.worker.start()
        self.addCleanup(self.stop_server)

    def stop_server(self):
        self.server.shutdown()
        self.worker.join()
        self.server.server_close()

    def test_valid_json_reaches_dispatch(self):
        request = Request(
            self.url,
            b'{"line":"pwd"}',
            {
                "Content-Type": "application/json",
                "X-FS3D-Token": "test-token",
            },
        )
        with urlopen(request, timeout=3) as response:
            self.assertEqual({"output": "/"}, json.load(response))
        self.assertEqual([("pwd", "ubuntu")], self.calls)

    def test_missing_token_is_rejected(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(Request(self.url, b'{"line":"pwd"}'), timeout=3)
        with caught.exception as response:
            self.assertEqual(403, response.code)
        self.assertEqual([], self.calls)


if __name__ == '__main__':
    unittest.main()
