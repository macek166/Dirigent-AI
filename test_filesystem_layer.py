#!/usr/bin/env python3
"""
Quick test script to verify the file system layer implementation.
"""

import sys
import logging
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, '.')

from documentation_system.managers import FileSystemManager, StructureManager, TemplateEngine

def test_filesystem_layer():
    """Test the file system layer implementation."""
    
    # Set up logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    
    print("Testing Documentation System File System Layer")
    print("=" * 50)
    
    try:
        # Test FileSystemManager
        print("\n1. Testing FileSystemManager...")
        fs_manager = FileSystemManager()
        
        # Test path validation
        test_path = "test_file.txt"
        validated_path = fs_manager._validate_path(test_path)
        print(f"   ✓ Path validation works: {test_path} -> {validated_path}")
        
        # Test StructureManager
        print("\n2. Testing StructureManager...")
        structure_manager = StructureManager(fs_manager)
        
        # Check current structure status
        structure_info = structure_manager.get_structure_info()
        print(f"   Current structure completion: {structure_info['completion_percentage']:.1f}%")
        print(f"   Missing components: {len(structure_info['missing_list'])}")
        
        # Test TemplateEngine
        print("\n3. Testing TemplateEngine...")
        template_engine = TemplateEngine(fs_manager)
        
        # Test template creation
        templates_created = template_engine.create_templates()
        print(f"   ✓ Template creation: {'Success' if templates_created else 'Failed'}")
        
        # Test template rendering
        test_data = {
            'component_name': 'TestComponent',
            'purpose': 'Testing the template system',
            'files': 'test.py',
            'dependencies': 'None',
            'api_interface': 'TestComponent.test()',
            'status': 'In Development'
        }
        
        rendered_content = template_engine.generate_content('component_template', test_data)
        if rendered_content:
            print("   ✓ Template rendering works")
            print(f"   Sample output (first 100 chars): {rendered_content[:100]}...")
        else:
            print("   ✗ Template rendering failed")
        
        # Test structure creation
        print("\n4. Testing Structure Creation...")
        structure_created = structure_manager.create_documentation_structure()
        print(f"   ✓ Structure creation: {'Success' if structure_created else 'Failed'}")
        
        if structure_created:
            # Verify structure after creation
            final_info = structure_manager.get_structure_info()
            print(f"   Final structure completion: {final_info['completion_percentage']:.1f}%")
            print(f"   Structure is complete: {final_info['is_complete']}")
        
        print("\n" + "=" * 50)
        print("File System Layer Test Complete!")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_filesystem_layer()
    sys.exit(0 if success else 1)