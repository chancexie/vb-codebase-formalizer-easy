# VB Codebase Formalizer

A lightweight local tool for batch-formalizing legacy Visual Basic (.vb) source files using local Ollama models.

## Features

- Simple web UI for selecting folders with VB code files
- Sends each VB file to a local Ollama model for formalization
- Preserves directory structure in the output
- Provides progress tracking and error reporting
- Creates downloadable ZIP of formalized code
- Works completely offline (air-gapped environments)

## Requirements

- Python 3.8+
- Local Ollama server (or on LAN)
- A code-capable model in Ollama (e.g., qwen2.5-coder:3b)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/your-username/vb-codebase-formalizer.git
cd vb-codebase-formalizer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure the application (optional):
   - Edit `config.json` to set your Ollama URL and model
   - Customize `prompt.txt` if you want to modify the formalization instructions

## Usage

1. Start the application:
```bash
python3 start_server.py
```

2. Open your browser and navigate to:
```
http://localhost:8000
```

3. In the web interface:
   - Configure Ollama settings (URL and model)
   - Test the connection to your Ollama server
   - Select a folder containing VB files
   - Click "Start Formalization"
   - Monitor progress and download results when complete

## Configuration

The application can be configured through the web UI or by editing `config.json`:

```json
{
  "ollama_url": "http://localhost:11434",
  "model": "qwen2.5-coder:3b",
  "temperature": 0.1,
  "num_ctx": 4096,
  "concurrency": 1,
  "max_chars": 400000,
  "prompt_path": "prompt.txt",
  "output_dir": "results"
}
```

## Prompt Customization

The default prompt instructs the model to formalize VB code by improving syntax, naming, formatting, and style. You can customize the instructions by editing `prompt.txt`. The file must contain the placeholder `<<<CODE>>>` where the VB code will be inserted.

## Limitations

- Files exceeding `max_chars` (default: 400,000) will be skipped
- No chunking for large files in this version
- Processing is sequential (one file at a time)

## Project Structure

- `app.py`: Main FastAPI application
- `static/`: Frontend files (HTML, CSS, JS)
- `prompt.txt`: Formalization instructions for the model
- `config.json`: Application configuration
- `results/`: Output directory for formalized code

## License

[MIT License](LICENSE)
