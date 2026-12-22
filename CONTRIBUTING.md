# Contributing

Follow the [community guidelines](CODE_OF_CONDUCT.md). For a substantial change, describe the problem in an issue first. Use synthetic examples. Report sensitive findings privately per SECURITY.md.

Fork the project, create a focused branch, and follow README.md to set up Python. Activate the environment with `source .venv/bin/activate` on macOS/Linux or use `.venv\Scripts\python.exe` instead of python on Windows. From the repository root run the following.

~~~sh
python -m unittest discover -v
node --check web/app.js
python -m pip install playwright==1.66.1
python -m tests.browser
~~~

Node is needed only for syntax checking. Browser tests use installed Google Chrome and require port 8765 to be free. No cloud credentials or Ollama needed. Run `docker compose up --build` when changing deployment. Confirm keyboard access, mobile layout and both themes. Add a regression test for fixes.

Keep destinations fixed in providers.py and key handling server-side. Include a source, date, rate units and a sanitized response fixture for any new model. Update the changelog and submit a pull request describing what changed, test results and limitations. Contributions use the project's MIT license.
