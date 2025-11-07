# Dirigent AI - Examples and Troubleshooting Guide

## 📋 Example Configurations

This section provides detailed examples of vibe inputs and their corresponding YAML configurations to help users understand how the system works.

### Example 1: Simple Content Creation

**Vibe Input:**
```
Create a blog post about the benefits of renewable energy, including solar and wind power. The post should be informative, engaging, and suitable for a general audience.
```

**Generated YAML Configuration:**
```yaml
agents:
  - name: research_analyst
    role: Renewable Energy Research Specialist
    goal: Gather comprehensive information about renewable energy benefits, focusing on solar and wind power
    backstory: You are an experienced energy sector analyst with deep knowledge of renewable technologies and their environmental and economic impacts.
    tools: [web_search, website_scraper]
    
  - name: content_writer
    role: Technical Content Writer
    goal: Create an engaging and informative blog post about renewable energy for general audiences
    backstory: You are a skilled technical writer who excels at making complex topics accessible and engaging for general readers.
    tools: [doc_writer, file_reader]

tasks:
  - description: Research current benefits and statistics of renewable energy, particularly solar and wind power
    expected_output: Comprehensive research summary with key benefits, statistics, and recent developments in renewable energy
    agent_name: research_analyst
    
  - description: Write an engaging blog post about renewable energy benefits based on the research findings
    expected_output: A 800-1000 word blog post in markdown format, suitable for general audiences with clear sections and engaging language
    agent_name: content_writer
    dependencies: [research_analyst]
```

### Example 2: Market Research Project

**Vibe Input:**
```
Conduct comprehensive market research on the electric vehicle industry, including current market leaders, emerging technologies, consumer trends, and future projections for the next 5 years. Provide a detailed report with actionable insights.
```

**Generated YAML Configuration:**
```yaml
agents:
  - name: market_researcher
    role: Senior Market Research Analyst
    goal: Collect comprehensive data on the electric vehicle industry including market leaders, technologies, and trends
    backstory: You are a seasoned market research professional with expertise in automotive industry analysis and emerging technology assessment.
    tools: [web_search, website_scraper]
    
  - name: data_analyst
    role: Industry Data Analyst
    goal: Analyze collected market data to identify trends, patterns, and future projections
    backstory: You are a skilled data analyst specializing in automotive market trends and predictive analysis with strong statistical background.
    tools: [file_reader, web_search]
    
  - name: report_writer
    role: Business Intelligence Report Writer
    goal: Create a comprehensive market research report with actionable insights and professional formatting
    backstory: You are an experienced business writer who creates executive-level reports with clear insights and strategic recommendations.
    tools: [doc_writer, file_reader]

tasks:
  - description: Research current electric vehicle market leaders, their market share, and key products
    expected_output: Detailed analysis of top 10 EV manufacturers with market share data, key models, and competitive positioning
    agent_name: market_researcher
    
  - description: Research emerging technologies in electric vehicles including battery tech, charging infrastructure, and autonomous features
    expected_output: Comprehensive overview of cutting-edge EV technologies, development timelines, and potential market impact
    agent_name: market_researcher
    
  - description: Analyze consumer trends, adoption rates, and purchasing factors for electric vehicles
    expected_output: Statistical analysis of EV adoption trends, consumer preferences, and market drivers with supporting data
    agent_name: data_analyst
    dependencies: [market_researcher]
    
  - description: Create comprehensive market research report with 5-year projections and actionable insights
    expected_output: Professional 15-20 page market research report in PDF format with executive summary, detailed analysis, charts, and strategic recommendations
    agent_name: report_writer
    dependencies: [market_researcher, data_analyst]
```

### Example 3: Creative Project - Interactive Gamebook

**Vibe Input:**
```
Create an interactive fantasy gamebook with multiple storylines, character development, and meaningful choices that affect the narrative outcome. Include at least 3 different character classes and branching paths based on player decisions.
```

