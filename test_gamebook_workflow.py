#!/usr/bin/env python3
"""
Test script for gamebook demonstration workflow
"""

import sys
import os
sys.path.append('dirigent_ai')

from skeleton_runner import SKELETON_RUNNER
import json

def test_gamebook_workflow():
    """Test the complete gamebook workflow"""
    print('Testing Gamebook Demonstration Workflow')
    print('=' * 50)
    
    try:
        # Execute workflow with gamebook vibe
        result = SKELETON_RUNNER.execute_workflow('vibes/gamebook_creation.txt', execute_crew=False)
        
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
            
            # Validate YAML structure for gamebook scenario
            import yaml
            try:
                parsed_yaml = yaml.safe_load(result['yaml_config'])
                print('\nYAML Structure Validation:')
                print(f"- Agents defined: {len(parsed_yaml.get('agents', []))}")
                print(f"- Tasks defined: {len(parsed_yaml.get('tasks', []))}")
                
                # Check for gamebook-specific elements
                yaml_str = result['yaml_config'].lower()
                gamebook_indicators = [
                    'gamebook', 'story', 'narrative', 'character', 'plot',
                    'creative', 'writing', 'fiction', 'interactive'
                ]
                found_indicators = [ind for ind in gamebook_indicators if ind in yaml_str]
                print(f"- Gamebook-related terms found: {found_indicators}")
                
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
    success = test_gamebook_workflow()
    sys.exit(0 if success else 1)