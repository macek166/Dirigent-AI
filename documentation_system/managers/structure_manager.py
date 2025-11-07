"""
Structure Manager for the Documentation System

This module provides the StructureManager class that handles the creation
and initialization of the documentation folder structure, including all
required directories and initial documentation files.
"""

from datetime import datetime
from typing import Optional, Dict, List
import logging

from .filesystem_manager import FileSystemManager
from ..config import Config, default_config, Paths, DOCUMENT_TEMPLATES


class StructureManager:
    """
    Manages the creation and initialization of documentation folder structure.
    
    Handles the setup of the docs-meta directory with all required subfolders
    and generates initial empty documentation files with proper headers.
    """
    
    def __init__(self, filesystem_manager: Optional[FileSystemManager] = None, config: Optional[Config] = None):
        """
        Initialize the StructureManager.
        
        Args:
            filesystem_manager: FileSystemManager instance. Creates new one if None.
            config: Configuration object. Uses default_config if None.
        """
        self.config = config or default_config
        self.fs_manager = filesystem_manager or FileSystemManager(self.config)
        self.logger = logging.getLogger(__name__)
    
    def create_documentation_structure(self) -> bool:
        """
        Create the complete documentation folder structure.
        
        Creates all required directories and initializes documentation files
        with proper headers and empty sections.
        
        Returns:
            True if structure was created successfully, False otherwise
        """
        try:
            self.logger.info("Creating documentation folder structure...")
            
            # Create main directories
            directories_created = self._create_directories()
            if not directories_created:
                return False
            
            # Create initial documentation files
            files_created = self._create_initial_files()
            if not files_created:
                return False
            
            self.logger.info("Documentation folder structure created successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create documentation structure: {str(e)}")
            return False
    
    def _create_directories(self) -> bool:
        """
        Create all required directories for the documentation system.
        
        Returns:
            True if all directories were created successfully, False otherwise
        """
        directories = [
            Paths.DOCS_META,
            Paths.TEMPLATES,
            Paths.ARCHIVE,
            Paths.DOCS  # Ensure docs directory exists
        ]
        
        for directory in directories:
            if not self.fs_manager.create_directory(directory):
                self.logger.error(f"Failed to create directory: {directory}")
                return False
            
        self.logger.info("All required directories created successfully")
        return True
    
    def _create_initial_files(self) -> bool:
        """
        Create initial documentation files with proper headers and structure.
        
        Returns:
            True if all files were created successfully, False otherwise
        """
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        # Core documentation files
        core_files = {
            Paths.CURRENT_PROBLEMS: DOCUMENT_TEMPLATES["problems"].format(date=current_date),
            Paths.FUNCTIONAL_COMPONENTS: DOCUMENT_TEMPLATES["components"].format(date=current_date),
            Paths.RUN_MANUAL: DOCUMENT_TEMPLATES["run_manual"].format(date=current_date),
            Paths.CODE_ORIENTATION: DOCUMENT_TEMPLATES["code_orientation"].format(date=current_date),
            Paths.SYSTEM_DESCRIPTION: DOCUMENT_TEMPLATES["system_description"].format(date=current_date)
        }
        
        # Create core documentation files only if they don't exist
        for file_path, content in core_files.items():
            if not self.fs_manager.file_exists(file_path):
                if not self.fs_manager.write_file(file_path, content):
                    self.logger.error(f"Failed to create file: {file_path}")
                    return False
                self.logger.info(f"Created documentation file: {file_path}")
            else:
                self.logger.info(f"Documentation file already exists: {file_path}")
        
        # Ensure root documentation files exist (create empty ones if missing)
        root_files = [
            Paths.README,
            Paths.DOCUMENTATION,
            Paths.PROGRESS,
            Paths.TABLE_OF_CONTENT
        ]
        
        for file_path in root_files:
            if not self.fs_manager.file_exists(file_path):
                # Create minimal content for root files
                content = self._get_root_file_template(file_path, current_date)
                if not self.fs_manager.write_file(file_path, content):
                    self.logger.error(f"Failed to create root file: {file_path}")
                    return False
                self.logger.info(f"Created root documentation file: {file_path}")
            else:
                self.logger.info(f"Root documentation file already exists: {file_path}")
        
        return True
    
    def _get_root_file_template(self, file_path: str, date: str) -> str:
        """
        Get template content for root documentation files.
        
        Args:
            file_path: Path to the file
            date: Current date string
            
        Returns:
            Template content for the file
        """
        if file_path == Paths.README:
            return f"""# Project Documentation System

Last updated: {date}

## Overview

This project uses a comprehensive documentation system to maintain up-to-date information about development progress, current issues, and system architecture.

## Documentation Structure

- `docs-meta/` - Main documentation folder with specialized project management documents
- `docs/` - Design proposals and implementation plans
- Root documentation files for project overview and progress tracking

## Quick Start

See `docs-meta/03_run_manual.md` for detailed setup and running instructions.

## Navigation

See `TableOfContent.md` for complete documentation navigation.
"""
        
        elif file_path == Paths.DOCUMENTATION:
            return f"""# Technical Documentation

Last updated: {date}

This file serves as an aggregation of key technical information from the documentation system.

## System Overview

See `docs-meta/05_system_description.md` for detailed system architecture and component descriptions.

## Current Status

See `docs-meta/02_functional_components.md` for current component status and functionality.

## Issues and Problems

See `docs-meta/01_current_problems.md` for current issues and their resolution status.
"""
        
        elif file_path == Paths.PROGRESS:
            return f"""# Development Progress Log

Last updated: {date}

## Recent Activity

This file tracks detailed progress and changes in the development process.

### {date}
- Documentation system structure initialized
- Core documentation files created
"""
        
        elif file_path == Paths.TABLE_OF_CONTENT:
            return f"""# Table of Contents

Last updated: {date}

## Documentation System Structure

### Core Documentation (`docs-meta/`)
- [Current Problems](docs-meta/01_current_problems.md) - Active issues and blockers
- [Functional Components](docs-meta/02_functional_components.md) - System component status
- [Run Manual](docs-meta/03_run_manual.md) - Setup and running instructions
- [Code Orientation](docs-meta/04_code_orientation.md) - File structure and data flows
- [System Description](docs-meta/05_system_description.md) - Architecture and design

### Root Documentation
- [README.md](README.md) - Project overview and quick start
- [documentation.md](documentation.md) - Technical documentation aggregation
- [progress.md](progress.md) - Development progress log

### Design and Planning (`docs/`)
- [Design Proposal](docs/design_proposal.md) - System architecture and design
- [Implementation Tasks](docs/tasks.md) - Planned implementation tasks

### Templates and Archive
- [Templates](docs-meta/templates/) - Document templates
- [Archive](docs-meta/archive/) - Archived documentation and resolved issues
"""
        
        else:
            return f"""# {file_path}

Last updated: {date}

This file was automatically created by the documentation system.
"""
    
    def verify_structure(self) -> Dict[str, bool]:
        """
        Verify that all required directories and files exist.
        
        Returns:
            Dictionary mapping file/directory paths to existence status
        """
        structure_status = {}
        
        # Check directories
        directories = [Paths.DOCS_META, Paths.TEMPLATES, Paths.ARCHIVE, Paths.DOCS]
        for directory in directories:
            structure_status[directory] = self.fs_manager.directory_exists(directory)
        
        # Check core documentation files
        core_files = [
            Paths.CURRENT_PROBLEMS,
            Paths.FUNCTIONAL_COMPONENTS,
            Paths.RUN_MANUAL,
            Paths.CODE_ORIENTATION,
            Paths.SYSTEM_DESCRIPTION
        ]
        for file_path in core_files:
            structure_status[file_path] = self.fs_manager.file_exists(file_path)
        
        # Check root files
        root_files = [Paths.README, Paths.DOCUMENTATION, Paths.PROGRESS, Paths.TABLE_OF_CONTENT]
        for file_path in root_files:
            structure_status[file_path] = self.fs_manager.file_exists(file_path)
        
        return structure_status
    
    def get_missing_components(self) -> List[str]:
        """
        Get a list of missing directories and files.
        
        Returns:
            List of missing component paths
        """
        structure_status = self.verify_structure()
        missing = [path for path, exists in structure_status.items() if not exists]
        return missing
    
    def repair_structure(self) -> bool:
        """
        Repair missing components of the documentation structure.
        
        Returns:
            True if repair was successful, False otherwise
        """
        missing_components = self.get_missing_components()
        
        if not missing_components:
            self.logger.info("Documentation structure is complete, no repair needed")
            return True
        
        self.logger.info(f"Repairing {len(missing_components)} missing components...")
        
        # Attempt to recreate the entire structure
        return self.create_documentation_structure()
    
    def get_structure_info(self) -> Dict[str, any]:
        """
        Get comprehensive information about the documentation structure.
        
        Returns:
            Dictionary with structure information and statistics
        """
        structure_status = self.verify_structure()
        missing_components = self.get_missing_components()
        
        total_components = len(structure_status)
        existing_components = sum(1 for exists in structure_status.values() if exists)
        
        return {
            'total_components': total_components,
            'existing_components': existing_components,
            'missing_components': len(missing_components),
            'completion_percentage': (existing_components / total_components) * 100 if total_components > 0 else 0,
            'structure_status': structure_status,
            'missing_list': missing_components,
            'is_complete': len(missing_components) == 0
        }