"""
Document Updaters for the Documentation System

This module provides specialized updater classes for each document type,
implementing logic for determining when updates are needed and handling
content merging and conflict resolution.
"""

import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from dataclasses import dataclass
from abc import ABC, abstractmethod

from ..models import Problem, Component, Document
from ..managers.document_manager import DocumentManager
from ..managers.filesystem_manager import FileSystemManager


@dataclass
class UpdateContext:
    """
    Context information for document updates.
    
    Attributes:
        trigger_type: What triggered the update
        timestamp: When the update was triggered
        data: Additional context data
        force_update: Whether to force update regardless of freshness
        merge_strategy: Strategy for merging content conflicts
    """
    trigger_type: str
    timestamp: datetime
    data: Dict[str, Any]
    force_update: bool = False
    merge_strategy: str = "append"  # append, replace, merge


class BaseDocumentUpdater(ABC):
    """
    Abstract base class for document updaters.
    
    Provides common functionality for all document updaters including
    freshness checking, content validation, and update coordination.
    """
    
    def __init__(self, document_manager: DocumentManager):
        """
        Initialize the base updater.
        
        Args:
            document_manager: DocumentManager instance for coordinating updates
        """
        self.document_manager = document_manager
        self.fs_manager = document_manager.fs_manager
        self.document_type = self._get_document_type()
        self.update_threshold_minutes = 5  # Minimum time between updates
        self.last_update_time: Optional[datetime] = None
    
    @abstractmethod
    def _get_document_type(self) -> str:
        """Get the document type this updater handles."""
        pass
    
    @abstractmethod
    def should_update(self, context: UpdateContext) -> bool:
        """
        Determine if the document should be updated based on the context.
        
        Args:
            context: UpdateContext with trigger information
            
        Returns:
            bool: True if document should be updated
        """
        pass
    
    @abstractmethod
    def generate_content(self, context: UpdateContext) -> str:
        """
        Generate new content for the document.
        
        Args:
            context: UpdateContext with data for content generation
            
        Returns:
            str: Generated document content
        """
        pass
    
    def update_document(self, context: UpdateContext) -> Optional[Document]:
        """
        Update the document if needed.
        
        Args:
            context: UpdateContext with update information
            
        Returns:
            Document: Updated document or None if no update was needed
        """
        # Check if update is needed
        if not self.should_update(context):
            return None
        
        # Check update throttling
        if not context.force_update and self._is_throttled():
            return None
        
        try:
            # Generate new content
            new_content = self.generate_content(context)
            
            # Handle content merging if document exists
            final_content = self._merge_content(new_content, context)
            
            # Update the document
            document = self.document_manager.update_document(
                self.document_type, final_content
            )
            
            self.last_update_time = datetime.now()
            return document
            
        except Exception as e:
            raise RuntimeError(f"Failed to update {self.document_type} document: {e}")
    
    def _is_throttled(self) -> bool:
        """Check if updates are being throttled."""
        if self.last_update_time is None:
            return False
        
        time_since_last = datetime.now() - self.last_update_time
        return time_since_last < timedelta(minutes=self.update_threshold_minutes)
    
    def _merge_content(self, new_content: str, context: UpdateContext) -> str:
        """
        Merge new content with existing content based on merge strategy.
        
        Args:
            new_content: New content to merge
            context: UpdateContext with merge strategy
            
        Returns:
            str: Merged content
        """
        try:
            existing_content = self.fs_manager.read_file(
                self.document_manager.document_paths[self.document_type]
            )
        except FileNotFoundError:
            # No existing content, use new content
            return new_content
        
        merge_strategy = context.merge_strategy
        
        if merge_strategy == "replace":
            return new_content
        elif merge_strategy == "append":
            return self._append_content(existing_content, new_content)
        elif merge_strategy == "merge":
            return self._intelligent_merge(existing_content, new_content)
        else:
            # Default to replace
            return new_content
    
    def _append_content(self, existing: str, new: str) -> str:
        """Append new content to existing content."""
        # Simple append - could be enhanced with section-specific logic
        return existing + "\n\n" + new
    
    def _intelligent_merge(self, existing: str, new: str) -> str:
        """
        Perform intelligent merging of content.
        
        This method attempts to merge content by sections, avoiding duplicates
        and preserving the structure of the document.
        """
        # Extract sections from both contents
        existing_sections = self._extract_sections(existing)
        new_sections = self._extract_sections(new)
        
        # Merge sections intelligently
        merged_sections = existing_sections.copy()
        
        for section_name, section_content in new_sections.items():
            if section_name in merged_sections:
                # Merge section content
                merged_sections[section_name] = self._merge_section_content(
                    merged_sections[section_name], section_content
                )
            else:
                # Add new section
                merged_sections[section_name] = section_content
        
        # Reconstruct document
        return self._reconstruct_document(merged_sections, existing)
    
    def _extract_sections(self, content: str) -> Dict[str, str]:
        """Extract sections from markdown content."""
        sections = {}
        current_section = None
        current_content = []
        
        for line in content.split('\n'):
            # Check for section headers (## or ###)
            header_match = re.match(r'^(#{2,3})\s+(.+)$', line)
            if header_match:
                # Save previous section
                if current_section:
                    sections[current_section] = '\n'.join(current_content)
                
                # Start new section
                current_section = header_match.group(2).strip()
                current_content = [line]
            else:
                if current_section:
                    current_content.append(line)
        
        # Save last section
        if current_section:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def _merge_section_content(self, existing: str, new: str) -> str:
        """Merge content within a section, avoiding duplicates."""
        # Simple implementation - could be enhanced with more sophisticated logic
        existing_lines = set(existing.split('\n'))
        new_lines = new.split('\n')
        
        merged_lines = existing.split('\n')
        
        for line in new_lines:
            if line.strip() and line not in existing_lines:
                merged_lines.append(line)
        
        return '\n'.join(merged_lines)
    
    def _reconstruct_document(self, sections: Dict[str, str], original: str) -> str:
        """Reconstruct document from sections, preserving header and structure."""
        # Extract header (everything before first ## section)
        header_match = re.search(r'^(.*?)(?=^#{2,3}\s)', original, re.MULTILINE | re.DOTALL)
        header = header_match.group(1) if header_match else ""
        
        # Reconstruct with sections
        result = header.rstrip() + "\n\n"
        
        for section_content in sections.values():
            result += section_content + "\n\n"
        
        return result.rstrip() + "\n"


