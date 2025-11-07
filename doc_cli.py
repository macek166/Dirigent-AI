#!/usr/bin/env python3
"""
Documentation System CLI Entry Point

Standalone script for running the Documentation System CLI.
This provides easy access to all CLI commands without needing to import modules.
"""

import sys
from pathlib import Path

# Add the current directory to Python path so we can import documentation_system
sys.path.insert(0, str(Path(__file__).parent))

from documentation_system.cli import main

if __name__ == '__main__':
    sys.exit(main())