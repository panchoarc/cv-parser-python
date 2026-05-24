# CV-Parser Agent Guidelines

## Repository Overview

CV-Parser is a FastAPI application that extracts structured data from resumes/CVs using a hybrid approach:
- **Regex parsing** for personal information (name, email, phone, LinkedIn, GitHub)
- **LLM-based extraction** for structured sections (profile, experience, education, skills, languages)
- **Deterministic skill categorization** (hard vs soft skills)

---

## Build & Test Commands

### Development Setup
```bash
# Activate virtual environment
.venv\Scripts\activate

# Install dependencies (optional if .venv already exists)
uv sync

# Run all tests
pytest tests/ -v

# Run a specific test file
pytest tests/test_process_cv.py -v

# Run a single test function
pytest tests/test_process_cv.py::test_parse_cv_with_mock_llm -v

# Test in debug mode (print statements enabled)
pytest tests/test_process_cv.py::test_parse_cv_with_mock_llm -v -s
```

### Make Targets
```bash
# Docker commands
make up              # Start all services
make down            # Stop services
make logs            # View logs (follow mode)
make gpu             # Start with GPU-enabled Ollama
make logs            # View service logs (follow mode)
```

### Running Tests
- **All tests**: `pytest tests/ -v`
- **Single test file**: `pytest tests/test_process_cv.py -v`
- **Single test function**: `pytest tests/test_process_cv.py::test_parse_cv_with_mock_llm -v`
- **Debug mode**: `pytest tests/test_process_cv.py::test_parse_cv_with_mock_llm -v -s`

---

## Architecture

### Application Structure
```
cv-parser/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI server with /parse-cv endpoint
│   ├── parser.py        # Main parsing orchestration
│   ├── llm.py           # Ollama client wrapper
│   ├── regex_parser.py  # Extract contact info with regex
│   ├── skills.py        # LLM-based skill extraction
│   ├── prompts.py       # Prompt definitions
│   ├── pipeline.py      # CV processing workflow
│   └── file_extractor.py # Text extraction from PDF/DOCX
├── tests/               # Pytest test suite
├── uploads/             # Temporary storage for uploaded CVs
└── .venv/               # Python virtual environment
```

### Processing Flow
1. **File Upload** (`app/main.py`)
   - Validates file type (PDF, DOCX)
   - Stores in `uploads/` with UUID-based name
   - Calls `process_cv()` (async via `run_in_threadpool`)

2. **Text Extraction** (`app/file_extractor.py`)
   - Uses PyMuPDF (fitz) for PDFs
   - Uses python-docx for DOCX files
   - Returns plain text content

3. **Parsing** (`app/parser.py`)
   - **Regex layer**: extracts name, email, phone, LinkedIn, GitHub
   - **LLM layer**: splits text into sections (profile, experience, etc.)
   - **Skill layer**: categorizes skills as hard/soft via LLM
   - Returns structured dict with all sections

4. **Cleanup**
   - Temporary file deleted via `safe_delete()`

---

## LLM Usage Guidelines

### LLM Client (`app/llm.py`)
**Configuration:**
```python
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
```

**Core Function (`call_llm`):**
```python
def call_llm(prompt: str, text: str) -> str:
    response = get_llm_client().chat(
        model=OLLAMA_MODEL,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ],
        options={"temperature": 0},  # Deterministic outputs
    )
    content = response["message"]["content"]
    return content.strip()
```

**JSON Cleaning (`clean_llm_json`):**
- Removes markdown code blocks if present
- Handles both ```json and ``` markers
- Strips whitespace from response

### LLM Error Handling
- **Empty response**: Raises `ValueError` ("Empty response from model")
- **Invalid JSON**: Propagated to caller, returns `build_empty_result()` with error
- **Unexpected errors**: Log with `exc_info=True`, return empty result with error string

---

## Code Style Guidelines

### Imports
- Import from top-level `app` package (e.g., `from app.parser import parse_cv`)
- Avoid wildcard imports
- Group: third-party → stdlib → local
- Use absolute imports

### Type Hints
- Always use explicit return types
- Use `Optional[T]` instead of `T | None`
- Include hints on function signatures
- Example:
```python
def parse_cv(text: str) -> dict:
    ...

def extract_email(text: str) -> str | None:
    ...
```

### Naming Conventions
- **Functions/Methods**: `snake_case` (`parse_cv`, `extract_email`)
- **Classes/Modules**: `CamelCase` or `snake_case` (`FastAPI`, `pipeline`)
- **Variables/Constants**: `snake_case` (`ollama_host`, `upload_dir`)
- **Private**: `snake_case` with underscore prefix
- **Constants**: All caps (`ALLOWED_TYPES`, `UPLOAD_DIR`)

### Error Handling
- Catch specific exceptions, not bare `except:`
- Log with context using `logger` module
- Return descriptive error messages
- Chain exceptions properly
```python
try:
    data = extract_text(filepath)
except ValueError as e:
    raise ValueError(f"Failed to extract text: {e}")
```

### Logging
- Use `logging.getLogger(__name__)` for module logger
- `logger.info()` for informational messages
- `logger.error()` with `exc_info=True` for failures
- `logger.warning()` for recoverable issues
```python
logger = logging.getLogger(__name__)
logger.error("Invalid JSON from LLM", exc_info=True)
```

### Async Handling
- Use `async def` only for async operations
- Wrap blocking code in `run_in_threadpool`
```python
from fastapi.concurrency import run_in_threadpool

result = await run_in_threadpool(process_cv, filename)
```

---

## FastAPI Integration

### Endpoint Pattern
```python
@app.post("/parse-cv")
async def parse_cv_endpoint(file: UploadFile):
    result = await run_in_threadpool(process_cv, filename)
    return result
```

### Requirements
- Validate Content-Type before processing
- Store files in `uploads/` subdirectory
- Clean up temporary files after processing

### Error Handling
- Return `dict` from endpoints (JSON-compatible)
- Raise `HTTPException` for client errors
- Catch exceptions internally, don't expose raw errors

---

## Testing Guidelines

### Unit Testing
- Use `pytest` with `pytest-mock` or `monkeypatch`
- Mock external dependencies (LLM, file operations)
- Use environment variables for test scenarios

### Mocking LLM in Tests
```python
import json
from unittest.mock import MagicMock
import os

# Set fake host
os.environ["OLLAMA_HOST"] = "http://fake-host"

# Mock call_llm
def mock_llm(*args, **kwargs):
    return json.dumps({"profile": "Test", "skills": ["Python"]})

monkeypatch.setattr("app.llm.call_llm", mock_llm)
monkeypatch.setattr("app.parser.call_llm", mock_llm)
```

### Testing Best Practices
- Tests should use deterministic mock responses
- Mock all external services (LLM, file readers)
- Use environment variables for configuration
- Keep tests isolated and fast

---

## Python Configuration

### Recommended: pyproject.toml
```toml
[project]
name = "cv-parser"
version = "0.1.0"
requires-python = ">=3.11"

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
lint.select = ["E", "F", "I", "W"]

[tool.ruff.lint.pydocstyle]
convention = "google"
```

### Environment Variables
```bash
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
```

---

## CI/CD Considerations

- Run tests in CI pipeline
- Include `pytest tests/` as validation step
- Set deterministic `temperature=0` for reproducible LLM outputs
- Test with mock LLM to avoid external dependencies
