"""
Configuration settings for Dirigent AI
"""

import os
from pathlib import Path
from typing import Optional


class DirigentConfig:
    """Configuration class for Dirigent AI system."""
    
    def __init__(self):
        """Initialize configuration with default values."""
        # Project paths
        self.project_root = Path(__file__).parent.parent
        self.dirigent_root = Path(__file__).parent
        
        # Kiro agent configuration
        self.kiro_agent_name = "dirigent-agent"
        self.kiro_timeout = 30  # seconds
        self.kiro_max_retries = 3
        
        # YAML configuration
        self.yaml_max_size = 50000  # Maximum YAML file size in characters
        self.yaml_validation_strict = True
        
        # CrewAI configuration
        self.crew_max_execution_time = 300  # seconds
        self.crew_verbose = True
        
        # Logging configuration
        self.log_level = os.getenv("DIRIGENT_LOG_LEVEL", "INFO")
        self.log_file = self.project_root / "logs" / "dirigent.log"
        
        # Environment variables
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.serper_api_key = os.getenv("SERPER_API_KEY")
        
        # Vibe files directory
        self.vibes_dir = self.project_root / "vibes"
        
        # Output directory
        self.output_dir = self.project_root / "output"
        
        # Ensure directories exist
        self._create_directories()
    
    def _create_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        directories = [
            self.log_file.parent,
            self.vibes_dir,
            self.output_dir
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def validate_environment(self) -> list[str]:
        """
        Validate that required environment variables are set.
        
        Returns:
            List of missing environment variables
        """
        missing = []
        
        if not self.openai_api_key:
            missing.append("OPENAI_API_KEY")
        
        # SERPER_API_KEY is optional but recommended for web search
        if not self.serper_api_key:
            missing.append("SERPER_API_KEY (optional but recommended)")
        
        return missing
    
    def get_vibe_file_path(self, filename: str) -> Path:
        """
        Get full path for a vibe file.
        
        Args:
            filename: Name of the vibe file
            
        Returns:
            Full path to the vibe file
        """
        if not filename.endswith('.txt'):
            filename += '.txt'
        
        return self.vibes_dir / filename
    
    def get_output_file_path(self, filename: str) -> Path:
        """
        Get full path for an output file.
        
        Args:
            filename: Name of the output file
            
        Returns:
            Full path to the output file
        """
        return self.output_dir / filename
    
    def get_current_timestamp(self) -> str:
        """
        Get current timestamp in ISO format.
        
        Returns:
            Current timestamp as ISO format string
        """
        from datetime import datetime
        return datetime.now().isoformat()


# Global configuration instance
CONFIG = DirigentConfig()