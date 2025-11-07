"""
System monitoring and validation for the Documentation System

This module implements document validation, system requirements verification,
and emergency recovery procedures.
"""

import re
import sys
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Set
from enum import Enum

from ..config import Config, Paths, DOCUMENT_TEMPLATES
from .diagnostic_engine import DiagnosticEngine, HealthStatus, DiagnosticResult


class ValidationSeverity(Enum):
    """Severity levels for validation issues"""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationResult:
    """Result of a validation check"""
    
    def __init__(self, check_name: str, passed: bool, severity: ValidationSeverity,
                 message: str, details: Dict[str, Any] = None):
        self.check_name = check_name
        self.passed = passed
        self.severity = severity
        self.message = message
        self.details = details or {}
        self.timestamp = datetime.now()


class MarkdownValidator:
    """Validates markdown documents for syntax and required sections"""
    
    def __init__(self, config: Config = None):
        self.config = config or Config()
        
    def validate_markdown_syntax(self, content: str, file_path: str = "") -> List[ValidationResult]:
        """Validate basic markdown syntax"""
        results = []
        lines = content.split('\n')
        
        # Check for common markdown syntax issues
        for i, line in enumerate(lines, 1):
            line_num = i
            
            # Check for unmatched brackets
            if line.count('[') != line.count(']'):
                results.append(ValidationResult(
                    "markdown_syntax",
                    False,
                    ValidationSeverity.WARNING,
                    f"Line {line_num}: Unmatched square brackets",
                    {"file": file_path, "line": line_num, "content": line}
                ))
            
            # Check for unmatched parentheses in links
            if '[' in line and ']' in line:
                # Simple check for markdown links
                link_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
                links = re.findall(link_pattern, line)
                for link_text, link_url in links:
                    if not link_url.strip():
                        results.append(ValidationResult(
                            "markdown_syntax",
                            False,
                            ValidationSeverity.WARNING,
                            f"Line {line_num}: Empty link URL",
                            {"file": file_path, "line": line_num, "link_text": link_text}
                        ))
            
            # Check for malformed headers
            if line.startswith('#'):
                if not re.match(r'^#+\s+.+', line):
                    results.append(ValidationResult(
                        "markdown_syntax",
                        False,
                        ValidationSeverity.WARNING,
                        f"Line {line_num}: Malformed header (missing space after #)",
                        {"file": file_path, "line": line_num, "content": line}
                    ))
        
        # Check for duplicate headers
        headers = []
        for line in lines:
            if line.startswith('#'):
                header_text = re.sub(r'^#+\s*', '', line).strip()
                if header_text in headers:
                    results.append(ValidationResult(
                        "markdown_syntax",
                        False,
                        ValidationSeverity.INFO,
                        f"Duplicate header found: {header_text}",
                        {"file": file_path, "header": header_text}
                    ))
                headers.append(header_text)
        
        if not results:
            results.append(ValidationResult(
                "markdown_syntax",
                True,
                ValidationSeverity.INFO,
                "Markdown syntax is valid",
                {"file": file_path}
            ))
        
        return results
    
    def validate_required_sections(self, content: str, doc_type: str, 
                                  file_path: str = "") -> List[ValidationResult]:
        """Validate that required sections are present"""
        results = []
        
        if doc_type not in self.config.required_sections:
            results.append(ValidationResult(
                "required_sections",
                False,
                ValidationSeverity.ERROR,
                f"Unknown document type: {doc_type}",
                {"file": file_path, "doc_type": doc_type}
            ))
            return results
        
        required_sections = self.config.required_sections[doc_type]
        found_sections = []
        
        # Extract headers from content
        lines = content.split('\n')
        for line in lines:
            if line.startswith('#'):
                header_text = re.sub(r'^#+\s*', '', line).strip()
                # Remove emoji and special characters for comparison
                clean_header = re.sub(r'[^\w\s]', '', header_text).strip()
                found_sections.append(clean_header)
        
        # Check for missing required sections
        missing_sections = []
        for required in required_sections:
            clean_required = re.sub(r'[^\w\s]', '', required).strip()
            found = False
            for found_section in found_sections:
                if clean_required.lower() in found_section.lower():
                    found = True
                    break
            if not found:
                missing_sections.append(required)
        
        if missing_sections:
            results.append(ValidationResult(
                "required_sections",
                False,
                ValidationSeverity.ERROR,
                f"Missing required sections: {', '.join(missing_sections)}",
                {"file": file_path, "missing": missing_sections, "found": found_sections}
            ))
        else:
            results.append(ValidationResult(
                "required_sections",
                True,
                ValidationSeverity.INFO,
                "All required sections are present",
                {"file": file_path, "sections": found_sections}
            ))
        
        return results
    
    def validate_document_freshness(self, file_path: str) -> List[ValidationResult]:
        """Check if document is up to date"""
        results = []
        path = Path(file_path)
        
        if not path.exists():
            results.append(ValidationResult(
                "document_freshness",
                False,
                ValidationSeverity.ERROR,
                f"Document does not exist: {file_path}",
                {"file": file_path}
            ))
            return results
        
        # Check file modification time
        mod_time = datetime.fromtimestamp(path.stat().st_mtime)
        age = datetime.now() - mod_time
        threshold = timedelta(hours=self.config.document_freshness_hours)
        
        if age > threshold:
            results.append(ValidationResult(
                "document_freshness",
                False,
                ValidationSeverity.WARNING,
                f"Document is stale (last modified {age.days} days ago)",
                {"file": file_path, "age_days": age.days, "last_modified": mod_time.isoformat()}
            ))
        else:
            results.append(ValidationResult(
                "document_freshness",
                True,
                ValidationSeverity.INFO,
                "Document is up to date",
                {"file": file_path, "last_modified": mod_time.isoformat()}
            ))
        
        return results
    
    def validate_document(self, file_path: str, doc_type: str = None) -> List[ValidationResult]:
        """Perform comprehensive document validation"""
        results = []
        path = Path(file_path)
        
        if not path.exists():
            results.append(ValidationResult(
                "document_validation",
                False,
                ValidationSeverity.ERROR,
                f"Document does not exist: {file_path}",
                {"file": file_path}
            ))
            return results
        
        try:
            content = path.read_text(encoding='utf-8')
        except Exception as e:
            results.append(ValidationResult(
                "document_validation",
                False,
                ValidationSeverity.ERROR,
                f"Could not read document: {str(e)}",
                {"file": file_path, "error": str(e)}
            ))
            return results
        
        # Validate markdown syntax
        results.extend(self.validate_markdown_syntax(content, file_path))
        
        # Validate required sections if doc_type is provided
        if doc_type:
            results.extend(self.validate_required_sections(content, doc_type, file_path))
        
        # Validate document freshness
        results.extend(self.validate_document_freshness(file_path))
        
        return results


