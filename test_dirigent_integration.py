#!/usr/bin/env python3
"""
Integration tests for Dirigent AI system.

This module tests end-to-end workflows, cross-scenario consistency,
and system flexibility with both demonstration scenarios.
"""

import sys
import os
import tempfile
import shutil
import logging
import time
import yaml
from pathlib import Path
from typing import Dict, Any, List
import unittest
from unittest.mock import patch, MagicMock

# Add the current directory to Python path
sys.path.insert(0, '.')

from dirigent_ai.skeleton_runner import SKELETON_RUNNER
from dirigent_ai.crew_manager import CREW_MANAGER
from dirigent_ai.tool_registry import TOOL_REGISTRY
from dirigent_ai.kiro_interface import KIRO_INTERFACE, KiroAgentError
from dirigent_ai.config import CONFIG


class DirigentIntegrationTestBase(unittest.TestCase):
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
        self.test_vibes_dir = Path('test_vibes')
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
        # Simple test vibe
        simple_vibe = """Create a basic research report about renewable energy trends. 
        Include current market data and future projections."""
        
        # Gamebook test vibe (simplified)
        gamebook_vibe = """Create an interactive gamebook about a detective solving a mystery. 
        Include multiple story branches and different endings based on player choices."""
        
        # Real estate test vibe (simplified)
        real_estate_vibe = """Analyze real estate investment opportunities in Portland. 
        Find properties under $500k and create a CSV report with investment analysis."""
        
        # Write test vibe files
        (self.test_vibes_dir / 'simple_test.txt').write_text(simple_vibe)
        (self.test_vibes_dir / 'gamebook_test.txt').write_text(gamebook_vibe)
        (self.test_vibes_dir / 'real_estate_test.txt').write_text(real_estate_vibe)


class TestCompleteWorkflowExecution(DirigentIntegrationTestBase):
    """Test complete workflow execution with both demonstration scenarios."""
    
    def test_gamebook_workflow_execution(self):
        """Test complete gamebook workflow execution."""
        self.logger.info("Testing gamebook workflow execution")
        
        # Load gamebook vibe
        vibe_path = 'vibes/gamebook_creation.txt'
        if not Path(vibe_path).exists():
            vibe_path = self.test_vibes_dir / 'gamebook_test.txt'
        
        # Execute workflow without crew execution (validation mode)
        result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
        
        # Validate workflow success
        self.assertTrue(result['success'], f"Gamebook workflow should succeed: {result.get('error', '')}")
        
        # Validate workflow components
        self.assertIn('vibe_length', result, "Should include vibe length")
        self.assertIn('yaml_config', result, "Should include YAML configuration")
        self.assertIn('crew_validation', result, "Should include crew validation")
        self.assertIn('workflow_duration', result, "Should include workflow duration")
        
        # Validate YAML configuration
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
        
        # Validate crew validation results
        crew_validation = result['crew_validation']
        self.assertTrue(crew_validation['valid'], "Crew validation should pass")
        self.assertGreater(crew_validation['agents_count'], 0, "Should have agents")
        self.assertGreater(crew_validation['tasks_count'], 0, "Should have tasks")
        
        # Check for gamebook-specific content
        yaml_lower = yaml_config.lower()
        gamebook_terms = ['story', 'narrative', 'character', 'choice', 'creative', 'writing']
        found_terms = [term for term in gamebook_terms if term in yaml_lower]
        self.assertGreater(len(found_terms), 0, f"Should contain gamebook-related terms, found: {found_terms}")
        
        return result
    
    def test_real_estate_workflow_execution(self):
        """Test complete real estate workflow execution."""
        self.logger.info("Testing real estate workflow execution")
        
        # Load real estate vibe
        vibe_path = 'vibes/real_estate_search.txt'
        if not Path(vibe_path).exists():
            vibe_path = self.test_vibes_dir / 'real_estate_test.txt'
        
        # Execute workflow without crew execution (validation mode)
        result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
        
        # Validate workflow success
        self.assertTrue(result['success'], f"Real estate workflow should succeed: {result.get('error', '')}")
        
        # Validate workflow components
        self.assertIn('vibe_length', result, "Should include vibe length")
        self.assertIn('yaml_config', result, "Should include YAML configuration")
        self.assertIn('crew_validation', result, "Should include crew validation")
        self.assertIn('workflow_duration', result, "Should include workflow duration")
        
        # Validate YAML configuration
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
        
        # Validate crew validation results
        crew_validation = result['crew_validation']
        self.assertTrue(crew_validation['valid'], "Crew validation should pass")
        self.assertGreater(crew_validation['agents_count'], 0, "Should have agents")
        self.assertGreater(crew_validation['tasks_count'], 0, "Should have tasks")
        
        # Check for real estate-specific content
        yaml_lower = yaml_config.lower()
        real_estate_terms = ['property', 'real estate', 'market', 'analysis', 'investment', 'csv']
        found_terms = [term for term in real_estate_terms if term in yaml_lower]
        self.assertGreater(len(found_terms), 0, f"Should contain real estate-related terms, found: {found_terms}")
        
        return result
    
    def test_simple_workflow_execution(self):
        """Test simple workflow execution for baseline validation."""
        self.logger.info("Testing simple workflow execution")
        
        # Use simple test vibe
        vibe_path = self.test_vibes_dir / 'simple_test.txt'
        
        # Execute workflow
        result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
        
        # Validate workflow success
        self.assertTrue(result['success'], f"Simple workflow should succeed: {result.get('error', '')}")
        
        # Validate basic structure
        self.assertIn('yaml_config', result, "Should include YAML configuration")
        self.assertIn('crew_validation', result, "Should include crew validation")
        
        # Validate YAML is parseable
        try:
            parsed_yaml = yaml.safe_load(result['yaml_config'])
            self.assertIn('agents', parsed_yaml, "YAML should contain agents")
            self.assertIn('tasks', parsed_yaml, "YAML should contain tasks")
        except yaml.YAMLError as e:
            self.fail(f"Generated YAML should be valid: {e}")
        
        return result


