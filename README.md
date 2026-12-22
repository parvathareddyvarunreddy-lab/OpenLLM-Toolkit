# OpenLLM Toolkit

Estimate a monthly AI budget, compare two prompts, and measure response times in a private browser workspace. Python serves the app on your computer. No account, cloud database, frontend build or paid key is needed for the demo.

**For one person on a trusted computer.** Publish the source freely. Keep the running server on localhost. It has no login, tenant isolation or spending quota.

## Run on Windows

1. Install [Python](https://www.python.org/downloads/) 3.11 or newer with the python command available on PATH. If you downloaded a ZIP, right-click and choose **Extract All**.
2. Open the extracted project and double-click **Start Toolkit.cmd**. It makes an isolated .venv folder and downloads Waitress, the web server, on first use. Leave the terminal open.
3. Visit [http://127.0.0.1:8765](http://127.0.0.1:8765). The page starts in **Offline demo**. Bookmark this exact address to reuse the same browser history.
4. Press Ctrl+C in the terminal to stop. Start it again with the same file. Only the first installation needs internet for the demo.

For manual setup, open PowerShell in the project folder and run these lines in order.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python app.py
~~~

## Run on macOS or Linux

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
~~~

Use the same browser address. On Linux install your distribution's python3-venv package if creating the environment fails.

## Two-minute demo

1. In **Cost calculator**, the example workload has 10,000 monthly calls with 1,500 input and 500 output tokens each. At the included GPT-5 mini rates this comes to $13.75. Select another model in the table.
2. In **Token estimator**, paste a sentence. Send the estimate back to the calculator. A token is a small piece of text a model processes. This shortcut rounds UTF-8 bytes divided by four up to a whole token. Use provider usage counts for real workloads.
3. In **Playground**, keep A and B, set three runs each and click **Run 6 demo calls**. Offline examples count words, characters or unique words, or reverse words. They exercise the interface without predicting the quality or speed of a model.
4. Choose **Check JSON** on a response, remove a brace and validate again. Validation checks syntax only. Formatting may collapse duplicate keys or round decimals. Unsafe integers are flagged. Keep your original data.
5. In **Usage**, see successful calls grouped by model. Export a JSON file or clear both modes. Switch to Live APIs to see the separate live totals.

## Try real models

Cloud calls may cost money. Set a provider budget and use a restricted key. Avoid sensitive prompts. Leave **Model B** on **No comparison** and **Runs per model** at 1 for a first call.

Stop the normal server. On Windows run `.\.venv\Scripts\python live.py` in PowerShell. On macOS or Linux use `.venv/bin/python live.py`. Enter OpenAI, Anthropic or Gemini exactly as written, then paste your API key at the hidden prompt and press Enter. The terminal shows no characters as you paste. Open the page again, select **Live APIs** and choose the enabled model in Playground. Confirm the request count before sending. Stop the server to end that session.

For multiple providers, supply these process environment variables through your secret manager before starting app.py. No .env file is read. Existing environment credentials also remain enabled when using live.py.

| Provider | Setting | Model | Standard input / output USD per million text tokens |
|---|---|---|---|
| [OpenAI](https://developers.openai.com/api/docs/models/gpt-5-mini) | OPENAI_API_KEY | gpt-5-mini | $0.25 / $2 |
| [Anthropic](https://platform.claude.com/docs/en/models/haiku-4-5/overview) | ANTHROPIC_API_KEY | claude-haiku-4-5-20251001 | $1 / $5 |
| [Gemini](https://ai.google.dev/gemini-api/docs/pricing) | GEMINI_API_KEY | gemini-3.1-flash-lite | $0.25 / $1.50 |
| [Ollama](https://ollama.com/library/llama3.2) | ENABLE_OLLAMA=1 | llama3.2:1b | No metered provider fee assumed |

Snapshot checked 2026-12-22. Cost = (input tokens × input rate + output tokens × output rate) / 1,000,000. Multiply by monthly calls for the plan. Rates and availability can change. No free tiers, batch or cached rates, hardware, taxes, tool charges or context limit checks. Use the provider invoice for billing.

For local inference install [Ollama](https://ollama.com/), start it and run `ollama pull llama3.2:1b` once. In PowerShell set `$env:ENABLE_OLLAMA="1"` then launch app.py as above. On macOS/Linux run `ENABLE_OLLAMA=1 .venv/bin/python app.py`. Choose Live APIs and the Ollama model. The adapter uses 127.0.0.1 port 11434.

## What the benchmark measures

Each round runs A then B sequentially, up to five rounds. The Python timer includes connection setup, generation, transfer and parsing of the complete response. It excludes browser time. Mean is the arithmetic average and p95 uses nearest rank, so for these small samples it equals the slowest call. Treat this as a quick comparison. Warm-up, network conditions and length affect results. Failures skip remaining attempts for that column. A failed request may still be billed. No automatic retries. Inputs are capped at 16,000 UTF-8 bytes per call and output requests at 1,024 tokens including applicable reasoning. The socket timeout is 45 seconds per blocking operation.

## Storage and privacy

The browser stores the theme and the newest 1,000 successful calls across modes in localStorage (date, mode, model ID, counts, estimated USD and milliseconds). Clearing site data removes them. Export covers the current mode. Use one tab for reliable updates. No synchronization or telemetry. Prompt and response text stay in page memory and are processed by Python. Live mode forwards prompts to selected providers under their data policies. External links open only on click. See [security](SECURITY.md).

## Docker deployment on your computer

Install Docker with Compose. From this directory run `docker compose up --build`, open the same local URL and stop with `docker compose down` from another terminal. Compose binds the published port to loopback and starts in demo configuration. Use a trusted Docker network. For a cloud key already set in the shell use `docker compose run --rm --service-ports -e OPENAI_API_KEY toolkit` with the regular service stopped. Container operators can inspect environment variables. Use native Python for host Ollama because container loopback is separate. Do not expose this service publicly or use GitHub Pages, which cannot run the Python backend.

## Troubleshooting

- **Python not found** — install Python and reopen the terminal. If Windows recognizes py instead, use `py -3 -m venv .venv` followed by the manual steps.
- **Address in use** — stop the earlier toolkit window before restarting or running browser tests.
- **Provider disabled** — check both selected models. Select No comparison for B if only one provider is configured. Restart after changing variables and reload.
- **No output** — verify model access, quota and connectivity. A model may consume its output allowance on reasoning. Try a simpler request.

## Development and publication

The Python application in app.py serves only allowlisted web assets, GET /models and same-origin POST /run. providers.py owns provider transport, demo analysis and measurement. models.json is the runtime price catalog. web/ contains plain HTML, CSS and JavaScript. See [contributing](CONTRIBUTING.md) for tests and [publishing](PUBLISHING.md) for a beginner release checklist.

[Roadmap](ROADMAP.md) · [Changes](CHANGELOG.md) · [Community guidelines](CODE_OF_CONDUCT.md) · [MIT license](LICENSE)