class ProblemsDocumentUpdater(BaseDocumentUpdater):
    """Updater for the current problems document (01_current_problems.md)."""
    
    def _get_document_type(self) -> str:
        return "problems"
    
    def should_update(self, context: UpdateContext) -> bool:
        """
        Determine if problems document should be updated.
        
        Updates are needed when:
        - New problems are detected
        - Problems are resolved
        - Problem status changes
        - Scheduled maintenance occurs
        """
        trigger_type = context.trigger_type
        
        # Always update for problem-related triggers
        if trigger_type in ["error_detected", "problem_resolved", "scheduled_maintenance"]:
            return True
        
        # Update for component success if it might resolve problems
        if trigger_type == "code_success":
            # Check if there are active problems that might be resolved
            return self._has_active_problems()
        
        return context.force_update
    
    def generate_content(self, context: UpdateContext) -> str:
        """Generate updated problems document content."""
        # The ProblemTracker handles the actual content generation
        # We just need to trigger it to update and return the current content
        
        if context.trigger_type == "error_detected":
            # Problem should already be added by the event handler
            pass
        elif context.trigger_type == "problem_resolved":
            # Problem should already be resolved by the event handler
            pass
        elif context.trigger_type == "scheduled_maintenance":
            # Archive old problems
            self.document_manager.problem_tracker.archive_old_problems(7)
        
        # Return current content from the file
        try:
            return self.fs_manager.read_file(
                self.document_manager.document_paths["problems"]
            )
        except FileNotFoundError:
            # Generate initial content if file doesn't exist
            return self._generate_initial_problems_content()
    
    def _has_active_problems(self) -> bool:
        """Check if there are active problems that might be resolved."""
        try:
            content = self.fs_manager.read_file(
                self.document_manager.document_paths["problems"]
            )
            # Simple check for active problems sections
            return "## 🚨 Critical Blockers" in content or "## ⚠️ Minor Problems" in content
        except FileNotFoundError:
            return False
    
    def _generate_initial_problems_content(self) -> str:
        """Generate initial problems document content."""
        now = datetime.now().strftime("%Y-%m-%d")
        return f"""# Current Problems - {now}

## 🚨 Critical Blockers

## ⚠️ Minor Problems

## ✅ Recently Resolved (last 7 days)

## 🔍 Investigation in Progress
"""


