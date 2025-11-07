# Run Manual - 2025-11-06

## Quick Start
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run the system: `python main.py`

## System Requirements
- **Python version:** 3.8+
- **Dependencies:** pydantic>=2.0.0, python-dateutil>=2.8.0, PyYAML>=6.0.0
- **Environment variables:** None required for basic operation

## Installation
### First Run (setting up virtual environment and installing dependencies)
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Normal Run (activating environment and running the application)
```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python main.py
```

## Configuration
- **Configuration files:** `documentation_system/config.py`, `documentation_system/settings.py`
- **Important settings:** Documentation directory paths, archive thresholds, update frequencies

## Troubleshooting
- **Error: Module not found** - Ensure virtual environment is activated and dependencies are installed
- **Error: Permission denied** - Check file permissions for documentation directories

## Run Options
- **Basic:** `python main.py` - Standard operation mode
- **Debug mode:** Set logging level to DEBUG in main.py
- **CLI mode:** `python doc_cli.py` - Command-line interface for manual operations