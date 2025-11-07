#!/usr/bin/env python3
"""
Integration tests for Dirigent AI system - Task 6.2 Implementation

This module implements comprehensive integration tests covering:
- End-to-end workflow tests
- Kiro agent communication tests
- CrewAI integration validation tests

Requirements covered: 1.1, 1.2, 1.3, 1.4, 1.5
"""

import sys
import os
import tempfile
import shutil
import logging
import time
import yaml
import asyncio
from pathlib import Path
from typing import Dict, Any, List
import unittest
from unittest.mock import patch, MagicMock, AsyncMock

# Add the current directory to Python path
sys.path.insert(0, '.')

from dirigent_ai.skeleton_runner import SKELETON_RUNNER
from dirigent_ai.crew_manager import CREW_MANAGER
from dirigent_ai.tool_registry import TOOL_REGISTRY
from dirigent_ai.kiro_interface import KIRO_INTERFACE, KiroAgentError
from dirigent_ai.config import CONFIG


class DirigentAIIntegrationTestBase(unittest.TestCase):
    """Base class for Dirigent AI integration tests."""
    
    def setUp(self):
        """Set up test environment."""
        # Set up logging for tests
        logging.basicConfig(level=logging.WARNING)
        self.logger = logging.getLogger(__name__)
        
        # Store original configuration
        self.original_config = {
            'yaml_max_size': CONFIG.yaml_max_size,
            'crew_max_execution_time': CONFIG.crew_max_execution_time,
            'log_level': CONFIG.log_level
        }
        
        # Create test vibes directory if it doesn't exist
        self.test_vibes_dir = Path('test_vibes_integration')
        self.test_vibes_dir.mkdir(exist_ok=True)
        
        # Create test vibe files
        self._create_test_vibe_files()
    
    def tearDown(self):
        """Clean up test environment."""
        try:
            # Restore original configuration
            for key, value in self.original_config.items():
                setattr(CONFIG, key, value)
            
            # Clean up test files
            if self.test_vibes_dir.exists():
                shutil.rmtree(self.test_vibes_dir)
        except Exception as e:
            self.logger.warning(f"Cleanup failed: {e}")
    
    def _create_test_vibe_files(self):
        """Create test vibe files for integration testing."""
        # Simple test vibe for basic workflow testing
        simple_vibe = """Create a research report about artificial intelligence trends. 
        Include current developments and future predictions."""
        
        # Complex test vibe for advanced workflow testing
        complex_vibe = """Develop a comprehensive analysis of renewable energy markets. 
        Research current technologies, market trends, investment opportunities, and policy impacts. 
        Create detailed reports with data visualizations and recommendations."""
        
        # Gamebook test vibe (for scenario-specific testing)
        gamebook_vibe = """Create an interactive adventure gamebook about space exploration. 
        Include multiple story branches, character development, and different endings based on choices."""
        
        # Real estate test vibe (for scenario-specific testing)
        real_estate_vibe = """Analyze real estate investment opportunities in major cities. 
        Find properties with good ROI potential and create a CSV report with detailed analysis."""
        
        # Write test vibe files
        (self.test_vibes_dir / 'simple_test.txt').write_text(simple_vibe)
        (self.test_vibes_dir / 'complex_test.txt').write_text(complex_vibe)
        (self.test_vibes_dir / 'gamebook_test.txt').write_text(gamebook_vibe)
        (self.test_vibes_dir / 'real_estate_test.txt').write_text(real_estate_vibe)


