# Unity AI Code Generator

![Unity AI Code Generator — Iron Crow](assets/social-preview.png)

[فارسی](README.fa.md) · [Architecture](docs/ARCHITECTURE.md) · [Changelog](CHANGELOG.md)

A dependency-free, bilingual browser application that helps Unity game developers draft C# AI scripts using a local OpenAI-compatible language-model server. It is a **code generator**, not a trained ML model, Unity package, or 3D asset generator.

## Screenshots — English and Persian

Actual English and Persian interfaces rendered in Chromium from the application source. No live AI inference was used for the screenshots. Run the browser test to refresh the gallery for the current version.

![English interface](assets/interface-en.png)

[Persian interface (RTL)](assets/interface-fa.png) · [Bilingual screenshot gallery](assets/SCREENSHOTS.md) · [Persian README](README.fa.md)

The output panel below shows a **mock API response used for browser testing**, not a live model result or a Unity-compiled script.

![Output panel with test fixture](assets/output-mock-en.png)

## Features

- 15 algorithm-specific templates and a custom request mode, with bilingual descriptions and prompts.
- Adjustable model endpoint, model ID, optional session-only API key and per-file token limit.
- Algorithm-specific parameters, validation and four selectable C# output roles: core, example, training/evaluation, and sample data/checks.
- Sequential generation; the generated core source is supplied to later requests to improve API consistency.
- Cancellation, request timeout, partial-result preservation, HTTP error and output truncation handling.
- Separate source download, clipboard copying when permitted, and a real ZIP archive of completed files.
- Local assets only; no CDN, tracking, or JavaScript runtime dependencies. Language preference is stored locally when browser storage is available.

## Template catalog

| Group | Templates |
| --- | --- |
| Neural networks | Perceptron, multilayer neural network, deep network |
| Reinforcement learning | Q-Learning, DQN |
| Data processing | CNN, RNN, LSTM, autoencoder |
| Optimization | Genetic algorithm, K-Means |
| Game AI | A* pathfinding, fuzzy logic, decision tree |
| Attention | Transformer |
| Custom | User-defined design |

Each template describes requirements sent to the LLM. The algorithms themselves are not bundled as implementations.

## Run locally

1. Start an OpenAI-compatible inference server (for example llama.cpp or a compatible local provider) with a model suitable for C# coding. The model is not included.
2. Serve this directory from loopback using Python 3 (or open `index.html` directly if the browser and API support file-origin requests):

   ```sh
   python -m http.server 8765 --bind 127.0.0.1
   ```

3. Open `http://127.0.0.1:8765/` in your browser. Set the full chat completions endpoint, e.g. `http://127.0.0.1:8080/v1/chat/completions`, and the model ID advertised by your server (check its `/v1/models` endpoint if supported). Set the optional key only if required. The server must permit the local UI origin via CORS. Avoid wildcard CORS or exposing your inference server to the internet.
4. Select a template, set parameters and desired outputs, and click **Generate C# code**. Review or download the completed files. Choose a larger token limit if your model truncates its output; larger limits must fit your server and hardware.
5. Inspect every file, adapt it to your project, and compile/test in a disposable Unity project before integrating. Files such as `ExampleUsage.cs` and `Trainer.cs` may need adjustments or other dependencies. When the core is not requested, other files may reference an implementation you must provide.

A live inference server is required for actual generation; the UI and automated core tests do not require one. No OpenAI account is required for a compatible local model.

## Tests

With Node.js 22 or compatible modern Node.js:

```sh
node --test tests/core.test.js
node --check app.js
```

13 unit tests passed in the preparation environment, including endpoint transport policy, expected C# type and bilingual catalog checks. The expanded browser suite exercises the actual application on loopback with mocked requests; see [test report](docs/TESTING.md) for what was and was not executed. Live inference, C# compilation in Unity, CORS on a real endpoint, and Windows publication have not been verified. Generated C# is untrusted source; the app does not execute it.

## About the creator & AI-assisted development

**Iron Crow — Unity Game Developer & AI-Assisted Project Engineer**

My primary professional specialization is game development in Unity. I engineered this project: its concept, requirements, intended workflows, feature direction, and design decisions. Coding and implementation were carried out with the assistance of OpenAI's GPT models (ChatGPT), under my direction. The projects in my GitHub portfolio are AI-assisted creations.

**Project engineering & direction:** Iron Crow ([GitHub profile](https://github.com/3dironworlds-debug))  
**Coding & implementation assistance:** OpenAI GPT / ChatGPT  
**Runtime inference:** your configured compatible model server, independent of the development assistance above.

Human Engineering × Artificial Intelligence

## Limitations and security

The generator cannot guarantee correct or compilable code, algorithm quality, model compatibility or consistent multi-file outputs. Templates are prompts, not certified implementations. Never execute generated code without review. API keys are held in the page only and sent to the chosen endpoint; prompts and core source are sent to that endpoint too. Non-loopback endpoints must use HTTPS and require confirmation. Redirects are rejected, browser credentials and referrers are omitted, and the optional API key is transmitted only to the explicitly selected endpoint. Use trusted servers. Avoid sending confidential game code or secrets. Browser CORS and server limits apply. Not affiliated with or endorsed by Unity or OpenAI.

## License

Released under the [MIT License](LICENSE).
