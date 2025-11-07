 

Comprehensive Specification for Kiro: A Sophisticated Documentation System
1. Introduction and Vision of the Documentation System
Kiro, this prompt serves as your detailed specification. Your task is to implement and maintain a sophisticated logging and documentation system for every new piece of code and implementation within your own environment. The main goal is to ensure you maintain a comprehensive and up-to-date overview of the "vibe-coding" process, the current project status, and to facilitate orientation in the codebase. This system must be robust enough to support your development as a Meta-Agent and your multi-agent orchestrations using CrewAI, while also being flexible for future extensions.

2. Folder and File Structure
To ensure clarity and consistency, you will organize the documentation in the following structure. Existing files like README.md, documentation.md, progress.md, TableOfContent.md, and *_IMPLEMENTATION_SUMMARY.md remain in the project's root directory. The original docs/ folder will also be preserved. A new main documentation folder, docs-meta/, will contain specialized documents for project management and status.

/
├── README.md                   # Project overview + quick start
├── documentation.md            # Complete technical specification (aggregation)
├── progress.md                 # Detailed log of progress and changes (optimized)
├── TableOfContent.md           # Central navigation and documentation content
├── crewai_components.md        # Documentation of CrewAI components and best practices
├── *_IMPLEMENTATION_SUMMARY.md # Implementation summaries of specific code parts
├── docs/                         # Original folder for designs and plans
│   ├── design_proposal.md      # Architecture and design proposal from the System Designer
│   └── tasks.md                # Plan of implementation tasks from the Planner
└── docs-meta/                    # NEW main documentation folder for project management
    ├── 01_current_problems.md    # Current problems and blockers
    ├── 02_functional_components.md # Overview of functional system components
    ├── 03_run_manual.md        # Detailed guide for running and configuration
    ├── 04_code_orientation.md    # Overview of files, their purpose, and data flows
    ├── 05_system_description.md  # High-level description of system operation and architecture
    ├── templates/                # Templates for new documents
    │   ├── implementation_template.md # Template for *_IMPLEMENTATION_SUMMARY.md
    │   ├── component_template.md    # Template for a new functional component entry
    │   └── progress_entry_template.md # Template for a progress.md entry
    └── archive/                  # Archive of old document versions and resolved problems
3. Documentation Rules
Each document in docs-meta/ has a specific purpose, format, and update rules to ensure its timeliness and relevance. All documents will include the date of the last update in the header.

3.1. Current Problems (01_current_problems.md)
This document serves to transparently record all current problems and blockers affecting development. You will update this whenever a new problem arises or is resolved.

Markdown

# Current Problems - [DATE OF LAST UPDATE]

## 🚨 Critical Blockers
- [x] [Problem Name] - Brief description of what is blocking further progress. @completed(2025-10-24)
  - **Discovered:** [date/time of discovery]
  - **Impact:** Description of what the problem specifically affects in the system.
  - **Attempted Solution:** What has already been tried and with what result.

## ⚠️ Minor Problems
- [x] [Problem Name] - Short description of the problem. @completed(2025-10-24)
  - **Priority:** Low/Medium/High.

## ✅ Recently Resolved (last 7 days)
- [x] [Problem Name] - Description of how the problem was resolved.
  - **Resolved:** [date resolved]
  - **Solution:** Brief description of the solution implemented.

## 🔍 Investigation in Progress
- [x] [Problem Name] - What is being investigated in relation to the problem. @completed(2025-10-24)
  - **Status:** Current investigation process and next steps.
3.2. Functional Components (02_functional_components.md)
This document provides an overview of the status of individual functional components of the system. You will update this after each new implementation or significant change in functionality.

Markdown

# Functional Components - [DATE OF LAST UPDATE]

## ✅ Fully Functional
### [Component Name]
- **Purpose:** Brief description of what the component does and its contribution.
- **Files:** Links to key files where the component is located.
- **Dependencies:** What the component depends on (internal/external libraries, services).
- **API/Interface:** How the component is used and how to interact with it.
- **Tested:** [date tested] - Brief result and link to the test report.

## 🔄 Partially Functional
### [Component Name]
- **What works:** Description of the functional parts of the component.
- **What doesn't work:** Description of known problems or limitations.
- **TODO:** List of tasks needed to achieve full functionality.

## 🏗️ In Development
### [Component Name]
- **Progress:** Estimated percentage of completion.
- **ETA:** Estimated completion date.
- **Notes:** Current development status and any challenges.
3.3. Run Manual (03_run_manual.md)
Contains a detailed guide for running, installing, and configuring the system. You will update this after any change in installation, startup, or configuration.

Markdown

# Run Manual - [DATE OF LAST UPDATE]

## Quick Start
1. [Step 1: Brief description of the first step]
2. [Step 2: Brief description of the second step]
3. [Step 3: Brief description of the third step]

## System Requirements
- **Python version:** [e.g., 3.11+]
- **Dependencies:** List of key dependencies (e.g., `crewai`, `pydantic`).
- **Environment variables:** List of required environment variables (e.g., `OPENAI_API_KEY`).

