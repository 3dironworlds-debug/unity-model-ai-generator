# Verification report

## Passed in preparation environment

- `node --test tests/core.test.js`: 10/10 passed with Node 22.
- `node --check app.js`, `core.js`, `catalog.js`: passed.
- Chromium test harness rendered the exact app markup, styles and scripts inline (direct file and local URL navigation were blocked by environment policy). The fetch function was replaced with deterministic test responses. Seven scenario groups passed:
  1. Bilingual switching, RTL direction, two-file generation, dependent prompt and actual interface capture.
  2. Downloaded ZIP opened with Python zipfile, checked filenames, contents and CRC.
  3. No-output and empty custom request validation.
  4. HTTP failure after first file preserves completed source.
  5. Stale output cleared and truncated response rejected.
  6. Cancellation of pending request.
  7. RTL layout at 390px viewport with no horizontal page overflow.

The screenshots are captures of rendered application source. The output screenshot contains an intentionally small mock response, not a live model result or compiled Unity code. Browser persistence after reload was not tested because navigation was blocked. The source handles browser storage availability defensively.

## Not verified

Live inference with llama.cpp/Strata, actual server CORS and authentication, C# compilation and algorithm correctness in Unity, physical Windows environment and GitHub publishing. The included PowerShell script is adapted from the previously used publication workflow; execute it on Windows to publish, then verify the repository.

To reproduce the mock browser scenarios, install Python Playwright and its Chromium browser, then run `python tests/browser_mock.py`. Set `CHROMIUM_PATH` if using an existing Chromium executable. The test refreshes screenshots.
