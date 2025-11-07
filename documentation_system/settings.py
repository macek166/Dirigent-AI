"""
Configuration and Settings Management

This module provides comprehensive configuration management including
file-based configuration, environment variable support, and settings validation.
"""

import json
import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field, validator
from datetime import datetime

from .config import Config


class DatabaseConfig(BaseModel):
    """Database configuration settings."""
    enabled: bool = Field(default=False, description="Enable database storage")
    url: str = Field(default="", description="Database connection URL")
    max_connections: int = Field(default=10, description="Maximum database connections")
    timeout: int = Field(default=30, description="Connection timeout in seconds")


class LoggingConfig(BaseModel):
    """Logging configuration settings."""
    level: str = Field(default="INFO", description="Logging level")
    file_path: str = Field(default="docs-meta/system.log", description="Log file path")
    max_file_size_mb: int = Field(default=10, description="Maximum log file size in MB")
    backup_count: int = Field(default=5, description="Number of backup log files")
    format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log message format"
    )


class NotificationConfig(BaseModel):
    """Notification configuration settings."""
    enabled: bool = Field(default=False, description="Enable notifications")
    email_enabled: bool = Field(default=False, description="Enable email notifications")
    email_smtp_server: str = Field(default="", description="SMTP server for email")
    email_smtp_port: int = Field(default=587, description="SMTP port")
    email_username: str = Field(default="", description="SMTP username")
    email_password: str = Field(default="", description="SMTP password")
    email_recipients: List[str] = Field(default_factory=list, description="Email recipients")
    webhook_enabled: bool = Field(default=False, description="Enable webhook notifications")
    webhook_url: str = Field(default="", description="Webhook URL")


class SchedulingConfig(BaseModel):
    """Scheduling configuration settings."""
    enabled: bool = Field(default=True, description="Enable scheduled tasks")
    maintenance_cron: str = Field(default="0 2 * * 0", description="Cron expression for weekly maintenance")
    health_check_interval_minutes: int = Field(default=60, description="Health check interval in minutes")
    document_check_interval_hours: int = Field(default=6, description="Document freshness check interval")


class SecurityConfig(BaseModel):
    """Security configuration settings."""
    api_key_required: bool = Field(default=False, description="Require API key for access")
    api_key: str = Field(default="", description="API key for authentication")
    allowed_ips: List[str] = Field(default_factory=list, description="Allowed IP addresses")
    rate_limit_enabled: bool = Field(default=False, description="Enable rate limiting")
    rate_limit_requests_per_minute: int = Field(default=60, description="Rate limit requests per minute")