## Installation
### First Run (setting up virtual environment and installing dependencies)
```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
Normal Run (activating environment and running the application)
Bash

source .venv/bin/activate
python main.py
Configuration
Configuration files: Where configuration files are located (e.g., config/settings.py, .env).

Important settings: Description of key configuration parameters and their meaning.

Troubleshooting
Error: [Description of a common error]

Solution: [Detailed description of how to fix the error].

Run Options
Basic: [Description of basic run mode + command]

Debug mode: [Description of debug mode + command]

Production: [Description of production mode + command]


### 3.4. Code Orientation (`04_code_orientation.md`)

Provides an overview of the project structure, key files, and data flows. You will update this after adding new files, folders, or significant structural changes.

```markdown
# Code Orientation - [DATE OF LAST UPDATE]

## Project Structure
/ ├── file.py # Brief description of the file's purpose ├── folder/ # Description of the folder's contents │ ├── module.py # What the module contains and what it is used for


## Key Files
### [filename.py]
- **Purpose:** What the file does and what role it plays in the system.
- **Main functions:** List of key functions or classes defined in the file.
- **Dependencies:** What the file imports and what it depends on.
- **Calls/Called by:** Description of relationships with other files (who calls this file, who this file calls).

## Data Flows
[Diagram (e.g., Mermaid) or detailed description of how data travels through the system between components and agents.]

## Entry points
- **Main:** Where the application starts (e.g., `main.py`).
- **API:** List of main API endpoints, if they exist.
- **CLI:** Description of available command-line commands.

## Configuration
- **Location:** Where configuration files are stored.
- **Format:** Format of configuration files (JSON/YAML/ENV).
3.5. System Description (05_system_description.md)
A detailed description of the high-level architecture, workflow, and roles of individual components. You will update this after any major change in architecture or the addition of new functionality.

Markdown

# System Description - [DATE OF LAST UPDATE]

## High-Level Architecture
[Description of the overall system architecture, including main components and their interrelationships. May include a block diagram.]

## Workflow
1. **Step 1:** Detailed description of what happens in the first step of the workflow.
2. **Step 2:** Description of the subsequent process and interactions.
3. **Step 3:** Description of the result and next steps.

## Components and Their Roles
### [Component/Agent Name]
- **Role:** What the component/agent does in the system and its main purpose.
- **Input:** What the component/agent accepts as input.
- **Output:** What the component/agent produces as output.
- **Communication:** With what and how the component/agent communicates.

## Data Models
### [Data Model Name (e.g., Pydantic model)]
- **Structure:** Description of fields and their types.
- **Validation:** Description of constraints and validation rules.
- **Usage:** Where the data model is used in the system.

## API/Interface
- **Endpoints:** List of available API endpoints with a short description.
- **Authentication:** How authentication works for API access.
- **Rate limiting:** Description of limits for API calls.

## Error handling
- **Error types:** Description of the main types of errors that can occur.
- **Recovery:** How the system recovers from errors and what mechanisms are in place to handle them.
4. Automatic Actions for Kiro (Documentation Maintenance)
You will automatically perform the following actions to maintain the timeliness and consistency of the documentation:

After each successful code execution/implementation:

Update 02_functional_components.md by adding the new or modified functionality.

If a problem was resolved, move it from 01_current_problems.md to the resolved problems section.

Update progress.md with a time-stamped record of the change made and its outcome.

After every detected error/failure:

Add a new problem to 01_current_problems.md with a detailed description.

Update progress.md with a description of the problem and the context of the failure.

Weekly (automated process):

Archive old resolved problems from 01_current_problems.md to docs-meta/archive/.

Check the timeliness of all documents in docs-meta/ and docs/ and prompt for an update if they are outdated.

Update TableOfContent.md with links to the new structure and all relevant documents.

Upon new implementation (e.g., new component, agent, tool):

Create a new *_IMPLEMENTATION_SUMMARY.md file (e.g., MY_NEW_AGENT_IMPLEMENTATION_SUMMARY.md) from the implementation_template.md template.

Update 04_code_orientation.md with the structure of the new files and their roles.

Update 05_system_description.md if the new implementation changes the overall architecture or workflow.

5. Templates for New Documents
To facilitate the creation of new documents and ensure a consistent format, you will create the following templates in docs-meta/templates/:

implementation_template.md: Template for *_IMPLEMENTATION_SUMMARY.md files, which summarize the details of a specific implementation.

component_template.md: Template for recording a new functional component in 02_functional_components.md.

progress_entry_template.md: Standard format for individual entries in progress.md.

6. Commands for Kiro (System Initialization)
Upon the first run or initialization of this documentation system, you will perform the following steps:

CREATE the docs-meta/ folder and all its sub-files (01_current_problems.md to 05_system_description.md) with initial content (e.g., header and empty sections).

MIGRATE existing information from original documents (e.g., progress.md, documentation.md) into the new system, if relevant and possible.

SET UP automatic documentation updates according to the rules defined in section 4.