class ComponentsDocumentUpdater(BaseDocumentUpdater):
    """Updater for the functional components document (02_functional_components.md)."""
    
    def _get_document_type(self) -> str:
        return "components"
    
    def should_update(self, context: UpdateContext) -> bool:
        """
        Determine if components document should be updated.
        
        Updates are needed when:
        - Components are updated or their status changes
        - New implementations are added
        - Code success events occur
        - Scheduled maintenance occurs
        """
        trigger_type = context.trigger_type
        
        return trigger_type in [
            "component_updated", "new_implementation", 
            "code_success", "scheduled_maintenance"
        ] or context.force_update
    
    def generate_content(self, context: UpdateContext) -> str:
        """Generate updated components document content."""
        # The ComponentMonitor handles the actual content generation
        # We just need to trigger it to update and return the current content
        
        if context.trigger_type == "new_implementation":
            # Component should already be registered by the event handler
            pass
        elif context.trigger_type == "component_updated":
            # Component should already be updated by the event handler
            pass
        
        # Return current content from the file
        try:
            return self.fs_manager.read_file(
                self.document_manager.document_paths["components"]
            )
        except FileNotFoundError:
            # Generate initial content if file doesn't exist
            return self._generate_initial_components_content()
    
    def _generate_initial_components_content(self) -> str:
        """Generate initial components document content."""
        now = datetime.now().strftime("%Y-%m-%d")
        return f"""# Functional Components - {now}

## ✅ Fully Functional

## 🔄 Partially Functional

## 🏗️ In Development
"""


class RunManualUpdater(BaseDocumentUpdater):
    """Updater for the run manual document (03_run_manual.md)."""
    
    def _get_document_type(self) -> str:
        return "run_manual"
    
    def should_update(self, context: UpdateContext) -> bool:
        """
        Determine if run manual should be updated.
        
        Updates are needed when:
        - Configuration changes occur
        - New installation requirements are added
        - System requirements change
        """
        trigger_type = context.trigger_type
        
        return trigger_type in [
            "configuration_changed", "new_implementation"
        ] or context.force_update
    
    def generate_content(self, context: UpdateContext) -> str:
        """Generate updated run manual content."""
        # For now, return existing content or generate basic content
        # In a full implementation, this would analyze the current system
        # and generate appropriate run instructions
        
        try:
            existing_content = self.fs_manager.read_file(
                self.document_manager.document_paths["run_manual"]
            )
            
            # Update timestamp in header
            updated_content = re.sub(
                r'# Run Manual - \d{4}-\d{2}-\d{2}',
                f'# Run Manual - {datetime.now().strftime("%Y-%m-%d")}',
                existing_content
            )
            
            return updated_content
            
        except FileNotFoundError:
            return self._generate_initial_run_manual_content()
    
    def _generate_initial_run_manual_content(self) -> str:
        """Generate initial run manual content."""
        now = datetime.now().strftime("%Y-%m-%d")
        return f"""# Run Manual - {now}

## Quick Start
1. Clone the repository
2. Install dependencies
3. Run the application

## System Requirements
- **Python version:** 3.11+
- **Dependencies:** See requirements.txt

## Installation
### First Run (setting up virtual environment and installing dependencies)
```bash
python3.11 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

### Normal Run (activating environment and running the application)
```bash
source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate
python main.py
```

## Configuration
- **Configuration files:** config.py, .env files
- **Environment variables:** Set required environment variables

## Troubleshooting
- **Error:** Common error description
  - **Solution:** How to fix the error

## Run Options
- **Basic:** `python main.py`
- **Debug mode:** `python main.py --debug`
"""