class AdvancedConfig(BaseModel):
    """Advanced configuration settings."""
    # Core settings (inherits from base Config)
    docs_meta_dir: str = Field(default="docs-meta", description="Main documentation directory")
    templates_dir: str = Field(default="docs-meta/templates", description="Templates directory")
    archive_dir: str = Field(default="docs-meta/archive", description="Archive directory")
    root_dir: str = Field(default=".", description="Project root directory")
    
    # Archive and maintenance settings
    archive_threshold_days: int = Field(default=7, description="Days before archiving resolved problems")
    weekly_maintenance_hours: int = Field(default=168, description="Hours between weekly maintenance")
    document_freshness_hours: int = Field(default=24, description="Hours before document is considered stale")
    
    # File handling settings
    max_file_size_mb: int = Field(default=10, description="Maximum file size in MB")
    backup_count: int = Field(default=5, description="Number of backup files to keep")
    encoding: str = Field(default="utf-8", description="File encoding")
    
    # Performance settings
    cache_enabled: bool = Field(default=True, description="Enable caching")
    cache_size_mb: int = Field(default=50, description="Cache size in MB")
    parallel_processing: bool = Field(default=True, description="Enable parallel processing")
    max_workers: int = Field(default=4, description="Maximum worker threads")
    
    # Feature flags
    auto_update_enabled: bool = Field(default=True, description="Enable automatic updates")
    diagnostics_enabled: bool = Field(default=True, description="Enable diagnostic features")
    metrics_collection: bool = Field(default=True, description="Enable metrics collection")
    
    # Integration settings
    git_integration: bool = Field(default=False, description="Enable Git integration")
    git_auto_commit: bool = Field(default=False, description="Auto-commit documentation changes")
    git_commit_message_template: str = Field(
        default="docs: update documentation - {timestamp}",
        description="Git commit message template"
    )
    
    # Component-specific settings
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    notifications: NotificationConfig = Field(default_factory=NotificationConfig)
    scheduling: SchedulingConfig = Field(default_factory=SchedulingConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    
    @validator('docs_meta_dir', 'templates_dir', 'archive_dir')
    def validate_directories(cls, v):
        """Validate directory paths."""
        if not v or '..' in v or v.startswith('/'):
            raise ValueError("Directory paths must be relative and not contain '..'")
        return v
    
    @validator('max_file_size_mb', 'cache_size_mb')
    def validate_positive_numbers(cls, v):
        """Validate positive numbers."""
        if v <= 0:
            raise ValueError("Size values must be positive")
        return v
    
    @validator('archive_threshold_days', 'weekly_maintenance_hours', 'document_freshness_hours')
    def validate_time_values(cls, v):
        """Validate time-related values."""
        if v <= 0:
            raise ValueError("Time values must be positive")
        return v


class ConfigurationManager:
    """
    Configuration Manager for the Documentation System.
    
    Handles loading, saving, and managing configuration from multiple sources:
    - Configuration files (JSON, YAML)
    - Environment variables
    - Default values
    """
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize the configuration manager.
        
        Args:
            config_file: Path to configuration file. If None, uses default locations.
        """
        self.config_file = config_file
        self.config: Optional[AdvancedConfig] = None
        self._env_prefix = "DOC_SYSTEM_"
        
        # Default configuration file locations (in order of preference)
        self.default_config_files = [
            "docs-meta/config.json",
            "docs-meta/config.yaml",
            "docs-meta/config.yml",
            "config.json",
            "config.yaml",
            "config.yml"
        ]
    
    def load_config(self) -> AdvancedConfig:
        """
        Load configuration from file and environment variables.
        
        Returns:
            AdvancedConfig: Loaded configuration
        """
        # Start with default configuration
        config_data = {}
        
        # Load from configuration file
        config_file_path = self._find_config_file()
        if config_file_path:
            config_data = self._load_config_file(config_file_path)
        
        # Override with environment variables
        env_overrides = self._load_env_variables()
        config_data = self._merge_config(config_data, env_overrides)
        
        # Create and validate configuration
        self.config = AdvancedConfig(**config_data)
        return self.config
    
    def _find_config_file(self) -> Optional[Path]:
        """Find the configuration file to use."""
        if self.config_file:
            config_path = Path(self.config_file)
            if config_path.exists():
                return config_path
            else:
                raise FileNotFoundError(f"Configuration file not found: {self.config_file}")
        
        # Search for default configuration files
        for config_file in self.default_config_files:
            config_path = Path(config_file)
            if config_path.exists():
                return config_path
        
        return None
    
    def _load_config_file(self, config_path: Path) -> Dict[str, Any]:
        """Load configuration from a file."""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                if config_path.suffix.lower() in ['.yaml', '.yml']:
                    return yaml.safe_load(f) or {}
                elif config_path.suffix.lower() == '.json':
                    return json.load(f) or {}
                else:
                    raise ValueError(f"Unsupported configuration file format: {config_path.suffix}")
        except Exception as e:
            raise RuntimeError(f"Failed to load configuration file {config_path}: {e}")
    
    def _load_env_variables(self) -> Dict[str, Any]:
        """Load configuration from environment variables."""
        env_config = {}
        
        # Map environment variables to configuration keys
        env_mappings = {
            f"{self._env_prefix}DOCS_META_DIR": "docs_meta_dir",
            f"{self._env_prefix}TEMPLATES_DIR": "templates_dir",
            f"{self._env_prefix}ARCHIVE_DIR": "archive_dir",
            f"{self._env_prefix}ROOT_DIR": "root_dir",
            f"{self._env_prefix}ARCHIVE_THRESHOLD_DAYS": ("archive_threshold_days", int),
            f"{self._env_prefix}DOCUMENT_FRESHNESS_HOURS": ("document_freshness_hours", int),
            f"{self._env_prefix}MAX_FILE_SIZE_MB": ("max_file_size_mb", int),
            f"{self._env_prefix}AUTO_UPDATE_ENABLED": ("auto_update_enabled", bool),
            f"{self._env_prefix}DIAGNOSTICS_ENABLED": ("diagnostics_enabled", bool),
            f"{self._env_prefix}LOG_LEVEL": "logging.level",
            f"{self._env_prefix}LOG_FILE": "logging.file_path",
            f"{self._env_prefix}DB_ENABLED": ("database.enabled", bool),
            f"{self._env_prefix}DB_URL": "database.url",
            f"{self._env_prefix}API_KEY": "security.api_key",
            f"{self._env_prefix}API_KEY_REQUIRED": ("security.api_key_required", bool),
        }
        
        for env_var, config_key in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                # Handle type conversion
                if isinstance(config_key, tuple):
                    config_key, value_type = config_key
                    if value_type == bool:
                        value = value.lower() in ('true', '1', 'yes', 'on')
                    elif value_type == int:
                        value = int(value)
                
                # Set nested configuration values
                self._set_nested_value(env_config, config_key, value)
        
        return env_config
    
    def _set_nested_value(self, config: Dict[str, Any], key: str, value: Any):
        """Set a nested configuration value using dot notation."""
        keys = key.split('.')
        current = config
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    def _merge_config(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Merge two configuration dictionaries."""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_config(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def save_config(self, config_file: Optional[str] = None) -> bool:
        """
        Save current configuration to file.
        
        Args:
            config_file: Path to save configuration. If None, uses current config file.
            
        Returns:
            bool: True if saved successfully
        """
        if not self.config:
            raise RuntimeError("No configuration loaded")
        
        save_path = Path(config_file or self.config_file or "docs-meta/config.json")
        
        try:
            # Ensure directory exists
            save_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Convert to dictionary
            config_dict = self.config.dict()
            
            # Add metadata
            config_dict["_metadata"] = {
                "generated_at": datetime.now().isoformat(),
                "version": "1.0.0"
            }
            
            # Save based on file extension
            with open(save_path, 'w', encoding='utf-8') as f:
                if save_path.suffix.lower() in ['.yaml', '.yml']:
                    yaml.dump(config_dict, f, default_flow_style=False, indent=2)
                else:
                    json.dump(config_dict, f, indent=2, default=str)
            
            return True
            
        except Exception as e:
            raise RuntimeError(f"Failed to save configuration to {save_path}: {e}")
    
    def get_config(self) -> AdvancedConfig:
        """Get the current configuration."""
        if not self.config:
            self.config = self.load_config()
        return self.config
    
    def update_config(self, updates: Dict[str, Any]) -> bool:
        """
        Update configuration with new values.
        
        Args:
            updates: Dictionary of configuration updates
            
        Returns:
            bool: True if updated successfully
        """
        if not self.config:
            self.config = self.load_config()
        
        try:
            # Merge updates
            current_dict = self.config.dict()
            updated_dict = self._merge_config(current_dict, updates)
            
            # Validate new configuration
            self.config = AdvancedConfig(**updated_dict)
            return True
            
        except Exception as e:
            raise RuntimeError(f"Failed to update configuration: {e}")
    
    def reset_to_defaults(self) -> AdvancedConfig:
        """Reset configuration to default values."""
        self.config = AdvancedConfig()
        return self.config
    
    def validate_config(self) -> Dict[str, Any]:
        """
        Validate current configuration.
        
        Returns:
            Dict containing validation results
        """
        if not self.config:
            return {"valid": False, "error": "No configuration loaded"}
        
        try:
            # Check directory paths exist or can be created
            validation_results = {
                "valid": True,
                "warnings": [],
                "errors": []
            }
            
            # Validate directories
            for dir_attr in ['docs_meta_dir', 'templates_dir', 'archive_dir']:
                dir_path = Path(getattr(self.config, dir_attr))
                if not dir_path.exists():
                    validation_results["warnings"].append(f"Directory does not exist: {dir_path}")
            
            # Validate file sizes
            if self.config.max_file_size_mb > 100:
                validation_results["warnings"].append("Large max file size may impact performance")
            
            # Validate time settings
            if self.config.archive_threshold_days < 1:
                validation_results["errors"].append("Archive threshold must be at least 1 day")
            
            # Validate database settings
            if self.config.database.enabled and not self.config.database.url:
                validation_results["errors"].append("Database URL required when database is enabled")
            
            # Validate notification settings
            if self.config.notifications.email_enabled:
                if not self.config.notifications.email_smtp_server:
                    validation_results["errors"].append("SMTP server required for email notifications")
                if not self.config.notifications.email_recipients:
                    validation_results["warnings"].append("No email recipients configured")
            
            if validation_results["errors"]:
                validation_results["valid"] = False
            
            return validation_results
            
        except Exception as e:
            return {"valid": False, "error": str(e)}
    
    def to_base_config(self) -> Config:
        """Convert AdvancedConfig to base Config for backward compatibility."""
        if not self.config:
            self.config = self.load_config()
        
        return Config(
            docs_meta_dir=self.config.docs_meta_dir,
            templates_dir=self.config.templates_dir,
            archive_dir=self.config.archive_dir,
            root_dir=self.config.root_dir,
            archive_threshold_days=self.config.archive_threshold_days,
            weekly_maintenance_hours=self.config.weekly_maintenance_hours,
            document_freshness_hours=self.config.document_freshness_hours,
            max_file_size_mb=self.config.max_file_size_mb,
            backup_count=self.config.backup_count
        )


# Global configuration manager instance
config_manager = ConfigurationManager()


def get_config(config_file: Optional[str] = None) -> AdvancedConfig:
    """
    Get configuration instance.
    
    Args:
        config_file: Optional path to configuration file
        
    Returns:
        AdvancedConfig: Configuration instance
    """
    if config_file:
        manager = ConfigurationManager(config_file)
        return manager.load_config()
    else:
        return config_manager.get_config()


def create_default_config_file(path: str = "docs-meta/config.json") -> bool:
    """
    Create a default configuration file.
    
    Args:
        path: Path where to create the configuration file
        
    Returns:
        bool: True if created successfully
    """
    try:
        config = AdvancedConfig()
        manager = ConfigurationManager()
        manager.config = config
        return manager.save_config(path)
    except Exception:
        return False