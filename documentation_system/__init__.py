"""
Documentation System for Kiro

A comprehensive, automated documentation management solution that maintains
project documentation, tracks problems, monitors component status, and provides
diagnostic capabilities.
"""

__version__ = "1.0.0"
__author__ = "Kiro Documentation System"

from .models import Problem, Component, Document
from .config import Config
from .managers import (
    FileSystemManager, StructureManager, TemplateEngine,
    ProblemTracker, ComponentMonitor, DocumentManager
)
from .triggers import UpdateTriggers, EventType, UpdateEvent
from .diagnostics import (
    DiagnosticEngine, SystemMonitor, ErrorRecoveryManager,
    with_error_handling, error_recovery_manager
)
from .main_system import DocumentationSystem
from .settings import ConfigurationManager, AdvancedConfig, get_config, create_default_config_file

__all__ = [
    "Problem", "Component", "Document", "Config",
    "FileSystemManager", "StructureManager", "TemplateEngine",
    "ProblemTracker", "ComponentMonitor", "DocumentManager",
    "UpdateTriggers", "EventType", "UpdateEvent",
    "DiagnosticEngine", "SystemMonitor", "ErrorRecoveryManager",
    "with_error_handling", "error_recovery_manager",
    "DocumentationSystem", "ConfigurationManager", "AdvancedConfig",
    "get_config", "create_default_config_file"
]