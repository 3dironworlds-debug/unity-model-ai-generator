# Changelog

## v1.0.1 — Bilingual status and endpoint security

- Require HTTPS for non-loopback endpoints; reject redirects and omit ambient browser credentials/referrer.
- Keep failure details localized when switching interface languages. Translate the footer slogan.
- Check the expected C# type name before adding an output file; still not a compiler.
- Strengthen automated endpoint, catalog, cancellation and browser scenario checks.
- Refresh the branded banner and support reproducible bilingual screenshot capture.


## v1.0.0 — Bilingual development release

- English and Persian UI, catalog and prompts; RTL/LTR and language preference.
- Configurable API endpoint, model, optional session key and token limit.
- Role-specific generation with core source context and parameter validation.
- Corrected perceptron example (linearly separable AND/OR instead of XOR); adjusted parameters to their algorithm-specific meaning.
- Actual ZIP output, individual downloads, cancellation, timeout, partial failure preservation and stale-result isolation.
- Offline local UI assets, screenshots from Chromium, bilingual documentation, core tests and CI.
- Live inference and Unity compilation remain unverified.
