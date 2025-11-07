"""
Diagnostics module for the Documentation System

This module contains classes for system health monitoring, error analysis,
and diagnostic capabilities.
"""

from .diagnostic_engine import (
    DiagnosticEngine, 
    ErrorSeverity, 
    HealthStatus, 
    ErrorPattern, 
    DiagnosticResult
)
from .error_handler import (
    ErrorRecoveryManager,
    RetryHandler,
    RetryStrategy,
    ErrorRecoveryAction,
    ErrorContext,
    ErrorLogger,
    GracefulDegradation,
    with_error_handling,
    error_recovery_manager
)
from .system_monitor import (
    SystemMonitor,
    MarkdownValidator,
    SystemRequirementsValidator,
    EmergencyRecovery,
    ValidationResult,
    ValidationSeverity
)

__all__ = [
    "DiagnosticEngine",
    "ErrorSeverity", 
    "HealthStatus", 
    "ErrorPattern", 
    "DiagnosticResult",
    "ErrorRecoveryManager",
    "RetryHandler",
    "RetryStrategy",
    "ErrorRecoveryAction",
    "ErrorContext",
    "ErrorLogger",
    "GracefulDegradation",
    "with_error_handling",
    "error_recovery_manager",
    "SystemMonitor",
    "MarkdownValidator",
    "SystemRequirementsValidator",
    "EmergencyRecovery",
    "ValidationResult",
    "ValidationSeverity"
]