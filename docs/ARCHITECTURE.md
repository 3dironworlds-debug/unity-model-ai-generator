# Architecture

`index.html` supplies the semantic page, `style.css` the local responsive theme, `catalog.js` the stable bilingual algorithm catalog, `core.js` pure prompt/validation/ZIP helpers, and `app.js` the browser controller.

## Request flow

1. Select a catalog entry. Only relevant parameter fields are displayed. Validate ranges, integer constraints and Transformer embedding/head compatibility.
2. Capture a snapshot of algorithm, parameter values, output roles, language, endpoint and credential. Disable inputs while generating; language switching remains available but does not change the in-flight prompt language.
3. Request one file per selected role through an OpenAI-compatible POST `/chat/completions` with `stream:false`. Later prompts include the completed core source if available. The runtime model is user-selected. Request timeout: five minutes per file.
4. Check HTTP status, response format, token truncation and the expected C# type name. Non-loopback requests require HTTPS; redirects and ambient browser credentials are disabled. Strip a single complete Markdown code fence if present. The basic class/struct/record heuristic is not a compiler. Preserve completed outputs if a later request fails or is cancelled. Clear stale results when a new valid generation starts.
5. Render source as text (not HTML), copy or download an individual file, or build an uncompressed standards-based ZIP using UTF-8 filenames and CRC32.

No JavaScript package install, remote fonts or CDN assets are required. Only language preference is stored in localStorage; keys and outputs are session memory. The app never runs generated C#.

## Known limits

A generated file may contain invalid C#, dependency mismatches, incorrect algorithm implementations, or other naming and syntax errors; static heuristic validation cannot certify it. A full Unity compile/test harness and live-model evaluation are future work. Local inference servers differ in CORS, API schema, token limits, and model identifiers. Cancellation stops the browser request, not necessarily the server's computation. A local HTTP page and local inference server should both be bound to loopback.
