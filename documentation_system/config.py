"""
Configuration and constants for the Documentation System

This module defines configuration settings, file paths, and constants
used throughout the documentation system.
"""

from pathlib import Path
from typing import Dict, List
from pydantic import BaseModel, Field


class Config(BaseModel):
    """
    Configuration settings for the Documentation System.
    
    Defines paths, update frequencies, archive thresholds, and other
    system-wide settings.
    """
    
    # Directory paths
    docs_meta_dir: str = Field(default="docs-meta", description="Main documentation directory")
    templates_dir: str = Field(default="docs-meta/templates", description="Templates directory")
    archive_dir: str = Field(default="docs-meta/archive", description="Archive directory")
    root_dir: str = Field(default=".", description="Project root directory")
    
    # Archive settings
    archive_threshold_days: int = Field(default=7, description="Days before archiving resolved problems")
    
    # Update frequencies (in hours)
    weekly_maintenance_hours: int = Field(default=168, description="Hours between weekly maintenance (168 = 1 week)")
    document_freshness_hours: int = Field(default=24, description="Hours before document is considered stale")
    
    # File settings
    max_file_size_mb: int = Field(default=10, description="Maximum file size in MB")
    backup_count: int = Field(default=5, description="Number of backup files to keep")
    
    # Validation settings
    required_sections: Dict[str, List[str]] = Field(
        default_factory=lambda: {
            "problems": ["Critical Blockers", "Minor Problems", "Recently Resolved", "Investigation in Progress"],
            "components": ["Fully Functional", "Partially Functional", "In Development"],
            "run_manual": ["Quick Start", "System Requirements", "Installation", "Configuration", "Troubleshooting"],
            "code_orientation": ["Project Structure", "Key Files", "Data Flows", "Entry points"],
            "system_description": ["High-Level Architecture", "Workflow", "Components and Their Roles", "Data Models"]
        },
        description="Required sections for each document type"
    )


# File path constants
class Paths:
    """Constants for file paths used throughout the system"""
    
    # Core documentation files
    CURRENT_PROBLEMS = "docs-meta/01_current_problems.md"
    FUNCTIONAL_COMPONENTS = "docs-meta/02_functional_components.md"
    RUN_MANUAL = "docs-meta/03_run_manual.md"
    CODE_ORIENTATION = "docs-meta/04_code_orientation.md"
    SYSTEM_DESCRIPTION = "docs-meta/05_system_description.md"
    
    # Root documentation files
    README = "README.md"
    DOCUMENTATION = "documentation.md"
    PROGRESS = "progress.md"
    TABLE_OF_CONTENT = "TableOfContent.md"
    
    # Template files
    IMPLEMENTATION_TEMPLATE = "docs-meta/templates/implementation_template.md"
    COMPONENT_TEMPLATE = "docs-meta/templates/component_template.md"
    PROGRESS_ENTRY_TEMPLATE = "docs-meta/templates/progress_entry_template.md"
    
    # Directories
    DOCS_META = "docs-meta"
    TEMPLATES = "docs-meta/templates"
    ARCHIVE = "docs-meta/archive"
    DOCS = "docs"


# Document type mappings
DOCUMENT_TYPE_MAPPING = {
    "problems": Paths.CURRENT_PROBLEMS,
    "components": Paths.FUNCTIONAL_COMPONENTS,
    "run_manual": Paths.RUN_MANUAL,
    "code_orientation": Paths.CODE_ORIENTATION,
    "system_description": Paths.SYSTEM_DESCRIPTION
}


# Problem severity levels with descriptions
PROBLEM_SEVERITY = {
    "Critical": "Blocks further development or causes system failure",
    "Minor": "Affects functionality but doesn't block development",
    "Investigation": "Requires investigation to determine impact and solution"
}


# Component status levels with descriptions
COMPONENT_STATUS = {
    "Fully Functional": "Component is complete and working as expected",
    "Partially Functional": "Component works but has known limitations or issues",
    "In Development": "Component is being actively developed"
}


# Template content for new documents
DOCUMENT_TEMPLATES = {
    "problems": """# Current Problems - {date}

## 🚨 Critical Blockers

## ⚠️ Minor Problems

## ✅ Recently Resolved (last 7 days)

## 🔍 Investigation in Progress
""",
    
    "components": """# Functional Components - {date}

## ✅ Fully Functional

## 🔄 Partially Functional

## 🏗️ In Development
""",
    
    "run_manual": """# Run Manual - {date}

## Quick Start

## System Requirements

## Installation

## Configuration

## Troubleshooting

## Run Options
""",
    
    "code_orientation": """# Code Orientation - {date}

## Project Structure

## Key Files

## Data Flows

## Entry points

## Configuration
""",
    
    "system_description": """# System Description - {date}

## High-Level Architecture

## Workflow

## Components and Their Roles

## Data Models

## API/Interface

## Error handling
"""
}


# Default configuration instance
default_config = Config()