class SystemRequirementsValidator:
    """Validates system requirements and environment"""
    
    def __init__(self):
        self.python_min_version = (3, 8)
        self.required_modules = [
            'pydantic', 'pathlib', 'datetime', 'typing', 'enum'
        ]
        self.optional_modules = [
            'markdown', 'yaml', 'requests'
        ]
    
    def validate_python_version(self) -> ValidationResult:
        """Validate Python version meets requirements"""
        current_version = sys.version_info[:2]
        
        if current_version >= self.python_min_version:
            return ValidationResult(
                "python_version",
                True,
                ValidationSeverity.INFO,
                f"Python version {'.'.join(map(str, current_version))} meets requirements",
                {"current_version": current_version, "required_version": self.python_min_version}
            )
        else:
            return ValidationResult(
                "python_version",
                False,
                ValidationSeverity.ERROR,
                f"Python version {'.'.join(map(str, current_version))} is below minimum {'.'.join(map(str, self.python_min_version))}",
                {"current_version": current_version, "required_version": self.python_min_version}
            )
    
    def validate_required_modules(self) -> List[ValidationResult]:
        """Validate required Python modules are available"""
        results = []
        
        for module in self.required_modules:
            try:
                __import__(module)
                results.append(ValidationResult(
                    "required_modules",
                    True,
                    ValidationSeverity.INFO,
                    f"Required module '{module}' is available",
                    {"module": module}
                ))
            except ImportError as e:
                results.append(ValidationResult(
                    "required_modules",
                    False,
                    ValidationSeverity.ERROR,
                    f"Required module '{module}' is not available: {str(e)}",
                    {"module": module, "error": str(e)}
                ))
        
        return results
    
    def validate_optional_modules(self) -> List[ValidationResult]:
        """Validate optional Python modules"""
        results = []
        
        for module in self.optional_modules:
            try:
                __import__(module)
                results.append(ValidationResult(
                    "optional_modules",
                    True,
                    ValidationSeverity.INFO,
                    f"Optional module '{module}' is available",
                    {"module": module}
                ))
            except ImportError:
                results.append(ValidationResult(
                    "optional_modules",
                    True,  # Still passes since it's optional
                    ValidationSeverity.WARNING,
                    f"Optional module '{module}' is not available (some features may be limited)",
                    {"module": module}
                ))
        
        return results
    
    def validate_disk_space(self, min_free_gb: float = 1.0) -> ValidationResult:
        """Validate available disk space"""
        try:
            total, used, free = shutil.disk_usage(Path.cwd())
            free_gb = free / (1024**3)
            
            if free_gb >= min_free_gb:
                return ValidationResult(
                    "disk_space",
                    True,
                    ValidationSeverity.INFO,
                    f"Sufficient disk space available: {free_gb:.1f}GB free",
                    {"free_gb": free_gb, "required_gb": min_free_gb}
                )
            else:
                return ValidationResult(
                    "disk_space",
                    False,
                    ValidationSeverity.WARNING,
                    f"Low disk space: {free_gb:.1f}GB free (minimum {min_free_gb}GB recommended)",
                    {"free_gb": free_gb, "required_gb": min_free_gb}
                )
        except Exception as e:
            return ValidationResult(
                "disk_space",
                False,
                ValidationSeverity.WARNING,
                f"Could not check disk space: {str(e)}",
                {"error": str(e)}
            )
    
    def validate_file_permissions(self, paths: List[str]) -> List[ValidationResult]:
        """Validate file and directory permissions"""
        results = []
        
        for path_str in paths:
            path = Path(path_str)
            
            if not path.exists():
                # Check if parent directory is writable for file creation
                parent = path.parent
                if parent.exists() and parent.is_dir():
                    if parent.stat().st_mode & 0o200:  # Owner write permission
                        results.append(ValidationResult(
                            "file_permissions",
                            True,
                            ValidationSeverity.INFO,
                            f"Can create file at {path_str} (parent directory is writable)",
                            {"path": path_str, "exists": False, "can_create": True}
                        ))
                    else:
                        results.append(ValidationResult(
                            "file_permissions",
                            False,
                            ValidationSeverity.ERROR,
                            f"Cannot create file at {path_str} (parent directory not writable)",
                            {"path": path_str, "exists": False, "can_create": False}
                        ))
                else:
                    results.append(ValidationResult(
                        "file_permissions",
                        False,
                        ValidationSeverity.ERROR,
                        f"Cannot create file at {path_str} (parent directory does not exist)",
                        {"path": path_str, "exists": False, "parent_exists": False}
                    ))
            else:
                # Check existing file/directory permissions
                is_readable = path.stat().st_mode & 0o400
                is_writable = path.stat().st_mode & 0o200
                
                if is_readable and is_writable:
                    results.append(ValidationResult(
                        "file_permissions",
                        True,
                        ValidationSeverity.INFO,
                        f"File {path_str} has correct permissions (read/write)",
                        {"path": path_str, "readable": True, "writable": True}
                    ))
                else:
                    results.append(ValidationResult(
                        "file_permissions",
                        False,
                        ValidationSeverity.ERROR,
                        f"File {path_str} has insufficient permissions (readable: {bool(is_readable)}, writable: {bool(is_writable)})",
                        {"path": path_str, "readable": bool(is_readable), "writable": bool(is_writable)}
                    ))
        
        return results
    
    def validate_system_requirements(self) -> List[ValidationResult]:
        """Perform comprehensive system requirements validation"""
        results = []
        
        # Validate Python version
        results.append(self.validate_python_version())
        
        # Validate required modules
        results.extend(self.validate_required_modules())
        
        # Validate optional modules
        results.extend(self.validate_optional_modules())
        
        # Validate disk space
        results.append(self.validate_disk_space())
        
        # Validate file permissions for key paths
        key_paths = [
            Paths.DOCS_META,
            Paths.TEMPLATES,
            Paths.ARCHIVE,
            Paths.CURRENT_PROBLEMS,
            Paths.FUNCTIONAL_COMPONENTS
        ]
        results.extend(self.validate_file_permissions(key_paths))
        
        return results


