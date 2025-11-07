"""
Document Manager for the Documentation System

This module provides the DocumentManager class that serves as the central
orchestrator for all documentation operations, including document updates,
validation, and freshness checking.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional, Literal
from pathlib import Path
import re

from ..models import Document
from .filesystem_manager import FileSystemManager
from .problem_tracker import ProblemTracker
from .component_monitor import ComponentMonitor
from .template_engine import TemplateEngine


class DocumentManager:
    """
    Central orchestrator for all documentation operations.
    
    Manages document updates, validation, freshness checking, and coordinates
    between different documentation components like problems and components.
    """
    
    def __init__(self, filesystem_manager: FileSystemManager, 
                 template_engine: TemplateEngine):
        """
        Initialize the DocumentManager.
        
        Args:
            filesystem_manager: FileSystemManager instance for file operations
            template_engine: TemplateEngine instance for template operations
        """
        self.fs_manager = filesystem_manager
        self.template_engine = template_engine
        self.problem_tracker = ProblemTracker(filesystem_manager)
        self.component_monitor = ComponentMonitor(filesystem_manager)
        
        # Document type mappings
        self.document_paths = {
            "problems": "docs-meta/01_current_problems.md",
            "components": "docs-meta/02_functional_components.md", 
            "run_manual": "docs-meta/03_run_manual.md",
            "code_orientation": "docs-meta/04_code_orientation.md",
            "system_description": "docs-meta/05_system_description.md"
        }
        
        self._documents_cache: Dict[str, Document] = {}
        self._load_documents()
    
    def update_document(self, doc_type: str, content: str, 
                       template_used: Optional[str] = None) -> Document:
        """
        Update a specific document with new content.
        
        Args:
            doc_type: Type of document to update
            content: New content for the document
            template_used: Template file used to generate content (optional)
            
        Returns:
            Document: Updated document instance
            
        Raises:
            ValueError: If doc_type is not valid
        """
        if doc_type not in self.document_paths:
            raise ValueError(f"Invalid document type: {doc_type}")
        
        doc_path = self.document_paths[doc_type]
        
        # Create or update document
        document = Document(
            path=doc_path,
            type=doc_type,
            content=content,
            template_used=template_used,
            last_updated=datetime.now()
        )
        
        # Write content to file
        self.fs_manager.write_file(doc_path, content)
        
        # Update cache
        self._documents_cache[doc_type] = document
        
        return document
    
    def update_problems_document(self) -> Document:
        """
        Update the problems document using the ProblemTracker.
        
        Returns:
            Document: Updated problems document
        """
        # The ProblemTracker automatically updates the file, so we just need
        # to create a Document instance to track it
        content = self.fs_manager.read_file(self.document_paths["problems"])
        
        return self.update_document("problems", content)
    
    def update_components_document(self) -> Document:
        """
        Update the components document using the ComponentMonitor.
        
        Returns:
            Document: Updated components document
        """
        # The ComponentMonitor automatically updates the file, so we just need
        # to create a Document instance to track it
        content = self.fs_manager.read_file(self.document_paths["components"])
        
        return self.update_document("components", content)
    
    def update_run_manual(self, quick_start: List[str], requirements: Dict[str, str],
                         installation_steps: List[str], configuration: Dict[str, str],
                         troubleshooting: Dict[str, str], run_options: Dict[str, str]) -> Document:
        """
        Update the run manual document with system information.
        
        Args:
            quick_start: List of quick start steps
            requirements: Dictionary of system requirements
            installation_steps: List of installation steps
            configuration: Dictionary of configuration information
            troubleshooting: Dictionary of common errors and solutions
            run_options: Dictionary of run modes and commands
            
        Returns:
            Document: Updated run manual document
        """
        content = self._generate_run_manual_content(
            quick_start, requirements, installation_steps, 
            configuration, troubleshooting, run_options
        )
        
        return self.update_document("run_manual", content)
    
    def update_code_orientation(self, project_structure: Dict[str, str],
                               key_files: Dict[str, Dict[str, str]], 
                               data_flows: str, entry_points: Dict[str, str],
                               config_info: Dict[str, str]) -> Document:
        """
        Update the code orientation document with project structure information.
        
        Args:
            project_structure: Dictionary mapping paths to descriptions
            key_files: Dictionary of file information
            data_flows: Description or diagram of data flows
            entry_points: Dictionary of system entry points
            config_info: Configuration file information
            
        Returns:
            Document: Updated code orientation document
        """
        content = self._generate_code_orientation_content(
            project_structure, key_files, data_flows, entry_points, config_info
        )
        
        return self.update_document("code_orientation", content)
    
    def update_system_description(self, architecture: str, workflow: List[str],
                                 components: Dict[str, Dict[str, str]], 
                                 data_models: Dict[str, Dict[str, str]],
                                 api_info: Dict[str, str], 
                                 error_handling: Dict[str, str]) -> Document:
        """
        Update the system description document with architecture information.
        
        Args:
            architecture: High-level architecture description
            workflow: List of workflow steps
            components: Dictionary of component information
            data_models: Dictionary of data model information
            api_info: API/interface information
            error_handling: Error handling information
            
        Returns:
            Document: Updated system description document
        """
        content = self._generate_system_description_content(
            architecture, workflow, components, data_models, api_info, error_handling
        )
        
        return self.update_document("system_description", content)
    
    def validate_document(self, doc_type: str) -> Dict[str, List[str]]:
        """
        Validate a document for markdown syntax and required sections.
        
        Args:
            doc_type: Type of document to validate
            
        Returns:
            Dict[str, List[str]]: Dictionary with 'errors' and 'warnings' lists
            
        Raises:
            ValueError: If doc_type is not valid
        """
        if doc_type not in self.document_paths:
            raise ValueError(f"Invalid document type: {doc_type}")
        
        doc_path = self.document_paths[doc_type]
        
        try:
            content = self.fs_manager.read_file(doc_path)
        except FileNotFoundError:
            return {"errors": [f"Document file not found: {doc_path}"], "warnings": []}
        
        errors = []
        warnings = []
        
        # Check for required sections based on document type
        required_sections = self._get_required_sections(doc_type)
        
        for section in required_sections:
            if not re.search(rf'^#{1,6}\s+.*{re.escape(section)}', content, re.MULTILINE | re.IGNORECASE):
                errors.append(f"Missing required section: {section}")
        
        # Check for valid markdown syntax (basic checks)
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            # Check for unmatched brackets
            if line.count('[') != line.count(']'):
                warnings.append(f"Line {i}: Unmatched square brackets")
            
            # Check for unmatched parentheses in links
            if '[' in line and ']' in line:
                bracket_content = re.findall(r'\[([^\]]*)\]', line)
                paren_content = re.findall(r'\(([^)]*)\)', line)
                if len(bracket_content) != len(paren_content):
                    warnings.append(f"Line {i}: Possible malformed link")
        
        # Check for date in header
        if not re.search(r'\d{4}-\d{2}-\d{2}', content[:200]):
            warnings.append("Document header should include last update date")
        
        return {"errors": errors, "warnings": warnings}
    
    def check_document_freshness(self, doc_type: str, max_age_days: int = 7) -> Dict[str, any]:
        """
        Check if a document is up to date.
        
        Args:
            doc_type: Type of document to check
            max_age_days: Maximum age in days before document is considered stale
            
        Returns:
            Dict: Information about document freshness
            
        Raises:
            ValueError: If doc_type is not valid
        """
        if doc_type not in self.document_paths:
            raise ValueError(f"Invalid document type: {doc_type}")
        
        doc_path = self.document_paths[doc_type]
        
        try:
            # Get file modification time
            file_path = Path(doc_path)
            if not file_path.exists():
                return {
                    "is_fresh": False,
                    "age_days": None,
                    "last_modified": None,
                    "status": "missing"
                }
            
            last_modified = datetime.fromtimestamp(file_path.stat().st_mtime)
            age_days = (datetime.now() - last_modified).days
            is_fresh = age_days <= max_age_days
            
            return {
                "is_fresh": is_fresh,
                "age_days": age_days,
                "last_modified": last_modified,
                "status": "fresh" if is_fresh else "stale"
            }
            
        except Exception as e:
            return {
                "is_fresh": False,
                "age_days": None,
                "last_modified": None,
                "status": "error",
                "error": str(e)
            }
    
    def get_stale_documents(self, max_age_days: int = 7) -> List[Dict[str, any]]:
        """
        Get all documents that are older than the specified age.
        
        Args:
            max_age_days: Maximum age in days before document is considered stale
            
        Returns:
            List[Dict]: List of stale document information
        """
        stale_docs = []
        
        for doc_type in self.document_paths.keys():
            freshness = self.check_document_freshness(doc_type, max_age_days)
            if not freshness["is_fresh"]:
                freshness["doc_type"] = doc_type
                freshness["path"] = self.document_paths[doc_type]
                stale_docs.append(freshness)
        
        return stale_docs
    
    def archive_old_content(self, days_threshold: int = 7) -> List[str]:
        """
        Archive old content from documents (primarily resolved problems).
        
        Args:
            days_threshold: Number of days threshold for archiving
            
        Returns:
            List[str]: List of archived items
        """
        archived_items = []
        
        # Archive old problems
        old_problems = self.problem_tracker.archive_old_problems(days_threshold)
        for problem in old_problems:
            archived_items.append(f"Problem: {problem.name}")
        
        return archived_items
    
    def get_document(self, doc_type: str) -> Optional[Document]:
        """
        Get a specific document by type.
        
        Args:
            doc_type: Type of document to retrieve
            
        Returns:
            Document: Document instance or None if not found
        """
        return self._documents_cache.get(doc_type)
    
    def get_all_documents(self) -> List[Document]:
        """
        Get all documents in the system.
        
        Returns:
            List[Document]: List of all documents
        """
        return list(self._documents_cache.values())
    
    def refresh_all_documents(self):
        """Refresh all documents by updating them from their respective sources."""
        # Update problems and components documents (these auto-update)
        self.update_problems_document()
        self.update_components_document()
        
        # Other documents would need specific update calls with new data
        # This method provides a way to refresh the document cache
    
    def _load_documents(self):
        """Load documents from files into cache."""
        for doc_type, doc_path in self.document_paths.items():
            try:
                content = self.fs_manager.read_file(doc_path)
                file_path = Path(doc_path)
                last_modified = datetime.fromtimestamp(file_path.stat().st_mtime)
                
                document = Document(
                    path=doc_path,
                    type=doc_type,
                    content=content,
                    last_updated=last_modified
                )
                
                self._documents_cache[doc_type] = document
                
            except FileNotFoundError:
                # Document doesn't exist yet, will be created when needed
                pass
    
    def _get_required_sections(self, doc_type: str) -> List[str]:
        """
        Get required sections for a document type.
        
        Args:
            doc_type: Type of document
            
        Returns:
            List[str]: List of required section names
        """
        sections_map = {
            "problems": ["Critical Blockers", "Minor Problems", "Recently Resolved", "Investigation"],
            "components": ["Fully Functional", "Partially Functional", "In Development"],
            "run_manual": ["Quick Start", "System Requirements", "Installation", "Configuration"],
            "code_orientation": ["Project Structure", "Key Files", "Data Flows", "Entry points"],
            "system_description": ["Architecture", "Workflow", "Components", "Data Models"]
        }
        
        return sections_map.get(doc_type, [])
    
    def _generate_run_manual_content(self, quick_start: List[str], requirements: Dict[str, str],
                                   installation_steps: List[str], configuration: Dict[str, str],
                                   troubleshooting: Dict[str, str], run_options: Dict[str, str]) -> str:
        """Generate content for the run manual document."""
        now = datetime.now().strftime("%Y-%m-%d")
        
        content = f"""# Run Manual - {now}