**Generated YAML Configuration:**
```yaml
agents:
  - name: game_designer
    role: Interactive Fiction Game Designer
    goal: Design the overall structure, mechanics, and character classes for the fantasy gamebook
    backstory: You are a creative game designer with extensive experience in interactive fiction, RPG mechanics, and branching narrative design.
    tools: [web_search, file_reader]
    
  - name: story_writer
    role: Fantasy Story Writer
    goal: Create compelling storylines, character development arcs, and meaningful choice scenarios
    backstory: You are a talented fantasy writer with expertise in character development, world-building, and interactive storytelling techniques.
    tools: [doc_writer, file_reader]
    
  - name: structure_organizer
    role: Narrative Structure Specialist
    goal: Organize the gamebook content into a coherent interactive format with proper branching logic
    backstory: You are a specialist in interactive media structure with experience in choice-based narratives and decision tree organization.
    tools: [doc_writer, file_reader]

tasks:
  - description: Research gamebook formats and design the core mechanics including character classes, stats, and choice systems
    expected_output: Complete game design document with 3 character classes, stat systems, choice mechanics, and overall structure framework
    agent_name: game_designer
    
  - description: Create the main storyline with multiple branching paths and character development opportunities
    expected_output: Detailed story outline with main plot, 5-7 major branching points, character development arcs, and choice consequences
    agent_name: story_writer
    dependencies: [game_designer]
    
  - description: Organize all content into a structured interactive gamebook format with proper navigation
    expected_output: Complete interactive gamebook in markdown format with numbered sections, choice links, character sheets, and navigation system
    agent_name: structure_organizer
    dependencies: [game_designer, story_writer]
```

## 🔧 Configuration Examples

### Environment Configuration (.env)

```bash
# Required API Keys
OPENAI_API_KEY=sk-your-openai-api-key-here
SERPER_API_KEY=your-serper-api-key-here

# Optional Configuration
DIRIGENT_LOG_LEVEL=INFO
DIRIGENT_TIMEOUT=300
DIRIGENT_MAX_RETRIES=3
DIRIGENT_YAML_MAX_SIZE=102400
DIRIGENT_CREW_MAX_EXECUTION_TIME=1800
```

### Custom Tool Registry Extension

```python
# Example: Adding a custom tool to the registry
from crewai_tools import BaseTool

class CustomAnalysisTool(BaseTool):
    name: str = "custom_analysis"
    description: str = "Performs custom data analysis"
    
    def _run(self, data: str) -> str:
        # Custom analysis logic here
        return f"Analysis result for: {data}"

# Add to tool registry
TOOL_REGISTRY["custom_analysis"] = CustomAnalysisTool()
```

## 🐛 Comprehensive Troubleshooting Guide

### Common Issues and Solutions

#### 1. Kiro Agent Communication Errors

**Error Message:**
```
KiroAgentError: Failed to communicate with Kiro Dirigent Agent
```

**Possible Causes and Solutions:**

**A. Kiro Agent Not Running**
- **Check**: Verify Kiro agent is active and accessible
- **Solution**: Start Kiro agent and ensure it's running properly
- **Verification**: Test with a simple Kiro command

**B. Network Connectivity Issues**
- **Check**: Test network connection to Kiro agent endpoint
- **Solution**: Verify firewall settings and network configuration
- **Verification**: Use `ping` or `curl` to test connectivity

**C. Timeout Issues**
- **Check**: Look for timeout errors in logs
- **Solution**: Increase timeout value in configuration
- **Configuration**: Set `DIRIGENT_TIMEOUT=600` for longer operations

**D. Authentication Problems**
- **Check**: Verify API keys and authentication credentials
- **Solution**: Regenerate and update API keys
- **Verification**: Test API keys with direct API calls

#### 2. YAML Configuration Errors

**Error Message:**
```
Invalid YAML configuration: Tool 'invalid_tool' not found in registry
```

**Possible Causes and Solutions:**

**A. Invalid Tool Names**
- **Check**: Compare tool names in YAML with available tools
- **Solution**: Use only tools from the registry: `web_search`, `website_scraper`, `file_reader`, `doc_writer`
- **Verification**: Run `--diagnostics` to see available tools

**B. YAML Syntax Errors**
- **Check**: Validate YAML syntax using online validators
- **Solution**: Fix indentation, quotes, and structure issues
- **Prevention**: Use YAML linting tools during development

