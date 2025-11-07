#!/usr/bin/env python3
"""
Unit tests for core Dirigent AI components.

This module provides focused unit tests for:
- Tool registry functionality
- YAML parsing and validation
- Agent and task creation logic
"""

import unittest
import yaml
import tempfile
import os
from unittest.mock import patch, MagicMock
from pathlib import Path

# Add the current directory to Python path
import sys
sys.path.insert(0, '.')

from dirigent_ai.tool_registry import ToolRegistry, TOOL_REGISTRY
from dirigent_ai.yaml_config import (
    YAMLConfigSystem, 
    CrewAIObjectGenerator,
    YAMLConfigurationError,
    AgentConfig,
    TaskConfig,
    CrewConfig
)


class TestToolRegistry(unittest.TestCase):
    """Unit tests for Tool Registry functionality."""
    
    def setUp(self):
        """Set up test environment."""
        self.registry = ToolRegistry()
    
    def test_tool_registry_initialization(self):
        """Test tool registry initializes correctly."""
        # Registry should be created
        self.assertIsInstance(self.registry, ToolRegistry)
        
        # Should have _tools dictionary
        self.assertTrue(hasattr(self.registry, '_tools'))
        self.assertIsInstance(self.registry._tools, dict)
    
    def test_add_and_get_tool(self):
        """Test adding and retrieving tools."""
        # Create mock tool
        mock_tool = MagicMock()
        mock_tool.name = "test_tool"
        
        # Add tool
        self.registry.add_tool("test_tool", mock_tool)
        
        # Retrieve tool
        retrieved_tool = self.registry.get_tool("test_tool")
        self.assertEqual(retrieved_tool, mock_tool)
        
        # Test non-existent tool
        non_existent = self.registry.get_tool("non_existent")
        self.assertIsNone(non_existent)
    
    def test_get_multiple_tools(self):
        """Test retrieving multiple tools."""
        # Add test tools
        tool1 = MagicMock()
        tool2 = MagicMock()
        self.registry.add_tool("tool1", tool1)
        self.registry.add_tool("tool2", tool2)
        
        # Get multiple tools
        tools = self.registry.get_tools(["tool1", "tool2", "non_existent"])
        
        # Should return only existing tools
        self.assertEqual(len(tools), 2)
        self.assertIn(tool1, tools)
        self.assertIn(tool2, tools)
    
    def test_validate_tools(self):
        """Test tool validation functionality."""
        # Add test tools
        self.registry.add_tool("existing_tool", MagicMock())
        
        # Validate mixed list
        validation_result = self.registry.validate_tools([
            "existing_tool", 
            "non_existent_tool"
        ])
        
        # Check validation results
        self.assertTrue(validation_result["existing_tool"])
        self.assertFalse(validation_result["non_existent_tool"])
    
    def test_list_available_tools(self):
        """Test listing available tools."""
        # Get initial tool count
        initial_tools = self.registry.list_available_tools()
        initial_count = len(initial_tools)
        
        # Add test tools
        self.registry.add_tool("tool1", MagicMock())
        self.registry.add_tool("tool2", MagicMock())
        
        # Get available tools
        available_tools = self.registry.list_available_tools()
        
        # Should contain added tools
        self.assertIn("tool1", available_tools)
        self.assertIn("tool2", available_tools)
        self.assertEqual(len(available_tools), initial_count + 2)
    
    def test_remove_tool(self):
        """Test removing tools from registry."""
        # Add test tool
        self.registry.add_tool("test_tool", MagicMock())
        
        # Verify tool exists
        self.assertIsNotNone(self.registry.get_tool("test_tool"))
        
        # Remove tool
        result = self.registry.remove_tool("test_tool")
        self.assertTrue(result)
        
        # Verify tool is removed
        self.assertIsNone(self.registry.get_tool("test_tool"))
        
        # Try to remove non-existent tool
        result = self.registry.remove_tool("non_existent")
        self.assertFalse(result)
    
    def test_global_tool_registry(self):
        """Test global tool registry instance."""
        # Global registry should exist
        self.assertIsInstance(TOOL_REGISTRY, ToolRegistry)
        
        # Should be the same instance across imports
        from dirigent_ai.tool_registry import TOOL_REGISTRY as REGISTRY2
        self.assertIs(TOOL_REGISTRY, REGISTRY2)