class EmergencyRecovery:
    """Emergency recovery procedures for system failures"""
    
    def __init__(self, config: Config = None):
        self.config = config or Config()
        self.backup_dir = Path("docs-meta/emergency_backup")
        
    def create_emergency_backup(self) -> Dict[str, Any]:
        """Create emergency backup of all documentation"""
        backup_info = {
            "timestamp": datetime.now().isoformat(),
            "backed_up_files": [],
            "errors": []
        }
        
        try:
            # Create backup directory
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Backup core documentation files
            core_files = [
                Paths.CURRENT_PROBLEMS,
                Paths.FUNCTIONAL_COMPONENTS,
                Paths.RUN_MANUAL,
                Paths.CODE_ORIENTATION,
                Paths.SYSTEM_DESCRIPTION
            ]
            
            for file_path in core_files:
                source = Path(file_path)
                if source.exists():
                    backup_name = f"{source.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{source.suffix}"
                    backup_path = self.backup_dir / backup_name
                    
                    try:
                        backup_path.write_text(source.read_text(encoding='utf-8'), encoding='utf-8')
                        backup_info["backed_up_files"].append({
                            "original": str(source),
                            "backup": str(backup_path),
                            "size": backup_path.stat().st_size
                        })
                    except Exception as e:
                        backup_info["errors"].append({
                            "file": str(source),
                            "error": str(e)
                        })
            
        except Exception as e:
            backup_info["errors"].append({
                "operation": "create_backup_directory",
                "error": str(e)
            })
        
        return backup_info
    
    def restore_from_template(self, doc_type: str) -> Dict[str, Any]:
        """Restore a document from its template"""
        restore_info = {
            "timestamp": datetime.now().isoformat(),
            "doc_type": doc_type,
            "success": False,
            "error": None
        }
        
        try:
            if doc_type not in DOCUMENT_TEMPLATES:
                restore_info["error"] = f"No template available for document type: {doc_type}"
                return restore_info
            
            # Get file path for document type
            if doc_type in ["problems", "components", "run_manual", "code_orientation", "system_description"]:
                file_path = {
                    "problems": Paths.CURRENT_PROBLEMS,
                    "components": Paths.FUNCTIONAL_COMPONENTS,
                    "run_manual": Paths.RUN_MANUAL,
                    "code_orientation": Paths.CODE_ORIENTATION,
                    "system_description": Paths.SYSTEM_DESCRIPTION
                }[doc_type]
            else:
                restore_info["error"] = f"Unknown document type: {doc_type}"
                return restore_info
            
            # Create content from template
            template_content = DOCUMENT_TEMPLATES[doc_type]
            content = template_content.format(date=datetime.now().strftime('%Y-%m-%d'))
            
            # Write to file
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')
            
            restore_info["success"] = True
            restore_info["file_path"] = str(path)
            restore_info["content_length"] = len(content)
            
        except Exception as e:
            restore_info["error"] = str(e)
        
        return restore_info
    
    def repair_documentation_structure(self) -> Dict[str, Any]:
        """Repair the entire documentation structure"""
        repair_info = {
            "timestamp": datetime.now().isoformat(),
            "operations": [],
            "errors": [],
            "success": True
        }
        
        try:
            # Create directories
            directories = [
                Path(self.config.docs_meta_dir),
                Path(self.config.templates_dir),
                Path(self.config.archive_dir)
            ]
            
            for directory in directories:
                if not directory.exists():
                    directory.mkdir(parents=True, exist_ok=True)
                    repair_info["operations"].append(f"Created directory: {directory}")
            
            # Restore missing core documents
            doc_types = ["problems", "components", "run_manual", "code_orientation", "system_description"]
            for doc_type in doc_types:
                file_path = {
                    "problems": Paths.CURRENT_PROBLEMS,
                    "components": Paths.FUNCTIONAL_COMPONENTS,
                    "run_manual": Paths.RUN_MANUAL,
                    "code_orientation": Paths.CODE_ORIENTATION,
                    "system_description": Paths.SYSTEM_DESCRIPTION
                }[doc_type]
                
                if not Path(file_path).exists():
                    restore_result = self.restore_from_template(doc_type)
                    if restore_result["success"]:
                        repair_info["operations"].append(f"Restored document: {file_path}")
                    else:
                        repair_info["errors"].append({
                            "operation": f"restore_{doc_type}",
                            "error": restore_result["error"]
                        })
                        repair_info["success"] = False
            
        except Exception as e:
            repair_info["errors"].append({
                "operation": "repair_structure",
                "error": str(e)
            })
            repair_info["success"] = False
        
        return repair_info


