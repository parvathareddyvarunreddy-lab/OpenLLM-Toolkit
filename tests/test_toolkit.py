import json
import os
import unittest
from io import BytesIO
from unittest.mock import patch
from wsgiref.util import setup_testing_defaults

import app
import providers


class Toolkit(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.payload = dict(model="gpt-5-mini", prompt="hello", demo=True)

    def call(self, path="/run", method="POST", **changes):
        env = {}
        setup_testing_defaults(env)
        env.update(PATH_INFO=path, REQUEST_METHOD=method, HTTP_HOST="localhost:8765",
                   HTTP_ORIGIN="http://localhost:8765", CONTENT_TYPE="application/json")
        env["wsgi.input"] = BytesIO(json.dumps(self.payload).encode())
        env.update(changes)
        meta = []
        body = b"".join(app.application(env, lambda *args: meta.extend(args)))
        self.assertIn("Content-Security-Policy", dict(meta[1]))
        return int(meta[0][:3]), body

    def test_static_allowlist(self):
        for path in ("/", "/app.js", "/style.css", "/models"):
            self.assertEqual(self.call(path, "GET")[0], 200)
        self.assertEqual(self.call("/../providers.py", "GET")[0], 404)

    def test_boundaries(self):
        for changes in (dict(HTTP_HOST="other"), dict(HTTP_ORIGIN="https://example.com"),
                        dict(CONTENT_TYPE="text/plain"), dict(HTTP_ORIGIN="")):
            self.assertEqual(self.call(**changes)[0], 403)
        for field, value in [("prompt", " "), ("prompt", "🙌" * 4001),
                             ("model", "http://example.com"), ("demo", "false")]:
            with patch.dict(self.payload, {field: value}):
                self.assertEqual(self.call()[0], 400)

    @patch("providers.post", side_effect=AssertionError)
    def test_demo_requires_no_network(self, post):
        for model in app.MODELS:
            self.payload["model"] = model
            status, raw = self.call()
            self.assertEqual(status, 200)
            result = json.loads(raw)
            self.assertEqual(result["incoming"], 2)
            self.assertIsInstance(json.loads(result["answer"]), dict)
            self.assertGreaterEqual(result["ms"], 0)
        post.assert_not_called()

    def test_missing_key(self):
        self.payload["demo"] = False
        self.assertEqual(self.call()[0], 403)

    def test_redaction(self):
        os.environ["OPENAI_API_KEY"] = "test-sensitive"
        self.payload["demo"] = False
        self.assertNotIn(b"test-sensitive", self.call("/models", "GET")[1])
        with patch("providers.post", side_effect=ValueError("test-sensitive")):
            status, raw = self.call()
            self.assertEqual(status, 502)
            self.assertNotIn(b"test-sensitive", raw)

    def test_adapters_and_prices(self):
        fixtures = {
            "OpenAI": (dict(choices=[dict(message=dict(content="ok"))],
                            usage=dict(prompt_tokens=10, completion_tokens=2)), 6.5),
            "Anthropic": (dict(content=[dict(text="ok")],
                               usage=dict(input_tokens=10, output_tokens=2)), 20),
            "Gemini": (dict(candidates=[dict(content=dict(parts=[dict(text="ok")]))],
                            usageMetadata=dict(promptTokenCount=10, totalTokenCount=12)), 5.5),
            "Ollama": (dict(response="ok", prompt_eval_count=10, eval_count=2), 0)
        }
        os.environ.update({key: "secret" for key in providers.KEYS.values()})
        os.environ["ENABLE_OLLAMA"] = "1"
        for model in app.MODELS.values():
            response, micros = fixtures[model["provider"]]
            self.payload.update(demo=False, model=model["id"])
            with patch("providers.post", return_value=response) as post:
                status, raw = self.call()
                self.assertEqual(status, 200)
                result = json.loads(raw)
                self.assertEqual(result["answer"], "ok")
                self.assertAlmostEqual(result["cost"] * 1e6, micros)
                host, path, headers, body = post.call_args.args
                self.assertNotIn("secret", path + host + str(body))
                self.assertIn("hello", str(body))
                if model["provider"] != "Ollama":
                    self.assertIn("secret", str(headers))