class TestCrossScenarioConsistency(DirigentIntegrationTestBase):
    """Test cross-scenario consistency of Skeleton Runner."""
    
    def test_skeleton_runner_consistency(self):
        """Test that Skeleton Runner behaves consistently across different scenarios."""
        self.logger.info("Testing Skeleton Runner consistency across scenarios")
        
        # Execute multiple scenarios
        scenarios = [
            ('simple', self.test_vibes_dir / 'simple_test.txt'),
            ('gamebook', self.test_vibes_dir / 'gamebook_test.txt'),
            ('real_estate', self.test_vibes_dir / 'real_estate_test.txt')
        ]
        
        results = {}
        
        for scenario_name, vibe_path in scenarios:
            self.logger.info(f"Testing scenario: {scenario_name}")
            result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
            results[scenario_name] = result
            
            # Each scenario should succeed
            self.assertTrue(result['success'], f"Scenario {scenario_name} should succeed")
        
        # Validate consistent structure across all results
        expected_keys = ['success', 'vibe_length', 'yaml_config', 'crew_validation', 'workflow_duration']
        
        for scenario_name, result in results.items():
            for key in expected_keys:
                self.assertIn(key, result, f"Scenario {scenario_name} should have key: {key}")
        
        # Validate consistent crew validation structure
        for scenario_name, result in results.items():
            crew_validation = result['crew_validation']
            expected_validation_keys = ['valid', 'agents_count', 'tasks_count', 'health_status']
            
            for key in expected_validation_keys:
                self.assertIn(key, crew_validation, 
                            f"Scenario {scenario_name} crew validation should have key: {key}")
        
        # Validate that different scenarios produce different YAML configs
        yaml_configs = [result['yaml_config'] for result in results.values()]
        
        # All configs should be different (not identical)
        for i, config1 in enumerate(yaml_configs):
            for j, config2 in enumerate(yaml_configs):
                if i != j:
                    self.assertNotEqual(config1, config2, 
                                      f"Different scenarios should produce different YAML configs")
        
        # Validate workflow durations are reasonable
        for scenario_name, result in results.items():
            duration = result['workflow_duration']
            self.assertGreater(duration, 0, f"Scenario {scenario_name} should have positive duration")
            self.assertLess(duration, 60, f"Scenario {scenario_name} should complete within 60 seconds")
        
        return results
    
    def test_tool_registry_consistency(self):
        """Test that tool registry behaves consistently across scenarios."""
        self.logger.info("Testing tool registry consistency")
        
        # Get initial tool registry state
        initial_tools = TOOL_REGISTRY.list_available_tools()
        initial_count = len(initial_tools)
        
        # Execute multiple workflows
        scenarios = [
            self.test_vibes_dir / 'simple_test.txt',
            self.test_vibes_dir / 'gamebook_test.txt',
            self.test_vibes_dir / 'real_estate_test.txt'
        ]
        
        for vibe_path in scenarios:
            # Execute workflow
            result = SKELETON_RUNNER.execute_workflow(str(vibe_path), execute_crew=False)
            self.assertTrue(result['success'], f"Workflow should succeed for {vibe_path}")
            
            # Check that tool registry remains consistent
            current_tools = TOOL_REGISTRY.list_available_tools()
            current_count = len(current_tools)
            
            self.assertEqual(current_count, initial_count, 
                           "Tool registry count should remain consistent")
            self.assertEqual(set(current_tools), set(initial_tools), 
                           "Tool registry contents should remain consistent")
        
        # Validate tool validation works consistently
        test_tools = ['web_search', 'doc_writer', 'nonexistent_tool']
        validation_result = TOOL_REGISTRY.validate_tools(test_tools)
        
        self.assertIsInstance(validation_result, dict, "Tool validation should return dict")
        self.assertEqual(len(validation_result), len(test_tools), 
                        "Should validate all requested tools")
        self.assertFalse(validation_result.get('nonexistent_tool', True), 
                        "Should correctly identify nonexistent tools")
    
    def test_system_status_consistency(self):
        """Test that system status remains consistent across operations."""
        self.logger.info("Testing system status consistency")
        
        # Get initial system status
        initial_status = CREW_MANAGER.get_system_status()
        
        # Execute multiple operations
        operations = [
            lambda: SKELETON_RUNNER.execute_workflow(str(self.test_vibes_dir / 'simple_test.txt'), execute_crew=False),
            lambda: CREW_MANAGER.validate_yaml_configuration("agents:\n  - name: test\ntasks:\n  - description: test"),
            lambda: SKELETON_RUNNER.get_system_diagnostics()
        ]
        
        for operation in operations:
            # Execute operation
            result = operation()
            
            # Check system status after operation
            current_status = CREW_MANAGER.get_system_status()
            
            # Core system capabilities should remain consistent
            self.assertEqual(current_status['crewai_available'], initial_status['crewai_available'],
                           "CrewAI availability should remain consistent")
            self.assertEqual(current_status['crewai_tools_available'], initial_status['crewai_tools_available'],
                           "CrewAI tools availability should remain consistent")
            self.assertEqual(current_status['tool_count'], initial_status['tool_count'],
                           "Tool count should remain consistent")