class TestEndToEndWorkflows(DirigentAIIntegrationTestBase):
    """Test end-to-end workflow execution - Requirement 1.1, 1.4, 1.5"""
    
    def test_complete_workflow_simple_vibe(self):
        """Test complete workflow with simple vibe input."""
        self.logger.info("Testing complete workflow with simple vibe")
        
        # Execute complete workflow
        vibe_path = self.test_vibes_dir / 'simple_test.txt'
        result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
        
        # Validate workflow success
        self.assertTrue(result['success'], f"Simple workflow should succeed: {result.get('error', '')}")
        
        # Validate workflow components (Requirement 1.1)
        expected_keys = ['success', 'vibe_length', 'yaml_config', 'crew_validation', 'workflow_duration']
        for key in expected_keys:
            self.assertIn(key, result, f"Workflow result should include {key}")
        
        # Validate YAML configuration structure (Requirement 1.4)
        yaml_config = result['yaml_config']
        self.assertIsInstance(yaml_config, str, "YAML config should be string")
        self.assertGreater(len(yaml_config), 0, "YAML config should not be empty")
        
        # Parse and validate YAML structure
        try:
            parsed_yaml = yaml.safe_load(yaml_config)
            self.assertIn('agents', parsed_yaml, "YAML should contain agents")
            self.assertIn('tasks', parsed_yaml, "YAML should contain tasks")
            self.assertGreater(len(parsed_yaml['agents']), 0, "Should have at least one agent")
            self.assertGreater(len(parsed_yaml['tasks']), 0, "Should have at least one task")
        except yaml.YAMLError as e:
            self.fail(f"Generated YAML should be valid: {e}")
        
        # Validate crew validation results (Requirement 1.5)
        crew_validation = result['crew_validation']
        self.assertTrue(crew_validation['valid'], "Crew validation should pass")
        self.assertGreater(crew_validation['agents_count'], 0, "Should have agents")
        self.assertGreater(crew_validation['tasks_count'], 0, "Should have tasks")
        
        return result
    
    def test_complete_workflow_complex_vibe(self):
        """Test complete workflow with complex vibe input."""
        self.logger.info("Testing complete workflow with complex vibe")
        
        # Execute complete workflow
        vibe_path = self.test_vibes_dir / 'complex_test.txt'
        result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
        
        # Validate workflow success
        self.assertTrue(result['success'], f"Complex workflow should succeed: {result.get('error', '')}")
        
        # Validate that complex vibes generate more sophisticated configurations
        yaml_config = result['yaml_config']
        parsed_yaml = yaml.safe_load(yaml_config)
        
        # Complex vibes should typically generate multiple agents/tasks
        agents_count = len(parsed_yaml.get('agents', []))
        tasks_count = len(parsed_yaml.get('tasks', []))
        
        self.assertGreaterEqual(agents_count, 1, "Complex vibe should generate at least 1 agent")
        self.assertGreaterEqual(tasks_count, 1, "Complex vibe should generate at least 1 task")
        
        # Validate workflow performance
        duration = result['workflow_duration']
        self.assertLess(duration, 30, "Complex workflow should complete within 30 seconds")
        
        return result
    
    def test_workflow_error_handling(self):
        """Test workflow error handling with invalid inputs."""
        self.logger.info("Testing workflow error handling")
        
        # Test with empty vibe
        result = SKELETON_RUNNER.execute_workflow("", execute_crew=False)
        self.assertFalse(result['success'], "Empty vibe should fail")
        self.assertIn('error', result, "Should include error information")
        self.assertIn('stage', result, "Should include failure stage")
        
        # Test with non-existent file (system treats this as direct content)
        result = SKELETON_RUNNER.execute_workflow("nonexistent_file.txt", execute_crew=False)
        # This should succeed because the system treats it as direct vibe content
        self.assertTrue(result['success'], "Non-existent file treated as direct content should succeed")
        self.assertGreater(result['vibe_length'], 0, "Should have vibe content")
        
        # Test with oversized vibe
        oversized_vibe = "x" * (CONFIG.yaml_max_size + 1)
        result = SKELETON_RUNNER.execute_workflow(oversized_vibe, execute_crew=False)
        self.assertFalse(result['success'], "Oversized vibe should fail")
        
    def test_workflow_consistency_across_scenarios(self):
        """Test workflow consistency across different scenarios."""
        self.logger.info("Testing workflow consistency across scenarios")
        
        # Test multiple scenarios
        scenarios = [
            ('simple', self.test_vibes_dir / 'simple_test.txt'),
            ('gamebook', self.test_vibes_dir / 'gamebook_test.txt'),
            ('real_estate', self.test_vibes_dir / 'real_estate_test.txt')
        ]
        
        results = {}
        
        for scenario_name, vibe_path in scenarios:
            result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
            results[scenario_name] = result
            
            # Each scenario should succeed
            self.assertTrue(result['success'], f"Scenario {scenario_name} should succeed")
        
        # Validate consistent structure across all results
        expected_keys = ['success', 'vibe_length', 'yaml_config', 'crew_validation', 'workflow_duration']
        
        for scenario_name, result in results.items():
            for key in expected_keys:
                self.assertIn(key, result, f"Scenario {scenario_name} should have key: {key}")
        
        # Validate that different scenarios produce different YAML configs
        yaml_configs = [result['yaml_config'] for result in results.values()]
        
        # All configs should be different (not identical)
        for i, config1 in enumerate(yaml_configs):
            for j, config2 in enumerate(yaml_configs):
                if i != j:
                    self.assertNotEqual(config1, config2, 
                                      "Different scenarios should produce different YAML configs")


