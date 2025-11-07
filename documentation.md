# Dirigent AI - Technical Documentation

Last updated: 2025-11-07

This document provides comprehensive technical documentation for the Dirigent AI meta-orchestration system.

## System Architecture Overview

Dirigent AI implements a sophisticated meta-orchestration pattern that separates configuration generation from execution, enabling dynamic creation of specialized AI workflows from natural language descriptions.

### Core Components

#### 1. Dirigent Agent (Kiro-based Intelligence Layer)
- **Location**: `.kiro/steering/dirigent-agent.md`
- **Purpose**: Intelligent YAML configuration generator
- **Technology**: Kiro agent with specialized steering document
- **Input**: Natural language "vibes" (user goals)
- **Output**: Valid YAML configurations for CrewAI teams

#### 2. Skeleton Runner (Universal Execution Engine)
- **Location**: `dirigent_ai/skeleton_runner.py`
- **Purpose**: Universal Python application for executing any generated configuration
- **Technology**: Python with CrewAI integration
- **Input**: YAML configurations from Dirigent Agent
- **Output**: Executed AI workflows and results

#### 3. Tool Registry (Capability Management)
- **Location**: `dirigent_ai/tool_registry.py`
- **Purpose**: Centralized management of available CrewAI tools
- **Available Tools**:
  - `web_search`: SerperDevTool for internet search
  - `website_scraper`: WebsiteSearchTool for content extraction
  - `file_reader`: FileReadTool for document analysis
  - `doc_writer`: FileWriteTool for content creation

### Data Flow Architecture

```mermaid
graph TD
    A[User Vibe Input] --> B[Skeleton Runner]
    B --> C[Vibe Loader]
    C --> D[Kiro Interface]
    D --> E[Dirigent Agent]
    E --> F[YAML Configuration]
    F --> G[YAML Parser]
    G --> H[Crew Manager]
    H --> I[Dynamic Agent Creation]
    I --> J[CrewAI Execution]
    J --> K[Results Output]
    
    L[Tool Registry] --> I
    M[Configuration] --> B
    N[Logging System] --> B
```

## Component Specifications

### Skeleton Runner (`dirigent_ai/skeleton_runner.py`)

**Primary Interface:**
```python
class SkeletonRunner:
    def __init__(self)
    def execute_workflow(self, vibe_source: str, execute_crew: bool = False) -> Dict
    def get_system_diagnostics(self) -> Dict
    def validate_yaml_config(self, yaml_content: str) -> Dict
```

**Key Responsibilities:**
- Orchestrate complete workflow from vibe to results
- Interface with Kiro Dirigent Agent
- Parse and validate YAML configurations
- Create and execute CrewAI teams
- Handle errors and provide diagnostics

### Kiro Interface (`dirigent_ai/kiro_interface.py`)

**Primary Interface:**
```python
class KiroInterface:
    def call_dirigent_agent(self, vibe_prompt: str) -> str
    def validate_response(self, response: str) -> bool
```

**Configuration:**
- Timeout: 300 seconds (configurable)
- Max retries: 3 attempts
- Error handling with exponential backoff

### Crew Manager (`dirigent_ai/crew_manager.py`)

**Primary Interface:**
```python
class CrewManager:
    def create_crew_from_yaml(self, yaml_content: str) -> Crew
    def validate_crew_health(self, crew: Crew) -> Dict
    def execute_crew(self, crew: Crew) -> Any
```

**Responsibilities:**
- Dynamic agent creation from YAML specifications
- Task creation and dependency management
- Tool assignment and validation
- Crew execution and result handling

### Configuration System (`dirigent_ai/config.py`)

**Environment Variables:**
```python
OPENAI_API_KEY: str          # Required - OpenAI API access
SERPER_API_KEY: str          # Optional - Web search functionality
DIRIGENT_LOG_LEVEL: str      # Optional - Logging level
DIRIGENT_TIMEOUT: int        # Optional - Kiro agent timeout
DIRIGENT_MAX_RETRIES: int    # Optional - Retry attempts
```

**Directory Structure:**
```python
vibes_dir: Path              # Input vibe files location
output_dir: Path             # Generated results location
logs_dir: Path               # Application logs location
```

## YAML Configuration Schema

### Agent Specification
```yaml
agents:
  - name: string              # Unique identifier (snake_case)
    role: string              # Professional title/role
    goal: string              # Specific, measurable objective
    backstory: string         # 2-3 sentences of context/expertise
    tools: [string]           # Array of tool names from registry
```

### Task Specification
```yaml
tasks:
  - description: string       # Clear, actionable task description
    expected_output: string   # Detailed output specification
    agent_name: string        # Must match existing agent name
    dependencies: [string]    # Optional task dependencies
```