class SystemMonitor:
    """Main system monitoring and validation coordinator"""
    
    def __init__(self, config: Config = None):
        self.config = config or Config()
        self.markdown_validator = MarkdownValidator(config)
        self.requirements_validator = SystemRequirementsValidator()
        self.emergency_recovery = EmergencyRecovery(config)
        self.diagnostic_engine = DiagnosticEngine(config)
        
    def run_comprehensive_validation(self) -> Dict[str, Any]:
        """Run comprehensive system validation"""
        validation_report = {
            "timestamp": datetime.now().isoformat(),
            "overall_status": "healthy",
            "validations": {
                "system_requirements": [],
                "document_validation": [],
                "health_checks": []
            },
            "summary": {
                "total_checks": 0,
                "passed": 0,
                "warnings": 0,
                "errors": 0
            }
        }
        
        # Validate system requirements
        req_results = self.requirements_validator.validate_system_requirements()
        validation_report["validations"]["system_requirements"] = [
            {
                "check": result.check_name,
                "passed": result.passed,
                "severity": result.severity.value,
                "message": result.message,
                "details": result.details
            }
            for result in req_results
        ]
        
        # Validate core documents
        doc_validations = []
        doc_types = {
            Paths.CURRENT_PROBLEMS: "problems",
            Paths.FUNCTIONAL_COMPONENTS: "components",
            Paths.RUN_MANUAL: "run_manual",
            Paths.CODE_ORIENTATION: "code_orientation",
            Paths.SYSTEM_DESCRIPTION: "system_description"
        }
        
        for file_path, doc_type in doc_types.items():
            doc_results = self.markdown_validator.validate_document(file_path, doc_type)
            for result in doc_results:
                doc_validations.append({
                    "check": result.check_name,
                    "passed": result.passed,
                    "severity": result.severity.value,
                    "message": result.message,
                    "details": result.details
                })
        
        validation_report["validations"]["document_validation"] = doc_validations
        
        # Run health checks
        health_results = self.diagnostic_engine.run_health_check()
        validation_report["validations"]["health_checks"] = [
            {
                "component": result.component,
                "status": result.status.value,
                "message": result.message,
                "details": result.details
            }
            for result in health_results
        ]
        
        # Calculate summary
        all_results = req_results + [
            ValidationResult(r["check"], r["passed"], ValidationSeverity(r["severity"]), r["message"])
            for r in doc_validations
        ]
        
        validation_report["summary"]["total_checks"] = len(all_results)
        for result in all_results:
            if result.passed:
                validation_report["summary"]["passed"] += 1
            elif result.severity == ValidationSeverity.WARNING:
                validation_report["summary"]["warnings"] += 1
            else:
                validation_report["summary"]["errors"] += 1
        
        # Determine overall status
        if validation_report["summary"]["errors"] > 0:
            validation_report["overall_status"] = "critical"
        elif validation_report["summary"]["warnings"] > 0:
            validation_report["overall_status"] = "warning"
        
        return validation_report
    
    def create_monitoring_report(self) -> str:
        """Create a comprehensive monitoring report"""
        validation_results = self.run_comprehensive_validation()
        
        report = f"""# System Monitoring Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overall Status: {validation_results['overall_status'].upper()}

## Summary
- Total Checks: {validation_results['summary']['total_checks']}
- Passed: {validation_results['summary']['passed']}
- Warnings: {validation_results['summary']['warnings']}
- Errors: {validation_results['summary']['errors']}

## System Requirements
"""
        
        for check in validation_results['validations']['system_requirements']:
            status_icon = "✅" if check['passed'] else "❌"
            report += f"{status_icon} **{check['check']}**: {check['message']}\n"
        
        report += "\n## Document Validation\n"
        for check in validation_results['validations']['document_validation']:
            if check['severity'] == 'error':
                status_icon = "❌"
            elif check['severity'] == 'warning':
                status_icon = "⚠️"
            else:
                status_icon = "✅"
            report += f"{status_icon} **{check['check']}**: {check['message']}\n"
        
        report += "\n## Health Checks\n"
        for check in validation_results['validations']['health_checks']:
            if check['status'] == 'critical':
                status_icon = "❌"
            elif check['status'] == 'warning':
                status_icon = "⚠️"
            else:
                status_icon = "✅"
            report += f"{status_icon} **{check['component']}**: {check['message']}\n"
        
        return report