"""Fixed destinations only. Keep all credentials inside this process."""
import http.client
import json
import os
import time

KEYS = {"OpenAI": "OPENAI_API_KEY", "Anthropic": "ANTHROPIC_API_KEY",
        "Gemini": "GEMINI_API_KEY"}


def ready(provider):
    if provider == "Ollama":
        return os.getenv("ENABLE_OLLAMA") == "1"
    return bool(os.getenv(KEYS[provider]))


def post(host, path, headers, body):
    transport = http.client.HTTPConnection if host == "127.0.0.1:11434" else http.client.HTTPSConnection
    conn = transport(host, timeout=45)
    try:
        conn.request("POST", path, json.dumps(body).encode(),
                     {"Content-Type": "application/json", **headers})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(response.status)
        return json.loads(response.read(2_000_000))
    finally:
        conn.close()


def generate(model, prompt):
    provider, identifier = model["provider"], model["id"]
    key = os.getenv(KEYS.get(provider, ""), "")
    messages = [{"role": "user", "content": prompt}]
    if provider == "OpenAI":
        data = post("api.openai.com", "/v1/chat/completions",
                    {"Authorization": "Bearer " + key},
                    dict(model=identifier, messages=messages, max_completion_tokens=1024,
                         reasoning_effort="minimal", store=False))
        usage = data["usage"]
        return (data["choices"][0]["message"]["content"],
                usage["prompt_tokens"], usage["completion_tokens"])
    if provider == "Anthropic":
        data = post("api.anthropic.com", "/v1/messages",
                    {"x-api-key": key, "anthropic-version": "2023-06-01"},
                    dict(model=identifier, messages=messages, max_tokens=1024))
        usage = data["usage"]
        return ("".join(p.get("text", "") for p in data["content"]),
                usage["input_tokens"], usage["output_tokens"])
    if provider == "Gemini":
        data = post("generativelanguage.googleapis.com",
                    f"/v1beta/models/{identifier}:generateContent",
                    {"x-goog-api-key": key},
                    dict(contents=[{"parts": [{"text": prompt}]}],
                         generationConfig={"maxOutputTokens": 1024}))
        usage = data["usageMetadata"]
        parts = data["candidates"][0]["content"]["parts"]
        return ("".join(p.get("text", "") for p in parts if not p.get("thought")),
                usage["promptTokenCount"], usage["totalTokenCount"] - usage["promptTokenCount"])
    data = post("127.0.0.1:11434", "/api/generate", {},
                dict(model=identifier, prompt=prompt, stream=False, options={"num_predict": 1024}))
    return data["response"], data["prompt_eval_count"], data["eval_count"]


def estimate(value):
    return (len(value.encode()) + 3) // 4


def run(model, prompt, demo):
    start = time.perf_counter()
    if demo:
        words = prompt.split()
        samples = {
            "OpenAI": {"preview": " ".join(words[:10]), "words": len(words)},
            "Anthropic": {"lines": len(prompt.splitlines()), "characters": len(prompt)},
            "Gemini": {"unique_words": len(set(prompt.lower().split()))},
            "Ollama": {"reversed_words": " ".join(words[::-1][:10])},
        }
        answer = json.dumps(samples[model["provider"]], ensure_ascii=False, indent=2)
        incoming, outgoing = estimate(prompt), estimate(answer)
    else:
        answer, incoming, outgoing = generate(model, prompt)
    elapsed = (time.perf_counter() - start) * 1000
    return dict(answer=answer or "No text returned. Check output limits or filtering.",
                incoming=incoming, outgoing=outgoing, ms=round(elapsed, 3),
                cost=(incoming * model["input"] + outgoing * model["output"]) / 1e6)