### Validation Rules
1. All agent names must be unique and use snake_case format
2. All tools must exist in the tool registry
3. Task agent_name fields must exactly match existing agent names
4. Task dependencies must not create circular references
5. YAML syntax must be valid with proper indentation

## Error Handling and Diagnostics

### Error Categories

#### 1. Input Validation Errors
- Invalid vibe content (empty, too long, malformed)
- Missing required files or arguments
- Invalid command-line parameters

#### 2. Communication Errors
- Kiro agent unreachable or timeout
- Network connectivity issues
- Authentication failures

#### 3. Configuration Errors
- Invalid YAML syntax or structure
- Tool assignment to non-existent tools
- Circular task dependencies
- Missing required agent fields

#### 4. Execution Errors
- CrewAI execution failures
- Tool execution errors
- Resource limitations or timeouts

### Diagnostic System

**System Health Check:**
```python
def get_system_diagnostics() -> Dict:
    return {
        'system_status': {
            'crewai_available': bool,
            'crewai_tools_available': bool,
            'tool_count': int,
            'system_ready': bool
        },
        'kiro_interface': {
            'status': str,
            'timeout': int,
            'max_retries': int
        },
        'config': {
            'yaml_max_size': int,
            'crew_max_execution_time': int,
            'log_level': str
        },
        'directories_exist': {
            'vibes': bool,
            'output': bool,
            'logs': bool
        }
    }
```

### Logging System

**Log Levels:**
- `DEBUG`: Detailed execution information
- `INFO`: General workflow progress
- `WARNING`: Non-critical issues
- `ERROR`: Execution failures and exceptions

**Log Locations:**
- Application logs: `logs/dirigent.log`
- System logs: `docs-meta/system.log`
- Error tracking: `docs-meta/error_log.txt`

## Performance Considerations

### Optimization Strategies

1. **YAML Validation**: Pre-validate configurations before CrewAI object creation
2. **Tool Registry Caching**: Cache tool instances to avoid repeated initialization
3. **Timeout Management**: Configurable timeouts for different operation types
4. **Memory Management**: Cleanup crew objects after execution

### Resource Limits

- Maximum YAML size: 100KB (configurable)
- Maximum execution time: 1800 seconds (30 minutes)
- Maximum retry attempts: 3
- Agent timeout: 300 seconds per Kiro call

## Security Considerations

### Input Sanitization
- Vibe content validation and size limits
- YAML structure validation before parsing
- Tool access control through registry

### API Key Management
- Environment variable storage only
- No hardcoded credentials in source code
- Validation of API key format and accessibility

### Execution Safety
- Sandboxed tool execution
- Resource limit enforcement
- Error containment and recovery

## Integration Patterns

### Vibe Input Methods
1. **File-based**: Load from text files in `vibes/` directory
2. **CLI argument**: Direct text input via command line
3. **Programmatic**: Direct function calls for integration

### Output Formats
1. **Console output**: Real-time progress and results
2. **File output**: Structured results in `output/` directory
3. **Logging**: Detailed execution logs for debugging

### Extension Points
1. **Tool Registry**: Add new CrewAI tools
2. **Vibe Loaders**: Support additional input formats
3. **Output Handlers**: Custom result processing
4. **Validation Rules**: Enhanced YAML validation

## Testing Strategy

### Unit Testing
- Individual component functionality
- YAML parsing and validation
- Tool registry operations
- Configuration management

### Integration Testing
- End-to-end workflow execution
- Kiro agent communication
- CrewAI integration validation
- Error handling scenarios

### Demonstration Testing
- Gamebook creation scenario
- Real estate search scenario
- Cross-scenario consistency validation
- Performance benchmarking

## Development Guidelines

### Code Organization
- Modular component design
- Clear separation of concerns
- Comprehensive error handling
- Extensive logging and diagnostics

### Configuration Management
- Environment-based configuration
- Sensible defaults for all settings
- Validation of configuration values
- Documentation of all options

### Documentation Standards
- Comprehensive docstrings for all functions
- Type hints for all parameters and returns
- Example usage in documentation
- Regular documentation updates

## Future Enhancements

### Planned Features
1. **Enhanced Tool Registry**: Dynamic tool loading and validation
2. **Advanced Vibe Processing**: Multi-format input support
3. **Result Caching**: Intelligent caching of workflow results
4. **Monitoring Dashboard**: Real-time system monitoring
5. **Batch Processing**: Multiple vibe processing capabilities

### Scalability Considerations
1. **Distributed Execution**: Support for distributed CrewAI execution
2. **Load Balancing**: Multiple Kiro agent instances
3. **Resource Pooling**: Shared tool and agent resources
4. **Horizontal Scaling**: Multi-instance deployment support
