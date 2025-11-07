"""
Crew Manager - High-level interface for YAML-based CrewAI orchestration

This module provides a simplified interface for the complete workflow:
1. Load and validate YAML configurations
2. Create CrewAI objects dynamically
3. Execute crews with proper error handling
"""

import logging
from typing import Any, Dict, Union
from pathlib import Path

from dirigent_ai.yaml_config import (
    YAML_CONFIG_SYSTEM,
    CREWAI_GENERATOR,
    CREW_ORCHESTRATOR,
    YAMLConfigurationError
)
from dirigent_ai.config import CONFIG
from dirigent_ai.tool_registry import TOOL_REGISTRY


class CrewManager:
    """High-level manager for YAML-based CrewAI orchestration."""
    
    def __init__(self):
        """Initialize the crew manager."""
        self.logger = logging.getLogger(__name__)
        self.yaml_system = YAML_CONFIG_SYSTEM
        self.generator = CREWAI_GENERATOR
        self.orchestrator = CREW_ORCHESTRATOR
    
    def load_and_execute_from_yaml_string(self, yaml_content: str) -> Dict[str, Any]:
        """
        Complete workflow from YAML string to execution results.
        
        Args:
            yaml_content: YAML configuration as string
            
        Returns:
            Dictionary containing execution results and metadata
        """
        try:
            self.logger.info("Starting YAML-based crew execution workflow")
            
            # Execute the complete workflow
            result = self.orchestrator.create_and_execute_crew(yaml_content)
            
            return {
                'success': True,
                'result': result,
                'message': 'Crew executed successfully'
            }
            
        except YAMLConfigurationError as e:
            self.logger.error(f"YAML configuration error: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': 'configuration',
                'message': 'YAML configuration or execution failed'
            }
        except Exception as e:
            self.logger.error(f"Unexpected error in crew execution: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': 'unexpected',
                'message': 'Unexpected error during execution'
            }
    
    def load_and_execute_from_yaml_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Complete workflow from YAML file to execution results.
        
        Args:
            file_path: Path to YAML configuration file
            
        Returns:
            Dictionary containing execution results and metadata
        """
        try:
            # Load YAML from file
            config_dict = self.yaml_system.load_yaml_from_file(file_path)
            
            # Convert back to string for orchestrator (could be optimized)
            import yaml
            yaml_content = yaml.dump(config_dict)
            
            return self.load_and_execute_from_yaml_string(yaml_content)
            
        except Exception as e:
            self.logger.error(f"Error loading YAML file {file_path}: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_type': 'file_loading',
                'message': f'Failed to load YAML file: {file_path}'
            }
    
    def validate_yaml_configuration(self, yaml_content: str) -> Dict[str, Any]:
        """
        Validate YAML configuration without executing.
        
        Args:
            yaml_content: YAML configuration as string
            
        Returns:
            Dictionary containing validation results
        """
        try:
            # Parse YAML
            config_dict = self.yaml_system.load_yaml_from_string(yaml_content)
            
            # Validate configuration
            crew_config = self.yaml_system.validate_configuration(config_dict)
            
            # Create crew for health check (without executing)
            crew = self.generator.create_crew_from_config(crew_config)
            
            # Perform health check
            health_status = self.orchestrator.validate_crew_health(crew)
            
            return {
                'valid': True,
                'agents_count': len(crew_config.agents),
                'tasks_count': len(crew_config.tasks),
                'health_status': health_status,
                'message': 'Configuration is valid and ready for execution'
            }
            
        except YAMLConfigurationError as e:
            return {
                'valid': False,
                'error': str(e),
                'error_type': 'configuration',
                'message': 'Configuration validation failed'
            }
        except Exception as e:
            return {
                'valid': False,
                'error': str(e),
                'error_type': 'unexpected',
                'message': 'Unexpected error during validation'
            }
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Get current system status and capabilities.
        
        Returns:
            Dictionary containing system status information
        """
        from dirigent_ai.tool_registry import CREWAI_TOOLS_AVAILABLE
        from dirigent_ai.yaml_config import CREWAI_AVAILABLE
        
        return {
            'crewai_available': CREWAI_AVAILABLE,
            'crewai_tools_available': CREWAI_TOOLS_AVAILABLE,
            'available_tools': TOOL_REGISTRY.list_available_tools(),
            'tool_count': len(TOOL_REGISTRY.list_available_tools()),
            'yaml_max_size': CONFIG.yaml_max_size,
            'crew_max_execution_time': CONFIG.crew_max_execution_time,
            'system_ready': CREWAI_AVAILABLE and len(TOOL_REGISTRY.list_available_tools()) > 0
        }
    
    def create_sample_yaml_config(self) -> str:
        """
        Generate a sample YAML configuration for testing.
        
        Returns:
            Sample YAML configuration as string
        """
        available_tools = TOOL_REGISTRY.list_available_tools()
        
        # Use available tools or fallback to basic ones
        sample_tools = available_tools[:2] if available_tools else ["web_search", "file_reader"]
        
        sample_config = {
            'agents': [
                {
                    'name': 'researcher',
                    'role': 'Research Specialist',
                    'goal': 'Conduct thorough research on given topics',
                    'backstory': 'You are an experienced researcher with expertise in gathering and analyzing information from various sources.',
                    'tools': sample_tools,
                    'verbose': True,
                    'allow_delegation': False
                },
                {
                    'name': 'writer',
                    'role': 'Content Writer',
                    'goal': 'Create well-structured and engaging content',
                    'backstory': 'You are a skilled writer who can transform research into clear, compelling content.',
                    'tools': ['doc_writer'] if 'doc_writer' in available_tools else [],
                    'verbose': True,
                    'allow_delegation': False
                }
            ],
            'tasks': [
                {
                    'description': 'Research the given topic and gather relevant information',
                    'expected_output': 'A comprehensive research summary with key findings and sources',
                    'agent_name': 'researcher',
                    'dependencies': []
                },
                {
                    'description': 'Write a detailed article based on the research findings',
                    'expected_output': 'A well-structured article with clear sections and conclusions',
                    'agent_name': 'writer',
                    'dependencies': [],
                    'output_file': 'research_article.md'
                }
            ],
            'verbose': True,
            'memory': False
        }
        
        import yaml
        return yaml.dump(sample_config, default_flow_style=False, sort_keys=False)


# Global crew manager instance
CREW_MANAGER = CrewManager()