# Verification report — v1.0.1

## Preparation

- Original version: 10/10 Node unit tests passed.
- Updated version: 13/13 Node unit tests passed, including transport security, localized key coverage and the expected C# type heuristic.
- JavaScript syntax checked.
- The previous release included actual browser captures made with mock API responses. The current environment could not launch Chromium and its browser download was blocked. The updated browser suite and capture tool must be executed on Windows or CI before the update is published. No new browser-pass result is claimed here.

## Reproduce the browser checks and actual screenshots

Install Playwright in a Python environment, then run:

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser_mock.py
```

On Windows the test uses installed Microsoft Edge through the Playwright channel when available (set `CHROMIUM_PATH` to an alternate Chromium executable if needed). The harness serves the real project on an isolated loopback port and replaces only the inference fetch with deterministic fixture responses. It captures the actual interfaces in English and Persian; generated-code images are mock responses, not live inference or compiled Unity code.

## Not verified

Live model inference (including Strata), real endpoint CORS and authentication, Unity compilation, algorithm accuracy, and the publishing script on Windows. The publisher runs the Node tests and browser suite before pushing, and waits for GitHub Actions before release creation.
