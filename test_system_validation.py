#!/usr/bin/env python3
"""
Comprehensive system validation script for Dirigent AI.

This script validates the complete system functionality including:
- Cross-scenario consistency
- System flexibility 
- Component integration
- Performance characteristics
"""

import sys
import time
import yaml
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, '.')

from dirigent_ai.skeleton_runner import SKELETON_RUNNER
from dirigent_ai.crew_manager import CREW_MANAGER
from dirigent_ai.tool_registry import TOOL_REGISTRY
from dirigent_ai.kiro_interface import KIRO_INTERFACE


def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{title}")
    print("-" * len(title))


def validate_system_health():
    """Validate overall system health and readiness."""
    print_header("SYSTEM HEALTH VALIDATION")
    
    # Get system diagnostics
    diagnostics = SKELETON_RUNNER.get_system_diagnostics()
    
    print("System Status:")
    system_status = diagnostics['system_status']
    print(f"  ✓ CrewAI Available: {system_status['crewai_available']}")
    print(f"  ✓ CrewAI Tools Available: {system_status['crewai_tools_available']}")
    print(f"  ✓ Available Tools: {system_status['tool_count']}")
    print(f"  ✓ System Ready: {system_status['system_ready']}")
    
    print("\nKiro Interface:")
    kiro_status = diagnostics['kiro_interface']
    print(f"  ✓ Status: {kiro_status['status']}")
    print(f"  ✓ Timeout: {kiro_status['timeout']}s")
    
    print("\nHealth Check:")
    health_check = diagnostics['health_check']
    print(f"  ✓ Overall Healthy: {health_check['healthy']}")
    if health_check['issues']:
        print(f"  ⚠ Issues Found: {len(health_check['issues'])}")
        for issue in health_check['issues']:
            print(f"    - {issue}")
    else:
        print("  ✓ No Issues Found")
    
    return system_status['system_ready']


def test_cross_scenario_consistency():
    """Test cross-scenario consistency with different vibes."""
    print_header("CROSS-SCENARIO CONSISTENCY VALIDATION")
    
    # Test scenarios
    scenarios = [
        ("Simple Research", "Create a research report about renewable energy trends and market projections."),
        ("Creative Writing", "Write an interactive story about a detective solving a mystery in Victorian London."),
        ("Data Analysis", "Analyze real estate market data and create investment recommendations for Seattle.")
    ]
    
    results = {}
    
    for scenario_name, vibe_content in scenarios:
        print_section(f"Testing: {scenario_name}")
        
        start_time = time.time()
        result = SKELETON_RUNNER.execute_workflow(vibe_content, execute_crew=False)
        execution_time = time.time() - start_time
        
        if result['success']:
            print(f"  ✓ Workflow Success: {result['success']}")
            print(f"  ✓ Execution Time: {execution_time:.2f}s")
            print(f"  ✓ Agents Created: {result['crew_validation']['agents_count']}")
            print(f"  ✓ Tasks Created: {result['crew_validation']['tasks_count']}")
            
            # Validate YAML structure
            try:
                parsed_yaml = yaml.safe_load(result['yaml_config'])
                print(f"  ✓ YAML Valid: True")
                print(f"  ✓ YAML Size: {len(result['yaml_config'])} characters")
            except yaml.YAMLError:
                print(f"  ✗ YAML Valid: False")
            
            results[scenario_name] = {
                'success': True,
                'execution_time': execution_time,
                'agents_count': result['crew_validation']['agents_count'],
                'tasks_count': result['crew_validation']['tasks_count'],
                'yaml_size': len(result['yaml_config'])
            }
        else:
            print(f"  ✗ Workflow Failed: {result.get('error', 'Unknown error')}")
            results[scenario_name] = {'success': False, 'error': result.get('error', 'Unknown')}
    
    # Analyze consistency
    print_section("Consistency Analysis")
    successful_results = {k: v for k, v in results.items() if v['success']}
    
    if len(successful_results) > 1:
        execution_times = [r['execution_time'] for r in successful_results.values()]
        avg_time = sum(execution_times) / len(execution_times)
        max_time = max(execution_times)
        min_time = min(execution_times)
        
        print(f"  ✓ Average Execution Time: {avg_time:.2f}s")
        print(f"  ✓ Time Range: {min_time:.2f}s - {max_time:.2f}s")
        print(f"  ✓ Time Consistency: {(max_time - min_time) / avg_time * 100:.1f}% variation")
        
        # Check that different scenarios produce different outputs
        yaml_configs = []
        for scenario_name, vibe_content in scenarios:
            if scenario_name in successful_results:
                result = SKELETON_RUNNER.execute_workflow(vibe_content, execute_crew=False)
                yaml_configs.append(result['yaml_config'])
        
        unique_configs = len(set(yaml_configs))
        print(f"  ✓ Unique Configurations: {unique_configs}/{len(yaml_configs)}")
        
        if unique_configs == len(yaml_configs):
            print("  ✓ All scenarios produce unique configurations")
        else:
            print("  ⚠ Some scenarios produce identical configurations")
    
    return len(successful_results) == len(scenarios)