class CodeOrientationUpdater(BaseDocumentUpdater):
    """Updater for the code orientation document (04_code_orientation.md)."""
    
    def _get_document_type(self) -> str:
        return "code_orientation"
    
    def should_update(self, context: UpdateContext) -> bool:
        """
        Determine if code orientation should be updated.
        
        Updates are needed when:
        - New implementations are added
        - File structure changes
        - New components are created
        """
        trigger_type = context.trigger_type
        
        return trigger_type in [
            "new_implementation", "component_updated"
        ] or context.force_update
    
    def generate_content(self, context: UpdateContext) -> str:
        """Generate updated code orientation content."""
        # Analyze current project structure and generate content
        project_structure = self._analyze_project_structure()
        key_files = self._analyze_key_files()
        
        now = datetime.now().strftime("%Y-%m-%d")
        
        content = f"""# Code Orientation - {now}

## Project Structure
"""
        
        for path, description in project_structure.items():
            content += f"- `{path}` - {description}\n"
        
        content += "\n## Key Files\n"
        
        for filename, info in key_files.items():
            content += f"### {filename}\n"
            content += f"- **Purpose:** {info.get('purpose', 'Not documented')}\n"
            content += f"- **Main functions:** {info.get('functions', 'Not analyzed')}\n"
            content += f"- **Dependencies:** {info.get('dependencies', 'Not analyzed')}\n\n"
        
        content += """## Data Flows
[Data flow analysis would be generated here based on code analysis]

## Entry points
- **Main:** main.py - Application entry point
- **API:** Not implemented yet
- **CLI:** Command line interface through main.py

## Configuration
- **Location:** config.py, documentation_system/config.py
- **Format:** Python configuration files
"""
        
        return content
    
    def _analyze_project_structure(self) -> Dict[str, str]:
        """Analyze the current project structure."""
        structure = {}
        
        # Basic structure analysis
        project_root = Path(".")
        
        for item in project_root.iterdir():
            if item.is_dir() and not item.name.startswith('.'):
                if item.name == "documentation_system":
                    structure[f"{item.name}/"] = "Main documentation system package"
                elif item.name == "docs-meta":
                    structure[f"{item.name}/"] = "Documentation files and templates"
                else:
                    structure[f"{item.name}/"] = f"Directory: {item.name}"
            elif item.is_file() and item.suffix == '.py':
                if item.name == "main.py":
                    structure[item.name] = "Main application entry point"
                else:
                    structure[item.name] = f"Python module: {item.stem}"
        
        return structure
    
    def _analyze_key_files(self) -> Dict[str, Dict[str, str]]:
        """Analyze key files in the project."""
        key_files = {}
        
        # Analyze main.py
        try:
            main_content = self.fs_manager.read_file("main.py")
            key_files["main.py"] = {
                "purpose": "Application entry point",
                "functions": "Main execution logic",
                "dependencies": "documentation_system package"
            }
        except FileNotFoundError:
            pass
        
        # Analyze key documentation system files
        key_system_files = [
            "documentation_system/__init__.py",
            "documentation_system/models.py",
            "documentation_system/config.py"
        ]
        
        for file_path in key_system_files:
            try:
                content = self.fs_manager.read_file(file_path)
                filename = Path(file_path).name
                key_files[file_path] = {
                    "purpose": self._extract_file_purpose(content),
                    "functions": self._extract_main_functions(content),
                    "dependencies": self._extract_dependencies(content)
                }
            except FileNotFoundError:
                pass
        
        return key_files
    
    def _extract_file_purpose(self, content: str) -> str:
        """Extract the purpose of a file from its docstring."""
        # Look for module docstring
        docstring_match = re.search(r'"""([^"]+)"""', content)
        if docstring_match:
            return docstring_match.group(1).strip().split('\n')[0]
        return "Purpose not documented"
    
    def _extract_main_functions(self, content: str) -> str:
        """Extract main functions/classes from file content."""
        functions = re.findall(r'^def\s+(\w+)', content, re.MULTILINE)
        classes = re.findall(r'^class\s+(\w+)', content, re.MULTILINE)
        
        items = []
        if classes:
            items.extend([f"{cls} (class)" for cls in classes[:3]])
        if functions:
            items.extend([f"{func}()" for func in functions[:3]])
        
        return ", ".join(items) if items else "No functions/classes found"
    
    def _extract_dependencies(self, content: str) -> str:
        """Extract import dependencies from file content."""
        imports = re.findall(r'^(?:from\s+(\S+)\s+import|import\s+(\S+))', content, re.MULTILINE)
        deps = []
        
        for from_import, direct_import in imports:
            if from_import:
                deps.append(from_import.split('.')[0])
            if direct_import:
                deps.append(direct_import.split('.')[0])
        
        # Filter out standard library imports
        external_deps = [dep for dep in set(deps) if not dep.startswith('_') and dep not in ['os', 'sys', 'datetime', 're', 'pathlib', 'typing']]
        
        return ", ".join(external_deps[:5]) if external_deps else "Standard library only"