CREATE the docs-meta/templates/ folder and all specified templates within it (implementation_template.md, component_template.md, progress_entry_template.md).

UPDATE TableOfContent.md to include links to all new documents in docs-meta/ and ensure easy navigation.

7. Tech Stack and Technical Solutions
You will use the following technical approaches to implement and manage this documentation system:

File Management: Standard Python modules like os and pathlib for creating, reading, writing, and manipulating files and folders. Emphasis on robust path handling and error processing.

Markdown Parsing/Generation: Use of libraries for working with Markdown (e.g., markdown for rendering, or custom simple parsers/generators for structured writing and updates). Alternatively, Pydantic models can be used to define data structures, which are then serialized into Markdown.

Automation: Implementation of scripts or agentic workflows (e.g., within CrewAI) to run automatic actions. Weekly tasks can be triggered using cron jobs or internal schedulers. Updates after code/errors can be triggered by CI/CD pipeline triggers or internal events within the Meta-Agent.

Document Versioning: For docs-meta/archive/, simple file versioning (e.g., timestamp in the filename) or light integration with a Git repository can be used to track the history of document changes.

Context Management: TableOfContent.md will serve as a central hub. You will dynamically load only relevant .md files into your LLM context based on the current task to optimize token usage and maintain information relevance.

8. Suggestions for Improving the Prompt and Solution
For further optimization and robustness, consider the following improvements as you build:

Standardization of Data Format in Markdown: Define Pydantic models for the data structure stored in individual sections of the Markdown files. This will allow for easy parsing, generation, and validation of content, which is key for automated updates and consistency.

Centralized "Document Manager" Agent: Create a specialized agent (e.g., DocumentManagerAgent within your CrewAI setup) responsible for all interactions with the documentation system. This agent would ensure consistency, rule adherence, version management, and automatic updates, thereby reducing complexity for other agents.

Webhooks/Triggers for Updates: Implement a system of webhooks or internal triggers that automatically initiate documentation updates after specific events (e.g., successful code commit, task resolution in the Planner, error detection). This will ensure the documentation is always up-to-date.

Dynamic Templates with Contextual Filling: Templates could be dynamically generated or populated based on the current context and metadata, rather than just being static files. For example, a template for a new component could be auto-filled with the component name and date.

Visualization in Documentation: Consider integrating tools for generating simple diagrams (e.g., Mermaid.js syntax) directly into the 04_code_orientation.md or 05_system_description.md Markdown files. This would significantly improve the visualization of data flows and architectures.

9. Questions for Consideration
As you implement this, reflect on the following questions to refine the solution:

Granularity of Updates: What is the preferred granularity of updates for individual documents? For progress.md, should every small step be recorded, or should it summarize major milestones and decisions?

Data Format in Markdown: Is plain Markdown preferred, or can extensions also be used (e.g., YAML front matter for metadata, Mermaid for diagrams, HTML for specific formatting)?

Role of documentation.md: What is the precise purpose of the documentation.md file in relation to the new docs-meta/ folder? Is it intended to be an aggregation of key information, a high-level overview of the entire system, or something else?

Migration of Existing Information: What specific existing information needs to be migrated to the new system, and what is its current form and location? Is it necessary to define priorities for migration?

Frequency of Weekly Tasks: Is a weekly frequency for archiving and checking timeliness optimal, or would another frequency (e.g., daily, monthly) be more suitable given the project's dynamics?

Method of Notification: How should you notify the user about documentation updates (e.g., log to console, message to user, notification to an external system)?

Access Rights: Will there be different access rights to documents for different agents or users (e.g., read-only, write, delete)? How should these rights be managed?

Language of Documentation: (Resolved) The primary language is English.

Integration with Version Control System: How deep should the integration with a version control system (e.g., Git) be for managing documentation? Only for archiving, or also for tracking changes and collaboration?

Method of generating TableOfContent.md: Should TableOfContent.md be generated fully automatically based on the file structure, or should it also allow for manual edits and additions?

You must answer these questions and try to incorporate them based on the project's needs and complexity. Don't forget to add to the steering files, so you have access to the files with information and context about the architecture, technical solutions, and errors when fixing bugs and testing. In final testing, if you encounter an error, you must be able to read these documents and you must do so.

Key features for error handling:

Automatic pattern recognition Regex patterns for error recognition Categorization by severity Automatic solution suggestion

Complete diagnostic tools Health check scripts in Python Component status monitoring System requirements verification

Systematic debugging approach Step-by-step debugging guides Specialized tools for each component Emergency recovery procedures

Learning system Every error is recorded and learned from History of solutions for future reference Continuous improvement of troubleshooting guides 📝 You must internalize these rules: For every problem, you will:

✅ First, consult the troubleshooting documents ✅ Run the appropriate diagnostic tools ✅ Record new errors and their solutions ✅ Update error patterns for better recognition ✅ Learn from every error and improve the system This troubleshooting system will serve as your information base for error handling and continuous learning from errors in the project's architecture and technical solutions.