class TestYAMLConfigSystem(unittest.TestCase):
    """Unit tests for YAML Configuration System."""
    
    def setUp(self):
        """Set up test environment."""
        self.yaml_system = YAMLConfigSystem()
        
        # Sample valid YAML configuration
        self.valid_yaml_dict = {
            'agents': [
                {
                    'name': 'test_agent',
                    'role': 'Test Role',
                    'goal': 'Test goal',
                    'backstory': 'Test backstory',
                    'tools': ['web_search']
                }
            ],
            'tasks': [
                {
                    'description': 'Test task',
                    'expected_output': 'Test output',
                    'agent_name': 'test_agent'
                }
            ]
        }
        
        self.valid_yaml_string = yaml.dump(self.valid_yaml_dict)
    
    def test_yaml_system_initialization(self):
        """Test YAML system initializes correctly."""
        self.assertIsInstance(self.yaml_system, YAMLConfigSystem)
        self.assertTrue(hasattr(self.yaml_system, 'logger'))
    
    def test_load_yaml_from_string_valid(self):
        """Test loading valid YAML from string."""
        result = self.yaml_system.load_yaml_from_string(self.valid_yaml_string)
        
        self.assertIsInstance(result, dict)
        self.assertIn('agents', result)
        self.assertIn('tasks', result)
        self.assertEqual(result['agents'][0]['name'], 'test_agent')
    
    def test_load_yaml_from_string_invalid(self):
        """Test loading invalid YAML from string."""
        invalid_yaml = "invalid: yaml: content:"
        
        with self.assertRaises(YAMLConfigurationError):
            self.yaml_system.load_yaml_from_string(invalid_yaml)
    
    def test_load_yaml_from_string_empty(self):
        """Test loading empty YAML from string."""
        with self.assertRaises(YAMLConfigurationError):
            self.yaml_system.load_yaml_from_string("")
    
    def test_load_yaml_from_file_valid(self):
        """Test loading YAML from valid file."""
        # Create temporary YAML file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(self.valid_yaml_string)
            temp_path = f.name
        
        try:
            result = self.yaml_system.load_yaml_from_file(temp_path)
            
            self.assertIsInstance(result, dict)
            self.assertIn('agents', result)
            self.assertIn('tasks', result)
        finally:
            os.unlink(temp_path)
    
    def test_load_yaml_from_file_nonexistent(self):
        """Test loading YAML from non-existent file."""
        with self.assertRaises(YAMLConfigurationError):
            self.yaml_system.load_yaml_from_file("non_existent_file.yaml")
    
    def test_validate_configuration_valid(self):
        """Test validating valid configuration."""
        crew_config = self.yaml_system.validate_configuration(self.valid_yaml_dict)
        
        self.assertIsInstance(crew_config, CrewConfig)
        self.assertEqual(len(crew_config.agents), 1)
        self.assertEqual(len(crew_config.tasks), 1)
        self.assertEqual(crew_config.agents[0].name, 'test_agent')
    
    def test_validate_configuration_missing_fields(self):
        """Test validating configuration with missing required fields."""
        invalid_config = {
            'agents': [
                {
                    'name': 'test_agent',
                    # Missing required fields: role, goal, backstory
                }
            ],
            'tasks': []
        }
        
        with self.assertRaises(YAMLConfigurationError):
            self.yaml_system.validate_configuration(invalid_config)
    
    def test_validate_configuration_duplicate_agent_names(self):
        """Test validating configuration with duplicate agent names."""
        invalid_config = {
            'agents': [
                {
                    'name': 'duplicate_agent',
                    'role': 'Role 1',
                    'goal': 'Goal 1',
                    'backstory': 'Backstory 1'
                },
                {
                    'name': 'duplicate_agent',  # Duplicate name
                    'role': 'Role 2',
                    'goal': 'Goal 2',
                    'backstory': 'Backstory 2'
                }
            ],
            'tasks': []
        }
        
        with self.assertRaises(YAMLConfigurationError):
            self.yaml_system.validate_configuration(invalid_config)
    
    def test_validate_configuration_invalid_agent_reference(self):
        """Test validating configuration with invalid agent reference in tasks."""
        invalid_config = {
            'agents': [
                {
                    'name': 'test_agent',
                    'role': 'Test Role',
                    'goal': 'Test goal',
                    'backstory': 'Test backstory'
                }
            ],
            'tasks': [
                {
                    'description': 'Test task',
                    'expected_output': 'Test output',
                    'agent_name': 'non_existent_agent'  # Invalid reference
                }
            ]
        }
        
        with self.assertRaises(YAMLConfigurationError):
            self.yaml_system.validate_configuration(invalid_config)
    
    @patch('dirigent_ai.yaml_config.TOOL_REGISTRY')
    def test_validate_tool_availability(self, mock_registry):
        """Test validating tool availability."""
        # Mock tool registry to return specific tools
        mock_registry.list_available_tools.return_value = ['web_search', 'doc_writer']
        
        # Valid configuration with available tools
        valid_config = {
            'agents': [
                {
                    'name': 'test_agent',
                    'role': 'Test Role',
                    'goal': 'Test goal',
                    'backstory': 'Test backstory',
                    'tools': ['web_search']  # Available tool
                }
            ],
            'tasks': [
                {
                    'description': 'Test task',
                    'expected_output': 'Test output',
                    'agent_name': 'test_agent'
                }
            ]
        }
        
        # Should not raise exception
        crew_config = self.yaml_system.validate_configuration(valid_config)
        self.assertIsInstance(crew_config, CrewConfig)
        
        # Invalid configuration with unavailable tools
        invalid_config = valid_config.copy()
        invalid_config['agents'][0]['tools'] = ['unavailable_tool']
        
        with self.assertRaises(YAMLConfigurationError):
            self.yaml_system.validate_configuration(invalid_config)


