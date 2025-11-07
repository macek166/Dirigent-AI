"""
Skeleton Runner - Main orchestration class for Dirigent AI

This is the universal Python application that loads and executes 
generated YAML configurations without requiring manual programming.
"""

import logging
from typing import Any, Dict
from pathlib import Path

from dirigent_ai.crew_manager import CREW_MANAGER
from dirigent_ai.config import CONFIG
from dirigent_ai.kiro_interface import KIRO_INTERFACE, KiroAgentError


class SkeletonRunner:
    """
    Universal Skeleton Runner that works with any generated YAML configuration.
    
    This class remains unchanged regardless of the specific use case or vibe,
    providing a consistent interface for YAML-based CrewAI orchestration.
    """
    
    def __init__(self):
        """Initialize the Skeleton Runner."""
        self.logger = logging.getLogger(__name__)
        self.crew_manager = CREW_MANAGER
        
        # Log system status on initialization
        status = self.crew_manager.get_system_status()
        self.logger.info(f"Skeleton Runner initialized - System ready: {status['system_ready']}")
    
    def load_vibe(self, source: str) -> str:
        """
        Load vibe content from various sources.
        
        Args:
            source: Path to vibe file or direct vibe content
            
        Returns:
            Vibe content as string
            
        Raises:
            FileNotFoundError: If vibe file doesn't exist
            ValueError: If vibe content is empty
        """
        # Check if source is a file path
        if Path(source).exists():
            with open(source, 'r', encoding='utf-8') as f:
                vibe_content = f.read().strip()
        else:
            # Treat as direct content
            vibe_content = source.strip()
        
        if not vibe_content:
            raise ValueError("Vibe content is empty")
        
        self.logger.info(f"Loaded vibe content ({len(vibe_content)} characters)")
        return vibe_content
    
    def call_kiro_dirigent(self, vibe_prompt: str) -> str:
        """
        Call the Kiro Dirigent Agent with vibe prompt.
        
        Args:
            vibe_prompt: Natural language vibe description
            
        Returns:
            Generated YAML configuration as string
            
        Raises:
            KiroAgentError: If communication with agent fails
        """
        self.logger.info("Calling Kiro Dirigent Agent")
        
        try:
            yaml_config = KIRO_INTERFACE.call_agent(vibe_prompt)
            self.logger.info("Successfully received YAML configuration from Dirigent Agent")
            return yaml_config
            
        except KiroAgentError as e:
            self.logger.error("Failed to communicate with Kiro Dirigent Agent: %s", str(e))
            raise
    
    def create_crew_from_yaml(self, yaml_string: str) -> Dict[str, Any]:
        """
        Create and validate CrewAI crew from YAML configuration.
        
        Args:
            yaml_string: YAML configuration as string
            
        Returns:
            Dictionary containing validation results and crew info
        """
        self.logger.info("Creating crew from YAML configuration")
        
        # Validate the YAML configuration
        validation_result = self.crew_manager.validate_yaml_configuration(yaml_string)
        
        if not validation_result['valid']:
            self.logger.error(f"YAML validation failed: {validation_result['error']}")
            return validation_result
        
        self.logger.info(f"YAML validated successfully: {validation_result['agents_count']} agents, {validation_result['tasks_count']} tasks")
        return validation_result
    
    def execute_workflow(self, vibe_source: str, execute_crew: bool = False) -> Dict[str, Any]:
        """
        Execute the complete Dirigent AI workflow with comprehensive error handling.
        
        Args:
            vibe_source: Path to vibe file or direct vibe content
            execute_crew: Whether to actually execute the crew (requires proper setup)
            
        Returns:
            Dictionary containing workflow results
        """
        workflow_start_time = None
        try:
            import time
            workflow_start_time = time.time()
            
            self.logger.info("Starting Dirigent AI workflow")
            
            # Pre-flight system health check
            health_check = self.perform_system_health_check()
            if not health_check['healthy']:
                return {
                    'success': False,
                    'stage': 'system_health_check',
                    'error': 'System health check failed',
                    'health_issues': health_check['issues'],
                    'message': 'System is not ready for workflow execution'
                }
            
            # Step 1: Load and validate vibe
            try:
                vibe_content = self.load_vibe(vibe_source)
                vibe_validation = self.validate_vibe_content(vibe_content)
                if not vibe_validation['valid']:
                    return {
                        'success': False,
                        'stage': 'vibe_validation',
                        'error': vibe_validation.get('error', 'Vibe validation failed'),
                        'message': 'Vibe content validation failed'
                    }
            except (FileNotFoundError, ValueError) as e:
                return {
                    'success': False,
                    'stage': 'vibe_loading',
                    'error': str(e),
                    'message': 'Failed to load vibe content'
                }
            
            # Step 2: Call Dirigent Agent with retry and timeout handling
            try:
                yaml_config = self.call_kiro_dirigent(vibe_content)
                yaml_validation = self.validate_yaml_response(yaml_config)
                if not yaml_validation['valid']:
                    return {
                        'success': False,
                        'stage': 'yaml_validation',
                        'error': yaml_validation.get('error', 'YAML validation failed'),
                        'message': 'Generated YAML validation failed'
                    }
            except KiroAgentError as e:
                return {
                    'success': False,
                    'stage': 'agent_communication',
                    'error': str(e),
                    'message': 'Failed to communicate with Kiro Dirigent Agent',
                    'troubleshooting': self.get_agent_troubleshooting_info()
                }
            
            # Step 3: Create and validate crew with detailed validation
            crew_result = self.create_crew_from_yaml(yaml_config)
            
            if not crew_result['valid']:
                return {
                    'success': False,
                    'stage': 'crew_creation',
                    'error': crew_result['error'],
                    'message': 'Failed to create crew from YAML',
                    'yaml_config': yaml_config  # Include for debugging
                }
            
            # Step 4: Execute crew with comprehensive error handling (optional)
            execution_result = None
            if execute_crew:
                self.logger.info("Executing crew...")
                try:
                    execution_result = self.execute_crew_with_monitoring(yaml_config)
                except Exception as e:
                    return {
                        'success': False,
                        'stage': 'crew_execution',
                        'error': str(e),
                        'message': 'Crew execution failed',
                        'crew_validation': crew_result
                    }
            else:
                self.logger.info("Skipping crew execution (execute_crew=False)")
            
            # Calculate workflow duration
            workflow_duration = time.time() - workflow_start_time if workflow_start_time else 0
            
            return {
                'success': True,
                'vibe_length': len(vibe_content),
                'yaml_config': yaml_config,
                'crew_validation': crew_result,
                'execution_result': execution_result,
                'workflow_duration': workflow_duration,
                'system_health': health_check,
                'message': 'Workflow completed successfully'
            }
            
        except Exception as e:
            self.logger.exception("Unexpected error in workflow execution")
            workflow_duration = time.time() - workflow_start_time if workflow_start_time else 0
            return {
                'success': False,
                'stage': 'unexpected_error',
                'error': str(e),
                'workflow_duration': workflow_duration,
                'message': 'Unexpected error during workflow execution'
            }
    
    def perform_system_health_check(self) -> Dict[str, Any]:
        """
        Perform comprehensive system health check before workflow execution.
        
        Returns:
            Dictionary containing health check results
        """
        issues = []
        
        # Check CrewAI availability
        system_status = self.crew_manager.get_system_status()
        if not system_status['crewai_available']:
            issues.append("CrewAI library not available")
        
        if not system_status['crewai_tools_available']:
            issues.append("CrewAI tools not available")
        
        if system_status['tool_count'] == 0:
            issues.append("No tools available in registry")
        
        # Check Kiro interface
        kiro_status = KIRO_INTERFACE.get_connection_status()
        if kiro_status['status'] != 'placeholder_mode':
            # Add checks for real Kiro connection when implemented
            pass
        
        # Check directories
        if not CONFIG.vibes_dir.exists():
            issues.append(f"Vibes directory does not exist: {CONFIG.vibes_dir}")
        
        if not CONFIG.output_dir.exists():
            try:
                CONFIG.output_dir.mkdir(parents=True, exist_ok=True)
                self.logger.info("Created output directory: %s", CONFIG.output_dir)
            except Exception as e:
                issues.append(f"Cannot create output directory: {e}")
        
        if not CONFIG.log_file.parent.exists():
            try:
                CONFIG.log_file.parent.mkdir(parents=True, exist_ok=True)
                self.logger.info("Created log directory: %s", CONFIG.log_file.parent)
            except Exception as e:
                issues.append(f"Cannot create log directory: {e}")
        
        # Check environment variables
        missing_vars = CONFIG.validate_environment()
        if missing_vars:
            for var in missing_vars:
                if "OPENAI_API_KEY" in var:
                    issues.append("OPENAI_API_KEY not set (required for agent execution)")
                elif "optional" not in var.lower():
                    # Only add non-optional missing variables as issues
                    issues.append(f"Missing environment variable: {var}")
        
        return {
            'healthy': len(issues) == 0,
            'issues': issues,
            'system_ready': system_status['system_ready'],
            'timestamp': CONFIG.get_current_timestamp()
        }
    
    def validate_vibe_content(self, vibe_content: str) -> Dict[str, Any]:
        """
        Validate vibe content for quality and safety.
        
        Args:
            vibe_content: The vibe content to validate
            
        Returns:
            Dictionary containing validation results
        """
        issues = []
        
        # Length validation
        if len(vibe_content) < 10:
            issues.append("Vibe content too short (minimum 10 characters)")
        
        if len(vibe_content) > CONFIG.yaml_max_size:
            issues.append(f"Vibe content too long: {len(vibe_content)} > {CONFIG.yaml_max_size}")
        
        # Content quality checks
        if not vibe_content.strip():
            issues.append("Vibe content is empty or only whitespace")
        
        # Basic safety checks (can be expanded)
        dangerous_patterns = ['rm -rf', 'del /f', 'format c:', '__import__', 'eval(', 'exec(']
        for pattern in dangerous_patterns:
            if pattern.lower() in vibe_content.lower():
                issues.append(f"Potentially dangerous content detected: {pattern}")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'length': len(vibe_content),
            'word_count': len(vibe_content.split())
        }
    
    def validate_yaml_response(self, yaml_content: str) -> Dict[str, Any]:
        """
        Validate YAML response from Dirigent Agent.
        
        Args:
            yaml_content: The YAML content to validate
            
        Returns:
            Dictionary containing validation results
        """
        issues = []
        
        try:
            # Basic YAML parsing
            import yaml
            parsed = yaml.safe_load(yaml_content)
            
            if not parsed:
                issues.append("YAML content is empty or invalid")
                return {'valid': False, 'issues': issues}
            
            # Structure validation
            if 'agents' not in parsed:
                issues.append("YAML missing 'agents' section")
            elif not isinstance(parsed['agents'], list) or len(parsed['agents']) == 0:
                issues.append("YAML 'agents' section must be a non-empty list")
            
            if 'tasks' not in parsed:
                issues.append("YAML missing 'tasks' section")
            elif not isinstance(parsed['tasks'], list) or len(parsed['tasks']) == 0:
                issues.append("YAML 'tasks' section must be a non-empty list")
            
            # Agent validation
            if 'agents' in parsed and isinstance(parsed['agents'], list):
                for i, agent in enumerate(parsed['agents']):
                    if not isinstance(agent, dict):
                        issues.append(f"Agent {i} must be a dictionary")
                        continue
                    
                    required_fields = ['name', 'role', 'goal', 'backstory']
                    for field in required_fields:
                        if field not in agent or not agent[field]:
                            issues.append(f"Agent {i} missing required field: {field}")
            
            # Task validation
            if 'tasks' in parsed and isinstance(parsed['tasks'], list):
                for i, task in enumerate(parsed['tasks']):
                    if not isinstance(task, dict):
                        issues.append(f"Task {i} must be a dictionary")
                        continue
                    
                    required_fields = ['description', 'expected_output', 'agent_name']
                    for field in required_fields:
                        if field not in task or not task[field]:
                            issues.append(f"Task {i} missing required field: {field}")
            
        except yaml.YAMLError as e:
            issues.append(f"YAML parsing error: {e}")
        except Exception as e:
            issues.append(f"Unexpected validation error: {e}")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'size': len(yaml_content)
        }
    
    def get_agent_troubleshooting_info(self) -> Dict[str, Any]:
        """
        Get troubleshooting information for agent communication issues.
        
        Returns:
            Dictionary containing troubleshooting information
        """
        kiro_status = KIRO_INTERFACE.get_connection_status()
        
        return {
            'kiro_status': kiro_status,
            'suggestions': [
                "Verify Kiro agent is running and accessible",
                "Check network connectivity",
                "Review agent configuration and steering documents",
                "Ensure proper authentication if required",
                "Check system logs for detailed error information"
            ],
            'common_issues': [
                "Agent timeout - increase timeout setting",
                "Network connectivity - check firewall/proxy settings",
                "Authentication failure - verify credentials",
                "Agent overload - reduce concurrent requests"
            ]
        }
    
    def execute_crew_with_monitoring(self, yaml_config: str) -> Dict[str, Any]:
        """
        Execute crew with comprehensive monitoring and error handling.
        
        Args:
            yaml_config: YAML configuration string
            
        Returns:
            Dictionary containing execution results
        """
        import time
        
        start_time = time.time()
        
        try:
            # Pre-execution validation
            crew_validation = self.crew_manager.validate_yaml_configuration(yaml_config)
            if not crew_validation['valid']:
                raise ValueError(f"Crew validation failed: {crew_validation['error']}")
            
            # Execute with monitoring
            self.logger.info("Starting monitored crew execution")
            result = self.crew_manager.load_and_execute_from_yaml_string(yaml_config)
            
            execution_time = time.time() - start_time
            
            # Add execution metadata
            result['execution_metadata'] = {
                'execution_time': execution_time,
                'max_allowed_time': CONFIG.crew_max_execution_time,
                'timed_out': execution_time > CONFIG.crew_max_execution_time,
                'timestamp': CONFIG.get_current_timestamp()
            }
            
            self.logger.info("Crew execution completed in %.2f seconds", execution_time)
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error("Crew execution failed after %.2f seconds: %s", execution_time, str(e))
            
            return {
                'success': False,
                'error': str(e),
                'execution_metadata': {
                    'execution_time': execution_time,
                    'failed': True,
                    'timestamp': CONFIG.get_current_timestamp()
                }
            }
    
    def get_system_diagnostics(self) -> Dict[str, Any]:
        """
        Get comprehensive system diagnostics.
        
        Returns:
            Dictionary containing system diagnostic information
        """
        status = self.crew_manager.get_system_status()
        kiro_status = KIRO_INTERFACE.get_connection_status()
        health_check = self.perform_system_health_check()
        
        diagnostics = {
            'system_status': status,
            'kiro_interface': kiro_status,
            'health_check': health_check,
            'config': {
                'yaml_max_size': CONFIG.yaml_max_size,
                'crew_max_execution_time': CONFIG.crew_max_execution_time,
                'log_level': CONFIG.log_level,
                'vibes_dir': str(CONFIG.vibes_dir),
                'output_dir': str(CONFIG.output_dir)
            },
            'directories_exist': {
                'vibes': CONFIG.vibes_dir.exists(),
                'output': CONFIG.output_dir.exists(),
                'logs': CONFIG.log_file.parent.exists()
            },
            'timestamp': CONFIG.get_current_timestamp()
        }
        
        return diagnostics


# Global skeleton runner instance
SKELETON_RUNNER = SkeletonRunner()