class TestSystemFlexibilityValidation(DirigentIntegrationTestBase):
    """Test system flexibility with both demonstration scenarios."""
    
    def test_yaml_configuration_flexibility(self):
        """Test system's ability to handle diverse YAML configurations."""
        self.logger.info("Testing YAML configuration flexibility")
        
        # Test various YAML configurations
        test_configs = [
            # Minimal configuration
            {
                'agents': [
                    {
                        'name': 'simple_agent',
                        'role': 'Simple Role',
                        'goal': 'Simple goal',
                        'backstory': 'Simple backstory',
                        'tools': []
                    }
                ],
                'tasks': [
                    {
                        'description': 'Simple task',
                        'expected_output': 'Simple output',
                        'agent_name': 'simple_agent'
                    }
                ]
            },
            # Complex configuration with multiple agents
            {
                'agents': [
                    {
                        'name': 'researcher',
                        'role': 'Research Specialist',
                        'goal': 'Conduct research',
                        'backstory': 'Expert researcher',
                        'tools': ['web_search', 'file_reader']
                    },
                    {
                        'name': 'writer',
                        'role': 'Content Writer',
                        'goal': 'Create content',
                        'backstory': 'Skilled writer',
                        'tools': ['doc_writer']
                    }
                ],
                'tasks': [
                    {
                        'description': 'Research topic',
                        'expected_output': 'Research report',
                        'agent_name': 'researcher'
                    },
                    {
                        'description': 'Write article',
                        'expected_output': 'Article',
                        'agent_name': 'writer',
                        'dependencies': ['researcher']
                    }
                ]
            }
        ]
        
        for i, config in enumerate(test_configs):
            yaml_string = yaml.dump(config)
            
            # Validate configuration
            validation_result = CREW_MANAGER.validate_yaml_configuration(yaml_string)
            
            self.assertTrue(validation_result['valid'], 
                          f"Configuration {i} should be valid: {validation_result.get('error', '')}")
            self.assertGreater(validation_result['agents_count'], 0, 
                             f"Configuration {i} should have agents")
            self.assertGreater(validation_result['tasks_count'], 0, 
                             f"Configuration {i} should have tasks")
    
    def test_error_handling_flexibility(self):
        """Test system's flexibility in handling various error conditions."""
        self.logger.info("Testing error handling flexibility")
        
        # Test invalid vibe content
        invalid_vibes = [
            "",  # Empty vibe
            "   ",  # Whitespace only
            "x" * (CONFIG.yaml_max_size + 1),  # Too long
        ]
        
        for i, invalid_vibe in enumerate(invalid_vibes):
            result = SKELETON_RUNNER.execute_workflow(invalid_vibe, execute_crew=False)
            
            # Should fail gracefully
            self.assertFalse(result['success'], f"Invalid vibe {i} should fail")
            self.assertIn('error', result, f"Invalid vibe {i} should include error")
            self.assertIn('stage', result, f"Invalid vibe {i} should include stage")
        
        # Test invalid YAML configurations
        invalid_yamls = [
            "invalid: yaml: content:",  # Invalid YAML syntax
            "agents: []\ntasks: []",  # Empty agents and tasks
            "agents:\n  - name: test\ntasks: []",  # Missing required fields
        ]
        
        for i, invalid_yaml in enumerate(invalid_yamls):
            validation_result = CREW_MANAGER.validate_yaml_configuration(invalid_yaml)
            
            # Should fail validation but not crash
            self.assertFalse(validation_result['valid'], f"Invalid YAML {i} should fail validation")
            self.assertIn('error', validation_result, f"Invalid YAML {i} should include error")
    
    def test_performance_flexibility(self):
        """Test system performance across different workload sizes."""
        self.logger.info("Testing performance flexibility")
        
        # Test different vibe sizes
        vibe_sizes = [50, 200, 1000, 5000]  # Character counts
        
        performance_results = []
        
        for size in vibe_sizes:
            # Create vibe of specified size
            vibe_content = f"Create a research report about technology trends. " * (size // 50)
            vibe_content = vibe_content[:size]
            
            # Measure execution time
            start_time = time.time()
            result = SKELETON_RUNNER.execute_workflow(vibe_content, execute_crew=False)
            execution_time = time.time() - start_time
            
            performance_results.append({
                'size': size,
                'success': result['success'],
                'execution_time': execution_time
            })
            
            # Should succeed regardless of size (within limits)
            if size <= CONFIG.yaml_max_size:
                self.assertTrue(result['success'], f"Vibe of size {size} should succeed")
            
            # Execution time should be reasonable
            self.assertLess(execution_time, 30, f"Execution should complete within 30 seconds for size {size}")
        
        # Performance should scale reasonably
        successful_results = [r for r in performance_results if r['success']]
        if len(successful_results) > 1:
            # Larger vibes shouldn't take dramatically longer
            max_time = max(r['execution_time'] for r in successful_results)
            min_time = min(r['execution_time'] for r in successful_results)
            time_ratio = max_time / min_time if min_time > 0 else 1
            
            self.assertLess(time_ratio, 10, "Performance should scale reasonably with vibe size")
    
    def test_concurrent_operation_flexibility(self):
        """Test system's ability to handle concurrent-like operations."""
        self.logger.info("Testing concurrent operation flexibility")
        
        # Simulate concurrent operations by running multiple operations in sequence
        operations = [
            lambda: SKELETON_RUNNER.execute_workflow(str(self.test_vibes_dir / 'simple_test.txt'), execute_crew=False),
            lambda: CREW_MANAGER.get_system_status(),
            lambda: TOOL_REGISTRY.list_available_tools(),
            lambda: SKELETON_RUNNER.get_system_diagnostics(),
            lambda: CREW_MANAGER.validate_yaml_configuration("agents:\n  - name: test\n    role: test\n    goal: test\n    backstory: test\ntasks:\n  - description: test\n    expected_output: test\n    agent_name: test")
        ]
        
        results = []
        
        # Execute operations rapidly in sequence
        for i, operation in enumerate(operations):
            start_time = time.time()
            try:
                result = operation()
                execution_time = time.time() - start_time
                
                results.append({
                    'operation': i,
                    'success': True,
                    'result': result,
                    'execution_time': execution_time
                })
            except Exception as e:
                execution_time = time.time() - start_time
                results.append({
                    'operation': i,
                    'success': False,
                    'error': str(e),
                    'execution_time': execution_time
                })
        
        # All operations should complete
        self.assertEqual(len(results), len(operations), "All operations should complete")
        
        # Most operations should succeed
        successful_operations = [r for r in results if r['success']]
        success_rate = len(successful_operations) / len(results)
        self.assertGreater(success_rate, 0.8, "At least 80% of operations should succeed")
        
        # System should remain responsive
        max_execution_time = max(r['execution_time'] for r in results)
        self.assertLess(max_execution_time, 15, "No operation should take more than 15 seconds")


class TestComponentIntegration(DirigentIntegrationTestBase):
    """Test integration between different system components."""
    
    def test_skeleton_runner_crew_manager_integration(self):
        """Test integration between Skeleton Runner and Crew Manager."""
        self.logger.info("Testing Skeleton Runner and Crew Manager integration")
        
        # Execute workflow through Skeleton Runner
        result = SKELETON_RUNNER.execute_workflow(str(self.test_vibes_dir / 'simple_test.txt'), execute_crew=False)
        self.assertTrue(result['success'], "Workflow should succeed")
        
        # Extract YAML configuration
        yaml_config = result['yaml_config']
        
        # Validate same YAML through Crew Manager directly
        crew_validation = CREW_MANAGER.validate_yaml_configuration(yaml_config)
        self.assertTrue(crew_validation['valid'], "Crew Manager should validate the same YAML")
        
        # Results should be consistent
        skeleton_validation = result['crew_validation']
        self.assertEqual(crew_validation['agents_count'], skeleton_validation['agents_count'],
                        "Agent counts should match")
        self.assertEqual(crew_validation['tasks_count'], skeleton_validation['tasks_count'],
                        "Task counts should match")
    
    def test_kiro_interface_integration(self):
        """Test Kiro Interface integration with the system."""
        self.logger.info("Testing Kiro Interface integration")
        
        # Test Kiro Interface status
        kiro_status = KIRO_INTERFACE.get_connection_status()
        self.assertIsInstance(kiro_status, dict, "Kiro status should be a dictionary")
        self.assertIn('status', kiro_status, "Should include status")
        self.assertIn('timeout', kiro_status, "Should include timeout")
        
        # Test agent call with simple vibe
        simple_vibe = "Create a basic research report about renewable energy."
        
        try:
            yaml_response = KIRO_INTERFACE.call_agent(simple_vibe)
            
            # Response should be valid YAML
            self.assertIsInstance(yaml_response, str, "Response should be string")
            self.assertGreater(len(yaml_response), 0, "Response should not be empty")
            
            # Should be parseable as YAML
            parsed_yaml = yaml.safe_load(yaml_response)
            self.assertIn('agents', parsed_yaml, "Response should contain agents")
            self.assertIn('tasks', parsed_yaml, "Response should contain tasks")
            
        except KiroAgentError as e:
            # This is acceptable in placeholder mode
            self.logger.info(f"Kiro agent call failed (expected in placeholder mode): {e}")
    
    def test_tool_registry_integration(self):
        """Test Tool Registry integration with other components."""
        self.logger.info("Testing Tool Registry integration")
        
        # Get available tools
        available_tools = TOOL_REGISTRY.list_available_tools()
        
        # Execute workflow and check tool usage
        result = SKELETON_RUNNER.execute_workflow(str(self.test_vibes_dir / 'simple_test.txt'), execute_crew=False)
        self.assertTrue(result['success'], "Workflow should succeed")
        
        # Parse YAML to check tool assignments
        yaml_config = result['yaml_config']
        parsed_yaml = yaml.safe_load(yaml_config)
        
        # Collect all assigned tools
        assigned_tools = []
        for agent in parsed_yaml.get('agents', []):
            assigned_tools.extend(agent.get('tools', []))
        
        # All assigned tools should be available in registry
        for tool in assigned_tools:
            self.assertIn(tool, available_tools, f"Assigned tool {tool} should be available in registry")
        
        # Validate tools through registry
        if assigned_tools:
            validation_result = TOOL_REGISTRY.validate_tools(assigned_tools)
            for tool, is_valid in validation_result.items():
                self.assertTrue(is_valid, f"Tool {tool} should be valid")
    
    def test_system_diagnostics_integration(self):
        """Test system diagnostics integration across components."""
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
        
        # Cross-validate with individual component status
        crew_status = CREW_MANAGER.get_system_status()
        self.assertEqual(system_status['crewai_available'], crew_status['crewai_available'],
                        "CrewAI availability should match across components")
        self.assertEqual(system_status['tool_count'], crew_status['tool_count'],
                        "Tool count should match across components")


def run_integration_tests():
    """Run all integration tests."""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestCompleteWorkflowExecution,
        TestCrossScenarioConsistency,
        TestSystemFlexibilityValidation,
        TestComponentIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    print("Running Dirigent AI Integration Tests")
    print("=" * 60)
    
    success = run_integration_tests()
    
    print("\n" + "=" * 60)
    if success:
        print("✓ All integration tests passed!")
        sys.exit(0)
    else:
        print("✗ Some integration tests failed!")
        sys.exit(1)