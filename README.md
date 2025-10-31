# Agentic Podcast Analysis System

An intelligent multi-agent system for processing podcast transcripts, generating summaries, extracting key insights, and fact-checking claims.

## Features

- **Automated Summarization**: 200-300 word episode summaries capturing core themes
- **Key Notes Extraction**: Top 5 takeaways, notable quotes with timestamps, topic tags
- **Fact-Checking**: Agentic verification of claims with confidence scoring
- **Multiple Outputs**: JSON and Markdown formats for easy integration
- **LangGraph Workflow**: Observable, testable agent orchestration
- **Docker Support**: Containerized deployment ready

## Quick Start

### Prerequisites

- Python 3.11+ (tested with 3.11, 3.13, 3.14)
- Anthropic API key (for Claude) **OR** any OpenAI-compatible local LLM server (for local models)
- Docker (optional)

### Installation

1. **Navigate to project directory**
```bash
cd seekr
```

2. **Create virtual environment**
```bash
# Use default Python 3 (recommended if 3.11+)
python3 -m venv venv

# Or specify Python version if you have multiple installed
# python3.11 -m venv venv
# python3.13 -m venv venv

# Activate the environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Verify Python version (should be 3.11+)
python --version
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
Edit .env and add your `ANTHROPIC_API_KEY`

```bash
set -a
source .env
set +a
```

### Usage

#### Command Line

```bash
# Make sure environment variables are loaded first
set -a
source .env
set +a

# Process a single transcript
python -m src.main --input sample_data/ep001_remote_work.json

# With debug logging
python -m src.main --input sample_data/ep001_remote_work.json --log-level DEBUG

# Custom output directory
python -m src.main --input sample_data/ep001_remote_work.json --output-dir my_outputs
```

**Note**: The `set -a; source .env; set +a` command exports all variables from `.env`. You need to run this in each new terminal session, or add it to your shell profile.

#### Docker

```bash
# Build image
docker build -t podcast-agent .

# Run with Docker Compose (automatically loads .env file)
docker-compose up

# Run specific file with docker run (must pass env vars manually)
docker run --env-file .env -v $(pwd):/app podcast-agent python -m src.main --input sample_data/ep002_ai_healthcare.json
```

**Note**: Docker Compose automatically loads the `.env` file via the `env_file` directive in `docker-compose.yml`. For `docker run`, you must explicitly pass `--env-file .env`.

## Project Structure

```
seekr/
├── src/
│   ├── main.py                 # CLI entry point
│   ├── app.py                  # LangGraph workflow
│   ├── config.py               # Configuration
│   ├── nodes/                  # LangGraph nodes
│   │   ├── parse_node.py
│   │   ├── summarize_node.py
│   │   ├── extract_node.py
│   │   ├── fact_check_node.py
│   │   └── output_node.py
│   ├── models/                 # Data models
│   │   ├── transcript.py
│   │   ├── state.py
│   │   └── output.py
│   └── utils/                  # Utilities
│       ├── mock_api.py
│       ├── logger.py
│       └── validators.py
├── tests/                      # Test suite
│   ├── unit/
│   └── integration/
├── outputs/                    # Generated files
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## Output Format

### JSON Output
```json
{
  "episode_id": "ep001_remote_work",
  "title": "The Future of Remote Work",
  "summary": "...",
  "key_notes": {
    "top_takeaways": ["...", "...", "...", "...", "..."],
    "notable_quotes": [
      {"text": "...", "speaker": "...", "timestamp": "..."}
    ],
    "topics": ["remote-work", "async-communication"]
  },
  "fact_checks": [
    {
      "claim": "...",
      "verification": "verified",
      "confidence": 0.92,
      "reasoning": "...",
      "source": "..."
    }
  ]
}
```

### Markdown Output
Generated markdown includes formatted summary, takeaways, quotes, topics, and fact-check table.

## Testing

```bash
# Run unit tests
pytest tests/unit/ -v

# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

## Configuration

Environment variables in `.env`:

### Using Anthropic Claude (Cloud)
- `ANTHROPIC_API_KEY`: Your Anthropic API key (required when USE_LOCAL_MODEL=false)
- `LLM_MODEL`: Model to use (default: claude-sonnet-4-20250514)
- `LLM_TEMPERATURE`: Temperature setting (default: 0.7)
- `LLM_MAX_TOKENS`: Maximum tokens for responses (default: 4096)

### Using Local Models (OpenAI-compatible servers)
- `USE_LOCAL_MODEL`: Set to `true` to use local model instead of Anthropic (default: false)
- `LOCAL_MODEL_URL`: OpenAI-compatible API endpoint URL (default: http://localhost:1234/v1)
- `LOCAL_MODEL_NAME`: Model name as configured in your local server (default: local-model)

### General
- `LOG_LEVEL`: Logging level (default: INFO)
- `OUTPUT_DIR`: Output directory for generated files (default: outputs)

### Local Model Setup

This system supports **any OpenAI-compatible local LLM server**. Examples include:
- **LM Studio** (GUI-based, easy to use)
- **Ollama** (CLI-based)
- **vLLM** (high-performance inference)
- **text-generation-webui** (Gradio-based)
- Any other server implementing the OpenAI API specification

#### Example

1. **Start any OpenAI Compatible Server**:
Note host and port for step 2.

2. **Configure .env for local model**:
```bash
USE_LOCAL_MODEL=true
LOCAL_MODEL_URL=http://localhost:1234/v1
LOCAL_MODEL_NAME=your-model-name
```

3. **Run the application**:
```bash
set -a; source .env; set +a
python -m src.main --input sample_data/ep001_remote_work.json
```

**Note**: Local models may produce different quality results compared to paid models like Claude. Adjust `LLM_TEMPERATURE` as needed for your model.

## Architecture

The system uses **LangGraph** for agent orchestration with 5 sequential nodes:

1. **Parse**: Load and validate transcript JSON
2. **Summarize**: Generate 200-300 word summary with Claude
3. **Extract**: Extract top 5 takeaways, quotes, and topics
4. **Fact-Check**: Verify claims using mock API + LLM reasoning
5. **Output**: Generate JSON and Markdown files
