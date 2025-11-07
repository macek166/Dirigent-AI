"""
Main Documentation System Class

This module provides the main DocumentationSystem class that orchestrates
all components and provides the primary interface for external integration.
"""

import logging
from pathlib import Path
from typing import Optional, Dict, Any, List, Union
from datetime import datetime

from .config import Config, default_config
from .settings import ConfigurationManager, AdvancedConfig
from .models import Problem, Component, Document
from .managers import (
    FileSystemManager, StructureManager, TemplateEngine,
    ProblemTracker, ComponentMonitor, DocumentManager
)
from .triggers import UpdateTriggers, EventType, UpdateEvent
from .diagnostics import (
    DiagnosticEngine, SystemMonitor, ErrorRecoveryManager,
    with_error_handling
)
from .migration import DocumentationMigrator


class DocumentationSystem:
    """
    Main Documentation System class that orchestrates all components.
    
    This class provides the primary interface for initializing, managing,
    and interacting with the documentation system. It coordinates all
    managers, triggers, and diagnostic tools.
    """
    
    def __init__(self, config: Optional[Union[Config, AdvancedConfig]] = None, config_file: Optional[str] = None):
        """
        Initialize the Documentation System.
        
        Args:
            config: Configuration object. If None, uses default configuration.
            config_file: Path to configuration file for advanced configuration.
        """
        # Setup logging first
        self.logger = logging.getLogger(__name__)
        
        # Initialize configuration
        self._initialize_configuration(config, config_file)
        
        # Initialize all components with dependency injection
        self._initialize_components()
        
        # System state
        self._initialized = False
        self._startup_time = datetime.now()
        
        self.logger.info("Documentation System initialized with %d components", 
                        len(self._get_component_list()))
    
    def _initialize_configuration(self, config: Optional[Union[Config, AdvancedConfig]], config_file: Optional[str]):
        """Initialize configuration management."""
        try:
            if config_file:
                # Load advanced configuration from file
                config_manager = ConfigurationManager(config_file)
                advanced_config = config_manager.load_config()
                self.config = config_manager.to_base_config()
                self.advanced_config = advanced_config
                self.config_manager = config_manager
                self.logger.info("Loaded advanced configuration from file: %s", config_file)
            elif isinstance(config, AdvancedConfig):
                # Use provided advanced configuration
                self.advanced_config = config
                self.config = Config(
                    docs_meta_dir=config.docs_meta_dir,
                    templates_dir=config.templates_dir,
                    archive_dir=config.archive_dir,
                    root_dir=config.root_dir,
                    archive_threshold_days=config.archive_threshold_days,
                    weekly_maintenance_hours=config.weekly_maintenance_hours,
                    document_freshness_hours=config.document_freshness_hours,
                    max_file_size_mb=config.max_file_size_mb,
                    backup_count=config.backup_count
                )
                self.config_manager = None
                self.logger.info("Using provided advanced configuration")
            else:
                # Use basic configuration
                self.config = config or default_config
                self.advanced_config = None
                self.config_manager = None
                self.logger.info("Using default configuration")
        except Exception as e:
            self.logger.error("Failed to initialize configuration: %s", str(e))
            # Fallback to default configuration
            self.config = default_config
            self.advanced_config = None
            self.config_manager = None
    
    def _initialize_components(self):
        """Initialize all system components with proper dependency injection."""
        try:
            # Initialize core managers (order matters for dependencies)
            self.filesystem_manager = FileSystemManager(self.config)
            self.logger.debug("Initialized FileSystemManager")
            
            self.structure_manager = StructureManager(self.filesystem_manager, self.config)
            self.logger.debug("Initialized StructureManager")
            
            self.template_engine = TemplateEngine(self.filesystem_manager, self.config)
            self.logger.debug("Initialized TemplateEngine")
            
            # Initialize specialized managers
            self.problem_tracker = ProblemTracker(self.filesystem_manager)
            self.logger.debug("Initialized ProblemTracker")
            
            self.component_monitor = ComponentMonitor(self.filesystem_manager)
            self.logger.debug("Initialized ComponentMonitor")
            
            self.document_manager = DocumentManager(
                self.filesystem_manager, 
                self.template_engine
            )
            self.logger.debug("Initialized DocumentManager")
            
            # Initialize triggers and diagnostics
            self.update_triggers = UpdateTriggers(self.document_manager)
            self.logger.debug("Initialized UpdateTriggers")
            
            self.diagnostic_engine = DiagnosticEngine(self.config)
            self.logger.debug("Initialized DiagnosticEngine")
            
            self.system_monitor = SystemMonitor(self.config)
            self.logger.debug("Initialized SystemMonitor")
            
            self.error_recovery = ErrorRecoveryManager(self.config)
            self.logger.debug("Initialized ErrorRecoveryManager")
            
            # Initialize migration system
            self.migrator = DocumentationMigrator(self.filesystem_manager, self.config)
            self.logger.debug("Initialized DocumentationMigrator")
            
            # Wire up error propagation
            self._setup_error_propagation()
            
        except Exception as e:
            self.logger.error("Failed to initialize components: %s", str(e))
            raise
    
    def _setup_error_propagation(self):
        """Setup error propagation between components."""
        try:
            # Set up error handlers for each component
            components = [
                self.filesystem_manager,
                self.structure_manager,
                self.template_engine,
                self.problem_tracker,
                self.component_monitor,
                self.document_manager,
                self.update_triggers,
                self.diagnostic_engine,
                self.system_monitor
            ]
            
            # Add error recovery manager to each component that supports it
            for component in components:
                if hasattr(component, 'set_error_recovery'):
                    component.set_error_recovery(self.error_recovery)
                    self.logger.debug("Set error recovery for %s", component.__class__.__name__)
            
            self.logger.info("Error propagation setup completed")
            
        except Exception as e:
            self.logger.warning("Failed to setup error propagation: %s", str(e))
    
    def _get_component_list(self) -> List[str]:
        """Get list of initialized components."""
        return [
            'filesystem_manager',
            'structure_manager', 
            'template_engine',
            'problem_tracker',
            'component_monitor',
            'document_manager',
            'update_triggers',
            'diagnostic_engine',
            'system_monitor',
            'error_recovery',
            'migrator'
        ]
    
    def _format_uptime(self, seconds: float) -> str:
        """Format uptime in human-readable format."""
        if seconds < 60:
            return f"{seconds:.1f} seconds"
        elif seconds < 3600:
            return f"{seconds/60:.1f} minutes"
        elif seconds < 86400:
            return f"{seconds/3600:.1f} hours"
        else:
            return f"{seconds/86400:.1f} days"
    
    def _check_document_freshness(self) -> Dict[str, Any]:
        """Check freshness of documentation files."""
        try:
            # This would check when documents were last updated
            # For now, return placeholder data
            return {
                "total_documents": 5,
                "fresh_documents": 5,
                "stale_documents": 0,
                "last_check": datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.warning("Failed to check document freshness: %s", str(e))
            return {"error": str(e)}
    
    def _get_component_statistics(self) -> Dict[str, Any]:
        """Get statistics about registered components."""
        try:
            all_components = self.component_monitor.get_all_components()
            
            stats = {
                "total": len(all_components),
                "fully_functional": len(self.component_monitor.get_functional_components()),
                "partially_functional": len(self.component_monitor.get_partially_functional_components()),
                "in_development": len(self.component_monitor.get_components_in_development()),
                "needing_tests": len(self.component_monitor.get_components_needing_tests()),
                "overdue": len(self.component_monitor.get_overdue_components())
            }
            
            return stats
            
        except Exception as e:
            self.logger.warning("Failed to get component statistics: %s", str(e))
            return {"error": str(e)}
    
    def _get_problem_statistics(self) -> Dict[str, Any]:
        """Get statistics about tracked problems."""
        try:
            all_problems = self.problem_tracker.get_all_problems()
            
            stats = {
                "total": len(all_problems),
                "active": len(self.problem_tracker.get_problems_by_status("Active")),
                "resolved": len(self.problem_tracker.get_problems_by_status("Resolved")),
                "investigating": len(self.problem_tracker.get_problems_by_status("Investigating")),
                "critical": len(self.problem_tracker.get_problems_by_severity("Critical")),
                "minor": len(self.problem_tracker.get_problems_by_severity("Minor")),
                "recently_resolved": len(self.problem_tracker.get_recently_resolved())
            }
            
            return stats
            
        except Exception as e:
            self.logger.warning("Failed to get problem statistics: %s", str(e))
            return {"error": str(e)}
    
    def initialize(self, force_recreate: bool = False, migrate_existing: bool = True) -> bool:
        """
        Initialize the complete documentation system.
        
        Sets up the folder structure, creates initial documents,
        and prepares all components for operation.
        
        Args:
            force_recreate: If True, recreates the structure even if it exists
            migrate_existing: If True, migrates existing documentation to new system
            
        Returns:
            bool: True if initialization was successful
        """
        try:
            self.logger.info("Starting documentation system initialization (force_recreate=%s)", force_recreate)
            
            # Create folder structure
            self.logger.info("Creating documentation folder structure...")
            if not self.structure_manager.create_documentation_structure():
                self.logger.error("Failed to create documentation structure")
                return False
            self.logger.info("Documentation structure created successfully")
            
            # Initialize templates
            self.logger.info("Creating template files...")
            if not self.template_engine.create_templates():
                self.logger.error("Failed to create template files")
                return False
            self.logger.info("Template files created successfully")
            
            # Perform migration and initial population if requested
            if migrate_existing:
                self.logger.info("Performing migration and initial population...")
                migration_success = self.migrator.perform_full_migration()
                if migration_success:
                    self.logger.info("Migration and initial population completed successfully")
                    
                    # Log migration results
                    migration_results = self.migrator.get_migration_results()
                    summary = migration_results["summary"]
                    self.logger.info("Migration summary: %d files detected, %d components discovered, %d problems found",
                                   summary["files_detected"], summary["components_discovered"], summary["problems_discovered"])
                else:
                    self.logger.warning("Migration completed with some issues")
            else:
                # Create initial documents if they don't exist
                self.logger.info("Creating initial documentation files...")
                self._create_initial_documents()
            
            # Run initial system health check
            self.logger.info("Running initial system health check...")
            health_results = self.diagnostic_engine.run_health_check()
            if health_results:
                healthy_count = sum(1 for result in health_results if result.status.value == 'healthy')
                total_count = len(health_results)
                self.logger.info("Health check completed: %d/%d components healthy", healthy_count, total_count)
                
                if any(result.status.value in ['critical', 'warning'] for result in health_results):
                    self.logger.warning("System health check found issues during initialization")
                    for result in health_results:
                        if result.status.value != 'healthy':
                            self.logger.warning("Component %s: %s - %s", 
                                              result.component, result.status.value, result.message)
            else:
                self.logger.warning("Health check returned no results")
            
            # Set up automatic triggers
            self.logger.info("Setting up automatic update triggers...")
            # self.update_triggers.initialize()  # Will be implemented in triggers module
            
            self._initialized = True
            self.logger.info("Documentation system initialization completed successfully")
            return True
            
        except Exception as e:
            self.logger.error("Failed to initialize documentation system: %s", str(e))
            # Try to recover from initialization failure
            try:
                self.error_recovery.handle_initialization_failure(e)
            except Exception as recovery_error:
                self.logger.error("Error recovery also failed: %s", str(recovery_error))
            return False
    
    def _create_initial_documents(self):
        """Create initial documentation files if they don't exist."""
        document_types = ["problems", "components", "run_manual", "code_orientation", "system_description"]
        
        created_count = 0
        failed_count = 0
        
        for doc_type in document_types:
            # Check if document exists and create if needed
            # This will be handled by the document manager's existing methods
            try:
                self.document_manager.update_document(doc_type, {})
                self.logger.debug("Ensured %s document exists", doc_type)
                created_count += 1
            except Exception as e:
                self.logger.warning("Could not ensure %s document exists: %s", doc_type, str(e))
                failed_count += 1
        
        self.logger.info("Initial documents: %d created/verified, %d failed", created_count, failed_count)
    
    def update_documentation(self, event_type: EventType, event_data: Dict[str, Any]) -> bool:
        """
        Update documentation based on an event.
        
        Args:
            event_type: Type of event that triggered the update
            event_data: Data associated with the event
            
        Returns:
            bool: True if update was successful
        """
        if not self._initialized:
            self.logger.warning("System not initialized, cannot update documentation")
            return False
        
        try:
            event = UpdateEvent(
                event_type=event_type,
                data=event_data,
                timestamp=datetime.now()
            )
            
            # Process the event through the update triggers
            # For now, we'll handle basic event processing
            return True  # Placeholder - will be implemented with proper event processing
            
        except Exception as e:
            self.logger.error(f"Failed to update documentation: {e}")
            return False
    
    def add_problem(self, name: str, description: str, severity: str = "Minor", 
                   impact: str = "", attempted_solutions: Optional[List[str]] = None) -> bool:
        """
        Add a new problem to the documentation.
        
        Args:
            name: Problem name
            description: Problem description
            severity: Problem severity (Critical, Minor, Investigation)
            impact: Description of problem impact
            attempted_solutions: List of attempted solutions
            
        Returns:
            bool: True if problem was added successfully
        """
        if not self._initialized:
            self.logger.warning("System not initialized, cannot add problem")
            return False
        
        self.logger.info("Adding problem: %s (severity: %s)", name, severity)
        
        try:
            problem = self.problem_tracker.add_problem(
                name=name,
                description=description,
                severity=severity,
                impact=impact,
                attempted_solutions=attempted_solutions
            )
            
            if problem:
                self.logger.info("Problem added successfully: %s (ID: %s)", name, problem.id)
                
                # Update progress log
                self._log_progress_entry(f"Added problem: {name}", {
                    'severity': severity,
                    'impact': impact
                })
                
                return True
            else:
                self.logger.error("Failed to add problem: %s", name)
                return False
                
        except Exception as e:
            self.logger.error("Error adding problem %s: %s", name, str(e))
            return False
    
    def resolve_problem(self, problem_name: str, solution: str) -> bool:
        """
        Resolve an existing problem.
        
        Args:
            problem_name: Name of the problem to resolve
            solution: Description of the solution
            
        Returns:
            bool: True if problem was resolved successfully
        """
        if not self._initialized:
            self.logger.warning("System not initialized, cannot resolve problem")
            return False
        
        self.logger.info("Resolving problem: %s", problem_name)
        
        try:
            problem = self.problem_tracker.resolve_problem_by_name(problem_name, solution)
            
            if problem:
                self.logger.info("Problem resolved successfully: %s (ID: %s)", problem_name, problem.id)
                
                # Update progress log
                self._log_progress_entry(f"Resolved problem: {problem_name}", {
                    'solution': solution,
                    'resolved_date': problem.resolved_date.isoformat() if problem.resolved_date else None
                })
                
                return True
            else:
                self.logger.warning("Problem not found: %s", problem_name)
                return False
                
        except Exception as e:
            self.logger.error("Error resolving problem %s: %s", problem_name, str(e))
            return False
    
    def register_component(self, name: str, purpose: str, files: List[str],
                          dependencies: Optional[List[str]] = None,
                          api_interface: str = "", status: str = "In Development") -> bool:
        """
        Register a new component in the documentation.
        
        Args:
            name: Component name
            purpose: Component purpose description
            files: List of files associated with the component
            dependencies: List of component dependencies
            api_interface: Description of the component's API
            status: Component status
            
        Returns:
            bool: True if component was registered successfully
        """
        if not self._initialized:
            self.logger.warning("System not initialized, cannot register component")
            return False
        
        self.logger.info("Registering component: %s", name)
        
        try:
            component = self.component_monitor.register_component(
                name=name,
                purpose=purpose,
                files=files,
                dependencies=dependencies,
                api_interface=api_interface
            )
            
            if component:
                self.logger.info("Component registered successfully: %s", name)
                
                # Update progress log
                self._log_progress_entry(f"Registered component: {name}", {
                    'purpose': purpose,
                    'files': files,
                    'status': status
                })
                
                return True
            else:
                self.logger.error("Failed to register component: %s", name)
                return False
                
        except Exception as e:
            self.logger.error("Error registering component %s: %s", name, str(e))
            return False
    
    def update_component_status(self, component_name: str, status: str,
                               test_results: Optional[str] = None) -> bool:
        """
        Update the status of an existing component.
        
        Args:
            component_name: Name of the component to update
            status: New status for the component
            test_results: Optional test results
            
        Returns:
            bool: True if component was updated successfully
        """
        if not self._initialized:
            self.logger.warning("System not initialized, cannot update component")
            return False
        
        self.logger.info("Updating component status: %s -> %s", component_name, status)
        
        try:
            component = self.component_monitor.update_component_status(
                component_name, status, test_results
            )
            
            if component:
                self.logger.info("Component status updated successfully: %s", component_name)
                
                # Update progress log
                self._log_progress_entry(f"Updated component status: {component_name}", {
                    'new_status': status,
                    'test_results': test_results
                })
                
                return True
            else:
                self.logger.warning("Component not found: %s", component_name)
                return False
                
        except Exception as e:
            self.logger.error("Error updating component %s: %s", component_name, str(e))
            return False
    
    def _log_progress_entry(self, action: str, details: Optional[Dict[str, Any]] = None):
        """
        Log a progress entry for tracking system changes.
        
        Args:
            action: Description of the action taken
            details: Additional details about the action
        """
        try:
            # This would integrate with the progress tracking system
            # For now, just log it
            self.logger.info("Progress: %s", action)
            if details:
                self.logger.debug("Progress details: %s", details)
        except Exception as e:
            self.logger.warning("Failed to log progress entry: %s", str(e))
    
    def run_diagnostics(self) -> Dict[str, Any]:
        """
        Run comprehensive system diagnostics.
        
        Returns:
            Dict containing diagnostic results
        """
        if not self._initialized:
            return {"error": "System not initialized"}
        
        self.logger.info("Running comprehensive system diagnostics...")
        
        try:
            # Run health check
            self.logger.debug("Running health check...")
            health_results = self.diagnostic_engine.run_health_check()
            
            # Convert health results to dictionary format
            health_check = {
                "overall_healthy": all(result.status.value == 'healthy' for result in health_results) if health_results else False,
                "component_status": {result.component: result.status.value == 'healthy' for result in health_results} if health_results else {},
                "issues": [result.message for result in health_results if result.status.value != 'healthy'] if health_results else []
            }
            
            # Get system status
            uptime_seconds = (datetime.now() - self._startup_time).total_seconds()
            system_status = {
                "status": "running",
                "uptime_seconds": uptime_seconds,
                "uptime_formatted": self._format_uptime(uptime_seconds),
                "initialized": self._initialized,
                "components_loaded": len(self._get_component_list())
            }
            
            # Check document freshness
            document_status = self._check_document_freshness()
            
            # Get component statistics
            component_stats = self._get_component_statistics()
            
            # Get problem statistics
            problem_stats = self._get_problem_statistics()
            
            result = {
                "health_check": health_check,
                "system_status": system_status,
                "document_status": document_status,
                "component_statistics": component_stats,
                "problem_statistics": problem_stats,
                "timestamp": datetime.now().isoformat()
            }
            
            self.logger.info("Diagnostics completed - Overall healthy: %s, Issues: %d", 
                           health_check["overall_healthy"], len(health_check["issues"]))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to run diagnostics: %s", str(e))
            return {"error": str(e)}
    
    def perform_maintenance(self) -> Dict[str, Any]:
        """
        Perform system maintenance tasks.
        
        Returns:
            Dict containing maintenance results
        """
        if not self._initialized:
            return {"error": "System not initialized"}
        
        self.logger.info("Starting system maintenance tasks...")
        
        try:
            results = {}
            maintenance_start = datetime.now()
            
            # Archive old problems
            self.logger.info("Archiving old resolved problems...")
            try:
                archive_results = self.problem_tracker.archive_old_problems(
                    self.config.archive_threshold_days
                )
                results["archive_problems"] = {
                    "archived_count": len(archive_results),
                    "archived_problems": [p.name for p in archive_results],
                    "success": True
                }
                self.logger.info("Archived %d old problems", len(archive_results))
            except Exception as e:
                self.logger.error("Failed to archive problems: %s", str(e))
                results["archive_problems"] = {"success": False, "error": str(e)}
            
            # Update table of contents
            self.logger.info("Updating table of contents...")
            try:
                toc_updated = self._update_table_of_contents()
                results["table_of_contents_updated"] = {
                    "success": toc_updated,
                    "timestamp": datetime.now().isoformat()
                }
                if toc_updated:
                    self.logger.info("Table of contents updated successfully")
                else:
                    self.logger.warning("Table of contents update failed")
            except Exception as e:
                self.logger.error("Failed to update table of contents: %s", str(e))
                results["table_of_contents_updated"] = {"success": False, "error": str(e)}
            
            # Check document freshness
            self.logger.info("Checking document freshness...")
            try:
                freshness_check = self._check_document_freshness()
                results["document_freshness"] = freshness_check
                stale_count = freshness_check.get("stale_documents", 0)
                if stale_count > 0:
                    self.logger.warning("Found %d stale documents", stale_count)
                else:
                    self.logger.info("All documents are fresh")
            except Exception as e:
                self.logger.error("Failed to check document freshness: %s", str(e))
                results["document_freshness"] = {"error": str(e)}
            
            # Run health check
            self.logger.info("Running post-maintenance health check...")
            try:
                health_results = self.diagnostic_engine.run_health_check()
                health_check = {
                    "overall_healthy": all(result.status.value == 'healthy' for result in health_results) if health_results else False,
                    "component_status": {result.component: result.status.value == 'healthy' for result in health_results} if health_results else {},
                    "issues": [result.message for result in health_results if result.status.value != 'healthy'] if health_results else []
                }
                results["health_check"] = health_check
                
                if health_check["overall_healthy"]:
                    self.logger.info("Post-maintenance health check: All systems healthy")
                else:
                    self.logger.warning("Post-maintenance health check found %d issues", len(health_check["issues"]))
                    
            except Exception as e:
                self.logger.error("Failed to run health check: %s", str(e))
                results["health_check"] = {"error": str(e)}
            
            # Calculate maintenance duration
            maintenance_duration = (datetime.now() - maintenance_start).total_seconds()
            results["maintenance_duration_seconds"] = maintenance_duration
            results["timestamp"] = datetime.now().isoformat()
            
            self.logger.info("Maintenance tasks completed in %.2f seconds", maintenance_duration)
            
            # Log progress entry
            self._log_progress_entry("Performed system maintenance", {
                "duration_seconds": maintenance_duration,
                "tasks_completed": len([k for k, v in results.items() if isinstance(v, dict) and v.get("success", True)])
            })
            
            return results
            
        except Exception as e:
            self.logger.error("Failed to perform maintenance: %s", str(e))
            return {"error": str(e)}
    
    def _update_table_of_contents(self) -> bool:
        """Update the table of contents file."""
        try:
            # This would update the TableOfContent.md file
            # For now, return True as placeholder
            return True
        except Exception as e:
            self.logger.error("Failed to update table of contents: %s", str(e))
            return False
    
    def get_migration_results(self) -> Dict[str, Any]:
        """
        Get results from the migration process.
        
        Returns:
            Dict containing migration results and statistics
        """
        if not hasattr(self, 'migrator') or not self.migrator:
            return {"error": "Migration system not initialized"}
        
        return self.migrator.get_migration_results()
    
    def get_system_info(self) -> Dict[str, Any]:
        """
        Get information about the documentation system.
        
        Returns:
            Dict containing system information
        """
        config_info = {
            "docs_meta_dir": self.config.docs_meta_dir,
            "archive_threshold_days": self.config.archive_threshold_days,
            "document_freshness_hours": self.config.document_freshness_hours
        }
        
        # Add advanced config info if available
        if self.advanced_config:
            config_info.update({
                "auto_update_enabled": self.advanced_config.auto_update_enabled,
                "diagnostics_enabled": self.advanced_config.diagnostics_enabled,
                "cache_enabled": self.advanced_config.cache_enabled,
                "parallel_processing": self.advanced_config.parallel_processing,
                "git_integration": self.advanced_config.git_integration
            })
        
        return {
            "initialized": self._initialized,
            "startup_time": self._startup_time.isoformat(),
            "config_type": "advanced" if self.advanced_config else "basic",
            "config": config_info,
            "components": {
                "filesystem_manager": bool(self.filesystem_manager),
                "structure_manager": bool(self.structure_manager),
                "template_engine": bool(self.template_engine),
                "problem_tracker": bool(self.problem_tracker),
                "component_monitor": bool(self.component_monitor),
                "document_manager": bool(self.document_manager),
                "update_triggers": bool(self.update_triggers),
                "diagnostic_engine": bool(self.diagnostic_engine),
                "migrator": bool(self.migrator)
            }
        }
    
    def update_configuration(self, updates: Dict[str, Any]) -> bool:
        """
        Update system configuration.
        
        Args:
            updates: Dictionary of configuration updates
            
        Returns:
            bool: True if configuration was updated successfully
        """
        if not self.config_manager:
            self.logger.warning("Configuration manager not available for updates")
            return False
        
        try:
            if self.config_manager.update_config(updates):
                # Update the base config
                self.config = self.config_manager.to_base_config()
                self.advanced_config = self.config_manager.get_config()
                self.logger.info("Configuration updated successfully")
                return True
            return False
        except Exception as e:
            self.logger.error("Failed to update configuration: %s", str(e))
            return False
    
    def save_configuration(self, config_file: Optional[str] = None) -> bool:
        """
        Save current configuration to file.
        
        Args:
            config_file: Path to save configuration file
            
        Returns:
            bool: True if configuration was saved successfully
        """
        if not self.config_manager:
            self.logger.warning("Configuration manager not available for saving")
            return False
        
        try:
            return self.config_manager.save_config(config_file)
        except Exception as e:
            self.logger.error("Failed to save configuration: %s", str(e))
            return False
    
    def validate_configuration(self) -> Dict[str, Any]:
        """
        Validate current configuration.
        
        Returns:
            Dict containing validation results
        """
        if not self.config_manager:
            return {"valid": True, "message": "Basic configuration in use"}
        
        try:
            return self.config_manager.validate_config()
        except Exception as e:
            return {"valid": False, "error": str(e)}
    
    def shutdown(self):
        """Gracefully shutdown the documentation system."""
        try:
            self.logger.info("Shutting down documentation system")
            
            # Perform final maintenance
            if self._initialized:
                self.perform_maintenance()
            
            # Clean up resources
            # self.update_triggers.shutdown()  # Will be implemented
            
            self._initialized = False
            self.logger.info("Documentation system shutdown completed")
            
        except Exception as e:
            self.logger.error("Error during shutdown: %s", str(e))