**C. Missing Required Fields**
- **Check**: Ensure all agents have name, role, goal, backstory, tools
- **Check**: Ensure all tasks have description, expected_output, agent_name
- **Solution**: Add missing fields according to schema

**D. Agent Name Mismatches**
- **Check**: Verify task `agent_name` fields match agent `name` fields exactly
- **Solution**: Use consistent naming (snake_case recommended)
- **Example**: Agent name `research_analyst` must match task `agent_name: research_analyst`

#### 3. API Key and Authentication Issues

**Error Message:**
```
OpenAI API Error: Invalid API key provided
```

**Possible Causes and Solutions:**

**A. Missing API Keys**
- **Check**: Verify `.env` file exists and contains required keys
- **Solution**: Copy from `.env.template` and add your keys
- **Required**: `OPENAI_API_KEY` is mandatory

**B. Invalid API Key Format**
- **Check**: Ensure API key starts with `sk-` for OpenAI
- **Solution**: Copy the complete key without truncation
- **Verification**: Test key with direct OpenAI API call

**C. Insufficient API Credits**
- **Check**: Verify your OpenAI account has available credits
- **Solution**: Add credits to your OpenAI account
- **Monitoring**: Set up usage alerts in OpenAI dashboard

**D. API Key Permissions**
- **Check**: Ensure API key has necessary permissions
- **Solution**: Generate new key with appropriate access levels
- **Verification**: Test with minimal API call

#### 4. CrewAI Execution Errors

**Error Message:**
```
CrewAI execution failed: Agent initialization error
```

**Possible Causes and Solutions:**

**A. Tool Assignment Errors**
- **Check**: Verify all assigned tools exist and are properly initialized
- **Solution**: Review tool registry and ensure tools are available
- **Debug**: Use `--diagnostics` to check tool status

**B. Task Dependency Issues**
- **Check**: Look for circular dependencies in task definitions
- **Solution**: Restructure tasks to have linear or tree-like dependencies
- **Validation**: Draw dependency graph to visualize relationships

**C. Memory or Resource Limitations**
- **Check**: Monitor system resources during execution
- **Solution**: Reduce concurrent operations or increase system resources
- **Configuration**: Adjust `DIRIGENT_CREW_MAX_EXECUTION_TIME`

**D. Agent Configuration Problems**
- **Check**: Ensure agent backstories and goals are well-defined
- **Solution**: Provide more specific and detailed agent configurations
- **Best Practice**: Include relevant expertise and context in backstories

#### 5. File and Directory Issues

**Error Message:**
```
FileNotFoundError: Vibe file not found
```

**Possible Causes and Solutions:**

**A. Missing Vibe Files**
- **Check**: Verify file path is correct and file exists
- **Solution**: Use absolute paths or ensure working directory is correct
- **Example**: `python -m dirigent_ai.main --vibe-file ./vibes/gamebook_creation.txt`

**B. Permission Issues**
- **Check**: Verify read/write permissions for directories
- **Solution**: Adjust file permissions or run with appropriate privileges
- **Directories**: Ensure `vibes/`, `output/`, `logs/` are accessible

**C. Directory Structure Problems**
- **Check**: Verify required directories exist
- **Solution**: Create missing directories manually or run setup script
- **Auto-creation**: Most directories are created automatically

#### 6. Performance and Timeout Issues

**Error Message:**
```
Workflow timeout: Operation exceeded maximum execution time
```

**Possible Causes and Solutions:**

**A. Long-Running Operations**
- **Check**: Monitor execution time for complex vibes
- **Solution**: Increase timeout values or simplify vibe requirements
- **Configuration**: Adjust `DIRIGENT_TIMEOUT` and `DIRIGENT_CREW_MAX_EXECUTION_TIME`

**B. Network Latency**
- **Check**: Test network speed and latency to API endpoints
- **Solution**: Use faster network connection or increase retry attempts
- **Configuration**: Set `DIRIGENT_MAX_RETRIES=5` for unstable connections

