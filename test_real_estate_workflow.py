#!/usr/bin/env python3
"""
Test script for real estate demonstration workflow
"""

import sys
import os
sys.path.append('dirigent_ai')

from skeleton_runner import SKELETON_RUNNER
import json

def test_real_estate_workflow():
    """Test the complete real estate workflow"""
    print('Testing Real Estate Demonstration Workflow')
    print('=' * 50)
    
    try:
        # Execute workflow with real estate vibe
        result = SKELETON_RUNNER.execute_workflow('vibes/real_estate_search.txt', execute_crew=False)
        
        # Display results
        print(f'Success: {result["success"]}')
        
        if result['success']:
            print(f'Vibe Length: {result["vibe_length"]} characters')
            print(f'Workflow Duration: {result["workflow_duration"]:.2f} seconds')
            print(f'Agents Count: {result["crew_validation"]["agents_count"]}')
            print(f'Tasks Count: {result["crew_validation"]["tasks_count"]}')
            print()
            print('Generated YAML Configuration:')
            print('-' * 30)
            print(result['yaml_config'])
            print('-' * 30)
            
            # Validate YAML structure for real estate scenario
            import yaml
            try:
                parsed_yaml = yaml.safe_load(result['yaml_config'])
                print('\nYAML Structure Validation:')
                print(f"- Agents defined: {len(parsed_yaml.get('agents', []))}")
                print(f"- Tasks defined: {len(parsed_yaml.get('tasks', []))}")
                
                # Check for real estate-specific elements
                yaml_str = result['yaml_config'].lower()
                real_estate_indicators = [
                    'real estate', 'property', 'properties', 'seattle', 'investment',
                    'rental', 'market', 'analysis', 'csv', 'search', 'housing'
                ]
                found_indicators = [ind for ind in real_estate_indicators if ind in yaml_str]
                print(f"- Real estate-related terms found: {found_indicators}")
                
                # Check for data analysis and CSV output focus
                tools_used = []
                for agent in parsed_yaml.get('agents', []):
                    tools_used.extend(agent.get('tools', []))
                
                print(f"- Tools assigned: {set(tools_used)}")
                
                # Verify CSV output expectation
                csv_mentioned = 'csv' in yaml_str
                print(f"- CSV output mentioned: {csv_mentioned}")
                
                return True
                
            except yaml.YAMLError as e:
                print(f'YAML parsing error: {e}')
                return False
                
        else:
            print(f'Error Stage: {result.get("stage", "unknown")}')
            print(f'Error: {result.get("error", "unknown")}')
            print(f'Message: {result.get("message", "unknown")}')
            
            if 'health_issues' in result:
                print(f'Health Issues: {result["health_issues"]}')
                
            return False
            
    except Exception as e:
        print(f'Test execution failed: {e}')
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_real_estate_workflow()
    sys.exit(0 if success else 1)