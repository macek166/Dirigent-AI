"""
Vibe Input Loading System for Dirigent AI

Handles loading, parsing, and validation of user vibe inputs from various sources.
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Optional, Union
import re


class VibeLoader:
    """Handles loading and validation of user vibe inputs."""
    
    def __init__(self):
        """Initialize the vibe loader."""
        self.max_vibe_length = 10000  # Maximum characters for a vibe input
        self.min_vibe_length = 10     # Minimum characters for a vibe input
    
    def load_from_file(self, file_path: Union[str, Path]) -> str:
        """
        Load vibe content from a text file.
        
        Args:
            file_path: Path to the vibe text file
            
        Returns:
            Sanitized vibe content
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file content is invalid
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Vibe file not found: {file_path}")
        
        if not file_path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            raise ValueError(f"File is not valid UTF-8: {file_path}")
        
        return self.validate_and_sanitize(content)
    
    def load_from_string(self, vibe_content: str) -> str:
        """
        Load vibe content from a string.
        
        Args:
            vibe_content: Raw vibe content string
            
        Returns:
            Sanitized vibe content
        """
        return self.validate_and_sanitize(vibe_content)
    
    def validate_and_sanitize(self, content: str) -> str:
        """
        Validate and sanitize vibe input content.
        
        Args:
            content: Raw vibe content
            
        Returns:
            Sanitized vibe content
            
        Raises:
            ValueError: If content is invalid
        """
        if not isinstance(content, str):
            raise ValueError("Vibe content must be a string")
        
        # Strip whitespace
        content = content.strip()
        
        # Check length constraints
        if len(content) < self.min_vibe_length:
            raise ValueError(f"Vibe content too short (minimum {self.min_vibe_length} characters)")
        
        if len(content) > self.max_vibe_length:
            raise ValueError(f"Vibe content too long (maximum {self.max_vibe_length} characters)")
        
        # Basic sanitization - remove potentially harmful patterns
        # Remove excessive whitespace
        content = re.sub(r'\s+', ' ', content)
        
        # Remove control characters except newlines and tabs
        content = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', content)
        
        # Check for empty content after sanitization
        if not content.strip():
            raise ValueError("Vibe content is empty after sanitization")
        
        return content
    
    def create_cli_parser(self) -> argparse.ArgumentParser:
        """
        Create CLI argument parser for vibe input.
        
        Returns:
            Configured ArgumentParser instance
        """
        parser = argparse.ArgumentParser(
            description="Dirigent AI - Meta-orchestration system for CrewAI",
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        
        # Vibe input options (mutually exclusive)
        vibe_group = parser.add_mutually_exclusive_group(required=True)
        vibe_group.add_argument(
            '--vibe-file', '-f',
            type=str,
            help='Path to text file containing the vibe description'
        )
        vibe_group.add_argument(
            '--vibe-text', '-t',
            type=str,
            help='Vibe description as a direct text argument'
        )
        
        # Optional arguments
        parser.add_argument(
            '--output', '-o',
            type=str,
            help='Output file path for results (optional)'
        )
        parser.add_argument(
            '--verbose', '-v',
            action='store_true',
            help='Enable verbose logging and diagnostics'
        )
        parser.add_argument(
            '--execute', '-e',
            action='store_true',
            help='Execute the generated crew (default: validation only)'
        )
        parser.add_argument(
            '--diagnostics', '-d',
            action='store_true',
            help='Show system diagnostics before execution'
        )
        
        return parser
    
    def load_from_cli_args(self, args: Optional[list] = None) -> tuple[str, dict]:
        """
        Load vibe content from CLI arguments.
        
        Args:
            args: Optional list of arguments (uses sys.argv if None)
            
        Returns:
            Tuple of (vibe_content, parsed_args_dict)
        """
        parser = self.create_cli_parser()
        
        if args is None:
            args = sys.argv[1:]
        
        parsed_args = parser.parse_args(args)
        
        # Load vibe content based on the provided option
        if parsed_args.vibe_file:
            vibe_content = self.load_from_file(parsed_args.vibe_file)
        elif parsed_args.vibe_text:
            vibe_content = self.load_from_string(parsed_args.vibe_text)
        else:
            raise ValueError("No vibe input provided")
        
        # Convert parsed args to dictionary for easier handling
        args_dict = {
            'output': parsed_args.output,
            'verbose': parsed_args.verbose,
            'execute': parsed_args.execute,
            'diagnostics': parsed_args.diagnostics,
            'source': 'file' if parsed_args.vibe_file else 'text',
            'source_path': parsed_args.vibe_file if parsed_args.vibe_file else None
        }
        
        return vibe_content, args_dict


# Global vibe loader instance
VIBE_LOADER = VibeLoader()