**C. Complex Vibe Processing**
- **Check**: Analyze vibe complexity and required processing
- **Solution**: Break complex vibes into smaller, simpler parts
- **Best Practice**: Start with simple vibes and gradually increase complexity

### Diagnostic Commands

#### System Health Check
```bash
python -m dirigent_ai.main --diagnostics
```

**Expected Output:**
```
System Status:
  CrewAI Available: ✓
  CrewAI Tools Available: ✓
  Available Tools: 4
  System Ready: ✓

Kiro Interface:
  Status: Ready
  Timeout: 300s
  Max Retries: 3

Configuration:
  YAML Max Size: 102400 bytes
  Max Execution Time: 1800s
  Log Level: INFO

Directories:
  Vibes: ✓ ./vibes
  Output: ✓ ./output
  Logs: ✓ ./logs

Available Tools:
  - web_search
  - website_scraper
  - file_reader
  - doc_writer
```

#### Validation Mode Testing
```bash
python -m dirigent_ai.main --vibe-text "Simple test vibe" --verbose
```

#### Log Analysis
```bash
# View recent logs
tail -f logs/dirigent.log

# Search for errors
grep -i error logs/dirigent.log

# View system logs
cat docs-meta/system.log
```

### Debug Mode Operations

#### Enable Verbose Logging
```bash
export DIRIGENT_LOG_LEVEL=DEBUG
python -m dirigent_ai.main --vibe-file vibes/test_simple.txt --verbose
```

#### Save Generated YAML
```bash
python -m dirigent_ai.main --vibe-file vibes/gamebook_creation.txt --verbose
# Check output/generated_config.yaml for the generated configuration
```

#### Test Individual Components
```python
# Test tool registry
from dirigent_ai.tool_registry import TOOL_REGISTRY
print(f"Available tools: {list(TOOL_REGISTRY.keys())}")

# Test configuration
from dirigent_ai.config import CONFIG
print(f"Config valid: {CONFIG.validate_environment()}")

# Test vibe loading
from dirigent_ai.vibe_loader import VIBE_LOADER
content = VIBE_LOADER.load_from_file("vibes/test_simple.txt")
print(f"Vibe loaded: {len(content)} characters")
```

### Recovery Procedures

#### Reset System State
```bash
# Clear logs
rm -f logs/dirigent.log
rm -f docs-meta/system.log

# Clear output
rm -rf output/*

# Restart with clean state
python -m dirigent_ai.main --diagnostics
```

#### Regenerate Configuration
```bash
# Backup current config
cp .env .env.backup

# Regenerate from template
cp .env.template .env
# Edit .env with your API keys

# Test new configuration
python -m dirigent_ai.main --diagnostics
```

#### Emergency Debugging
```python
# Direct component testing
import sys
sys.path.append('.')

from dirigent_ai.skeleton_runner import SKELETON_RUNNER
diagnostics = SKELETON_RUNNER.get_system_diagnostics()
print(f"System diagnostics: {diagnostics}")

# Test Kiro interface
from dirigent_ai.kiro_interface import KIRO_INTERFACE
try:
    result = KIRO_INTERFACE.call_dirigent_agent("test vibe")
    print(f"Kiro test successful: {len(result)} characters")
except Exception as e:
    print(f"Kiro test failed: {e}")
```

### Getting Help

#### Log Collection for Support
```bash
# Collect all relevant logs
mkdir debug_info
cp logs/dirigent.log debug_info/
cp docs-meta/system.log debug_info/
cp .env debug_info/env_template  # Remove sensitive data first!
python -m dirigent_ai.main --diagnostics > debug_info/diagnostics.txt 2>&1
```

#### Minimal Reproduction Case
```bash
# Create minimal test case
echo "Create a simple hello world document" > debug_vibe.txt
python -m dirigent_ai.main --vibe-file debug_vibe.txt --verbose > debug_output.txt 2>&1
```

#### Community Resources
- Check project documentation in `docs-meta/`
- Review example vibe files in `vibes/`
- Consult the technical documentation in `documentation.md`
- Review the system requirements in `.kiro/specs/dirigent-ai/requirements.md`

Remember: Always include relevant log files, error messages, and system diagnostics when seeking help with issues.