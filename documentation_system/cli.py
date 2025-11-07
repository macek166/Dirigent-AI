"""
Command Line Interface for the Documentation System

This module provides a comprehensive CLI for manual documentation operations,
diagnostics, health checks, and maintenance tasks.
"""

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

from .main_system import DocumentationSystem
from .config import Config
from .settings import ConfigurationManager, create_default_config_file
from .triggers import EventType


class DocumentationCLI:
    """
    Command Line Interface for the Documentation System.
    
    Provides commands for manual documentation updates, diagnostics,
    health checks, and maintenance operations.
    """
    
    def __init__(self, config: Optional[Config] = None, config_file: Optional[str] = None):
        """Initialize the CLI with optional configuration."""
        if config_file:
            self.doc_system = DocumentationSystem(config_file=config_file)
        else:
            self.config = config or Config()
            self.doc_system = DocumentationSystem(self.config)
        self.logger = logging.getLogger(__name__)
    
    def setup_logging(self, verbose: bool = False):
        """Set up logging configuration."""
        level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def initialize_system(self, force: bool = False) -> bool:
        """Initialize the documentation system."""
        print("Initializing documentation system...")
        
        if self.doc_system.initialize(force_recreate=force):
            print("✅ Documentation system initialized successfully")
            return True
        else:
            print("❌ Failed to initialize documentation system")
            return False
    
    def add_problem(self, name: str, description: str, severity: str = "Minor",
                   impact: str = "", solutions: Optional[str] = None) -> bool:
        """Add a new problem to the documentation."""
        attempted_solutions = solutions.split(',') if solutions else []
        
        if self.doc_system.add_problem(name, description, severity, impact, attempted_solutions):
            print(f"✅ Problem '{name}' added successfully")
            return True
        else:
            print(f"❌ Failed to add problem '{name}'")
            return False
    
    def resolve_problem(self, name: str, solution: str) -> bool:
        """Resolve an existing problem."""
        if self.doc_system.resolve_problem(name, solution):
            print(f"✅ Problem '{name}' resolved successfully")
            return True
        else:
            print(f"❌ Failed to resolve problem '{name}'")
            return False
    
    def register_component(self, name: str, purpose: str, files: str,
                          dependencies: Optional[str] = None,
                          api_interface: str = "", status: str = "In Development") -> bool:
        """Register a new component."""
        file_list = files.split(',')
        dep_list = dependencies.split(',') if dependencies else []
        
        if self.doc_system.register_component(name, purpose, file_list, dep_list, api_interface, status):
            print(f"✅ Component '{name}' registered successfully")
            return True
        else:
            print(f"❌ Failed to register component '{name}'")
            return False
    
    def update_component(self, name: str, status: str, test_results: Optional[str] = None) -> bool:
        """Update component status."""
        if self.doc_system.update_component_status(name, status, test_results):
            print(f"✅ Component '{name}' updated successfully")
            return True
        else:
            print(f"❌ Failed to update component '{name}'")
            return False
    
    def run_diagnostics(self, output_file: Optional[str] = None) -> bool:
        """Run comprehensive system diagnostics."""
        print("Running system diagnostics...")
        
        diagnostics = self.doc_system.run_diagnostics()
        
        if 'error' in diagnostics:
            print(f"❌ Diagnostics failed: {diagnostics['error']}")
            return False
        
        # Display results
        print("\n📊 Diagnostic Results:")
        print("=" * 50)
        
        # Health check results
        health_check = diagnostics.get('health_check', {})
        overall_healthy = health_check.get('overall_healthy', False)
        print(f"Overall Health: {'✅ Healthy' if overall_healthy else '⚠️ Issues detected'}")
        
        if 'component_status' in health_check:
            print("\nComponent Status:")
            for component, status in health_check['component_status'].items():
                status_icon = "✅" if status else "❌"
                print(f"  {status_icon} {component}")
        
        # System status
        system_status = diagnostics.get('system_status', {})
        if system_status:
            print(f"\nSystem Status:")
            print(f"  - Uptime: {system_status.get('uptime', 'Unknown')}")
            print(f"  - Memory usage: {system_status.get('memory_usage', 'Unknown')}")
            print(f"  - Disk usage: {system_status.get('disk_usage', 'Unknown')}")
        
        # Document status
        document_status = diagnostics.get('document_status', {})
        if document_status:
            print(f"\nDocument Status:")
            for doc_type, status in document_status.items():
                freshness = status.get('fresh', True)
                freshness_icon = "✅" if freshness else "⚠️"
                print(f"  {freshness_icon} {doc_type}: {status.get('last_updated', 'Unknown')}")
        
        # Save to file if requested
        if output_file:
            try:
                with open(output_file, 'w') as f:
                    json.dump(diagnostics, f, indent=2, default=str)
                print(f"\n💾 Diagnostics saved to {output_file}")
            except Exception as e:
                print(f"⚠️ Failed to save diagnostics to file: {e}")
        
        return True
    
    def run_health_check(self) -> bool:
        """Run a quick health check."""
        print("Running health check...")
        
        diagnostics = self.doc_system.run_diagnostics()
        
        if 'error' in diagnostics:
            print(f"❌ Health check failed: {diagnostics['error']}")
            return False
        
        health_check = diagnostics.get('health_check', {})
        overall_healthy = health_check.get('overall_healthy', False)
        
        if overall_healthy:
            print("✅ System is healthy")
            return True
        else:
            print("⚠️ System health issues detected")
            
            # Show specific issues
            if 'issues' in health_check:
                print("\nIssues found:")
                for issue in health_check['issues']:
                    print(f"  - {issue}")
            
            return False
    
    def perform_maintenance(self, output_file: Optional[str] = None) -> bool:
        """Perform system maintenance tasks."""
        print("Performing system maintenance...")
        
        results = self.doc_system.perform_maintenance()
        
        if 'error' in results:
            print(f"❌ Maintenance failed: {results['error']}")
            return False
        
        print("\n🔧 Maintenance Results:")
        print("=" * 50)
        
        # Archive results
        archive_results = results.get('archive_problems', {})
        if archive_results:
            archived_count = archive_results.get('archived_count', 0)
            print(f"📦 Archived {archived_count} old problems")
        
        # Table of contents update
        toc_updated = results.get('table_of_contents_updated', False)
        toc_icon = "✅" if toc_updated else "⚠️"
        print(f"{toc_icon} Table of contents {'updated' if toc_updated else 'update failed'}")
        
        # Document freshness
        freshness_check = results.get('document_freshness', {})
        if freshness_check:
            stale_docs = [doc for doc, status in freshness_check.items() if not status.get('fresh', True)]
            if stale_docs:
                print(f"⚠️ {len(stale_docs)} documents need updating: {', '.join(stale_docs)}")
            else:
                print("✅ All documents are up to date")
        
        # Health check
        health_check = results.get('health_check', {})
        if health_check:
            overall_healthy = health_check.get('overall_healthy', False)
            health_icon = "✅" if overall_healthy else "⚠️"
            print(f"{health_icon} Post-maintenance health check: {'Passed' if overall_healthy else 'Issues detected'}")
        
        # Save to file if requested
        if output_file:
            try:
                with open(output_file, 'w') as f:
                    json.dump(results, f, indent=2, default=str)
                print(f"\n💾 Maintenance results saved to {output_file}")
            except Exception as e:
                print(f"⚠️ Failed to save results to file: {e}")
        
        print(f"\n✅ Maintenance completed at {results.get('timestamp', 'Unknown time')}")
        return True
    
    def show_system_info(self) -> bool:
        """Display system information."""
        info = self.doc_system.get_system_info()
        
        print("\n📋 System Information:")
        print("=" * 50)
        print(f"Initialized: {'✅ Yes' if info['initialized'] else '❌ No'}")
        print(f"Startup time: {info['startup_time']}")
        
        print(f"\nConfiguration:")
        config_info = info['config']
        for key, value in config_info.items():
            print(f"  - {key}: {value}")
        
        print(f"\nComponents:")
        components = info['components']
        for component, loaded in components.items():
            status_icon = "✅" if loaded else "❌"
            print(f"  {status_icon} {component}")
        
        return True
    
    def update_documentation(self, event_type: str, event_data: str) -> bool:
        """Update documentation based on an event."""
        try:
            # Parse event type
            if event_type.upper() not in [e.value for e in EventType]:
                print(f"❌ Invalid event type: {event_type}")
                print(f"Valid types: {', '.join([e.value for e in EventType])}")
                return False
            
            # Parse event data (JSON string)
            try:
                data = json.loads(event_data)
            except json.JSONDecodeError:
                print(f"❌ Invalid JSON in event data: {event_data}")
                return False
            
            event_type_enum = EventType(event_type.upper())
            
            if self.doc_system.update_documentation(event_type_enum, data):
                print(f"✅ Documentation updated for {event_type} event")
                return True
            else:
                print(f"❌ Failed to update documentation for {event_type} event")
                return False
                
        except Exception as e:
            print(f"❌ Error updating documentation: {e}")
            return False
    
    def create_config_file(self, path: str = "docs-meta/config.json") -> bool:
        """Create a default configuration file."""
        if create_default_config_file(path):
            print(f"✅ Default configuration file created at {path}")
            return True
        else:
            print(f"❌ Failed to create configuration file at {path}")
            return False
    
    def show_config(self) -> bool:
        """Display current configuration."""
        try:
            system_info = self.doc_system.get_system_info()
            config_info = system_info.get('config', {})
            config_type = system_info.get('config_type', 'basic')
            
            print(f"\n⚙️ Configuration ({config_type}):")
            print("=" * 50)
            
            for key, value in config_info.items():
                print(f"  {key}: {value}")
            
            # Show validation results if advanced config
            if config_type == 'advanced':
                validation = self.doc_system.validate_configuration()
                print(f"\nValidation: {'✅ Valid' if validation.get('valid') else '❌ Invalid'}")
                
                if validation.get('warnings'):
                    print("Warnings:")
                    for warning in validation['warnings']:
                        print(f"  ⚠️ {warning}")
                
                if validation.get('errors'):
                    print("Errors:")
                    for error in validation['errors']:
                        print(f"  ❌ {error}")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to show configuration: {e}")
            return False
    
    def update_config(self, updates_json: str) -> bool:
        """Update configuration with JSON updates."""
        try:
            updates = json.loads(updates_json)
            
            if self.doc_system.update_configuration(updates):
                print("✅ Configuration updated successfully")
                return True
            else:
                print("❌ Failed to update configuration")
                return False
                
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON in updates: {updates_json}")
            return False
        except Exception as e:
            print(f"❌ Error updating configuration: {e}")
            return False
    
    def save_config(self, output_file: Optional[str] = None) -> bool:
        """Save current configuration to file."""
        if self.doc_system.save_configuration(output_file):
            file_path = output_file or "docs-meta/config.json"
            print(f"✅ Configuration saved to {file_path}")
            return True
        else:
            print("❌ Failed to save configuration")
            return False


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        description="Documentation System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s init                                    # Initialize the system
  %(prog)s init --force                           # Force reinitialize
  %(prog)s add-problem "Bug in parser" "Parser fails on large files" --severity Critical
  %(prog)s resolve-problem "Bug in parser" "Fixed memory allocation issue"
  %(prog)s register-component "Parser" "File parsing component" "parser.py,utils.py"
  %(prog)s update-component "Parser" "Fully Functional" --test-results "All tests pass"
  %(prog)s diagnostics --output diagnostics.json  # Run diagnostics and save to file
  %(prog)s health-check                           # Quick health check
  %(prog)s maintenance --output maintenance.json  # Run maintenance tasks
  %(prog)s info                                   # Show system information
        """
    )
    
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    parser.add_argument('--config', type=str,
                       help='Path to configuration file')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Initialize command
    init_parser = subparsers.add_parser('init', help='Initialize the documentation system')
    init_parser.add_argument('--force', action='store_true',
                           help='Force recreation of existing structure')
    
    # Add problem command
    add_problem_parser = subparsers.add_parser('add-problem', help='Add a new problem')
    add_problem_parser.add_argument('name', help='Problem name')
    add_problem_parser.add_argument('description', help='Problem description')
    add_problem_parser.add_argument('--severity', choices=['Critical', 'Minor', 'Investigation'],
                                   default='Minor', help='Problem severity')
    add_problem_parser.add_argument('--impact', default='', help='Problem impact description')
    add_problem_parser.add_argument('--solutions', help='Comma-separated list of attempted solutions')
    
    # Resolve problem command
    resolve_problem_parser = subparsers.add_parser('resolve-problem', help='Resolve an existing problem')
    resolve_problem_parser.add_argument('name', help='Problem name')
    resolve_problem_parser.add_argument('solution', help='Solution description')
    
    # Register component command
    register_component_parser = subparsers.add_parser('register-component', help='Register a new component')
    register_component_parser.add_argument('name', help='Component name')
    register_component_parser.add_argument('purpose', help='Component purpose')
    register_component_parser.add_argument('files', help='Comma-separated list of files')
    register_component_parser.add_argument('--dependencies', help='Comma-separated list of dependencies')
    register_component_parser.add_argument('--api-interface', default='', help='API interface description')
    register_component_parser.add_argument('--status', choices=['Fully Functional', 'Partially Functional', 'In Development'],
                                          default='In Development', help='Component status')
    
    # Update component command
    update_component_parser = subparsers.add_parser('update-component', help='Update component status')
    update_component_parser.add_argument('name', help='Component name')
    update_component_parser.add_argument('status', choices=['Fully Functional', 'Partially Functional', 'In Development'],
                                        help='New component status')
    update_component_parser.add_argument('--test-results', help='Test results description')
    
    # Diagnostics command
    diagnostics_parser = subparsers.add_parser('diagnostics', help='Run comprehensive system diagnostics')
    diagnostics_parser.add_argument('--output', help='Output file for diagnostics results (JSON)')
    
    # Health check command
    subparsers.add_parser('health-check', help='Run a quick health check')
    
    # Maintenance command
    maintenance_parser = subparsers.add_parser('maintenance', help='Perform system maintenance')
    maintenance_parser.add_argument('--output', help='Output file for maintenance results (JSON)')
    
    # System info command
    subparsers.add_parser('info', help='Show system information')
    
    # Update documentation command
    update_doc_parser = subparsers.add_parser('update-doc', help='Update documentation based on event')
    update_doc_parser.add_argument('event_type', help='Event type (CODE_SUCCESS, ERROR_DETECTED, etc.)')
    update_doc_parser.add_argument('event_data', help='Event data as JSON string')
    
    # Configuration commands
    create_config_parser = subparsers.add_parser('create-config', help='Create default configuration file')
    create_config_parser.add_argument('--path', default='docs-meta/config.json', help='Path for configuration file')
    
    subparsers.add_parser('show-config', help='Show current configuration')
    
    update_config_parser = subparsers.add_parser('update-config', help='Update configuration')
    update_config_parser.add_argument('updates', help='Configuration updates as JSON string')
    
    save_config_parser = subparsers.add_parser('save-config', help='Save current configuration')
    save_config_parser.add_argument('--output', help='Output file for configuration')
    
    return parser


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Initialize CLI
    config = None
    config_file = None
    if args.config:
        config_file = args.config
    
    cli = DocumentationCLI(config, config_file)
    cli.setup_logging(args.verbose)
    
    try:
        # Execute command
        if args.command == 'init':
            success = cli.initialize_system(args.force)
        elif args.command == 'add-problem':
            success = cli.add_problem(args.name, args.description, args.severity, args.impact, args.solutions)
        elif args.command == 'resolve-problem':
            success = cli.resolve_problem(args.name, args.solution)
        elif args.command == 'register-component':
            success = cli.register_component(args.name, args.purpose, args.files, args.dependencies, args.api_interface, args.status)
        elif args.command == 'update-component':
            success = cli.update_component(args.name, args.status, args.test_results)
        elif args.command == 'diagnostics':
            success = cli.run_diagnostics(args.output)
        elif args.command == 'health-check':
            success = cli.run_health_check()
        elif args.command == 'maintenance':
            success = cli.perform_maintenance(args.output)
        elif args.command == 'info':
            success = cli.show_system_info()
        elif args.command == 'update-doc':
            success = cli.update_documentation(args.event_type, args.event_data)
        elif args.command == 'create-config':
            success = cli.create_config_file(getattr(args, 'path', 'docs-meta/config.json'))
        elif args.command == 'show-config':
            success = cli.show_config()
        elif args.command == 'update-config':
            success = cli.update_config(args.updates)
        elif args.command == 'save-config':
            success = cli.save_config(getattr(args, 'output', None))
        else:
            print(f"Unknown command: {args.command}")
            return 1
        
        return 0 if success else 1
        
    except KeyboardInterrupt:
        print("\n⚠️ Operation cancelled by user")
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())