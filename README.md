# Python AI Coding Helper

A command-line coding assistant that connects an LLM to a small set of local Python tools. Given a prompt, it can inspect the included calculator project, read or edit its files, run Python scripts, and use the results in subsequent model calls.

Built by **Yaroslav Yaldin** as a **Boot.dev guided project**. The calculator was supplied as starting code; the agent orchestration and most API-call code were implemented while following the course guidance.

## What it does

- Sends chat-completion requests through the OpenAI Python SDK to OpenRouter.
- Maintains conversation history across model responses and tool results within one invocation.
- Dispatches model-selected tools through an explicit function registry.
- Runs Python scripts with optional arguments, captures stdout and stderr, and applies a 30-second execution timeout.
- Checks requested paths against the configured working directory and returns tool errors as text.
- Supports verbose output for prompts, token usage, tool arguments, and tool results.
- Stops after a final response or a maximum of 20 model-call iterations.

The working directory is currently fixed to `./calculator`. The model identifier is hard-coded to `openrouter/free` in `main.py`.

## Quick start

### Requirements

- Python **3.13**, matching `.python-version` (`pyproject.toml` requires Python 3.13 or newer).
- `uv` installed and available in your terminal, or `pip` with a virtual environment.
- An OpenRouter API key and network access for model requests.

Run commands from the repository root, where `main.py` and `pyproject.toml` are located.

### 1. Install dependencies

With `uv`, use the committed lockfile:

```bash
uv sync --frozen
```

Alternatively, on macOS or Linux:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install openai==2.44.0 python-dotenv==1.1.0
```

### 2. Configure your API key

Create a `.env` file in the repository root:

```dotenv
OPENROUTER_API_KEY=your_openrouter_api_key
```

The application loads this file with `python-dotenv`. `.env` is already excluded by `.gitignore`; keep the real key out of source control.

### 3. Run a prompt

```bash
uv run python main.py "Explain how the calculator evaluates an expression."
```

To inspect the tool calls and their results:

```bash
uv run python main.py "Run the calculator tests and explain the results." --verbose
```

If using the activated `pip` environment, replace `uv run python` with `python`.

The assistant prints tool-call progress and, when the model finishes, a `Final response:`. The exact response and tool sequence depend on the model.

## How the agent works

1. `main.py` loads configuration, parses the prompt, and starts the message history with the system instructions.
2. The model receives that history and the available tool schemas.
3. `call_function.py` parses each tool call, selects the registered function, and injects `./calculator` as its working directory.
4. Each result is appended as a tool message, associated with the originating tool-call ID.
5. The loop continues until the model responds without tool calls or reaches the iteration limit.

### Available tools

| Tool | Behavior |
| --- | --- |
| `get_files_info` | Lists a directory's entries, sizes, and directory flags. |
| `get_file_content` | Reads up to 10,000 characters and appends a truncation notice when needed. |
| `write_file` | Creates parent directories and writes or overwrites a text file. |
| `run_python_file` | Executes a `.py` file using `python`, with optional arguments, captured output, and a 30-second timeout. |

### Source layout

| Path | Purpose |
| --- | --- |
| `main.py` | CLI, OpenRouter client, message history, and agent loop. |
| `prompts.py` | System instructions describing the available operations. |
| `call_function.py` | Tool schemas, registry, dispatch, and tool-result messages. |
| `functions/` | Directory listing, file reading/writing, and Python execution helpers. |
| `calculator/` | Included example workspace and calculator unit tests. |
| `test_*.py` | Standalone scripts that print tool results for manual inspection. |
| `pyproject.toml`, `uv.lock` | Dependency declarations and locked environment. |

## Local checks

The calculator and tool-check scripts can run without an API key because they do not import the model client.

Run the calculator unit tests:

```bash
uv run python calculator/tests.py
```

Run the calculator directly:

```bash
uv run python calculator/main.py "3 + 5 * 2"
```

Expected result:

```json
{
  "expression": "3 + 5 * 2",
  "result": 13
}
```

Inspect the file-reading, directory-listing, and Python-execution helpers:

```bash
uv run python test_get_files_info.py
uv run python test_get_file_content.py
uv run python test_run_python_file.py
```

These scripts print results rather than assert pass/fail conditions. `test_write_file.py` is also available, but it **overwrites** `calculator/lorem.txt` and `calculator/pkg/morelorem.txt`; run it in a disposable copy if you want to preserve those fixtures. The calculator unit tests do not validate the complete LLM interaction loop.

## Execution boundaries

This is an educational agent with local file-writing and code-execution capabilities. Use trusted code in a disposable workspace.

- Path checks use normalized paths and `os.path.commonpath`; they do not resolve symlinks.
- Executed Python runs with the current user's permissions and inherited environment. It is **not an isolated security sandbox**.
- There is no user-confirmation step before model-selected writes or execution.
- Tool results, including file contents and process output, become part of subsequent model requests.

## Current limitations and troubleshooting

- **`Api Key was not found`:** set `OPENROUTER_API_KEY` in the root `.env` file or environment. Client initialization happens before argument parsing, so even `--help` currently requires a key.
- **Missing files or imports:** run from the repository root. The calculator path is relative to the current directory; the execution helper also requires `python` on `PATH`.
- **Provider errors:** model requests have no application-level retry or exception-handling loop. The configured model must be available and support tool calls.
- **Iteration limit:** reaching 20 calls prints an error and exits with status 1; conversation history is not saved between runs.
- **Malformed tool arguments:** JSON parsing and argument dispatch are not wrapped in a dedicated validation layer.

## Possible next steps

- Make the workspace and model configurable through CLI options.
- Add assertion-based tool tests and mocked agent-loop tests.
- Add explicit approval for writes and execution, plus stronger process isolation.