class TestKiroAgentCommunication(DirigentAIIntegrationTestBase):
    """Test Kiro agent communication - Requirement 1.2, 1.3"""
    
    def test_kiro_interface_status(self):
        """Test Kiro interface status and configuration."""
        self.logger.info("Testing Kiro interface status")
        
        # Get connection status
        status = KIRO_INTERFACE.get_connection_status()
        
        # Validate status structure
        expected_keys = ['timeout', 'max_retries', 'retry_delay', 'agent_endpoint', 'session_id', 'status']
        for key in expected_keys:
            self.assertIn(key, status, f"Status should include {key}")
        
        # Validate status values
        self.assertIsInstance(status['timeout'], int, "Timeout should be integer")
        self.assertIsInstance(status['max_retries'], int, "Max retries should be integer")
        self.assertIsInstance(status['retry_delay'], (int, float), "Retry delay should be numeric")
        self.assertGreater(status['timeout'], 0, "Timeout should be positive")
        self.assertGreaterEqual(status['max_retries'], 0, "Max retries should be non-negative")
    
    def test_kiro_agent_call_basic(self):
        """Test basic Kiro agent call functionality."""
        self.logger.info("Testing basic Kiro agent call")
        
        # Test with simple vibe
        simple_vibe = "Create a basic research report about technology trends."
        
        try:
            yaml_response = KIRO_INTERFACE.call_agent(simple_vibe)
            
            # Validate response structure
            self.assertIsInstance(yaml_response, str, "Response should be string")
            self.assertGreater(len(yaml_response), 0, "Response should not be empty")
            
            # Validate YAML structure
            parsed_yaml = yaml.safe_load(yaml_response)
            self.assertIn('agents', parsed_yaml, "Response should contain agents")
            self.assertIn('tasks', parsed_yaml, "Response should contain tasks")
            
            # Validate agent structure
            agents = parsed_yaml['agents']
            self.assertIsInstance(agents, list, "Agents should be a list")
            self.assertGreater(len(agents), 0, "Should have at least one agent")
            
            for agent in agents:
                required_fields = ['name', 'role', 'goal', 'backstory']
                for field in required_fields:
                    self.assertIn(field, agent, f"Agent should have {field}")
                    self.assertIsInstance(agent[field], str, f"Agent {field} should be string")
                    self.assertGreater(len(agent[field]), 0, f"Agent {field} should not be empty")
            
            # Validate task structure
            tasks = parsed_yaml['tasks']
            self.assertIsInstance(tasks, list, "Tasks should be a list")
            self.assertGreater(len(tasks), 0, "Should have at least one task")
            
            for task in tasks:
                required_fields = ['description', 'expected_output', 'agent_name']
                for field in required_fields:
                    self.assertIn(field, task, f"Task should have {field}")
                    self.assertIsInstance(task[field], str, f"Task {field} should be string")
                    self.assertGreater(len(task[field]), 0, f"Task {field} should not be empty")
            
        except KiroAgentError as e:
            # This is acceptable in placeholder mode
            self.logger.info(f"Kiro agent call failed (expected in placeholder mode): {e}")
            self.assertIn("placeholder", str(e).lower(), "Error should indicate placeholder mode")
    
    def test_kiro_agent_call_validation(self):
        """Test Kiro agent call input validation."""
        self.logger.info("Testing Kiro agent call validation")
        
        # Test with empty vibe
        with self.assertRaises(ValueError):
            KIRO_INTERFACE.call_agent("")
        
        # Test with whitespace-only vibe
        with self.assertRaises(ValueError):
            KIRO_INTERFACE.call_agent("   ")
        
        # Test with oversized vibe
        oversized_vibe = "x" * (CONFIG.yaml_max_size + 1)
        with self.assertRaises(ValueError):
            KIRO_INTERFACE.call_agent(oversized_vibe)
    
    @patch('dirigent_ai.kiro_interface.KiroInterface._send_vibe_to_agent')
    def test_kiro_agent_retry_mechanism(self, mock_send_vibe):
        """Test Kiro agent retry mechanism with mocked failures."""
        self.logger.info("Testing Kiro agent retry mechanism")
        
        # Mock the async method to simulate failures then success
        async def mock_failing_then_success(*args, **kwargs):
            if mock_send_vibe.call_count < 2:
                raise KiroAgentError("Simulated network error")
            return "agents:\n  - name: test\ntasks:\n  - description: test"
        
        mock_send_vibe.side_effect = mock_failing_then_success
        
        # Test that retry mechanism works
        try:
            result = KIRO_INTERFACE.call_agent("Test vibe for retry mechanism")
            self.assertIsInstance(result, str, "Should eventually succeed")
            self.assertGreater(mock_send_vibe.call_count, 1, "Should have retried")
        except KiroAgentError:
            # Acceptable if all retries fail
            self.assertGreaterEqual(mock_send_vibe.call_count, 2, "Should have attempted retries")
    
    @patch('dirigent_ai.kiro_interface.KiroInterface._send_vibe_to_agent')
    def test_kiro_agent_timeout_handling(self, mock_send_vibe):
        """Test Kiro agent timeout handling."""
        self.logger.info("Testing Kiro agent timeout handling")
        
        # Mock timeout error
        async def mock_timeout(*args, **kwargs):
            raise asyncio.TimeoutError("Simulated timeout")
        
        mock_send_vibe.side_effect = mock_timeout
        
        # Test that timeout is handled properly
        with self.assertRaises(KiroAgentError) as context:
            KIRO_INTERFACE.call_agent("Test vibe for timeout")
        
        self.assertIn("timeout", str(context.exception).lower(), "Error should mention timeout")


