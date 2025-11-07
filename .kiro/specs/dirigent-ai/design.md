# Design Document

## Overview

Dirigent AI implements a meta-orchestration pattern where a Kiro-based "Dirigent" agent serves as an intelligent configuration generator for CrewAI teams. The system separates concerns between configuration generation (handled by Kiro) and execution (handled by a universal Python skeleton), enabling dynamic creation of specialized AI workflows from natural language descriptions.

## Architecture

```mermaid
graph TD
    A[User Vibe Input] --> B[Skeleton Runner]
    B --> C[Dirigent Agent Call]
    C --> D[Kiro Dirigent Agent]
    D --> E[YAML Configuration]
    E --> B
    B --> F[YAML Parser]
    F --> G[Dynamic Agent Creation]
    G --> H[CrewAI Execution]
    H --> I[Output Results]
    
    J[Tool Registry] --> G
    K[Steering Document] --> D
```

The architecture follows a pipeline pattern:
1. **Input Layer**: Accepts user vibes through various channels
2. **Orchestration Layer**: Skeleton Runner coordinates the entire process
3. **Intelligence Layer**: Dirigent Agent analyzes and generates configurations
4. **Execution Layer**: CrewAI processes the dynamically created agents and tasks

## Components and Interfaces

### Skeleton Runner (`runner.py`)

**Primary Interface:**
```python
class SkeletonRunner:
    def __init__(self, tool_registry: Dict[str, Any])
    def load_vibe(self, source: str) -> str
    def call_kiro_dirigent(self, vibe_prompt: str) -> str
    def create_crew_from_yaml(self, yaml_string: str) -> Crew
    def execute_workflow(self, vibe_source: str) -> Any
```

**Responsibilities:**
- Maintain tool registry with available CrewAI tools
- Interface with Kiro Dirigent Agent
- Parse YAML configurations into CrewAI objects
- Orchestrate the complete workflow execution

### Dirigent Agent (Kiro Steering Document)

**Interface:** Kiro steering document that defines system behavior

**Key Behaviors:**
- Analyze natural language vibes for intent and requirements
- Map requirements to appropriate agent roles and capabilities
- Generate valid YAML configurations with proper structure
- Select appropriate tools from available registry

### Tool Registry

**Structure:**
```python
TOOL_REGISTRY = {
    "web_search": SerperDevTool(),
    "website_scraper": WebsiteSearchTool(),
    "file_reader": FileReadTool(),
    "doc_writer": FileWriteTool(),
    # Additional tools as needed
}
```

**Purpose:**
- Centralized management of available tools
- Consistent tool naming and access
- Easy extension with new capabilities

## Data Models

### YAML Configuration Schema

```yaml
agents:
  - name: string
    role: string
    goal: string
    backstory: string
    tools: [string]  # References to tool_registry keys
    
tasks:
  - description: string
    expected_output: string
    agent_role: string  # References agent name
    dependencies: [string]  # Optional task dependencies
```

### Vibe Input Format

**Text File Structure:**
- Single paragraph or multi-paragraph natural language description
- No specific formatting requirements
- Should contain clear intent and desired outcomes

## Error Handling

### YAML Validation
- Schema validation before agent creation
- Clear error messages for malformed configurations
- Fallback mechanisms for missing optional fields

### Tool Resolution
- Validation that requested tools exist in registry
- Graceful degradation when tools are unavailable
- Logging of tool assignment decisions

### Communication Errors
- Timeout handling for Kiro agent calls
- Retry mechanisms with exponential backoff
- Clear user feedback for system unavailability

### Execution Errors
- CrewAI execution error capture and reporting
- Partial result preservation when possible
- Detailed logging for debugging

## Testing Strategy

### Unit Testing
- Tool registry functionality
- YAML parsing and validation
- Agent and task creation logic
- Error handling scenarios

### Integration Testing
- End-to-end workflow execution
- Kiro agent communication
- CrewAI integration validation
- Multiple vibe scenario testing

### Demonstration Testing
- Gamebook creation scenario validation
- Real estate search scenario validation
- Cross-scenario skeleton consistency verification
- Output quality assessment

## Implementation Phases

### Phase 1: Core Infrastructure
- Skeleton Runner basic structure
- Tool Registry implementation
- YAML parsing capabilities
- Basic error handling

### Phase 2: Kiro Integration
- Dirigent Agent steering document
- Communication interface implementation
- Configuration generation testing
- Integration validation

### Phase 3: CrewAI Integration
- Dynamic agent creation
- Task orchestration
- Execution pipeline
- Result handling

### Phase 4: Demonstration Scenarios
- Gamebook vibe implementation
- Real estate vibe implementation
- Cross-scenario validation
- Performance optimization

## Security Considerations

### Input Validation
- Sanitize vibe inputs to prevent injection attacks
- Validate YAML structure before execution
- Limit resource consumption during processing

### Tool Access Control
- Restrict tool registry to approved tools only
- Implement tool-specific permission checks
- Log all tool usage for audit purposes

### Configuration Security
- Validate generated configurations for safety
- Prevent execution of potentially harmful commands
- Implement resource limits for agent execution