"""
YAML Configuration System for Dirigent AI

Handles YAML parsing, validation, and dynamic CrewAI object generation.
"""

import yaml
import logging
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
from pydantic import BaseModel, Field, ValidationError

# Import CrewAI components with graceful fallback
try:
    from crewai import Agent, Task, Crew
    CREWAI_AVAILABLE = True
except ImportError as e:
    logging.warning(f"CrewAI not available: {e}")
    # Create placeholder classes for when CrewAI is not available
    class Agent:
        def __init__(self, **kwargs):
            raise ImportError("crewai not installed. Run: pip install crewai")
    
    class Task:
        def __init__(self, **kwargs):
            raise ImportError("crewai not installed. Run: pip install crewai")
    
    class Crew:
        def __init__(self, **kwargs):
            raise ImportError("crewai not installed. Run: pip install crewai")
    
    CREWAI_AVAILABLE = False

from dirigent_ai.tool_registry import TOOL_REGISTRY
from dirigent_ai.config import CONFIG


class AgentConfig(BaseModel):
    """Pydantic model for agent configuration validation."""
    name: str = Field(..., description="Unique name for the agent")
    role: str = Field(..., description="Role description for the agent")
    goal: str = Field(..., description="Goal description for the agent")
    backstory: str = Field(..., description="Backstory for the agent")
    tools: List[str] = Field(default_factory=list, description="List of tool names from registry")
    verbose: bool = Field(default=True, description="Whether agent should be verbose")
    allow_delegation: bool = Field(default=False, description="Whether agent can delegate tasks")
    max_iter: int = Field(default=25, description="Maximum iterations for agent")


class TaskConfig(BaseModel):
    """Pydantic model for task configuration validation."""
    description: str = Field(..., description="Task description")
    expected_output: str = Field(..., description="Expected output description")
    agent_name: str = Field(..., description="Name of the agent assigned to this task")
    dependencies: List[str] = Field(default_factory=list, description="List of task names this depends on")
    output_file: Optional[str] = Field(default=None, description="Optional output file path")


class CrewConfig(BaseModel):
    """Pydantic model for complete crew configuration validation."""
    agents: List[AgentConfig] = Field(..., description="List of agent configurations")
    tasks: List[TaskConfig] = Field(..., description="List of task configurations")
    verbose: bool = Field(default=True, description="Whether crew should be verbose")
    memory: bool = Field(default=False, description="Whether crew should use memory")


class YAMLConfigurationError(Exception):
    """Custom exception for YAML configuration errors."""
    pass


