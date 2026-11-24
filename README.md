# Rag using Python

## Run using

### Agent Rag

upload your pdf and ask questions about that.

```bash
streamlit run rag/app.py
```

## Jupyter notebooks

Install the project environment, including the development dependencies:

```bash
uv sync
```

In VS Code, open a `.ipynb` file and select the project's `.venv` Python environment as its kernel.

## Download the latest Qdrant image from Dockerhub:

```bash
docker pull qdrant/qdrant
```

Then, run the service:

```bash
docker run -p 6333:6333 -p 6334:6334 -v "$(pwd)/qdrant_storage:/qdrant/storage:z" qdrant/qdrant
```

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
