"""
Managers module for the Documentation System

This module contains manager classes that handle specific aspects of the
documentation system, including file operations, templates, and updates.
"""

from .filesystem_manager import FileSystemManager
from .structure_manager import StructureManager
from .template_engine import TemplateEngine
from .problem_tracker import ProblemTracker
from .component_monitor import ComponentMonitor
from .document_manager import DocumentManager

__all__ = [
    "FileSystemManager", "StructureManager", "TemplateEngine",
    "ProblemTracker", "ComponentMonitor", "DocumentManager"
]