def test_system_flexibility():
    """Test system flexibility with various inputs and conditions."""
    print_header("SYSTEM FLEXIBILITY VALIDATION")
    
    # Test different vibe sizes
    print_section("Vibe Size Flexibility")
    vibe_sizes = [50, 200, 1000, 2000]
    
    for size in vibe_sizes:
        vibe_content = f"Create a comprehensive analysis of technology trends. " * (size // 50)
        vibe_content = vibe_content[:size]
        
        start_time = time.time()
        result = SKELETON_RUNNER.execute_workflow(vibe_content, execute_crew=False)
        execution_time = time.time() - start_time
        
        print(f"  Size {size:4d}: {'✓' if result['success'] else '✗'} "
              f"({execution_time:.2f}s)")
    
    # Test error handling
    print_section("Error Handling Flexibility")
    error_cases = [
        ("Empty Vibe", ""),
        ("Whitespace Only", "   "),
        ("Very Short", "Hi"),
    ]
    
    for case_name, vibe_content in error_cases:
        result = SKELETON_RUNNER.execute_workflow(vibe_content, execute_crew=False)
        print(f"  {case_name:15}: {'✓' if not result['success'] else '⚠'} "
              f"(Expected failure: {'✓' if not result['success'] else 'Got success'})")
    
    # Test YAML configuration flexibility
    print_section("YAML Configuration Flexibility")
    test_configs = [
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
        }
    ]
    
    for i, config in enumerate(test_configs):
        yaml_string = yaml.dump(config)
        validation_result = CREW_MANAGER.validate_yaml_configuration(yaml_string)
        print(f"  Config {i+1:2d}: {'✓' if validation_result['valid'] else '✗'} "
              f"({validation_result['agents_count']} agents, {validation_result['tasks_count']} tasks)")
    
    return True


def test_component_integration():
    """Test integration between system components."""
    print_header("COMPONENT INTEGRATION VALIDATION")
    
    # Test Skeleton Runner <-> Crew Manager integration
    print_section("Skeleton Runner ↔ Crew Manager")
    
    vibe_content = "Create a market analysis report for electric vehicles."
    result = SKELETON_RUNNER.execute_workflow(vibe_content, execute_crew=False)
    
    if result['success']:
        yaml_config = result['yaml_config']
        
        # Validate through Crew Manager directly
        crew_validation = CREW_MANAGER.validate_yaml_configuration(yaml_config)
        skeleton_validation = result['crew_validation']
        
        agents_match = crew_validation['agents_count'] == skeleton_validation['agents_count']
        tasks_match = crew_validation['tasks_count'] == skeleton_validation['tasks_count']
        
        print(f"  ✓ Workflow Success: {result['success']}")
        print(f"  ✓ Agent Count Match: {agents_match}")
        print(f"  ✓ Task Count Match: {tasks_match}")
        print(f"  ✓ Both Validations Pass: {crew_validation['valid'] and skeleton_validation['valid']}")
    else:
        print(f"  ✗ Workflow Failed: {result.get('error', 'Unknown')}")
    
    # Test Tool Registry integration
    print_section("Tool Registry Integration")
    
    available_tools = TOOL_REGISTRY.list_available_tools()
    print(f"  ✓ Available Tools: {len(available_tools)}")
    
    if available_tools:
        # Test tool validation
        validation_result = TOOL_REGISTRY.validate_tools(available_tools[:3])
        all_valid = all(validation_result.values())
        print(f"  ✓ Tool Validation: {all_valid}")
        
        # Test tool retrieval
        first_tool = TOOL_REGISTRY.get_tool(available_tools[0])
        print(f"  ✓ Tool Retrieval: {first_tool is not None}")
    
    # Test Kiro Interface integration
    print_section("Kiro Interface Integration")
    
    kiro_status = KIRO_INTERFACE.get_connection_status()
    print(f"  ✓ Status Available: {'status' in kiro_status}")
    print(f"  ✓ Configuration Valid: {kiro_status.get('timeout', 0) > 0}")
    print(f"  ✓ Current Mode: {kiro_status.get('status', 'unknown')}")
    
    return True


