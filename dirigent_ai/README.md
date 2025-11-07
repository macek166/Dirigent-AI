# Dirigent AI

A meta-orchestration system that enables users to create complex AI workflows through natural language "vibes". The system uses a Kiro "Dirigent" agent to analyze user goals and dynamically generate YAML configurations for specialized CrewAI agent teams.

## Overview

Dirigent AI consists of two main components:

1. **Dirigent Agent** (Kiro-based): Analyzes natural language "vibes" and generates YAML configurations
2. **Skeleton Runner** (Python): Universal application that loads and executes generated configurations

## Quick Start

### Prerequisites

- Python 3.11+
- OpenAI API key
- Serper API key (optional, for web search functionality)

### Installation

1. Run the setup script:
```bash
python dirigent_ai/setup.py
```

2. Copy the environment template and configure your API keys:
```bash
cp .env.template .env
# Edit .env file with your API keys
```

### Usage

Run with a vibe file:
```bash
python -m dirigent_ai.main --vibe-file vibes/gamebook_creation.txt
```

Run with direct text input:
```bash
python -m dirigent_ai.main --vibe-text "Create a simple task management system"
```

### Available Options

- `--vibe-file, -f`: Path to text file containing the vibe description
- `--vibe-text, -t`: Vibe description as direct text argument
- `--output, -o`: Output file path for results (optional)
- `--verbose, -v`: Enable verbose logging

## Project Structure

```
dirigent_ai/
├── __init__.py           # Package initialization
├── main.py              # Main entry point
├── config.py            # Configuration settings
├── tool_registry.py     # CrewAI tools management
├── vibe_loader.py       # Vibe input handling
├── setup.py             # Setup and installation script
├── requirements.txt     # Python dependencies
└── README.md           # This file

vibes/                   # Example vibe files
├── gamebook_creation.txt
└── real_estate_search.txt

output/                  # Generated outputs
logs/                    # Application logs
```

## Available Tools

The system includes the following CrewAI tools:

- **web_search**: SerperDevTool for web searching
- **website_scraper**: WebsiteSearchTool for scraping websites
- **file_reader**: FileReadTool for reading files
- **doc_writer**: FileWriteTool for writing documents

## Development Status

This is the initial project structure implementation. The following components are functional:

- ✅ Tool registry system with CrewAI tools
- ✅ Vibe input loading and validation
- ✅ CLI argument parsing
- ✅ Basic configuration management
- ✅ Project structure and setup

### Upcoming Features

- Kiro Dirigent Agent integration
- YAML configuration generation
- Dynamic CrewAI object creation
- Complete workflow orchestration
- Demonstration scenarios

## Environment Variables

Required:
- `OPENAI_API_KEY`: Your OpenAI API key

Optional:
- `SERPER_API_KEY`: Your Serper API key for web search
- `DIRIGENT_LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

## Contributing

This project follows the Dirigent AI specification. See the design and requirements documents in `.kiro/specs/dirigent-ai/` for detailed implementation guidelines.