class TestCrewAIObjectGenerator(unittest.TestCase):
    """Unit tests for CrewAI Object Generator."""
    
    def setUp(self):
        """Set up test environment."""
        # Mock CrewAI availability
        self.crewai_available_patcher = patch('dirigent_ai.yaml_config.CREWAI_AVAILABLE', True)
        self.crewai_available_patcher.start()
        
        # Mock CrewAI classes
        self.mock_agent_class = patch('dirigent_ai.yaml_config.Agent').start()
        self.mock_task_class = patch('dirigent_ai.yaml_config.Task').start()
        self.mock_crew_class = patch('dirigent_ai.yaml_config.Crew').start()
        
        # Mock tool registry
        self.mock_registry = patch('dirigent_ai.yaml_config.TOOL_REGISTRY').start()
        self.mock_registry.get_tools.return_value = [MagicMock(), MagicMock()]
        
        self.generator = CrewAIObjectGenerator()
        
        # Sample configurations
        self.agent_config = AgentConfig(
            name='test_agent',
            role='Test Role',
            goal='Test goal',
            backstory='Test backstory',
            tools=['web_search', 'doc_writer']
        )
        
        self.task_config = TaskConfig(
            description='Test task description',
            expected_output='Test expected output',
            agent_name='test_agent'
        )
    
    def tearDown(self):
        """Clean up test environment."""
        patch.stopall()
    
    def test_generator_initialization(self):
        """Test generator initializes correctly."""
        self.assertIsInstance(self.generator, CrewAIObjectGenerator)
        self.assertTrue(hasattr(self.generator, 'logger'))
    
    def test_create_agent_from_config(self):
        """Test creating agent from configuration."""
        # Mock agent instance
        mock_agent = MagicMock()
        self.mock_agent_class.return_value = mock_agent
        
        # Create agent
        result = self.generator.create_agent_from_config(self.agent_config)
        
        # Verify agent creation
        self.assertEqual(result, mock_agent)
        self.mock_agent_class.assert_called_once()
        
        # Verify agent was called with correct parameters
        call_args = self.mock_agent_class.call_args
        self.assertEqual(call_args.kwargs['role'], 'Test Role')
        self.assertEqual(call_args.kwargs['goal'], 'Test goal')
        self.assertEqual(call_args.kwargs['backstory'], 'Test backstory')
    
    def test_create_task_from_config(self):
        """Test creating task from configuration."""
        # Mock task instance
        mock_task = MagicMock()
        self.mock_task_class.return_value = mock_task
        
        # Mock agent
        mock_agent = MagicMock()
        agents = {'test_agent': mock_agent}
        
        # Create task
        result = self.generator.create_task_from_config(self.task_config, agents)
        
        # Verify task creation
        self.assertEqual(result, mock_task)
        self.mock_task_class.assert_called_once()
        
        # Verify task was called with correct parameters
        call_args = self.mock_task_class.call_args
        self.assertEqual(call_args.kwargs['description'], 'Test task description')
        self.assertEqual(call_args.kwargs['expected_output'], 'Test expected output')
        self.assertEqual(call_args.kwargs['agent'], mock_agent)
    
    def test_create_task_from_config_missing_agent(self):
        """Test creating task with missing agent reference."""
        agents = {}  # Empty agents dict
        
        with self.assertRaises(YAMLConfigurationError):
            self.generator.create_task_from_config(self.task_config, agents)
    
    def test_create_agents_from_config(self):
        """Test creating multiple agents from crew configuration."""
        # Create crew config with multiple agents
        crew_config = CrewConfig(
            agents=[
                self.agent_config,
                AgentConfig(
                    name='agent2',
                    role='Role 2',
                    goal='Goal 2',
                    backstory='Backstory 2'
                )
            ],
            tasks=[]
        )
        
        # Mock agent instances
        mock_agent1 = MagicMock()
        mock_agent2 = MagicMock()
        self.mock_agent_class.side_effect = [mock_agent1, mock_agent2]
        
        # Create agents
        result = self.generator.create_agents_from_config(crew_config)
        
        # Verify results
        self.assertEqual(len(result), 2)
        self.assertEqual(result['test_agent'], mock_agent1)
        self.assertEqual(result['agent2'], mock_agent2)
        self.assertEqual(self.mock_agent_class.call_count, 2)
    
    def test_create_tasks_from_config(self):
        """Test creating multiple tasks from crew configuration."""
        # Create crew config with multiple tasks
        crew_config = CrewConfig(
            agents=[self.agent_config],
            tasks=[
                self.task_config,
                TaskConfig(
                    description='Task 2',
                    expected_output='Output 2',
                    agent_name='test_agent'
                )
            ]
        )
        
        # Mock task instances
        mock_task1 = MagicMock()
        mock_task2 = MagicMock()
        self.mock_task_class.side_effect = [mock_task1, mock_task2]
        
        # Mock agents
        mock_agent = MagicMock()
        agents = {'test_agent': mock_agent}
        
        # Create tasks
        result = self.generator.create_tasks_from_config(crew_config, agents)
        
        # Verify results
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0], mock_task1)
        self.assertEqual(result[1], mock_task2)
        self.assertEqual(self.mock_task_class.call_count, 2)
    
    def test_create_crew_from_config(self):
        """Test creating complete crew from configuration."""
        # Create crew config
        crew_config = CrewConfig(
            agents=[self.agent_config],
            tasks=[self.task_config]
        )
        
        # Mock instances
        mock_agent = MagicMock()
        mock_task = MagicMock()
        mock_crew = MagicMock()
        
        self.mock_agent_class.return_value = mock_agent
        self.mock_task_class.return_value = mock_task
        self.mock_crew_class.return_value = mock_crew
        
        # Create crew
        result = self.generator.create_crew_from_config(crew_config)
        
        # Verify crew creation
        self.assertEqual(result, mock_crew)
        self.mock_crew_class.assert_called_once()
        
        # Verify crew was called with correct parameters
        call_args = self.mock_crew_class.call_args
        self.assertEqual(call_args.kwargs['agents'], [mock_agent])
        self.assertEqual(call_args.kwargs['tasks'], [mock_task])
    
    def test_crewai_unavailable_error(self):
        """Test error handling when CrewAI is unavailable."""
        # Stop the CREWAI_AVAILABLE patch to simulate unavailability
        self.crewai_available_patcher.stop()
        
        with patch('dirigent_ai.yaml_config.CREWAI_AVAILABLE', False):
            with self.assertRaises(YAMLConfigurationError):
                CrewAIObjectGenerator()


