"""
Main entry point for Dirigent AI system
"""

import sys
import logging
from pathlib import Path

# Add the parent directory to the path so we can import dirigent_ai modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from dirigent_ai.config import CONFIG
from dirigent_ai.vibe_loader import VIBE_LOADER
from dirigent_ai.skeleton_runner import SKELETON_RUNNER
from dirigent_ai.kiro_interface import KiroAgentError


def setup_logging():
    """Setup logging configuration."""
    logging.basicConfig(
        level=getattr(logging, CONFIG.log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(CONFIG.log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )


def validate_environment():
    """
    Validate environment setup and system health.

    Returns:
        bool: True if environment is valid, False otherwise
    """
    missing_vars = CONFIG.validate_environment()
    if missing_vars:
        print("Warning: Missing environment variables:")
        for var in missing_vars:
            print(f"  - {var}")
        print("\nPlease set these variables in your .env file or environment.")
        if "OPENAI_API_KEY" in [var.split()[0] for var in missing_vars]:
            print("OPENAI_API_KEY is required for the system to function.")
            return False
    return True


def display_system_diagnostics(logger):
    """
    Display comprehensive system diagnostics.

    Args:
        logger: Logger instance for diagnostic output
    """
    print("\n" + "=" * 50)
    print("System Diagnostics")
    print("=" * 50)

    diagnostics = SKELETON_RUNNER.get_system_diagnostics()

    # System status
    system_status = diagnostics['system_status']
    print(f"\nSystem Status:")
    print(f"  CrewAI Available: {system_status['crewai_available']}")
    print(f"  CrewAI Tools Available: {system_status['crewai_tools_available']}")
    print(f"  Available Tools: {system_status['tool_count']}")
    print(f"  System Ready: {system_status['system_ready']}")

    # Kiro interface status
    kiro_status = diagnostics['kiro_interface']
    print(f"\nKiro Interface:")
    print(f"  Status: {kiro_status['status']}")
    print(f"  Timeout: {kiro_status['timeout']}s")
    print(f"  Max Retries: {kiro_status['max_retries']}")

    # Configuration
    config = diagnostics['config']
    print(f"\nConfiguration:")
    print(f"  YAML Max Size: {config['yaml_max_size']} bytes")
    print(f"  Max Execution Time: {config['crew_max_execution_time']}s")
    print(f"  Log Level: {config['log_level']}")

    # Directory status
    dirs = diagnostics['directories_exist']
    print(f"\nDirectories:")
    print(f"  Vibes: {'✓' if dirs['vibes'] else '✗'} {config['vibes_dir']}")
    print(f"  Output: {'✓' if dirs['output'] else '✗'} {config['output_dir']}")
    print(f"  Logs: {'✓' if dirs['logs'] else '✗'}")

    # Available tools
    if system_status['available_tools']:
        print(f"\nAvailable Tools:")
        for tool in system_status['available_tools']:
            print(f"  - {tool}")

    logger.info("System diagnostics displayed")


def execute_workflow(vibe_content, args, logger):
    """
    Execute the complete Dirigent AI workflow.

    Args:
        vibe_content: The vibe content to process
        args: Command-line arguments
        logger: Logger instance

    Returns:
        int: Exit code (0 for success, 1 for failure)
    """
    try:
        print("\n" + "=" * 50)
        print("Starting Dirigent AI Workflow")
        print("=" * 50)

        # Determine if we should execute the crew
        execute_crew = args.get('execute', False)

        if not execute_crew:
            print("\nNote: Running in validation mode (no crew execution)")
            print("Use --execute flag to run the complete workflow with crew execution")

        # Execute workflow through SkeletonRunner
        result = SKELETON_RUNNER.execute_workflow(
            vibe_source=vibe_content,
            execute_crew=execute_crew
        )

        # Handle workflow results
        if result['success']:
            print("\n" + "=" * 50)
            print("Workflow Completed Successfully")
            print("=" * 50)

            print(f"\nVibe Length: {result['vibe_length']} characters")

            # Display crew validation results
            crew_validation = result['crew_validation']
            print(f"\nCrew Configuration:")
            print(f"  Agents: {crew_validation['agents_count']}")
            print(f"  Tasks: {crew_validation['tasks_count']}")

            health_status = crew_validation['health_status']
            print(f"\nHealth Check:")
            print(f"  Overall: {'✓ Healthy' if health_status['overall_healthy'] else '✗ Issues Found'}")
            print(f"  Agents: {'✓' if health_status['agents_healthy'] else '✗'}")
            print(f"  Tasks: {'✓' if health_status['tasks_healthy'] else '✗'}")

            if health_status['issues']:
                print(f"\n  Issues:")
                for issue in health_status['issues']:
                    print(f"    - {issue}")

            # Display execution results if crew was executed
            if execute_crew and result['execution_result']:
                print(f"\nExecution Result:")
                print(f"  Status: {result['execution_result'].get('success', 'Unknown')}")
                if result['execution_result'].get('result'):
                    print(f"  Output: {result['execution_result']['result']}")

            # Save YAML configuration if verbose
            if args.get('verbose'):
                yaml_output_path = CONFIG.output_dir / 'generated_config.yaml'
                with open(yaml_output_path, 'w', encoding='utf-8') as f:
                    f.write(result['yaml_config'])
                print(f"\nGenerated YAML saved to: {yaml_output_path}")

            logger.info("Workflow completed successfully")
            return 0

        else:
            # Workflow failed
            print("\n" + "=" * 50)
            print("Workflow Failed")
            print("=" * 50)

            print(f"\nStage: {result.get('stage', 'unknown')}")
            print(f"Error: {result.get('error', 'Unknown error')}")
            print(f"Message: {result.get('message', 'No additional information')}")

            logger.error("Workflow failed: %s", result.get('error', 'Unknown error'))
            return 1

    except KiroAgentError as e:
        print("\n" + "=" * 50)
        print("Kiro Agent Communication Error")
        print("=" * 50)
        print(f"\nError: {str(e)}")
        print("\nTroubleshooting:")
        print("  1. Verify Kiro agent is accessible")
        print("  2. Check network connectivity")
        print("  3. Review agent configuration")
        logger.error("Kiro agent error: %s", str(e))
        return 1

    except Exception as e:
        print("\n" + "=" * 50)
        print("Unexpected Error")
        print("=" * 50)
        print(f"\nError: {str(e)}")
        print("\nPlease check the logs for more details.")
        logger.exception("Unexpected error in workflow execution")
        return 1


def main():
    """Main entry point with comprehensive error handling and orchestration."""
    # Check if help is requested first
    if '--help' in sys.argv or '-h' in sys.argv:
        parser = VIBE_LOADER.create_cli_parser()
        parser.print_help()
        return

    print("Dirigent AI - Meta-orchestration system for CrewAI")
    print("=" * 50)

    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)

    try:
        # Validate environment
        if not validate_environment():
            logger.error("Environment validation failed")
            sys.exit(1)

        # Display system diagnostics if verbose
        if '--diagnostics' in sys.argv or '--verbose' in sys.argv:
            display_system_diagnostics(logger)

        # Load vibe from CLI arguments
        try:
            vibe_content, args = VIBE_LOADER.load_from_cli_args()
            logger.info("Loaded vibe content (%d characters)", len(vibe_content))

            if args.get('verbose'):
                print(f"\nVibe content preview:")
                print("-" * 50)
                print(f"{vibe_content[:300]}...")
                print("-" * 50)

        except FileNotFoundError as e:
            print(f"\nError: Vibe file not found - {e}")
            print("\nUsage: python main.py <vibe_file_path>")
            logger.error("Vibe file not found: %s", str(e))
            sys.exit(1)

        except ValueError as e:
            print(f"\nError: Invalid vibe content - {e}")
            logger.error("Invalid vibe content: %s", str(e))
            sys.exit(1)

        # Execute the workflow
        exit_code = execute_workflow(vibe_content, args, logger)
        sys.exit(exit_code)

    except KeyboardInterrupt:
        print("\n\nWorkflow interrupted by user")
        logger.info("Workflow interrupted by user")
        sys.exit(130)

    except Exception as e:
        print(f"\n\nFatal error: {str(e)}")
        logger.exception("Fatal error in main")
        sys.exit(1)


if __name__ == "__main__":
    main()
