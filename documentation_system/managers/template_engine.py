"""
Template Engine for the Documentation System

This module provides the TemplateEngine class that handles loading and rendering
of documentation templates, including implementation summaries, component entries,
and progress entries.
"""

import re
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path
import logging

from .filesystem_manager import FileSystemManager
from ..config import Config, default_config, Paths


class TemplateEngine:
    """
    Manages template loading and rendering for documentation generation.
    
    Provides functionality to load template files, render them with data,
    and generate various types of documentation content.
    """
    
    def __init__(self, filesystem_manager: Optional[FileSystemManager] = None, config: Optional[Config] = None):
        """
        Initialize the TemplateEngine.
        
        Args:
            filesystem_manager: FileSystemManager instance. Creates new one if None.
            config: Configuration object. Uses default_config if None.
        """
        self.config = config or default_config
        self.fs_manager = filesystem_manager or FileSystemManager(self.config)
        self.logger = logging.getLogger(__name__)
        self._template_cache = {}
    
    def load_template(self, template_name: str) -> Optional[str]:
        """
        Load a template file by name.
        
        Args:
            template_name: Name of the template file (without .md extension)
            
        Returns:
            Template content as string, or None if loading failed
        """
        try:
            # Check cache first
            if template_name in self._template_cache:
                return self._template_cache[template_name]
            
            # Construct template path
            template_path = f"{self.config.templates_dir}/{template_name}.md"
            
            # Load template content
            content = self.fs_manager.read_file(template_path)
            if content is not None:
                # Cache the template
                self._template_cache[template_name] = content
                self.logger.debug(f"Loaded template: {template_name}")
                return content
            else:
                self.logger.error(f"Failed to load template: {template_name}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error loading template {template_name}: {str(e)}")
            return None
    
    def render_template(self, template_content: str, data: Dict[str, Any]) -> str:
        """
        Render a template with provided data.
        
        Args:
            template_content: Template content with placeholders
            data: Dictionary of data to substitute in template
            
        Returns:
            Rendered template content
        """
        try:
            rendered = template_content
            
            # Add default data
            default_data = {
                'date': datetime.now().strftime("%Y-%m-%d"),
                'datetime': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'timestamp': datetime.now().isoformat()
            }
            
            # Merge with provided data (provided data takes precedence)
            render_data = {**default_data, **data}
            
            # Replace placeholders using simple string formatting
            for key, value in render_data.items():
                placeholder = f"{{{key}}}"
                if placeholder in rendered:
                    rendered = rendered.replace(placeholder, str(value))
            
            # Handle conditional blocks
            rendered = self._process_conditional_blocks(rendered, render_data)
            
            # Handle loops
            rendered = self._process_loops(rendered, render_data)
            
            return rendered
            
        except Exception as e:
            self.logger.error(f"Error rendering template: {str(e)}")
            return template_content  # Return original content on error
    
    def _process_conditional_blocks(self, content: str, data: Dict[str, Any]) -> str:
        """
        Process conditional blocks in template content.
        
        Supports syntax: {{#if condition}}content{{/if}}
        
        Args:
            content: Template content
            data: Data dictionary
            
        Returns:
            Content with conditional blocks processed
        """
        # Pattern for conditional blocks
        pattern = r'\{\{#if\s+(\w+)\}\}(.*?)\{\{/if\}\}'
        
        def replace_conditional(match):
            condition = match.group(1)
            block_content = match.group(2)
            
            # Check if condition is true in data
            if condition in data and data[condition]:
                return block_content
            else:
                return ""
        
        return re.sub(pattern, replace_conditional, content, flags=re.DOTALL)
    
    def _process_loops(self, content: str, data: Dict[str, Any]) -> str:
        """
        Process loop blocks in template content.
        
        Supports syntax: {{#each items}}{{item}}{{/each}}
        
        Args:
            content: Template content
            data: Data dictionary
            
        Returns:
            Content with loops processed
        """
        # Pattern for loop blocks
        pattern = r'\{\{#each\s+(\w+)\}\}(.*?)\{\{/each\}\}'
        
        def replace_loop(match):
            list_name = match.group(1)
            loop_content = match.group(2)
            
            if list_name not in data or not isinstance(data[list_name], list):
                return ""
            
            result = ""
            for item in data[list_name]:
                item_content = loop_content
                # Replace {{item}} with actual item value
                if isinstance(item, dict):
                    for key, value in item.items():
                        item_content = item_content.replace(f"{{{{item.{key}}}}}", str(value))
                else:
                    item_content = item_content.replace("{{item}}", str(item))
                result += item_content
            
            return result
        
        return re.sub(pattern, replace_loop, content, flags=re.DOTALL)
    
    def generate_content(self, template_name: str, data: Dict[str, Any]) -> Optional[str]:
        """
        Generate content by loading and rendering a template.
        
        Args:
            template_name: Name of the template to use
            data: Data to render in the template
            
        Returns:
            Generated content, or None if generation failed
        """
        template_content = self.load_template(template_name)
        if template_content is None:
            return None
        
        return self.render_template(template_content, data)
    
    def create_implementation_summary(self, component_name: str, **kwargs) -> Optional[str]:
        """
        Create an implementation summary using the implementation template.
        
        Args:
            component_name: Name of the component
            **kwargs: Additional data for the template
            
        Returns:
            Generated implementation summary content
        """
        data = {
            'component_name': component_name,
            'filename': f"{component_name.lower().replace(' ', '_')}_IMPLEMENTATION_SUMMARY.md",
            **kwargs
        }
        
        return self.generate_content('implementation_template', data)
    
    def create_component_entry(self, component_name: str, **kwargs) -> Optional[str]:
        """
        Create a component entry using the component template.
        
        Args:
            component_name: Name of the component
            **kwargs: Additional data for the template
            
        Returns:
            Generated component entry content
        """
        data = {
            'component_name': component_name,
            **kwargs
        }
        
        return self.generate_content('component_template', data)
    
    def create_progress_entry(self, action: str, **kwargs) -> Optional[str]:
        """
        Create a progress entry using the progress template.
        
        Args:
            action: Description of the action/change
            **kwargs: Additional data for the template
            
        Returns:
            Generated progress entry content
        """
        data = {
            'action': action,
            'time': datetime.now().strftime("%H:%M:%S"),
            **kwargs
        }
        
        return self.generate_content('progress_entry_template', data)
    
    def create_templates(self) -> bool:
        """
        Create all required template files with default content.
        
        Returns:
            True if all templates were created successfully, False otherwise
        """
        try:
            # Ensure templates directory exists
            if not self.fs_manager.create_directory(self.config.templates_dir):
                return False
            
            templates = {
                'implementation_template': self._get_implementation_template(),
                'component_template': self._get_component_template(),
                'progress_entry_template': self._get_progress_entry_template()
            }
            
            for template_name, content in templates.items():
                template_path = f"{self.config.templates_dir}/{template_name}.md"
                
                # Only create if doesn't exist
                if not self.fs_manager.file_exists(template_path):
                    if not self.fs_manager.write_file(template_path, content):
                        self.logger.error(f"Failed to create template: {template_name}")
                        return False
                    self.logger.info(f"Created template: {template_name}")
                else:
                    self.logger.info(f"Template already exists: {template_name}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create templates: {str(e)}")
            return False
    
    def _get_implementation_template(self) -> str:
        """Get the implementation template content."""
        return """# {component_name} Implementation Summary

**Created:** {date}  
**Last Updated:** {datetime}

## Overview

Brief description of what {component_name} does and its role in the system.

## Implementation Details

### Files Created/Modified
- `file1.py` - Description of what this file contains
- `file2.py` - Description of what this file contains

### Key Components
- **Class/Function Name**: Description of its purpose and functionality
- **Class/Function Name**: Description of its purpose and functionality

### Dependencies
- List of internal dependencies
- List of external dependencies

## Architecture

Description of how this component fits into the overall system architecture.

{{#if has_diagram}}
```mermaid
graph TD
    A[Component] --> B[Dependency]
    B --> C[Output]
```
{{/if}}

## API/Interface

### Public Methods
- `method_name(params)` - Description of what the method does
- `method_name(params)` - Description of what the method does

### Usage Examples
```python
# Example of how to use the component
from {component_name.lower()} import ComponentClass

component = ComponentClass()
result = component.method_name()
```

## Testing

{{#if has_tests}}
### Test Coverage
- Unit tests: Description of unit test coverage
- Integration tests: Description of integration test coverage

### Running Tests
```bash
# Command to run tests for this component
python -m pytest tests/test_{component_name.lower()}.py
```
{{/if}}

## Configuration

{{#if has_config}}
### Configuration Options
- `option_name`: Description of configuration option
- `option_name`: Description of configuration option

### Environment Variables
- `ENV_VAR_NAME`: Description of environment variable
{{/if}}

## Known Issues

{{#if has_issues}}
{{#each issues}}
- {{item}}
{{/each}}
{{/if}}

## Future Enhancements

{{#if has_enhancements}}
{{#each enhancements}}
- {{item}}
{{/each}}
{{/if}}

## Related Documentation

- [System Description](docs-meta/05_system_description.md)
- [Component Overview](docs-meta/02_functional_components.md)
- [Code Orientation](docs-meta/04_code_orientation.md)
"""
    
    def _get_component_template(self) -> str:
        """Get the component template content."""
        return """### {component_name}
- **Purpose:** {purpose}
- **Files:** {files}
- **Dependencies:** {dependencies}
- **API/Interface:** {api_interface}
- **Status:** {status}
{{#if tested_date}}
- **Tested:** {tested_date} - {test_results}
{{/if}}
{{#if progress_percentage}}
- **Progress:** {progress_percentage}% complete
{{/if}}
{{#if eta}}
- **ETA:** {eta}
{{/if}}
{{#if notes}}
- **Notes:** {notes}
{{/if}}
"""
    
    def _get_progress_entry_template(self) -> str:
        """Get the progress entry template content."""
        return """### {date} {time}
**Action:** {action}
{{#if details}}
**Details:** {details}
{{/if}}
{{#if files_changed}}
**Files Changed:**
{{#each files_changed}}
- {item}
{{/each}}
{{/if}}
{{#if outcome}}
**Outcome:** {outcome}
{{/if}}
{{#if next_steps}}
**Next Steps:** {next_steps}
{{/if}}
"""
    
    def clear_cache(self) -> None:
        """Clear the template cache."""
        self._template_cache.clear()
        self.logger.debug("Template cache cleared")
    
    def get_available_templates(self) -> List[str]:
        """
        Get list of available template files.
        
        Returns:
            List of template names (without .md extension)
        """
        try:
            template_files = self.fs_manager.list_files(self.config.templates_dir, "*.md")
            template_names = [f.stem for f in template_files]
            return sorted(template_names)
        except Exception as e:
            self.logger.error(f"Failed to get available templates: {str(e)}")
            return []
    
    def validate_template(self, template_name: str) -> Dict[str, Any]:
        """
        Validate a template file for syntax and required elements.
        
        Args:
            template_name: Name of the template to validate
            
        Returns:
            Dictionary with validation results
        """
        try:
            template_content = self.load_template(template_name)
            if template_content is None:
                return {
                    'valid': False,
                    'errors': ['Template file not found or could not be loaded'],
                    'warnings': []
                }
            
            errors = []
            warnings = []
            
            # Check for basic template structure
            if not template_content.strip():
                errors.append("Template is empty")
            
            # Check for placeholder syntax
            placeholders = re.findall(r'\{(\w+)\}', template_content)
            if not placeholders:
                warnings.append("No placeholders found in template")
            
            # Check for conditional blocks syntax
            conditional_blocks = re.findall(r'\{\{#if\s+(\w+)\}\}.*?\{\{/if\}\}', template_content, re.DOTALL)
            loop_blocks = re.findall(r'\{\{#each\s+(\w+)\}\}.*?\{\{/each\}\}', template_content, re.DOTALL)
            
            # Validate conditional block syntax
            unmatched_ifs = template_content.count('{{#if') - template_content.count('{{/if}}')
            if unmatched_ifs != 0:
                errors.append(f"Unmatched conditional blocks: {unmatched_ifs}")
            
            # Validate loop block syntax
            unmatched_loops = template_content.count('{{#each') - template_content.count('{{/each}}')
            if unmatched_loops != 0:
                errors.append(f"Unmatched loop blocks: {unmatched_loops}")
            
            return {
                'valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings,
                'placeholders': placeholders,
                'conditional_blocks': len(conditional_blocks),
                'loop_blocks': len(loop_blocks)
            }
            
        except Exception as e:
            return {
                'valid': False,
                'errors': [f"Validation error: {str(e)}"],
                'warnings': []
            }