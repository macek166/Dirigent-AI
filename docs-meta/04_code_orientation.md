# Code Orientation - 2025-11-06

## Project Structure
```
/
├── doc_cli.py
├── docs/
├── docs-meta/
├── documentation.md
├── documentation_system/
│   ├── cli.py
│   ├── config.py
│   ├── diagnostics
├── main.py
├── progress.md
├── README.md
├── requirements.txt
├── TableOfContent.md
├── test_filesystem_layer.py
├── test_migration.py
```

## Key Files
### main.py
- **Purpose:** Main entry point for the documentation system
- **Main functions:** System initialization, example usage demonstrations
- **Dependencies:** documentation_system package

### documentation_system/main_system.py
- **Purpose:** Core DocumentationSystem class that orchestrates all components
- **Main functions:** initialize(), add_problem(), register_component(), run_diagnostics()
- **Dependencies:** All manager classes, diagnostic tools, configuration

### documentation_system/models.py
- **Purpose:** Pydantic data models for Problem, Component, and Document
- **Main functions:** Data validation, serialization, model definitions
- **Dependencies:** pydantic, datetime

## Data Flows
1. **Initialization Flow:** main.py → DocumentationSystem → Managers → File System
2. **Problem Tracking:** Event → ProblemTracker → DocumentManager → File Update
3. **Component Monitoring:** Registration → ComponentMonitor → DocumentManager → File Update
4. **Diagnostic Flow:** DiagnosticEngine → SystemMonitor → Health Results

## Entry points
- **Main:** `python main.py` - Primary application entry point
- **CLI:** `python doc_cli.py` - Command-line interface for manual operations
- **API:** DocumentationSystem class provides programmatic interface

## Configuration
- **Location:** `documentation_system/config.py`, `documentation_system/settings.py`
- **Format:** Python configuration classes with Pydantic validation