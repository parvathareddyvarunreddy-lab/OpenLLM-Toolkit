# Working in this repository

Read README.md, SECURITY.md and CONTRIBUTING.md first. Keep changes focused and preserve the offline workflow. Use Python 3.11+ and browser-native assets. Keep external requests in providers.py and model facts in models.json.

Never use real credentials in automated tests. Avoid prompt logging, remote scripts, arbitrary endpoint URLs and unsafe HTML. Preserve the loopback boundary. Update pricing sources, fixtures and docs together.

Run python -m unittest discover -v and node --check web/app.js. Run python -m tests.browser for UI changes with Chrome and Playwright installed. Report skipped checks and distinguish simulated results from provider measurements.
