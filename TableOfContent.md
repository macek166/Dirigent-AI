# Dirigent AI - Documentation Navigation

Last updated: 2025-11-07

## 📚 Complete Documentation Index

### 🚀 Getting Started
- [README.md](README.md) - **Main project overview, quick start, and usage guide**
- [EXAMPLES_AND_TROUBLESHOOTING.md](EXAMPLES_AND_TROUBLESHOOTING.md) - **Example configurations and comprehensive troubleshooting**
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - **Production deployment and scaling guide**

### 🔧 Technical Documentation
- [documentation.md](documentation.md) - **Complete technical architecture and API documentation**
- [dirigent_ai/README.md](dirigent_ai/README.md) - **Package-specific documentation and development guide**

### 📋 Project Specifications
- [Requirements](.kiro/specs/dirigent-ai/requirements.md) - **System requirements and acceptance criteria**
- [Design](.kiro/specs/dirigent-ai/design.md) - **Detailed system design and architecture**
- [Implementation Tasks](.kiro/specs/dirigent-ai/tasks.md) - **Development task list and progress tracking**

### 🎯 Configuration and Setup
- [Dirigent Agent Configuration](.kiro/steering/dirigent-agent.md) - **Kiro agent behavior and YAML generation rules**
- [Environment Template](.env.template) - **Environment variable configuration template**
- [Project Settings](.kiro/steering/Project%20settings.md) - **Development guidelines and documentation system**

### 📊 System Management (`docs-meta/`)
- [Current Problems](docs-meta/01_current_problems.md) - **Active issues and blockers**
- [Functional Components](docs-meta/02_functional_components.md) - **System component status and health**
- [Run Manual](docs-meta/03_run_manual.md) - **Detailed setup and running instructions**
- [Code Orientation](docs-meta/04_code_orientation.md) - **File structure and data flows**
- [System Description](docs-meta/05_system_description.md) - **High-level architecture and workflow**

### 📈 Development Tracking
- [progress.md](progress.md) - **Development progress log and change history**
- [Templates](docs-meta/templates/) - **Document templates for consistent formatting**
- [Archive](docs-meta/archive/) - **Archived documentation and resolved issues**

### 🎮 Example Files
- [Gamebook Creation Vibe](vibes/gamebook_creation.txt) - **Interactive fiction creation example**
- [Real Estate Search Vibe](vibes/real_estate_search.txt) - **Market research example**
- [Simple Test Vibe](vibes/test_simple.txt) - **Basic functionality test**

## 📖 Documentation Categories

### For New Users
1. **Start Here**: [README.md](README.md) - Overview and quick start
2. **Examples**: [EXAMPLES_AND_TROUBLESHOOTING.md](EXAMPLES_AND_TROUBLESHOOTING.md) - Learn from examples
3. **Setup**: [docs-meta/03_run_manual.md](docs-meta/03_run_manual.md) - Detailed installation

### For Developers
1. **Architecture**: [documentation.md](documentation.md) - Technical deep dive
2. **Code Structure**: [docs-meta/04_code_orientation.md](docs-meta/04_code_orientation.md) - Navigate the codebase
3. **Requirements**: [.kiro/specs/dirigent-ai/requirements.md](.kiro/specs/dirigent-ai/requirements.md) - System specifications

### For System Administrators
1. **Deployment**: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Production setup
2. **Monitoring**: [docs-meta/02_functional_components.md](docs-meta/02_functional_components.md) - System health
3. **Troubleshooting**: [EXAMPLES_AND_TROUBLESHOOTING.md](EXAMPLES_AND_TROUBLESHOOTING.md) - Problem resolution

### For Project Management
1. **Progress**: [progress.md](progress.md) - Development status
2. **Issues**: [docs-meta/01_current_problems.md](docs-meta/01_current_problems.md) - Current blockers
3. **Tasks**: [.kiro/specs/dirigent-ai/tasks.md](.kiro/specs/dirigent-ai/tasks.md) - Implementation plan

## 🔍 Quick Reference

### Key Commands
```bash
# System diagnostics
python -m dirigent_ai.main --diagnostics

# Run with vibe file
python -m dirigent_ai.main --vibe-file vibes/gamebook_creation.txt --execute

# Validation mode
python -m dirigent_ai.main --vibe-text "Your vibe here" --verbose
```

### Important Files
- **Main Entry**: `dirigent_ai/main.py`
- **Configuration**: `dirigent_ai/config.py`
- **Core Logic**: `dirigent_ai/skeleton_runner.py`
- **Agent Config**: `.kiro/steering/dirigent-agent.md`

### Log Locations
- **Application Logs**: `logs/dirigent.log`
- **System Logs**: `docs-meta/system.log`
- **Error Tracking**: `docs-meta/error_log.txt`

## 📝 Documentation Standards

All documentation follows these principles:
- **Comprehensive**: Complete coverage of functionality and usage
- **Accessible**: Clear language for users of all technical levels
- **Current**: Regular updates to reflect system changes
- **Practical**: Includes examples, commands, and troubleshooting
- **Structured**: Consistent formatting and organization

---

**Navigation Tip**: Use Ctrl+F (Cmd+F on Mac) to search for specific topics across all documentation files.
