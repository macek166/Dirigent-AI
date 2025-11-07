"""
Main entry point for the Documentation System

This file serves as the primary entry point for running the documentation system.
It demonstrates the main DocumentationSystem class and provides basic functionality.
"""

import logging
import sys
from pathlib import Path

from documentation_system import DocumentationSystem, Config
from documentation_system.triggers import EventType


def setup_logging():
    """Set up logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('docs-meta/system.log', mode='a')
        ]
    )


def main():
    """
    Main function to initialize and run the documentation system.
    """
    print("Documentation System - Main Entry Point")
    print("=" * 50)
    
    # Set up logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Initialize the documentation system
        doc_system = DocumentationSystem()
        
        print(f"Documentation directory: {doc_system.config.docs_meta_dir}")
        print(f"Archive threshold: {doc_system.config.archive_threshold_days} days")
        
        # Initialize the system with migration
        print("\nInitializing documentation system with migration...")
        if doc_system.initialize(migrate_existing=True):
            print("✅ Documentation system initialized successfully")
            
            # Display migration results
            migration_results = doc_system.get_migration_results()
            if 'error' not in migration_results:
                summary = migration_results["summary"]
                print(f"\nMigration Summary:")
                print(f"- Files detected: {summary['files_detected']}")
                print(f"- Files migrated: {summary['files_migrated']}")
                print(f"- Components discovered: {summary['components_discovered']}")
                print(f"- Problems discovered: {summary['problems_discovered']}")
                if summary['errors_encountered'] > 0:
                    print(f"- Errors encountered: {summary['errors_encountered']}")
            else:
                print(f"⚠️ Migration results unavailable: {migration_results['error']}")
            
            # Display system information
            system_info = doc_system.get_system_info()
            print(f"\nSystem Status:")
            print(f"- Initialized: {system_info['initialized']}")
            print(f"- Startup time: {system_info['startup_time']}")
            print(f"- Components loaded: {len([k for k, v in system_info['components'].items() if v])}")
            
            # Run initial diagnostics
            print("\nRunning system diagnostics...")
            diagnostics = doc_system.run_diagnostics()
            if isinstance(diagnostics, dict) and 'error' not in diagnostics:
                health_status = diagnostics.get('health_check', {})
                print(f"- System health: {'✅ Healthy' if health_status.get('overall_healthy') else '⚠️ Issues detected'}")
                print(f"- Document status: {len(diagnostics.get('document_status', {}))} documents checked")
            else:
                print(f"⚠️ Diagnostics failed: {diagnostics['error']}")
            
            # Example usage - add a sample problem
            print("\nExample: Adding a sample problem...")
            if doc_system.add_problem(
                name="Sample Problem",
                description="This is a sample problem for demonstration",
                severity="Minor",
                impact="No impact - this is just a demo"
            ):
                print("✅ Sample problem added successfully")
            
            # Example usage - register a sample component
            print("\nExample: Registering a sample component...")
            if doc_system.register_component(
                name="DocumentationSystem",
                purpose="Main orchestrator for the documentation system",
                files=["documentation_system/main_system.py"],
                dependencies=["FileSystemManager", "DocumentManager"],
                api_interface="Public API for external integration",
                status="Fully Functional"
            ):
                print("✅ Sample component registered successfully")
            
            print("\n" + "=" * 50)
            print("Documentation system is ready for use!")
            print("Use the DocumentationSystem class to interact with the system programmatically.")
            
        else:
            print("❌ Failed to initialize documentation system")
            return 1
            
    except Exception as e:
        import traceback
        logger.error(f"Error in main: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        print(f"❌ Error: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())