class TestPydanticModels(unittest.TestCase):
    """Unit tests for Pydantic configuration models."""
    
    def test_agent_config_valid(self):
        """Test valid agent configuration."""
        config = AgentConfig(
            name='test_agent',
            role='Test Role',
            goal='Test goal',
            backstory='Test backstory',
            tools=['web_search']
        )
        
        self.assertEqual(config.name, 'test_agent')
        self.assertEqual(config.role, 'Test Role')
        self.assertEqual(config.tools, ['web_search'])
        self.assertTrue(config.verbose)  # Default value
    
    def test_agent_config_missing_required(self):
        """Test agent configuration with missing required fields."""
        with self.assertRaises(Exception):  # Pydantic ValidationError
            AgentConfig(
                name='test_agent'
                # Missing required fields
            )
    
    def test_task_config_valid(self):
        """Test valid task configuration."""
        config = TaskConfig(
            description='Test task',
            expected_output='Test output',
            agent_name='test_agent'
        )
        
        self.assertEqual(config.description, 'Test task')
        self.assertEqual(config.expected_output, 'Test output')
        self.assertEqual(config.agent_name, 'test_agent')
        self.assertEqual(config.dependencies, [])  # Default value
    
    def test_task_config_with_dependencies(self):
        """Test task configuration with dependencies."""
        config = TaskConfig(
            description='Test task',
            expected_output='Test output',
            agent_name='test_agent',
            dependencies=['other_task']
        )
        
        self.assertEqual(config.dependencies, ['other_task'])
    
    def test_crew_config_valid(self):
        """Test valid crew configuration."""
        agent_config = AgentConfig(
            name='test_agent',
            role='Test Role',
            goal='Test goal',
            backstory='Test backstory'
        )
        
        task_config = TaskConfig(
            description='Test task',
            expected_output='Test output',
            agent_name='test_agent'
        )
        
        crew_config = CrewConfig(
            agents=[agent_config],
            tasks=[task_config]
        )
        
        self.assertEqual(len(crew_config.agents), 1)
        self.assertEqual(len(crew_config.tasks), 1)
        self.assertTrue(crew_config.verbose)  # Default value
        self.assertFalse(crew_config.memory)  # Default value


def run_unit_tests():
    """Run all unit tests."""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestToolRegistry,
        TestYAMLConfigSystem,
        TestCrewAIObjectGenerator,
        TestPydanticModels
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    print("Running Dirigent AI Core Components Unit Tests")
    print("=" * 60)
    
    success = run_unit_tests()
    
    print("\n" + "=" * 60)
    if success:
        print("✓ All unit tests passed!")
        sys.exit(0)
    else:
        print("✗ Some unit tests failed!")
        sys.exit(1)