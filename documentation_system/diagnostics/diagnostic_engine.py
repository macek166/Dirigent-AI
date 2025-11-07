"""
DiagnosticEngine for the Documentation System

This module implements health check scripts, error pattern recognition,
and solution suggestion capabilities for system components.
"""

import os
import re
import logging
import traceback
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
from enum import Enum

from ..models import Problem, Component
from ..config import Config, Paths


class ErrorSeverity(Enum):
    """Enumeration for error severity levels"""
    CRITICAL = "Critical"
    MINOR = "Minor"
    INVESTIGATION = "Investigation"


class HealthStatus(Enum):
    """Enumeration for component health status"""
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


class ErrorPattern:
    """Class representing an error pattern for recognition"""
    
    def __init__(self, pattern: str, severity: ErrorSeverity, category: str, 
                 solution: str, description: str = ""):
        self.pattern = re.compile(pattern, re.IGNORECASE)
        self.severity = severity
        self.category = category
        self.solution = solution
        self.description = description
        self.match_count = 0
        self.last_matched = None


class DiagnosticResult:
    """Class representing the result of a diagnostic check"""
    
    def __init__(self, component: str, status: HealthStatus, 
                 message: str, details: Dict[str, Any] = None):
        self.component = component
        self.status = status
        self.message = message
        self.details = details or {}
        self.timestamp = datetime.now()


