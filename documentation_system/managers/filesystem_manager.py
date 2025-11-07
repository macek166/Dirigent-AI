"""
File System Manager for the Documentation System

This module provides the FileSystemManager class that handles all file system
operations including directory creation, file reading/writing, and security
validation to prevent directory traversal attacks.
"""

import os
import shutil
from pathlib import Path
from typing import Optional, List, Union
from datetime import datetime
import logging

from ..config import Config, default_config


class FileSystemManager:
    """
    Manages all file system operations for the documentation system.
    
    Provides secure file operations with path validation, directory creation,
    and file management capabilities while preventing directory traversal attacks.
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the FileSystemManager.
        
        Args:
            config: Configuration object. Uses default_config if None.
        """
        self.config = config or default_config
        self.root_path = Path(self.config.root_dir).resolve()
        self.logger = logging.getLogger(__name__)
        
    def _validate_path(self, path: Union[str, Path]) -> Path:
        """
        Validate and resolve a file path to prevent directory traversal.
        
        Args:
            path: The path to validate
            
        Returns:
            Resolved Path object
            
        Raises:
            ValueError: If path is invalid or attempts directory traversal
        """
        try:
            # Convert to Path object and resolve
            path_obj = Path(path)
            
            # If path is absolute, make it relative to root
            if path_obj.is_absolute():
                # Try to make it relative to root_path
                try:
                    path_obj = path_obj.relative_to(self.root_path)
                except ValueError:
                    raise ValueError(f"Path {path} is outside the project root")
            
            # Resolve the full path
            full_path = (self.root_path / path_obj).resolve()
            
            # Ensure the resolved path is within the project root
            if not str(full_path).startswith(str(self.root_path)):
                raise ValueError(f"Path {path} attempts directory traversal")
                
            return full_path
            
        except Exception as e:
            raise ValueError(f"Invalid path {path}: {str(e)}")
    
    def create_directory(self, path: Union[str, Path], exist_ok: bool = True) -> bool:
        """
        Create a directory and any necessary parent directories.
        
        Args:
            path: Directory path to create
            exist_ok: If True, don't raise error if directory exists
            
        Returns:
            True if directory was created or already exists, False otherwise
        """
        try:
            validated_path = self._validate_path(path)
            validated_path.mkdir(parents=True, exist_ok=exist_ok)
            self.logger.info(f"Created directory: {validated_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create directory {path}: {str(e)}")
            return False
    
    def write_file(self, path: Union[str, Path], content: str, encoding: str = 'utf-8') -> bool:
        """
        Write content to a file, creating parent directories if needed.
        
        Args:
            path: File path to write to
            content: Content to write
            encoding: File encoding (default: utf-8)
            
        Returns:
            True if file was written successfully, False otherwise
        """
        try:
            validated_path = self._validate_path(path)
            
            # Create parent directories if they don't exist
            validated_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Check file size limit
            content_size_mb = len(content.encode(encoding)) / (1024 * 1024)
            if content_size_mb > self.config.max_file_size_mb:
                raise ValueError(f"Content size ({content_size_mb:.2f}MB) exceeds limit ({self.config.max_file_size_mb}MB)")
            
            # Write the file
            with open(validated_path, 'w', encoding=encoding) as f:
                f.write(content)
                
            self.logger.info(f"Wrote file: {validated_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to write file {path}: {str(e)}")
            return False
    
    def read_file(self, path: Union[str, Path], encoding: str = 'utf-8') -> Optional[str]:
        """
        Read content from a file.
        
        Args:
            path: File path to read from
            encoding: File encoding (default: utf-8)
            
        Returns:
            File content as string, or None if reading failed
        """
        try:
            validated_path = self._validate_path(path)
            
            if not validated_path.exists():
                self.logger.warning(f"File does not exist: {validated_path}")
                return None
                
            if not validated_path.is_file():
                self.logger.error(f"Path is not a file: {validated_path}")
                return None
            
            with open(validated_path, 'r', encoding=encoding) as f:
                content = f.read()
                
            self.logger.debug(f"Read file: {validated_path}")
            return content
            
        except Exception as e:
            self.logger.error(f"Failed to read file {path}: {str(e)}")
            return None
    
    def file_exists(self, path: Union[str, Path]) -> bool:
        """
        Check if a file exists.
        
        Args:
            path: File path to check
            
        Returns:
            True if file exists, False otherwise
        """
        try:
            validated_path = self._validate_path(path)
            return validated_path.exists() and validated_path.is_file()
        except Exception:
            return False
    
    def directory_exists(self, path: Union[str, Path]) -> bool:
        """
        Check if a directory exists.
        
        Args:
            path: Directory path to check
            
        Returns:
            True if directory exists, False otherwise
        """
        try:
            validated_path = self._validate_path(path)
            return validated_path.exists() and validated_path.is_dir()
        except Exception:
            return False
    
    def list_files(self, path: Union[str, Path], pattern: str = "*") -> List[Path]:
        """
        List files in a directory matching a pattern.
        
        Args:
            path: Directory path to list
            pattern: Glob pattern to match (default: "*")
            
        Returns:
            List of Path objects for matching files
        """
        try:
            validated_path = self._validate_path(path)
            
            if not validated_path.exists() or not validated_path.is_dir():
                return []
                
            files = [f for f in validated_path.glob(pattern) if f.is_file()]
            return sorted(files)
            
        except Exception as e:
            self.logger.error(f"Failed to list files in {path}: {str(e)}")
            return []
    
    def delete_file(self, path: Union[str, Path]) -> bool:
        """
        Delete a file.
        
        Args:
            path: File path to delete
            
        Returns:
            True if file was deleted successfully, False otherwise
        """
        try:
            validated_path = self._validate_path(path)
            
            if not validated_path.exists():
                self.logger.warning(f"File does not exist: {validated_path}")
                return True  # Consider it successful if file doesn't exist
                
            if not validated_path.is_file():
                self.logger.error(f"Path is not a file: {validated_path}")
                return False
            
            validated_path.unlink()
            self.logger.info(f"Deleted file: {validated_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to delete file {path}: {str(e)}")
            return False
    
    def move_file(self, src_path: Union[str, Path], dst_path: Union[str, Path]) -> bool:
        """
        Move a file from source to destination.
        
        Args:
            src_path: Source file path
            dst_path: Destination file path
            
        Returns:
            True if file was moved successfully, False otherwise
        """
        try:
            validated_src = self._validate_path(src_path)
            validated_dst = self._validate_path(dst_path)
            
            if not validated_src.exists():
                self.logger.error(f"Source file does not exist: {validated_src}")
                return False
            
            # Create destination directory if needed
            validated_dst.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.move(str(validated_src), str(validated_dst))
            self.logger.info(f"Moved file from {validated_src} to {validated_dst}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to move file from {src_path} to {dst_path}: {str(e)}")
            return False
    
    def copy_file(self, src_path: Union[str, Path], dst_path: Union[str, Path]) -> bool:
        """
        Copy a file from source to destination.
        
        Args:
            src_path: Source file path
            dst_path: Destination file path
            
        Returns:
            True if file was copied successfully, False otherwise
        """
        try:
            validated_src = self._validate_path(src_path)
            validated_dst = self._validate_path(dst_path)
            
            if not validated_src.exists():
                self.logger.error(f"Source file does not exist: {validated_src}")
                return False
            
            # Create destination directory if needed
            validated_dst.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.copy2(str(validated_src), str(validated_dst))
            self.logger.info(f"Copied file from {validated_src} to {validated_dst}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to copy file from {src_path} to {dst_path}: {str(e)}")
            return False
    
    def get_file_info(self, path: Union[str, Path]) -> Optional[dict]:
        """
        Get information about a file.
        
        Args:
            path: File path to get info for
            
        Returns:
            Dictionary with file information, or None if file doesn't exist
        """
        try:
            validated_path = self._validate_path(path)
            
            if not validated_path.exists():
                return None
            
            stat = validated_path.stat()
            
            return {
                'path': str(validated_path),
                'size': stat.st_size,
                'size_mb': stat.st_size / (1024 * 1024),
                'created': datetime.fromtimestamp(stat.st_ctime),
                'modified': datetime.fromtimestamp(stat.st_mtime),
                'is_file': validated_path.is_file(),
                'is_directory': validated_path.is_dir()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get file info for {path}: {str(e)}")
            return None
    
    def backup_file(self, path: Union[str, Path]) -> Optional[Path]:
        """
        Create a backup of a file with timestamp.
        
        Args:
            path: File path to backup
            
        Returns:
            Path to backup file, or None if backup failed
        """
        try:
            validated_path = self._validate_path(path)
            
            if not validated_path.exists() or not validated_path.is_file():
                self.logger.error(f"File does not exist or is not a file: {validated_path}")
                return None
            
            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{validated_path.stem}_{timestamp}{validated_path.suffix}"
            backup_path = validated_path.parent / backup_name
            
            if self.copy_file(validated_path, backup_path):
                return backup_path
            else:
                return None
                
        except Exception as e:
            self.logger.error(f"Failed to backup file {path}: {str(e)}")
            return None
    
    def cleanup_old_backups(self, directory: Union[str, Path], pattern: str = "*_????????_??????.*") -> int:
        """
        Clean up old backup files, keeping only the most recent ones.
        
        Args:
            directory: Directory to clean up
            pattern: Glob pattern for backup files
            
        Returns:
            Number of files deleted
        """
        try:
            validated_dir = self._validate_path(directory)
            
            if not validated_dir.exists() or not validated_dir.is_dir():
                return 0
            
            backup_files = list(validated_dir.glob(pattern))
            backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Keep only the most recent backups
            files_to_delete = backup_files[self.config.backup_count:]
            deleted_count = 0
            
            for file_path in files_to_delete:
                if self.delete_file(file_path):
                    deleted_count += 1
            
            if deleted_count > 0:
                self.logger.info(f"Cleaned up {deleted_count} old backup files in {validated_dir}")
            
            return deleted_count
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup old backups in {directory}: {str(e)}")
            return 0