class SystemDescriptionUpdater(BaseDocumentUpdater):
    """Updater for the system description document (05_system_description.md)."""
    
    def _get_document_type(self) -> str:
        return "system_description"
    
    def should_update(self, context: UpdateContext) -> bool:
        """
        Determine if system description should be updated.
        
        Updates are needed when:
        - Major architectural changes occur
        - New components are added
        - System workflow changes
        """
        trigger_type = context.trigger_type
        
        return trigger_type in [
            "new_implementation", "component_updated", "scheduled_maintenance"
        ] or context.force_update
    
    def generate_content(self, context: UpdateContext) -> str:
        """Generate updated system description content."""
        now = datetime.now().strftime("%Y-%m-%d")
        
        # Generate high-level system description
        content = f"""# System Description - {now}

## High-Level Architecture
The Documentation System is a comprehensive, automated documentation management solution built with a layered architecture. The system consists of core data models (Problem, Component, Document), manager classes for handling specific operations, and trigger systems for automatic updates.

## Workflow
1. **Event Detection:** System monitors for code changes, errors, and scheduled maintenance
2. **Event Processing:** UpdateTriggers processes events and determines required documentation updates
3. **Content Generation:** Specialized updaters generate appropriate content for each document type
4. **Document Updates:** DocumentManager coordinates updates and maintains document consistency
5. **Archive Management:** Old content is automatically archived based on configured thresholds

## Components and Their Roles
### DocumentManager
- **Role:** Central orchestrator for all documentation operations
- **Input:** Update requests, content data, validation requirements
- **Output:** Updated documentation files, validation reports
- **Communication:** Coordinates with all other system components

### UpdateTriggers
- **Role:** Handles automatic update triggers and event processing
- **Input:** System events (code success, errors, maintenance schedules)
- **Output:** Processed update requests to DocumentManager
- **Communication:** Receives events from external systems, sends updates to DocumentManager

### ProblemTracker
- **Role:** Manages problem lifecycle and categorization
- **Input:** Error reports, problem resolutions, status updates
- **Output:** Updated problems documentation
- **Communication:** Integrates with UpdateTriggers and DocumentManager

### ComponentMonitor
- **Role:** Tracks component status and functionality
- **Input:** Component registrations, status changes, test results
- **Output:** Updated components documentation
- **Communication:** Receives updates from development processes

## Data Models
### Problem Model
- **Structure:** ID, name, description, severity, status, timestamps, solutions
- **Validation:** Required fields, valid severity levels, status transitions
- **Usage:** Tracking issues from discovery through resolution

### Component Model
- **Structure:** Name, purpose, files, dependencies, status, test information
- **Validation:** Status values, progress percentages, file path validation
- **Usage:** Monitoring system components and their development status

### Document Model
- **Structure:** Path, type, content, timestamps, template information
- **Validation:** Path format, document type validation, content structure
- **Usage:** Managing documentation files and their metadata

## API/Interface
- **Event Interface:** Async methods for triggering updates (on_code_success, on_error_detected)
- **Document Interface:** Methods for updating specific document types
- **Query Interface:** Methods for checking document status and retrieving information

## Error handling
- **Event Processing Errors:** Retry mechanism with exponential backoff
- **File System Errors:** Graceful degradation and error logging
- **Content Generation Errors:** Fallback to basic templates and error reporting
- **Validation Errors:** Detailed error messages and recovery suggestions
"""
        
        return content