## Quick Start
"""
        for i, step in enumerate(quick_start, 1):
            content += f"{i}. {step}\n"
        
        content += "\n## System Requirements\n"
        for req, desc in requirements.items():
            content += f"- **{req}:** {desc}\n"
        
        content += "\n## Installation\n"
        content += "### First Run (setting up virtual environment and installing dependencies)\n"
        for step in installation_steps:
            content += f"- {step}\n"
        
        content += "\n## Configuration\n"
        for config, desc in configuration.items():
            content += f"- **{config}:** {desc}\n"
        
        content += "\n## Troubleshooting\n"
        for error, solution in troubleshooting.items():
            content += f"- **Error:** {error}\n"
            content += f"  - **Solution:** {solution}\n\n"
        
        content += "## Run Options\n"
        for option, command in run_options.items():
            content += f"- **{option}:** {command}\n"
        
        return content
    
    def _generate_code_orientation_content(self, project_structure: Dict[str, str],
                                         key_files: Dict[str, Dict[str, str]], 
                                         data_flows: str, entry_points: Dict[str, str],
                                         config_info: Dict[str, str]) -> str:
        """Generate content for the code orientation document."""
        now = datetime.now().strftime("%Y-%m-%d")
        
        content = f"""# Code Orientation - {now}

## Project Structure
"""
        for path, desc in project_structure.items():
            content += f"- `{path}` - {desc}\n"
        
        content += "\n## Key Files\n"
        for filename, info in key_files.items():
            content += f"### {filename}\n"
            for key, value in info.items():
                content += f"- **{key}:** {value}\n"
            content += "\n"
        
        content += f"## Data Flows\n{data_flows}\n\n"
        
        content += "## Entry points\n"
        for entry_type, desc in entry_points.items():
            content += f"- **{entry_type}:** {desc}\n"
        
        content += "\n## Configuration\n"
        for config_type, desc in config_info.items():
            content += f"- **{config_type}:** {desc}\n"
        
        return content
    
    def _generate_system_description_content(self, architecture: str, workflow: List[str],
                                           components: Dict[str, Dict[str, str]], 
                                           data_models: Dict[str, Dict[str, str]],
                                           api_info: Dict[str, str], 
                                           error_handling: Dict[str, str]) -> str:
        """Generate content for the system description document."""
        now = datetime.now().strftime("%Y-%m-%d")
        
        content = f"""# System Description - {now}

## High-Level Architecture
{architecture}

## Workflow
"""
        for i, step in enumerate(workflow, 1):
            content += f"{i}. {step}\n"
        
        content += "\n## Components and Their Roles\n"
        for comp_name, comp_info in components.items():
            content += f"### {comp_name}\n"
            for key, value in comp_info.items():
                content += f"- **{key}:** {value}\n"
            content += "\n"
        
        content += "## Data Models\n"
        for model_name, model_info in data_models.items():
            content += f"### {model_name}\n"
            for key, value in model_info.items():
                content += f"- **{key}:** {value}\n"
            content += "\n"
        
        content += "## API/Interface\n"
        for api_type, desc in api_info.items():
            content += f"- **{api_type}:** {desc}\n"
        
        content += "\n## Error handling\n"
        for error_type, desc in error_handling.items():
            content += f"- **{error_type}:** {desc}\n"
        
        return content