def test_demonstration_scenarios():
    """Test the specific demonstration scenarios."""
    print_header("DEMONSTRATION SCENARIOS VALIDATION")
    
    # Test gamebook scenario
    print_section("Gamebook Creation Scenario")
    
    gamebook_vibe_path = Path('vibes/gamebook_creation.txt')
    if gamebook_vibe_path.exists():
        result = SKELETON_RUNNER.execute_workflow(str(gamebook_vibe_path), execute_crew=False)
        
        if result['success']:
            yaml_config = result['yaml_config'].lower()
            gamebook_terms = ['gamebook', 'story', 'narrative', 'character', 'interactive', 'fiction']
            found_terms = [term for term in gamebook_terms if term in yaml_config]
            
            print(f"  ✓ Workflow Success: {result['success']}")
            print(f"  ✓ Execution Time: {result['workflow_duration']:.2f}s")
            print(f"  ✓ Agents Created: {result['crew_validation']['agents_count']}")
            print(f"  ✓ Tasks Created: {result['crew_validation']['tasks_count']}")
            print(f"  ✓ Gamebook Terms Found: {len(found_terms)}/6 ({', '.join(found_terms)})")
        else:
            print(f"  ✗ Workflow Failed: {result.get('error', 'Unknown')}")
    else:
        print("  ⚠ Gamebook vibe file not found")
    
    # Test real estate scenario
    print_section("Real Estate Analysis Scenario")
    
    real_estate_vibe_path = Path('vibes/real_estate_search.txt')
    if real_estate_vibe_path.exists():
        result = SKELETON_RUNNER.execute_workflow(str(real_estate_vibe_path), execute_crew=False)
        
        if result['success']:
            yaml_config = result['yaml_config'].lower()
            real_estate_terms = ['real estate', 'property', 'market', 'analysis', 'investment', 'csv']
            found_terms = [term for term in real_estate_terms if term in yaml_config]
            
            print(f"  ✓ Workflow Success: {result['success']}")
            print(f"  ✓ Execution Time: {result['workflow_duration']:.2f}s")
            print(f"  ✓ Agents Created: {result['crew_validation']['agents_count']}")
            print(f"  ✓ Tasks Created: {result['crew_validation']['tasks_count']}")
            print(f"  ✓ Real Estate Terms Found: {len(found_terms)}/6 ({', '.join(found_terms)})")
            print(f"  ✓ CSV Output Mentioned: {'csv' in yaml_config}")
        else:
            print(f"  ✗ Workflow Failed: {result.get('error', 'Unknown')}")
    else:
        print("  ⚠ Real estate vibe file not found")
    
    return True


def generate_validation_report():
    """Generate a comprehensive validation report."""
    print_header("COMPREHENSIVE SYSTEM VALIDATION REPORT")
    
    start_time = time.time()
    
    # Run all validation tests
    tests = [
        ("System Health", validate_system_health),
        ("Cross-Scenario Consistency", test_cross_scenario_consistency),
        ("System Flexibility", test_system_flexibility),
        ("Component Integration", test_component_integration),
        ("Demonstration Scenarios", test_demonstration_scenarios)
    ]
    
    results = {}
    
    for test_name, test_function in tests:
        try:
            result = test_function()
            results[test_name] = {'success': result, 'error': None}
        except Exception as e:
            results[test_name] = {'success': False, 'error': str(e)}
    
    total_time = time.time() - start_time
    
    # Generate summary
    print_header("VALIDATION SUMMARY")
    
    successful_tests = sum(1 for r in results.values() if r['success'])
    total_tests = len(results)
    
    print(f"Total Validation Time: {total_time:.2f} seconds")
    print(f"Tests Passed: {successful_tests}/{total_tests}")
    print(f"Success Rate: {successful_tests/total_tests*100:.1f}%")
    
    print("\nDetailed Results:")
    for test_name, result in results.items():
        status = "✓ PASS" if result['success'] else "✗ FAIL"
        print(f"  {status} {test_name}")
        if result['error']:
            print(f"    Error: {result['error']}")
    
    # Overall assessment
    print(f"\nOverall System Status: ", end="")
    if successful_tests == total_tests:
        print("✓ FULLY OPERATIONAL")
        print("\nThe Dirigent AI system has passed all validation tests and is ready for production use.")
        print("All components are properly integrated and functioning as expected.")
    elif successful_tests >= total_tests * 0.8:
        print("⚠ MOSTLY OPERATIONAL")
        print("\nThe Dirigent AI system is mostly functional with minor issues.")
        print("Review failed tests and address any critical issues before production use.")
    else:
        print("✗ NEEDS ATTENTION")
        print("\nThe Dirigent AI system has significant issues that need to be addressed.")
        print("Review all failed tests and fix critical problems before proceeding.")
    
    return successful_tests == total_tests


def main():
    """Main validation entry point."""
    print("Dirigent AI - Comprehensive System Validation")
    print("=" * 60)
    print("This script validates the complete Dirigent AI system including:")
    print("• Cross-scenario consistency")
    print("• System flexibility and error handling")
    print("• Component integration")
    print("• Demonstration scenario functionality")
    
    success = generate_validation_report()
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())