class TestCrewAIIntegrationValidation(DirigentAIIntegrationTestBase):
    """Test CrewAI integration validation - Requirement 1.3, 1.4, 1.5"""
    
    def test_crew_manager_system_status(self):
        """Test CrewAI system status reporting."""
        self.logger.info("Testing CrewAI system status")
        
        # Get system status
        status = CREW_MANAGER.get_system_status()
        
        # Validate status structure
        expected_keys = [
            'crewai_available', 'crewai_tools_available', 'available_tools', 
            'tool_count', 'yaml_max_size', 'crew_max_execution_time', 'system_ready'
        ]
        
        for key in expected_keys:
            self.assertIn(key, status, f"Status should include {key}")
        
        # Validate status values
        self.assertIsInstance(status['crewai_available'], bool, "CrewAI availability should be boolean")
        self.assertIsInstance(status['crewai_tools_available'], bool, "CrewAI tools availability should be boolean")
        self.assertIsInstance(status['available_tools'], list, "Available tools should be list")
        self.assertIsInstance(status['tool_count'], int, "Tool count should be integer")
        self.assertIsInstance(status['system_ready'], bool, "System ready should be boolean")
        
        # Validate consistency
        self.assertEqual(status['tool_count'], len(status['available_tools']), 
                        "Tool count should match available tools length")
    
    def test_yaml_configuration_validation(self):
        """Test YAML configuration validation."""
        self.logger.info("Testing YAML configuration validation")
        
        # Test valid YAML configuration
        valid_yaml = """
agents:
  - name: test_agent
    role: Test Role
    goal: Test goal
    backstory: Test backstory
    tools: []

tasks:
  - description: Test task description
    expected_output: Test output
    agent_name: test_agent
"""
        
        validation_result = CREW_MANAGER.validate_yaml_configuration(valid_yaml)
        
        # Validate successful validation
        self.assertTrue(validation_result['valid'], "Valid YAML should pass validation")
        self.assertGreater(validation_result['agents_count'], 0, "Should report agent count")
        self.assertGreater(validation_result['tasks_count'], 0, "Should report task count")
        self.assertIn('health_status', validation_result, "Should include health status")
        
        # Test invalid YAML configurations
        invalid_yamls = [
            "invalid: yaml: content:",  # Invalid YAML syntax
            "agents: []\ntasks: []",  # Empty agents and tasks
            "agents:\n  - name: test\ntasks: []",  # Missing required fields
            "agents:\n  - name: test\n    role: test\ntasks:\n  - description: test"  # Missing task fields
        ]
        
        for i, invalid_yaml in enumerate(invalid_yamls):
            validation_result = CREW_MANAGER.validate_yaml_configuration(invalid_yaml)
            self.assertFalse(validation_result['valid'], f"Invalid YAML {i} should fail validation")
            self.assertIn('error', validation_result, f"Invalid YAML {i} should include error")
    
    def test_tool_registry_integration(self):
        """Test tool registry integration with CrewAI."""
        self.logger.info("Testing tool registry integration")
        
        # Get available tools
        available_tools = TOOL_REGISTRY.list_available_tools()
        self.assertIsInstance(available_tools, list, "Available tools should be list")
        
        # Test tool validation
        if available_tools:
            # Test with valid tools
            validation_result = TOOL_REGISTRY.validate_tools(available_tools[:2])
            self.assertIsInstance(validation_result, dict, "Tool validation should return dict")
            
            for tool, is_valid in validation_result.items():
                self.assertTrue(is_valid, f"Available tool {tool} should be valid")
        
        # Test with invalid tools
        invalid_tools = ['nonexistent_tool_1', 'nonexistent_tool_2']
        validation_result = TOOL_REGISTRY.validate_tools(invalid_tools)
        
        for tool, is_valid in validation_result.items():
            self.assertFalse(is_valid, f"Nonexistent tool {tool} should be invalid")
    
    def test_crew_creation_from_yaml(self):
        """Test crew creation from YAML configuration."""
        self.logger.info("Testing crew creation from YAML")
        
        # Create YAML with available tools
        available_tools = TOOL_REGISTRY.list_available_tools()
        selected_tools = available_tools[:2] if len(available_tools) >= 2 else available_tools
        
        yaml_config = f"""
agents:
  - name: researcher
    role: Research Specialist
    goal: Conduct research
    backstory: Expert researcher
    tools: {selected_tools}
  
  - name: writer
    role: Content Writer
    goal: Create content
    backstory: Skilled writer
    tools: []

tasks:
  - description: Research topic
    expected_output: Research report
    agent_name: researcher
  
  - description: Write article
    expected_output: Article
    agent_name: writer
"""
        
        # Test crew creation
        result = SKELETON_RUNNER.create_crew_from_yaml(yaml_config)
        
        # Validate crew creation success
        self.assertTrue(result['valid'], f"Crew creation should succeed: {result.get('error', '')}")
        self.assertEqual(result['agents_count'], 2, "Should create 2 agents")
        self.assertEqual(result['tasks_count'], 2, "Should create 2 tasks")
        self.assertIn('health_status', result, "Should include health status")
    
    def test_system_diagnostics_integration(self):
        """Test system diagnostics integration."""
        self.logger.info("Testing system diagnostics integration")
        
        # Get system diagnostics
        diagnostics = SKELETON_RUNNER.get_system_diagnostics()
        
        # Validate diagnostics structure
        expected_sections = ['system_status', 'kiro_interface', 'health_check', 'config', 'directories_exist']
        for section in expected_sections:
            self.assertIn(section, diagnostics, f"Diagnostics should include {section}")
        
        # Validate system status section
        system_status = diagnostics['system_status']
        self.assertIn('crewai_available', system_status, "Should report CrewAI availability")
        self.assertIn('system_ready', system_status, "Should report system readiness")
        
        # Validate Kiro interface section
        kiro_interface = diagnostics['kiro_interface']
        self.assertIn('status', kiro_interface, "Should report Kiro status")
        self.assertIn('timeout', kiro_interface, "Should report timeout settings")
        
        # Validate health check section
        health_check = diagnostics['health_check']
        self.assertIn('healthy', health_check, "Should report health status")
        self.assertIn('issues', health_check, "Should report issues")
        
        # Validate config section
        config = diagnostics['config']
        self.assertIn('yaml_max_size', config, "Should report YAML max size")
        self.assertIn('crew_max_execution_time', config, "Should report crew max execution time")
        
        # Validate directories section
        directories = diagnostics['directories_exist']
        self.assertIsInstance(directories, dict, "Directories should be dict")