class DocumentUpdaterManager:
    """
    Manager class that coordinates all document updaters.
    
    This class provides a unified interface for updating all document types
    and handles the coordination between different updaters.
    """
    
    def __init__(self, document_manager: DocumentManager):
        """
        Initialize the document updater manager.
        
        Args:
            document_manager: DocumentManager instance for coordinating updates
        """
        self.document_manager = document_manager
        
        # Initialize all updaters
        self.updaters = {
            "problems": ProblemsDocumentUpdater(document_manager),
            "components": ComponentsDocumentUpdater(document_manager),
            "run_manual": RunManualUpdater(document_manager),
            "code_orientation": CodeOrientationUpdater(document_manager),
            "system_description": SystemDescriptionUpdater(document_manager)
        }
    
    def update_document(self, doc_type: str, context: UpdateContext) -> Optional[Document]:
        """
        Update a specific document type.
        
        Args:
            doc_type: Type of document to update
            context: UpdateContext with update information
            
        Returns:
            Document: Updated document or None if no update was needed
        """
        updater = self.updaters.get(doc_type)
        if not updater:
            raise ValueError(f"No updater available for document type: {doc_type}")
        
        return updater.update_document(context)
    
    def update_all_documents(self, context: UpdateContext) -> List[Document]:
        """
        Update all documents that need updating based on the context.
        
        Args:
            context: UpdateContext with update information
            
        Returns:
            List[Document]: List of updated documents
        """
        updated_documents = []
        
        for doc_type, updater in self.updaters.items():
            try:
                document = updater.update_document(context)
                if document:
                    updated_documents.append(document)
            except Exception as e:
                # Log error but continue with other documents
                print(f"Error updating {doc_type}: {e}")
        
        return updated_documents
    
    def should_update_any(self, context: UpdateContext) -> bool:
        """
        Check if any documents should be updated based on the context.
        
        Args:
            context: UpdateContext with update information
            
        Returns:
            bool: True if any document should be updated
        """
        return any(
            updater.should_update(context) 
            for updater in self.updaters.values()
        )
    
    def get_updater(self, doc_type: str) -> Optional[BaseDocumentUpdater]:
        """
        Get a specific document updater.
        
        Args:
            doc_type: Type of document updater to retrieve
            
        Returns:
            BaseDocumentUpdater: Updater instance or None if not found
        """
        return self.updaters.get(doc_type)