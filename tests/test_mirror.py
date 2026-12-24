"""Update checks through the developer's server, and what happens when it does not answer."""
import io
import json
import os
import tempfile
import unittest
import urllib.error
from unittest import mock

from app_hub import core

RELEASE = {"tag_name": "v1", "assets": []}
URL = core.API + "/repos/Hafij-DEU/harbor/releases/latest"


class Answer(io.BytesIO):
    headers = {"ETag": '"e"'}


class Mirror(unittest.TestCase):
    def setUp(self):
        self.start()

    def start(self):
        """An empty cache and nothing asked yet."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.asked, self.down, self.token = [], {}, ""
        values = {"API_CACHE": os.path.join(folder.name, "cache.json"), "CACHE_DIR": folder.name,
                  "_mirror_off": 0.0, "github_token": lambda: self.token}
        if hasattr(core, "_api_mem"):
            values["_api_mem"] = None
        for patch in (mock.patch.multiple(core, **values), mock.patch.object(core.urllib.request, "urlopen", self.urlopen)):
            patch.start()
            self.addCleanup(patch.stop)

    def urlopen(self, req, timeout=0):
        url = req.full_url
        self.asked.append((url, req.get_header("Authorization")))
        for start, code in self.down.items():
            if url.startswith(start):
                raise urllib.error.HTTPError(url, code, "", {}, None) if code else urllib.error.URLError("no network")
        return Answer(json.dumps(RELEASE).encode())

    def test_without_a_login_the_server_is_asked(self):
        self.assertEqual(core._get_json(URL)["tag_name"], "v1")
        self.assertEqual(self.asked, [(core.MIRROR + "/repos/Hafij-DEU/harbor/releases/latest", None)])

    def test_own_login_and_other_accounts_go_to_github(self):
        other = core.API + "/repos/torvalds/linux/releases/latest"
        core._get_json(other)
        self.token = "mine"
        core._get_json(URL)
        self.assertEqual([u for u, _a in self.asked], [other, URL])
        self.assertEqual(self.asked[1][1], "Bearer mine")

    def test_server_down_falls_back_and_is_left_alone(self):
        for code, again in ((0, False), (500, False), (429, False), (503, True), (404, True)):
            with self.subTest(code=code):
                self.start()
                self.down[core.MIRROR] = code
                self.assertEqual(core._get_json(URL)["tag_name"], "v1")
                core._get_json(URL)
                self.assertEqual([u.startswith(core.MIRROR) for u, _a in self.asked],
                                 [True, False] + ([True, False] if again else [False]))

    def test_both_down_shows_the_last_answer(self):
        core._get_json(URL)
        self.down[core.MIRROR], self.down[core.API] = 503, 403
        old = core._get_json(URL)
        self.assertEqual(old["tag_name"], "v1")
        self.assertEqual(old.reason, "GitHub limit reached")


if __name__ == "__main__":
    unittest.main()