class YAMLConfigSystem:
    """YAML Configuration System for dynamic CrewAI object generation."""
    
    def __init__(self):
        """Initialize the YAML configuration system."""
        self.logger = logging.getLogger(__name__)
        self._validate_dependencies()
    
    def _validate_dependencies(self) -> None:
        """Validate that required dependencies are available."""
        if not CREWAI_AVAILABLE:
            self.logger.warning("CrewAI not available. Some functionality will be limited.")
    
    def load_yaml_from_string(self, yaml_content: str) -> Dict[str, Any]:
        """
        Load and parse YAML content from string.
        
        Args:
            yaml_content: YAML content as string
            
        Returns:
            Parsed YAML as dictionary
            
        Raises:
            YAMLConfigurationError: If YAML parsing fails
        """
        try:
            # Validate YAML size
            if len(yaml_content) > CONFIG.yaml_max_size:
                raise YAMLConfigurationError(
                    f"YAML content too large: {len(yaml_content)} > {CONFIG.yaml_max_size}"
                )
            
            # Parse YAML
            parsed_yaml = yaml.safe_load(yaml_content)
            
            if parsed_yaml is None:
                raise YAMLConfigurationError("YAML content is empty or invalid")
            
            self.logger.info("Successfully parsed YAML content")
            return parsed_yaml
            
        except yaml.YAMLError as e:
            raise YAMLConfigurationError(f"YAML parsing error: {e}") from e
        except Exception as e:
            raise YAMLConfigurationError(f"Unexpected error parsing YAML: {e}") from e
    
    def load_yaml_from_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Load and parse YAML content from file.
        
        Args:
            file_path: Path to YAML file
            
        Returns:
            Parsed YAML as dictionary
            
        Raises:
            YAMLConfigurationError: If file reading or YAML parsing fails
        """
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                raise YAMLConfigurationError(f"YAML file not found: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                yaml_content = f.read()
            
            return self.load_yaml_from_string(yaml_content)
            
        except Exception as e:
            if isinstance(e, YAMLConfigurationError):
                raise
            raise YAMLConfigurationError(f"Error reading YAML file {file_path}: {e}") from e
    
    def validate_configuration(self, config_dict: Dict[str, Any]) -> CrewConfig:
        """
        Validate YAML configuration against schema.
        
        Args:
            config_dict: Dictionary containing configuration
            
        Returns:
            Validated CrewConfig instance
            
        Raises:
            YAMLConfigurationError: If validation fails
        """
        try:
            # Validate using Pydantic model
            crew_config = CrewConfig(**config_dict)
            
            # Additional validation checks
            self._validate_agent_names(crew_config)
            self._validate_task_dependencies(crew_config)
            self._validate_tool_availability(crew_config)
            
            self.logger.info(f"Configuration validated: {len(crew_config.agents)} agents, {len(crew_config.tasks)} tasks")
            return crew_config
            
        except ValidationError as e:
            raise YAMLConfigurationError(f"Configuration validation error: {e}") from e
        except Exception as e:
            raise YAMLConfigurationError(f"Unexpected validation error: {e}") from e
    
    def _validate_agent_names(self, config: CrewConfig) -> None:
        """Validate that agent names are unique and referenced correctly."""
        agent_names = [agent.name for agent in config.agents]
        
        # Check for duplicate agent names
        if len(agent_names) != len(set(agent_names)):
            duplicates = [name for name in agent_names if agent_names.count(name) > 1]
            raise YAMLConfigurationError(f"Duplicate agent names found: {duplicates}")
        
        # Check that all task agent references are valid
        for task in config.tasks:
            if task.agent_name not in agent_names:
                raise YAMLConfigurationError(
                    f"Task references unknown agent: {task.agent_name}. Available: {agent_names}"
                )
    
    def _validate_task_dependencies(self, config: CrewConfig) -> None:
        """Validate task dependencies for circular references."""
        task_names = [f"task_{i}" for i in range(len(config.tasks))]
        
        # Simple check for now - could be enhanced with proper cycle detection
        for i, task in enumerate(config.tasks):
            current_task_name = task_names[i]
            if current_task_name in task.dependencies:
                raise YAMLConfigurationError(f"Task cannot depend on itself: {current_task_name}")
    
    def _validate_tool_availability(self, config: CrewConfig) -> None:
        """Validate that requested tools are available in the registry."""
        available_tools = TOOL_REGISTRY.list_available_tools()
        
        for agent in config.agents:
            for tool_name in agent.tools:
                if tool_name not in available_tools:
                    raise YAMLConfigurationError(
                        f"Agent '{agent.name}' requests unavailable tool: {tool_name}. "
                        f"Available: {available_tools}"
                    )


# Global YAML configuration system instance
YAML_CONFIG_SYSTEM = YAMLConfigSystem()

class CrewAIObjectGenerator:
    """Generates CrewAI objects (Agents, Tasks, Crew) from validated configuration."""
    
    def __init__(self):
        """Initialize the CrewAI object generator."""
        self.logger = logging.getLogger(__name__)
        self._validate_crewai_availability()
    
    def _validate_crewai_availability(self) -> None:
        """Validate that CrewAI is available for object generation."""
        if not CREWAI_AVAILABLE:
            raise YAMLConfigurationError(
                "CrewAI not available. Install with: pip install crewai"
            )
    
    def create_agent_from_config(self, agent_config: AgentConfig) -> Agent:
        """
        Create a CrewAI Agent instance from configuration.
        
        Args:
            agent_config: Validated agent configuration
            
        Returns:
            CrewAI Agent instance
            
        Raises:
            YAMLConfigurationError: If agent creation fails
        """
        try:
            # Get tools from registry
            tools = TOOL_REGISTRY.get_tools(agent_config.tools)
            
            # Log tool assignment
            if agent_config.tools:
                available_tools = [name for name in agent_config.tools 
                                 if TOOL_REGISTRY.get_tool(name) is not None]
                self.logger.info(f"Agent '{agent_config.name}' assigned tools: {available_tools}")
            
            # Create Agent instance
            agent = Agent(
                role=agent_config.role,
                goal=agent_config.goal,
                backstory=agent_config.backstory,
                tools=tools,
                verbose=agent_config.verbose,
                allow_delegation=agent_config.allow_delegation,
                max_iter=agent_config.max_iter
            )
            
            self.logger.info(f"Created agent: {agent_config.name}")
            return agent
            
        except Exception as e:
            raise YAMLConfigurationError(
                f"Failed to create agent '{agent_config.name}': {e}"
            ) from e
    
    def create_task_from_config(self, task_config: TaskConfig, agents: Dict[str, Agent]) -> Task:
        """
        Create a CrewAI Task instance from configuration.
        
        Args:
            task_config: Validated task configuration
            agents: Dictionary mapping agent names to Agent instances
            
        Returns:
            CrewAI Task instance
            
        Raises:
            YAMLConfigurationError: If task creation fails
        """
        try:
            # Get the assigned agent
            if task_config.agent_name not in agents:
                raise YAMLConfigurationError(
                    f"Agent '{task_config.agent_name}' not found for task"
                )
            
            agent = agents[task_config.agent_name]
            
            # Prepare task parameters
            task_params = {
                'description': task_config.description,
                'expected_output': task_config.expected_output,
                'agent': agent
            }
            
            # Add output file if specified
            if task_config.output_file:
                output_path = CONFIG.get_output_file_path(task_config.output_file)
                task_params['output_file'] = str(output_path)
            
            # Create Task instance
            task = Task(**task_params)
            
            self.logger.info(f"Created task for agent: {task_config.agent_name}")
            return task
            
        except Exception as e:
            raise YAMLConfigurationError(
                f"Failed to create task for agent '{task_config.agent_name}': {e}"
            ) from e
    
    def create_agents_from_config(self, crew_config: CrewConfig) -> Dict[str, Agent]:
        """
        Create all agents from crew configuration.
        
        Args:
            crew_config: Validated crew configuration
            
        Returns:
            Dictionary mapping agent names to Agent instances
        """
        agents = {}
        
        for agent_config in crew_config.agents:
            agent = self.create_agent_from_config(agent_config)
            agents[agent_config.name] = agent
        
        self.logger.info(f"Created {len(agents)} agents")
        return agents
    
    def create_tasks_from_config(self, crew_config: CrewConfig, agents: Dict[str, Agent]) -> List[Task]:
        """
        Create all tasks from crew configuration.
        
        Args:
            crew_config: Validated crew configuration
            agents: Dictionary mapping agent names to Agent instances
            
        Returns:
            List of Task instances in dependency order
        """
        tasks = []
        
        for task_config in crew_config.tasks:
            task = self.create_task_from_config(task_config, agents)
            tasks.append(task)
        
        self.logger.info(f"Created {len(tasks)} tasks")
        return tasks
    
    def create_crew_from_config(self, crew_config: CrewConfig) -> Crew:
        """
        Create a complete CrewAI Crew from configuration.
        
        Args:
            crew_config: Validated crew configuration
            
        Returns:
            CrewAI Crew instance ready for execution
            
        Raises:
            YAMLConfigurationError: If crew creation fails
        """
        try:
            # Create agents
            agents = self.create_agents_from_config(crew_config)
            
            # Create tasks
            tasks = self.create_tasks_from_config(crew_config, agents)
            
            # Create crew
            crew = Crew(
                agents=list(agents.values()),
                tasks=tasks,
                verbose=crew_config.verbose,
                memory=crew_config.memory
            )
            
            self.logger.info(f"Created crew with {len(agents)} agents and {len(tasks)} tasks")
            return crew
            
        except Exception as e:
            if isinstance(e, YAMLConfigurationError):
                raise
            raise YAMLConfigurationError(f"Failed to create crew: {e}") from e


# Global CrewAI object generator instance
CREWAI_GENERATOR = CrewAIObjectGenerator()


class CrewOrchestrator:
    """Handles crew orchestration, task dependencies, and execution."""
    
    def __init__(self):
        """Initialize the crew orchestrator."""
        self.logger = logging.getLogger(__name__)
        self.generator = CREWAI_GENERATOR
    
    def resolve_task_dependencies(self, crew_config: CrewConfig) -> List[TaskConfig]:
        """
        Resolve task dependencies and return tasks in execution order.
        
        Args:
            crew_config: Validated crew configuration
            
        Returns:
            List of TaskConfig instances in dependency-resolved order
            
        Raises:
            YAMLConfigurationError: If circular dependencies are detected
        """
        tasks = crew_config.tasks.copy()
        resolved_tasks = []
        
        # Create a mapping of agent names to task indices for dependency resolution
        agent_to_task_index = {}
        for i, task in enumerate(tasks):
            agent_to_task_index[task.agent_name] = i
        
        # Simple topological sort for task dependencies
        remaining_tasks = list(enumerate(tasks))
        max_iterations = len(tasks) * 2  # Prevent infinite loops
        iterations = 0
        
        while remaining_tasks and iterations < max_iterations:
            iterations += 1
            made_progress = False
            
            for i, (original_index, task) in enumerate(remaining_tasks):
                # Check if all dependencies are resolved
                dependencies_resolved = True
                for dep in task.dependencies:
                    # Check if the dependency refers to an agent name that has been resolved
                    dep_resolved = False
                    for resolved_task in resolved_tasks:
                        if resolved_task.agent_name == dep:
                            dep_resolved = True
                            break
                    
                    if not dep_resolved:
                        dependencies_resolved = False
                        break
                
                if dependencies_resolved:
                    resolved_tasks.append(task)
                    remaining_tasks.pop(i)
                    made_progress = True
                    break
            
            if not made_progress and remaining_tasks:
                # Check if we have actual circular dependencies or just unresolved references
                unresolved_deps = []
                for _, task in remaining_tasks:
                    for dep in task.dependencies:
                        if dep not in [t.agent_name for t in resolved_tasks]:
                            unresolved_deps.append(f"{task.agent_name} -> {dep}")
                
                if unresolved_deps:
                    raise YAMLConfigurationError(
                        f"Unresolved task dependencies: {unresolved_deps}"
                    )
                else:
                    # True circular dependency
                    remaining_names = [task.agent_name for _, task in remaining_tasks]
                    raise YAMLConfigurationError(
                        f"Circular dependency detected in tasks: {remaining_names}"
                    )
        
        self.logger.info("Resolved task dependencies: %d tasks ordered", len(resolved_tasks))
        return resolved_tasks
    
    def execute_crew_with_error_handling(self, crew: Crew) -> Any:
        """
        Execute crew with comprehensive error handling.
        
        Args:
            crew: CrewAI Crew instance to execute
            
        Returns:
            Crew execution result
            
        Raises:
            YAMLConfigurationError: If execution fails
        """
        try:
            self.logger.info("Starting crew execution...")
            
            # Set execution timeout if configured
            import signal
            
            def timeout_handler(signum, frame):
                raise TimeoutError(f"Crew execution timed out after {CONFIG.crew_max_execution_time} seconds")
            
            # Set up timeout (Unix-like systems only)
            try:
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(CONFIG.crew_max_execution_time)
            except (AttributeError, OSError):
                # Windows or systems without signal support
                self.logger.warning("Timeout not supported on this system")
            
            # Execute the crew
            result = crew.kickoff()
            
            # Clear timeout
            try:
                signal.alarm(0)
            except (AttributeError, OSError):
                pass
            
            self.logger.info("Crew execution completed successfully")
            return result
            
        except TimeoutError as e:
            raise YAMLConfigurationError(f"Crew execution timeout: {e}") from e
        except Exception as e:
            raise YAMLConfigurationError(f"Crew execution failed: {e}") from e
    
    def create_and_execute_crew(self, yaml_content: str) -> Any:
        """
        Complete workflow: parse YAML, create crew, and execute.
        
        Args:
            yaml_content: YAML configuration as string
            
        Returns:
            Crew execution result
            
        Raises:
            YAMLConfigurationError: If any step fails
        """
        try:
            # Parse and validate YAML
            config_dict = YAML_CONFIG_SYSTEM.load_yaml_from_string(yaml_content)
            crew_config = YAML_CONFIG_SYSTEM.validate_configuration(config_dict)
            
            # Resolve task dependencies
            ordered_tasks = self.resolve_task_dependencies(crew_config)
            
            # Update crew config with ordered tasks
            crew_config.tasks = ordered_tasks
            
            # Create crew
            crew = self.generator.create_crew_from_config(crew_config)
            
            # Execute crew
            result = self.execute_crew_with_error_handling(crew)
            
            self.logger.info("Complete workflow executed successfully")
            return result
            
        except Exception as e:
            if isinstance(e, YAMLConfigurationError):
                raise
            raise YAMLConfigurationError(f"Workflow execution failed: {e}") from e
    
    def validate_crew_health(self, crew: Crew) -> Dict[str, Any]:
        """
        Perform health checks on a crew before execution.
        
        Args:
            crew: CrewAI Crew instance to validate
            
        Returns:
            Dictionary with health check results
        """
        health_status = {
            'agents_count': len(crew.agents),
            'tasks_count': len(crew.tasks),
            'agents_healthy': True,
            'tasks_healthy': True,
            'issues': []
        }
        
        try:
            # Check agents
            for i, agent in enumerate(crew.agents):
                if not hasattr(agent, 'role') or not agent.role:
                    health_status['agents_healthy'] = False
                    health_status['issues'].append(f"Agent {i} missing role")
            
            # Check tasks
            for i, task in enumerate(crew.tasks):
                if not hasattr(task, 'description') or not task.description:
                    health_status['tasks_healthy'] = False
                    health_status['issues'].append(f"Task {i} missing description")
                
                if not hasattr(task, 'agent') or task.agent is None:
                    health_status['tasks_healthy'] = False
                    health_status['issues'].append(f"Task {i} missing agent assignment")
            
            health_status['overall_healthy'] = (
                health_status['agents_healthy'] and 
                health_status['tasks_healthy'] and 
                len(health_status['issues']) == 0
            )
            
        except Exception as e:
            health_status['overall_healthy'] = False
            health_status['issues'].append(f"Health check error: {e}")
        
        return health_status


# Global crew orchestrator instance
CREW_ORCHESTRATOR = CrewOrchestrator()