class DiagnosticEngine:
    """
    Main diagnostic engine for system health monitoring and error analysis.
    
    Provides health check scripts, error pattern recognition, and solution
    suggestions for system components.
    """
    
    def __init__(self, config: Config = None):
        self.config = config or Config()
        self.logger = logging.getLogger(__name__)
        self.error_patterns = self._initialize_error_patterns()
        self.component_health = {}
        self.error_history = []
        
    def _initialize_error_patterns(self) -> List[ErrorPattern]:
        """Initialize common error patterns for recognition"""
        patterns = [
            # File system errors
            ErrorPattern(
                r"FileNotFoundError|No such file or directory",
                ErrorSeverity.CRITICAL,
                "filesystem",
                "Check if the file path exists and has correct permissions. "
                "Verify the file hasn't been moved or deleted.",
                "File or directory not found"
            ),
            ErrorPattern(
                r"PermissionError|Permission denied",
                ErrorSeverity.CRITICAL,
                "filesystem",
                "Check file/directory permissions. Run with appropriate privileges "
                "or change file ownership/permissions.",
                "Permission denied accessing file or directory"
            ),
            ErrorPattern(
                r"OSError.*No space left on device",
                ErrorSeverity.CRITICAL,
                "filesystem",
                "Free up disk space by removing unnecessary files or expanding storage.",
                "Insufficient disk space"
            ),
            
            # Python/Import errors
            ErrorPattern(
                r"ModuleNotFoundError|ImportError",
                ErrorSeverity.CRITICAL,
                "import",
                "Install missing module using pip or check if module name is correct. "
                "Verify virtual environment is activated.",
                "Missing Python module or import error"
            ),
            ErrorPattern(
                r"AttributeError.*has no attribute",
                ErrorSeverity.MINOR,
                "code",
                "Check if the attribute name is correct and the object has been "
                "properly initialized. Review API documentation.",
                "Object attribute not found"
            ),
            ErrorPattern(
                r"TypeError.*takes.*positional argument",
                ErrorSeverity.MINOR,
                "code",
                "Check function signature and ensure correct number of arguments "
                "are being passed.",
                "Incorrect number of function arguments"
            ),
            
            # Configuration errors
            ErrorPattern(
                r"KeyError.*config|Configuration.*missing",
                ErrorSeverity.CRITICAL,
                "configuration",
                "Check configuration file for missing keys. Verify environment "
                "variables are set correctly.",
                "Missing configuration parameter"
            ),
            
            # Network/API errors
            ErrorPattern(
                r"ConnectionError|TimeoutError|requests.*timeout",
                ErrorSeverity.MINOR,
                "network",
                "Check network connectivity. Verify API endpoints are accessible. "
                "Consider implementing retry logic with exponential backoff.",
                "Network connectivity or timeout issue"
            ),
            
            # Documentation system specific errors
            ErrorPattern(
                r"Template.*not found|TemplateNotFound",
                ErrorSeverity.MINOR,
                "documentation",
                "Check if template file exists in templates directory. "
                "Verify template path configuration.",
                "Documentation template not found"
            ),
            ErrorPattern(
                r"Markdown.*validation|Invalid.*markdown",
                ErrorSeverity.MINOR,
                "documentation",
                "Check markdown syntax. Ensure required sections are present. "
                "Validate markdown formatting.",
                "Markdown validation error"
            ),
        ]
        
        return patterns
    
    def run_health_check(self, component: str = None) -> List[DiagnosticResult]:
        """
        Execute comprehensive health check for system components.
        
        Args:
            component: Specific component to check, or None for all components
            
        Returns:
            List of DiagnosticResult objects
        """
        results = []
        
        if component:
            components_to_check = [component]
        else:
            components_to_check = [
                "filesystem",
                "documentation_structure", 
                "templates",
                "configuration",
                "python_environment"
            ]
        
        for comp in components_to_check:
            try:
                if comp == "filesystem":
                    result = self._check_filesystem_health()
                elif comp == "documentation_structure":
                    result = self._check_documentation_structure()
                elif comp == "templates":
                    result = self._check_templates_health()
                elif comp == "configuration":
                    result = self._check_configuration_health()
                elif comp == "python_environment":
                    result = self._check_python_environment()
                else:
                    result = DiagnosticResult(
                        comp, HealthStatus.UNKNOWN, 
                        f"Unknown component: {comp}"
                    )
                
                results.append(result)
                self.component_health[comp] = result
                
            except Exception as e:
                error_result = DiagnosticResult(
                    comp, HealthStatus.CRITICAL,
                    f"Health check failed: {str(e)}",
                    {"exception": str(e), "traceback": traceback.format_exc()}
                )
                results.append(error_result)
                self.component_health[comp] = error_result
        
        return results
    
    def _check_filesystem_health(self) -> DiagnosticResult:
        """Check filesystem health and permissions"""
        issues = []
        
        # Check if required directories exist and are writable
        required_dirs = [
            self.config.docs_meta_dir,
            self.config.templates_dir,
            self.config.archive_dir
        ]
        
        for dir_path in required_dirs:
            path = Path(dir_path)
            if not path.exists():
                issues.append(f"Directory {dir_path} does not exist")
            elif not path.is_dir():
                issues.append(f"Path {dir_path} exists but is not a directory")
            elif not os.access(path, os.W_OK):
                issues.append(f"Directory {dir_path} is not writable")
        
        # Check disk space
        try:
            import shutil
            total, used, free = shutil.disk_usage(Path.cwd())
            free_gb = free // (1024**3)
            if free_gb < 1:  # Less than 1GB free
                issues.append(f"Low disk space: {free_gb}GB remaining")
        except Exception as e:
            issues.append(f"Could not check disk space: {e}")
        
        if issues:
            return DiagnosticResult(
                "filesystem", HealthStatus.WARNING,
                f"Filesystem issues detected: {'; '.join(issues)}",
                {"issues": issues}
            )
        else:
            return DiagnosticResult(
                "filesystem", HealthStatus.HEALTHY,
                "Filesystem is healthy"
            )
    
    def _check_documentation_structure(self) -> DiagnosticResult:
        """Check documentation structure integrity"""
        issues = []
        
        # Check if core documentation files exist
        core_files = [
            Paths.CURRENT_PROBLEMS,
            Paths.FUNCTIONAL_COMPONENTS,
            Paths.RUN_MANUAL,
            Paths.CODE_ORIENTATION,
            Paths.SYSTEM_DESCRIPTION
        ]
        
        for file_path in core_files:
            path = Path(file_path)
            if not path.exists():
                issues.append(f"Core documentation file missing: {file_path}")
            elif path.stat().st_size == 0:
                issues.append(f"Core documentation file is empty: {file_path}")
        
        if issues:
            return DiagnosticResult(
                "documentation_structure", HealthStatus.CRITICAL,
                f"Documentation structure issues: {'; '.join(issues)}",
                {"missing_files": issues}
            )
        else:
            return DiagnosticResult(
                "documentation_structure", HealthStatus.HEALTHY,
                "Documentation structure is complete"
            )
    
    def _check_templates_health(self) -> DiagnosticResult:
        """Check template files health"""
        issues = []
        
        template_files = [
            Paths.IMPLEMENTATION_TEMPLATE,
            Paths.COMPONENT_TEMPLATE,
            Paths.PROGRESS_ENTRY_TEMPLATE
        ]
        
        for template_path in template_files:
            path = Path(template_path)
            if not path.exists():
                issues.append(f"Template file missing: {template_path}")
            elif path.stat().st_size == 0:
                issues.append(f"Template file is empty: {template_path}")
        
        if issues:
            return DiagnosticResult(
                "templates", HealthStatus.WARNING,
                f"Template issues: {'; '.join(issues)}",
                {"missing_templates": issues}
            )
        else:
            return DiagnosticResult(
                "templates", HealthStatus.HEALTHY,
                "All templates are available"
            )
    
    def _check_configuration_health(self) -> DiagnosticResult:
        """Check configuration validity"""
        issues = []
        
        try:
            # Validate configuration object
            config = self.config
            
            # Check required directories are configured
            if not config.docs_meta_dir:
                issues.append("docs_meta_dir not configured")
            if not config.templates_dir:
                issues.append("templates_dir not configured")
            if not config.archive_dir:
                issues.append("archive_dir not configured")
            
            # Check numeric values are reasonable
            if config.archive_threshold_days < 1:
                issues.append("archive_threshold_days must be positive")
            if config.max_file_size_mb < 1:
                issues.append("max_file_size_mb must be positive")
                
        except Exception as e:
            issues.append(f"Configuration validation error: {e}")
        
        if issues:
            return DiagnosticResult(
                "configuration", HealthStatus.WARNING,
                f"Configuration issues: {'; '.join(issues)}",
                {"config_issues": issues}
            )
        else:
            return DiagnosticResult(
                "configuration", HealthStatus.HEALTHY,
                "Configuration is valid"
            )
    
    def _check_python_environment(self) -> DiagnosticResult:
        """Check Python environment health"""
        issues = []
        
        try:
            import sys
            
            # Check Python version
            if sys.version_info < (3, 8):
                issues.append(f"Python version {sys.version} may be too old")
            
            # Check required modules
            required_modules = ['pydantic', 'pathlib', 'datetime', 'typing']
            for module in required_modules:
                try:
                    __import__(module)
                except ImportError:
                    issues.append(f"Required module not available: {module}")
            
        except Exception as e:
            issues.append(f"Environment check error: {e}")
        
        if issues:
            return DiagnosticResult(
                "python_environment", HealthStatus.WARNING,
                f"Python environment issues: {'; '.join(issues)}",
                {"env_issues": issues}
            )
        else:
            return DiagnosticResult(
                "python_environment", HealthStatus.HEALTHY,
                "Python environment is healthy"
            )
    
    def analyze_error(self, error_text: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze error text and categorize it using pattern recognition.
        
        Args:
            error_text: The error message or traceback to analyze
            context: Additional context about where the error occurred
            
        Returns:
            Dictionary containing error analysis results
        """
        context = context or {}
        
        # Find matching patterns
        matches = []
        for pattern in self.error_patterns:
            if pattern.pattern.search(error_text):
                pattern.match_count += 1
                pattern.last_matched = datetime.now()
                matches.append(pattern)
        
        # Determine severity (use highest severity from matches)
        severity = ErrorSeverity.INVESTIGATION
        if matches:
            severities = [match.severity for match in matches]
            if ErrorSeverity.CRITICAL in severities:
                severity = ErrorSeverity.CRITICAL
            elif ErrorSeverity.MINOR in severities:
                severity = ErrorSeverity.MINOR
        
        # Generate analysis result
        analysis = {
            "timestamp": datetime.now().isoformat(),
            "error_text": error_text,
            "severity": severity.value,
            "matches": len(matches),
            "patterns_matched": [
                {
                    "category": match.category,
                    "description": match.description,
                    "solution": match.solution
                }
                for match in matches
            ],
            "context": context
        }
        
        # Store in error history
        self.error_history.append(analysis)
        
        return analysis
    
    def suggest_solution(self, error_analysis: Dict[str, Any]) -> List[str]:
        """
        Suggest solutions based on error analysis.
        
        Args:
            error_analysis: Result from analyze_error method
            
        Returns:
            List of suggested solutions
        """
        suggestions = []
        
        # Add solutions from matched patterns
        for pattern_match in error_analysis.get("patterns_matched", []):
            if pattern_match["solution"]:
                suggestions.append(pattern_match["solution"])
        
        # Add general suggestions based on severity
        severity = error_analysis.get("severity", "Investigation")
        if severity == "Critical":
            suggestions.append(
                "This is a critical error that may block system operation. "
                "Address immediately and consider implementing preventive measures."
            )
        elif severity == "Minor":
            suggestions.append(
                "This is a minor issue that should be addressed when convenient. "
                "Monitor for frequency and impact."
            )
        else:
            suggestions.append(
                "This error requires investigation to determine root cause and impact. "
                "Gather additional context and logs."
            )
        
        # Add context-specific suggestions
        context = error_analysis.get("context", {})
        if "component" in context:
            suggestions.append(
                f"Check the {context['component']} component documentation "
                "and run component-specific diagnostics."
            )
        
        return suggestions
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get statistics about error patterns and frequency"""
        stats = {
            "total_errors_analyzed": len(self.error_history),
            "pattern_matches": {},
            "severity_distribution": {"Critical": 0, "Minor": 0, "Investigation": 0},
            "most_common_categories": {},
            "recent_errors": []
        }
        
        # Calculate pattern statistics
        for pattern in self.error_patterns:
            if pattern.match_count > 0:
                stats["pattern_matches"][pattern.category] = {
                    "count": pattern.match_count,
                    "last_matched": pattern.last_matched.isoformat() if pattern.last_matched else None,
                    "description": pattern.description
                }
        
        # Calculate severity distribution
        for error in self.error_history:
            severity = error.get("severity", "Investigation")
            stats["severity_distribution"][severity] += 1
        
        # Get recent errors (last 10)
        stats["recent_errors"] = self.error_history[-10:] if self.error_history else []
        
        return stats
    
    def create_problem_from_error(self, error_analysis: Dict[str, Any]) -> Problem:
        """
        Create a Problem object from error analysis results.
        
        Args:
            error_analysis: Result from analyze_error method
            
        Returns:
            Problem object ready to be tracked
        """
        # Generate problem ID based on error content
        import hashlib
        error_hash = hashlib.md5(error_analysis["error_text"].encode()).hexdigest()[:8]
        problem_id = f"error_{error_hash}"
        
        # Extract problem name from error
        error_lines = error_analysis["error_text"].split('\n')
        problem_name = error_lines[-1] if error_lines else "Unknown Error"
        if len(problem_name) > 100:
            problem_name = problem_name[:97] + "..."
        
        # Create problem description
        description = f"Error detected: {error_analysis['error_text']}"
        if error_analysis.get("context"):
            description += f"\nContext: {error_analysis['context']}"
        
        # Determine impact based on severity
        severity_map = {
            "Critical": "System functionality is blocked or severely impacted",
            "Minor": "System functionality is partially affected",
            "Investigation": "Impact is unknown and requires investigation"
        }
        impact = severity_map.get(error_analysis["severity"], "Unknown impact")
        
        # Get suggested solutions
        solutions = self.suggest_solution(error_analysis)
        
        return Problem(
            id=problem_id,
            name=problem_name,
            description=description,
            severity=error_analysis["severity"],
            impact=impact,
            attempted_solutions=solutions[:3]  # Limit to first 3 suggestions
        )