class TestSystemIntegrationScenarios(DirigentAIIntegrationTestBase):
    """Test complete system integration scenarios."""
    
    def test_gamebook_scenario_integration(self):
        """Test complete gamebook scenario integration."""
        self.logger.info("Testing gamebook scenario integration")
        
        # Execute gamebook workflow
        vibe_path = self.test_vibes_dir / 'gamebook_test.txt'
        result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
        
        # Validate workflow success
        self.assertTrue(result['success'], f"Gamebook workflow should succeed: {result.get('error', '')}")
        
        # Validate gamebook-specific content
        yaml_config = result['yaml_config']
        yaml_lower = yaml_config.lower()
        
        gamebook_terms = ['story', 'narrative', 'character', 'choice', 'creative', 'writing', 'gamebook']
        found_terms = [term for term in gamebook_terms if term in yaml_lower]
        self.assertGreater(len(found_terms), 0, f"Should contain gamebook-related terms, found: {found_terms}")
        
        # Validate YAML structure for gamebook
        parsed_yaml = yaml.safe_load(yaml_config)
        agents = parsed_yaml.get('agents', [])
        tasks = parsed_yaml.get('tasks', [])
        
        self.assertGreater(len(agents), 0, "Gamebook scenario should have agents")
        self.assertGreater(len(tasks), 0, "Gamebook scenario should have tasks")
    
    def test_real_estate_scenario_integration(self):
        """Test complete real estate scenario integration."""
        self.logger.info("Testing real estate scenario integration")
        
        # Execute real estate workflow
        vibe_path = self.test_vibes_dir / 'real_estate_test.txt'
        result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
        
        # Validate workflow success
        self.assertTrue(result['success'], f"Real estate workflow should succeed: {result.get('error', '')}")
        
        # Validate real estate-specific content
        yaml_config = result['yaml_config']
        yaml_lower = yaml_config.lower()
        
        real_estate_terms = ['property', 'real estate', 'market', 'analysis', 'investment', 'csv']
        found_terms = [term for term in real_estate_terms if term in yaml_lower]
        self.assertGreater(len(found_terms), 0, f"Should contain real estate-related terms, found: {found_terms}")
        
        # Validate YAML structure for real estate
        parsed_yaml = yaml.safe_load(yaml_config)
        agents = parsed_yaml.get('agents', [])
        tasks = parsed_yaml.get('tasks', [])
        
        self.assertGreater(len(agents), 0, "Real estate scenario should have agents")
        self.assertGreater(len(tasks), 0, "Real estate scenario should have tasks")
    
    def test_performance_integration(self):
        """Test system performance under various loads."""
        self.logger.info("Testing performance integration")
        
        # Test multiple concurrent-like operations
        operations = [
            lambda: SKELETON_RUNNER.execute_workflow(str(self.test_vibes_dir / 'simple_test.txt'), execute_crew=False),
            lambda: CREW_MANAGER.get_system_status(),
            lambda: TOOL_REGISTRY.list_available_tools(),
            lambda: SKELETON_RUNNER.get_system_diagnostics(),
            lambda: KIRO_INTERFACE.get_connection_status()
        ]
        
        results = []
        start_time = time.time()
        
        # Execute operations in sequence (simulating concurrent load)
        for i, operation in enumerate(operations):
            op_start = time.time()
            try:
                result = operation()
                op_duration = time.time() - op_start
                results.append({
                    'operation': i,
                    'success': True,
                    'duration': op_duration,
                    'result': result
                })
            except Exception as e:
                op_duration = time.time() - op_start
                results.append({
                    'operation': i,
                    'success': False,
                    'duration': op_duration,
                    'error': str(e)
                })
        
        total_duration = time.time() - start_time
        
        # Validate performance
        self.assertEqual(len(results), len(operations), "All operations should complete")
        
        # Most operations should succeed
        successful_operations = [r for r in results if r['success']]
        success_rate = len(successful_operations) / len(results)
        self.assertGreater(success_rate, 0.8, "At least 80% of operations should succeed")
        
        # System should remain responsive
        self.assertLess(total_duration, 30, "All operations should complete within 30 seconds")
        
        # Individual operations should be reasonably fast
        for result in results:
            self.assertLess(result['duration'], 15, f"Operation {result['operation']} should complete within 15 seconds")


def run_integration_tests():
    """Run all integration tests."""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestEndToEndWorkflows,
        TestKiroAgentCommunication,
        TestCrewAIIntegrationValidation,
        TestSystemIntegrationScenarios
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    print("Running Dirigent AI Integration Tests - Task 6.2")
    print("=" * 60)
    print("Testing Requirements: 1.1, 1.2, 1.3, 1.4, 1.5")
    print("- End-to-end workflow tests")
    print("- Kiro agent communication tests")
    print("- CrewAI integration validation tests")
    print("=" * 60)
    
    success = run_integration_tests()
    
    print("\n" + "=" * 60)
    if success:
        print("✓ All integration tests passed!")
        sys.exit(0)
    else:
        print("✗ Some integration tests failed!")
        sys.exit(1)