# Rag using Python

## Run using

```bash
uv run rag
```

## Jupyter notebooks

Install the project environment, including the development dependencies:

```bash
uv sync
```

In VS Code, open a `.ipynb` file and select the project's `.venv` Python environment as its kernel.

## Formatting

```bash
uvx ruff check .            # lint, no install needed
uvx ruff check . --fix      # lint and auto-fix
uvx ruff format .           # format
```

## Type-checking

```bash
uvx ty check
```
