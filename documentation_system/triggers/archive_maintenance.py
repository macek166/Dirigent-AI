"""
Archive and Maintenance System for the Documentation System

This module provides classes for handling weekly archiving of resolved problems,
document timeliness checking, and TableOfContent.md update mechanisms.
"""

import os
import shutil
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Tuple
from pathlib import Path
import re
from dataclasses import dataclass

from ..models import Problem, Document
from ..managers.filesystem_manager import FileSystemManager
from ..managers.document_manager import DocumentManager
from ..config import Paths


@dataclass
class ArchiveItem:
    """
    Represents an item that has been archived.
    
    Attributes:
        original_path: Original file path
        archive_path: Path where item was archived
        archive_date: When the item was archived
        item_type: Type of item (problem, document, etc.)
        metadata: Additional metadata about the archived item
    """
    original_path: str
    archive_path: str
    archive_date: datetime
    item_type: str
    metadata: Dict[str, Any]


@dataclass
class MaintenanceReport:
    """
    Report of maintenance operations performed.
    
    Attributes:
        timestamp: When maintenance was performed
        archived_items: List of items that were archived
        stale_documents: List of documents that are stale
        updated_documents: List of documents that were updated
        errors: List of errors encountered during maintenance
        duration_seconds: How long maintenance took
    """
    timestamp: datetime
    archived_items: List[ArchiveItem]
    stale_documents: List[Dict[str, Any]]
    updated_documents: List[str]
    errors: List[str]
    duration_seconds: float


class ArchiveManager:
    """
    Manages archiving of old content and resolved problems.
    
    This class handles the archiving of resolved problems older than a specified
    threshold and maintains the archive directory structure.
    """
    
    def __init__(self, filesystem_manager: FileSystemManager):
        """
        Initialize the ArchiveManager.
        
        Args:
            filesystem_manager: FileSystemManager instance for file operations
        """
        self.fs_manager = filesystem_manager
        self.archive_dir = Paths.ARCHIVE
        self.problems_file = Paths.CURRENT_PROBLEMS
        
        # Ensure archive directory exists
        self._ensure_archive_structure()
    
    def archive_resolved_problems(self, days_threshold: int = 7) -> List[ArchiveItem]:
        """
        Archive resolved problems older than the specified threshold.
        
        Args:
            days_threshold: Number of days after which resolved problems are archived
            
        Returns:
            List[ArchiveItem]: List of archived problem items
        """
        archived_items = []
        
        try:
            # Read current problems file
            problems_content = self.fs_manager.read_file(self.problems_file)
            
            # Parse resolved problems section
            resolved_problems = self._extract_resolved_problems(problems_content)
            
            # Filter problems older than threshold
            cutoff_date = datetime.now() - timedelta(days=days_threshold)
            old_problems = [
                problem for problem in resolved_problems
                if problem['resolved_date'] and problem['resolved_date'] < cutoff_date
            ]
            
            if old_problems:
                # Create archive file for this batch
                archive_filename = f"resolved_problems_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
                archive_path = f"{self.archive_dir}/{archive_filename}"
                
                # Generate archive content
                archive_content = self._generate_archive_content(old_problems)
                
                # Write archive file
                self.fs_manager.write_file(archive_path, archive_content)
                
                # Remove archived problems from current problems file
                updated_content = self._remove_archived_problems(problems_content, old_problems)
                self.fs_manager.write_file(self.problems_file, updated_content)
                
                # Create archive items
                for problem in old_problems:
                    archived_items.append(ArchiveItem(
                        original_path=self.problems_file,
                        archive_path=archive_path,
                        archive_date=datetime.now(),
                        item_type="resolved_problem",
                        metadata={
                            "problem_name": problem['name'],
                            "resolved_date": problem['resolved_date'].isoformat() if problem['resolved_date'] else None,
                            "days_old": (datetime.now() - problem['resolved_date']).days if problem['resolved_date'] else None
                        }
                    ))
        
        except Exception as e:
            raise RuntimeError(f"Failed to archive resolved problems: {e}")
        
        return archived_items
    
    def archive_document_version(self, document_path: str, reason: str = "maintenance") -> Optional[ArchiveItem]:
        """
        Archive a specific version of a document.
        
        Args:
            document_path: Path to the document to archive
            reason: Reason for archiving
            
        Returns:
            ArchiveItem: Information about the archived item, or None if archiving failed
        """
        try:
            if not self.fs_manager.file_exists(document_path):
                return None
            
            # Generate archive filename
            doc_name = Path(document_path).stem
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            archive_filename = f"{doc_name}_{timestamp}_{reason}.md"
            archive_path = f"{self.archive_dir}/documents/{archive_filename}"
            
            # Ensure documents archive directory exists
            self.fs_manager.create_directory(f"{self.archive_dir}/documents")
            
            # Copy document to archive
            content = self.fs_manager.read_file(document_path)
            
            # Add archive header
            archive_header = f"""<!-- ARCHIVED DOCUMENT -->
<!-- Original Path: {document_path} -->
<!-- Archive Date: {datetime.now().isoformat()} -->
<!-- Archive Reason: {reason} -->

"""
            
            self.fs_manager.write_file(archive_path, archive_header + content)
            
            return ArchiveItem(
                original_path=document_path,
                archive_path=archive_path,
                archive_date=datetime.now(),
                item_type="document_version",
                metadata={
                    "reason": reason,
                    "original_size": len(content),
                    "document_type": doc_name
                }
            )
            
        except Exception as e:
            raise RuntimeError(f"Failed to archive document {document_path}: {e}")
    
    def get_archive_summary(self) -> Dict[str, Any]:
        """
        Get a summary of archived items.
        
        Returns:
            Dict containing archive statistics and information
        """
        try:
            archive_files = []
            total_size = 0
            
            if self.fs_manager.directory_exists(self.archive_dir):
                for item in Path(self.archive_dir).rglob("*.md"):
                    if item.is_file():
                        stat = item.stat()
                        archive_files.append({
                            "path": str(item.relative_to(Path(self.archive_dir))),
                            "size": stat.st_size,
                            "modified": datetime.fromtimestamp(stat.st_mtime)
                        })
                        total_size += stat.st_size
            
            return {
                "total_files": len(archive_files),
                "total_size_bytes": total_size,
                "files": archive_files,
                "archive_directory": self.archive_dir
            }
            
        except Exception as e:
            return {"error": f"Failed to get archive summary: {e}"}
    
    def cleanup_old_archives(self, days_threshold: int = 90) -> List[str]:
        """
        Clean up archive files older than the specified threshold.
        
        Args:
            days_threshold: Number of days after which archive files are deleted
            
        Returns:
            List[str]: List of deleted archive file paths
        """
        deleted_files = []
        
        try:
            if not self.fs_manager.directory_exists(self.archive_dir):
                return deleted_files
            
            cutoff_date = datetime.now() - timedelta(days=days_threshold)
            
            for item in Path(self.archive_dir).rglob("*.md"):
                if item.is_file():
                    modified_time = datetime.fromtimestamp(item.stat().st_mtime)
                    if modified_time < cutoff_date:
                        item.unlink()
                        deleted_files.append(str(item))
        
        except Exception as e:
            raise RuntimeError(f"Failed to cleanup old archives: {e}")
        
        return deleted_files
    
    def _ensure_archive_structure(self):
        """Ensure the archive directory structure exists."""
        directories = [
            self.archive_dir,
            f"{self.archive_dir}/problems",
            f"{self.archive_dir}/documents",
            f"{self.archive_dir}/maintenance_reports"
        ]
        
        for directory in directories:
            self.fs_manager.create_directory(directory)
    
    def _extract_resolved_problems(self, content: str) -> List[Dict[str, Any]]:
        """Extract resolved problems from the problems document content."""
        resolved_problems = []
        
        # Find the "Recently Resolved" section
        resolved_section_match = re.search(
            r'## ✅ Recently Resolved.*?\n(.*?)(?=\n## |\n# |\Z)',
            content,
            re.DOTALL
        )
        
        if resolved_section_match:
            resolved_section = resolved_section_match.group(1)
            
            # Parse individual problem entries
            problem_pattern = r'- \[x\] (.+?) - (.+?)(?:\n  - \*\*Resolved:\*\* (.+?)\n  - \*\*Solution:\*\* (.+?))?(?=\n- |\n## |\Z)'
            
            for match in re.finditer(problem_pattern, resolved_section, re.DOTALL):
                problem_name = match.group(1).strip()
                description = match.group(2).strip()
                resolved_date_str = match.group(3).strip() if match.group(3) else None
                solution = match.group(4).strip() if match.group(4) else None
                
                # Parse resolved date
                resolved_date = None
                if resolved_date_str:
                    try:
                        # Try different date formats
                        for fmt in ['%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']:
                            try:
                                resolved_date = datetime.strptime(resolved_date_str, fmt)
                                break
                            except ValueError:
                                continue
                    except:
                        pass
                
                resolved_problems.append({
                    'name': problem_name,
                    'description': description,
                    'resolved_date': resolved_date,
                    'solution': solution,
                    'full_text': match.group(0)
                })
        
        return resolved_problems
    
    def _generate_archive_content(self, problems: List[Dict[str, Any]]) -> str:
        """Generate content for archived problems file."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        content = f"""# Archived Resolved Problems - {now}

This file contains problems that were resolved and archived from the current problems document.

## Archived Problems

"""
        
        for problem in problems:
            content += f"### {problem['name']}\n"
            content += f"- **Description:** {problem['description']}\n"
            if problem['resolved_date']:
                content += f"- **Resolved:** {problem['resolved_date'].strftime('%Y-%m-%d')}\n"
            if problem['solution']:
                content += f"- **Solution:** {problem['solution']}\n"
            content += f"- **Archived:** {now}\n\n"
        
        return content
    
    def _remove_archived_problems(self, content: str, archived_problems: List[Dict[str, Any]]) -> str:
        """Remove archived problems from the current problems content."""
        updated_content = content
        
        for problem in archived_problems:
            # Remove the problem entry from the content
            if 'full_text' in problem:
                updated_content = updated_content.replace(problem['full_text'], '')
        
        # Clean up any double newlines
        updated_content = re.sub(r'\n\n\n+', '\n\n', updated_content)
        
        return updated_content


class DocumentFreshnessChecker:
    """
    Checks document timeliness and provides update prompts.
    
    This class monitors document freshness and identifies documents
    that need updating based on age and content analysis.
    """
    
    def __init__(self, document_manager: DocumentManager):
        """
        Initialize the DocumentFreshnessChecker.
        
        Args:
            document_manager: DocumentManager instance for document operations
        """
        self.document_manager = document_manager
        self.fs_manager = document_manager.fs_manager
    
    def check_all_documents(self, max_age_days: int = 7) -> List[Dict[str, Any]]:
        """
        Check freshness of all documentation files.
        
        Args:
            max_age_days: Maximum age in days before document is considered stale
            
        Returns:
            List[Dict]: List of document freshness information
        """
        freshness_reports = []
        
        # Check core documentation files
        for doc_type, doc_path in self.document_manager.document_paths.items():
            freshness = self.document_manager.check_document_freshness(doc_type, max_age_days)
            freshness['doc_type'] = doc_type
            freshness['path'] = doc_path
            freshness_reports.append(freshness)
        
        # Check root documentation files
        root_docs = [
            Paths.README,
            Paths.DOCUMENTATION,
            Paths.PROGRESS,
            Paths.TABLE_OF_CONTENT
        ]
        
        for doc_path in root_docs:
            freshness = self._check_file_freshness(doc_path, max_age_days)
            freshness['doc_type'] = Path(doc_path).stem
            freshness['path'] = doc_path
            freshness_reports.append(freshness)
        
        return freshness_reports
    
    def get_stale_documents(self, max_age_days: int = 7) -> List[Dict[str, Any]]:
        """
        Get documents that are stale and need updating.
        
        Args:
            max_age_days: Maximum age in days before document is considered stale
            
        Returns:
            List[Dict]: List of stale documents with update suggestions
        """
        all_freshness = self.check_all_documents(max_age_days)
        stale_docs = [doc for doc in all_freshness if not doc.get('is_fresh', True)]
        
        # Add update suggestions
        for doc in stale_docs:
            doc['update_suggestions'] = self._generate_update_suggestions(doc)
        
        return stale_docs
    
    def generate_freshness_report(self, max_age_days: int = 7) -> str:
        """
        Generate a human-readable freshness report.
        
        Args:
            max_age_days: Maximum age in days before document is considered stale
            
        Returns:
            str: Formatted freshness report
        """
        freshness_data = self.check_all_documents(max_age_days)
        
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        report = f"""# Document Freshness Report - {now}

## Summary
"""
        
        fresh_count = sum(1 for doc in freshness_data if doc.get('is_fresh', True))
        stale_count = len(freshness_data) - fresh_count
        
        report += f"- **Total Documents:** {len(freshness_data)}\n"
        report += f"- **Fresh Documents:** {fresh_count}\n"
        report += f"- **Stale Documents:** {stale_count}\n\n"
        
        if stale_count > 0:
            report += "## Stale Documents (Need Update)\n\n"
            
            for doc in freshness_data:
                if not doc.get('is_fresh', True):
                    report += f"### {doc['path']}\n"
                    report += f"- **Age:** {doc.get('age_days', 'Unknown')} days\n"
                    report += f"- **Last Modified:** {doc.get('last_modified', 'Unknown')}\n"
                    report += f"- **Status:** {doc.get('status', 'Unknown')}\n"
                    
                    suggestions = self._generate_update_suggestions(doc)
                    if suggestions:
                        report += f"- **Update Suggestions:** {suggestions}\n"
                    
                    report += "\n"
        
        report += "## Fresh Documents\n\n"
        
        for doc in freshness_data:
            if doc.get('is_fresh', True):
                report += f"- **{doc['path']}** - {doc.get('age_days', 0)} days old\n"
        
        return report
    
    def _check_file_freshness(self, file_path: str, max_age_days: int) -> Dict[str, Any]:
        """Check freshness of a specific file."""
        try:
            if not self.fs_manager.file_exists(file_path):
                return {
                    "is_fresh": False,
                    "age_days": None,
                    "last_modified": None,
                    "status": "missing"
                }
            
            file_path_obj = Path(file_path)
            last_modified = datetime.fromtimestamp(file_path_obj.stat().st_mtime)
            age_days = (datetime.now() - last_modified).days
            is_fresh = age_days <= max_age_days
            
            return {
                "is_fresh": is_fresh,
                "age_days": age_days,
                "last_modified": last_modified,
                "status": "fresh" if is_fresh else "stale"
            }
            
        except Exception as e:
            return {
                "is_fresh": False,
                "age_days": None,
                "last_modified": None,
                "status": "error",
                "error": str(e)
            }
    
    def _generate_update_suggestions(self, doc_info: Dict[str, Any]) -> str:
        """Generate update suggestions for a stale document."""
        doc_type = doc_info.get('doc_type', '')
        age_days = doc_info.get('age_days', 0)
        
        suggestions = []
        
        if doc_type == 'problems':
            suggestions.append("Review and resolve active problems")
            suggestions.append("Archive old resolved problems")
        elif doc_type == 'components':
            suggestions.append("Update component statuses")
            suggestions.append("Add new components if implemented")
        elif doc_type == 'run_manual':
            suggestions.append("Verify installation instructions")
            suggestions.append("Update system requirements")
        elif doc_type == 'code_orientation':
            suggestions.append("Update project structure")
            suggestions.append("Document new files and modules")
        elif doc_type == 'system_description':
            suggestions.append("Review architecture changes")
            suggestions.append("Update component relationships")
        elif doc_type == 'README':
            suggestions.append("Update project overview")
            suggestions.append("Verify quick start instructions")
        elif doc_type == 'progress':
            suggestions.append("Add recent development progress")
            suggestions.append("Update milestone status")
        
        if age_days > 14:
            suggestions.append("Document is significantly outdated - priority update needed")
        
        return "; ".join(suggestions) if suggestions else "Review and update content as needed"


class TableOfContentsUpdater:
    """
    Updates the TableOfContent.md file with current documentation structure.
    
    This class scans the documentation structure and maintains an up-to-date
    table of contents file for easy navigation.
    """
    
    def __init__(self, filesystem_manager: FileSystemManager):
        """
        Initialize the TableOfContentsUpdater.
        
        Args:
            filesystem_manager: FileSystemManager instance for file operations
        """
        self.fs_manager = filesystem_manager
        self.toc_file = Paths.TABLE_OF_CONTENT
    
    def update_table_of_contents(self) -> str:
        """
        Update the TableOfContent.md file with current structure.
        
        Returns:
            str: Path to the updated table of contents file
        """
        try:
            # Scan documentation structure
            structure = self._scan_documentation_structure()
            
            # Generate table of contents content
            toc_content = self._generate_toc_content(structure)
            
            # Write updated table of contents
            self.fs_manager.write_file(self.toc_file, toc_content)
            
            return self.toc_file
            
        except Exception as e:
            raise RuntimeError(f"Failed to update table of contents: {e}")
    
    def _scan_documentation_structure(self) -> Dict[str, Any]:
        """Scan the current documentation structure."""
        structure = {
            "core_docs": [],
            "root_docs": [],
            "templates": [],
            "archive_info": {},
            "implementation_summaries": []
        }
        
        # Core documentation files
        core_docs = [
            ("Current Problems", Paths.CURRENT_PROBLEMS),
            ("Functional Components", Paths.FUNCTIONAL_COMPONENTS),
            ("Run Manual", Paths.RUN_MANUAL),
            ("Code Orientation", Paths.CODE_ORIENTATION),
            ("System Description", Paths.SYSTEM_DESCRIPTION)
        ]
        
        for title, path in core_docs:
            if self.fs_manager.file_exists(path):
                structure["core_docs"].append({
                    "title": title,
                    "path": path,
                    "exists": True,
                    "last_modified": self._get_file_modified_date(path)
                })
            else:
                structure["core_docs"].append({
                    "title": title,
                    "path": path,
                    "exists": False
                })
        
        # Root documentation files
        root_docs = [
            ("README", Paths.README),
            ("Documentation", Paths.DOCUMENTATION),
            ("Progress", Paths.PROGRESS)
        ]
        
        for title, path in root_docs:
            if self.fs_manager.file_exists(path):
                structure["root_docs"].append({
                    "title": title,
                    "path": path,
                    "exists": True,
                    "last_modified": self._get_file_modified_date(path)
                })
        
        # Template files
        template_files = [
            ("Implementation Template", Paths.IMPLEMENTATION_TEMPLATE),
            ("Component Template", Paths.COMPONENT_TEMPLATE),
            ("Progress Entry Template", Paths.PROGRESS_ENTRY_TEMPLATE)
        ]
        
        for title, path in template_files:
            if self.fs_manager.file_exists(path):
                structure["templates"].append({
                    "title": title,
                    "path": path,
                    "exists": True
                })
        
        # Archive information
        if self.fs_manager.directory_exists(Paths.ARCHIVE):
            archive_files = []
            try:
                for item in Path(Paths.ARCHIVE).rglob("*.md"):
                    if item.is_file():
                        archive_files.append({
                            "name": item.name,
                            "path": str(item),
                            "modified": self._get_file_modified_date(str(item))
                        })
            except:
                pass
            
            structure["archive_info"] = {
                "exists": True,
                "file_count": len(archive_files),
                "files": archive_files[:10]  # Limit to first 10 files
            }
        
        # Implementation summary files
        try:
            for item in Path(".").glob("*_IMPLEMENTATION_SUMMARY.md"):
                if item.is_file():
                    structure["implementation_summaries"].append({
                        "title": item.stem.replace("_IMPLEMENTATION_SUMMARY", ""),
                        "path": str(item),
                        "last_modified": self._get_file_modified_date(str(item))
                    })
        except:
            pass
        
        return structure
    
    def _generate_toc_content(self, structure: Dict[str, Any]) -> str:
        """Generate the table of contents content."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        content = f"""# Table of Contents - {datetime.now().strftime('%Y-%m-%d')}

Welcome to the Documentation System. This table of contents provides an overview of all available documentation and their current status.

## 📋 Core Documentation (docs-meta/)

The main documentation files that provide comprehensive project information:

"""
        
        for doc in structure["core_docs"]:
            status_icon = "✅" if doc["exists"] else "❌"
            modified_info = ""
            if doc["exists"] and "last_modified" in doc:
                modified_info = f" *(last updated: {doc['last_modified']})*"
            
            content += f"- {status_icon} [{doc['title']}]({doc['path']}){modified_info}\n"
        
        content += "\n## 📄 Root Documentation\n\nCore project documentation files:\n\n"
        
        for doc in structure["root_docs"]:
            modified_info = ""
            if "last_modified" in doc:
                modified_info = f" *(last updated: {doc['last_modified']})*"
            
            content += f"- [{doc['title']}]({doc['path']}){modified_info}\n"
        
        if structure["implementation_summaries"]:
            content += "\n## 🔧 Implementation Summaries\n\nDetailed implementation documentation:\n\n"
            
            for impl in structure["implementation_summaries"]:
                modified_info = ""
                if "last_modified" in impl:
                    modified_info = f" *(last updated: {impl['last_modified']})*"
                
                content += f"- [{impl['title']}]({impl['path']}){modified_info}\n"
        
        if structure["templates"]:
            content += "\n## 📝 Templates\n\nDocument templates for creating new documentation:\n\n"
            
            for template in structure["templates"]:
                content += f"- [{template['title']}]({template['path']})\n"
        
        # Archive information
        archive_info = structure["archive_info"]
        if archive_info.get("exists"):
            content += f"\n## 🗄️ Archive\n\nArchived documentation and resolved items:\n\n"
            content += f"- **Archive Directory:** [{Paths.ARCHIVE}]({Paths.ARCHIVE})\n"
            content += f"- **Archived Files:** {archive_info['file_count']} files\n"
            
            if archive_info["files"]:
                content += "\n### Recent Archive Files:\n\n"
                for archive_file in archive_info["files"][:5]:  # Show first 5
                    content += f"- [{archive_file['name']}]({archive_file['path']}) *(archived: {archive_file.get('modified', 'unknown')})*\n"
        
        content += f"""

## 🔄 Documentation Status

This table of contents is automatically updated during system maintenance.

- **Last Updated:** {now}
- **Core Documents:** {len([d for d in structure['core_docs'] if d['exists']])}/{len(structure['core_docs'])} available
- **Root Documents:** {len(structure['root_docs'])} files
- **Templates:** {len(structure['templates'])} available
- **Implementation Summaries:** {len(structure['implementation_summaries'])} files
- **Archive Files:** {archive_info.get('file_count', 0)} files

## 📖 How to Use This Documentation

1. **Start with the [README](README.md)** for a quick project overview
2. **Check [Current Problems](docs-meta/01_current_problems.md)** for known issues
3. **Review [Functional Components](docs-meta/02_functional_components.md)** for system status
4. **Use [Run Manual](docs-meta/03_run_manual.md)** for setup and running instructions
5. **Explore [Code Orientation](docs-meta/04_code_orientation.md)** to understand the codebase
6. **Read [System Description](docs-meta/05_system_description.md)** for architecture details

---
*This table of contents is maintained automatically by the Documentation System.*
"""
        
        return content
    
    def _get_file_modified_date(self, file_path: str) -> str:
        """Get the last modified date of a file as a formatted string."""
        try:
            if self.fs_manager.file_exists(file_path):
                stat = Path(file_path).stat()
                modified_date = datetime.fromtimestamp(stat.st_mtime)
                return modified_date.strftime("%Y-%m-%d")
        except:
            pass
        return "unknown"


class MaintenanceSystem:
    """
    Coordinates all maintenance operations for the documentation system.
    
    This class brings together archiving, freshness checking, and table of
    contents updating into a unified maintenance system.
    """
    
    def __init__(self, document_manager: DocumentManager):
        """
        Initialize the MaintenanceSystem.
        
        Args:
            document_manager: DocumentManager instance for coordinating operations
        """
        self.document_manager = document_manager
        self.fs_manager = document_manager.fs_manager
        
        # Initialize subsystems
        self.archive_manager = ArchiveManager(self.fs_manager)
        self.freshness_checker = DocumentFreshnessChecker(document_manager)
        self.toc_updater = TableOfContentsUpdater(self.fs_manager)
    
    def run_weekly_maintenance(self, archive_threshold_days: int = 7, 
                              freshness_threshold_days: int = 7) -> MaintenanceReport:
        """
        Run complete weekly maintenance operations.
        
        Args:
            archive_threshold_days: Days threshold for archiving resolved problems
            freshness_threshold_days: Days threshold for document freshness
            
        Returns:
            MaintenanceReport: Comprehensive report of maintenance operations
        """
        start_time = datetime.now()
        errors = []
        archived_items = []
        updated_documents = []
        stale_documents = []
        
        try:
            # 1. Archive old resolved problems
            try:
                archived_items = self.archive_manager.archive_resolved_problems(archive_threshold_days)
                if archived_items:
                    updated_documents.append("01_current_problems.md")
            except Exception as e:
                errors.append(f"Archive operation failed: {e}")
            
            # 2. Check document freshness
            try:
                stale_documents = self.freshness_checker.get_stale_documents(freshness_threshold_days)
            except Exception as e:
                errors.append(f"Freshness check failed: {e}")
            
            # 3. Update table of contents
            try:
                toc_path = self.toc_updater.update_table_of_contents()
                updated_documents.append(toc_path)
            except Exception as e:
                errors.append(f"Table of contents update failed: {e}")
            
            # 4. Generate maintenance report file
            try:
                report_path = self._generate_maintenance_report_file(
                    archived_items, stale_documents, updated_documents, errors
                )
                updated_documents.append(report_path)
            except Exception as e:
                errors.append(f"Maintenance report generation failed: {e}")
            
        except Exception as e:
            errors.append(f"General maintenance error: {e}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        return MaintenanceReport(
            timestamp=start_time,
            archived_items=archived_items,
            stale_documents=stale_documents,
            updated_documents=updated_documents,
            errors=errors,
            duration_seconds=duration
        )
    
    def run_quick_maintenance(self) -> MaintenanceReport:
        """
        Run quick maintenance operations (just TOC update and freshness check).
        
        Returns:
            MaintenanceReport: Report of quick maintenance operations
        """
        start_time = datetime.now()
        errors = []
        updated_documents = []
        stale_documents = []
        
        try:
            # Check document freshness
            try:
                stale_documents = self.freshness_checker.get_stale_documents(7)
            except Exception as e:
                errors.append(f"Freshness check failed: {e}")
            
            # Update table of contents
            try:
                toc_path = self.toc_updater.update_table_of_contents()
                updated_documents.append(toc_path)
            except Exception as e:
                errors.append(f"Table of contents update failed: {e}")
        
        except Exception as e:
            errors.append(f"Quick maintenance error: {e}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        return MaintenanceReport(
            timestamp=start_time,
            archived_items=[],
            stale_documents=stale_documents,
            updated_documents=updated_documents,
            errors=errors,
            duration_seconds=duration
        )
    
    def _generate_maintenance_report_file(self, archived_items: List[ArchiveItem],
                                        stale_documents: List[Dict[str, Any]],
                                        updated_documents: List[str],
                                        errors: List[str]) -> str:
        """Generate a maintenance report file."""
        timestamp = datetime.now()
        report_filename = f"maintenance_report_{timestamp.strftime('%Y%m%d_%H%M%S')}.md"
        report_path = f"{self.archive_manager.archive_dir}/maintenance_reports/{report_filename}"
        
        # Ensure maintenance reports directory exists
        self.fs_manager.create_directory(f"{self.archive_manager.archive_dir}/maintenance_reports")
        
        content = f"""# Maintenance Report - {timestamp.strftime('%Y-%m-%d %H:%M:%S')}

## Summary

- **Archived Items:** {len(archived_items)}
- **Stale Documents:** {len(stale_documents)}
- **Updated Documents:** {len(updated_documents)}
- **Errors:** {len(errors)}

## Archived Items

"""
        
        if archived_items:
            for item in archived_items:
                content += f"- **{item.metadata.get('problem_name', 'Unknown')}**\n"
                content += f"  - Archive Path: {item.archive_path}\n"
                content += f"  - Days Old: {item.metadata.get('days_old', 'Unknown')}\n\n"
        else:
            content += "No items were archived during this maintenance cycle.\n\n"
        
        content += "## Stale Documents\n\n"
        
        if stale_documents:
            for doc in stale_documents:
                content += f"- **{doc['path']}**\n"
                content += f"  - Age: {doc.get('age_days', 'Unknown')} days\n"
                content += f"  - Status: {doc.get('status', 'Unknown')}\n"
                content += f"  - Suggestions: {doc.get('update_suggestions', 'None')}\n\n"
        else:
            content += "All documents are up to date.\n\n"
        
        content += "## Updated Documents\n\n"
        
        if updated_documents:
            for doc in updated_documents:
                content += f"- {doc}\n"
        else:
            content += "No documents were updated during maintenance.\n\n"
        
        if errors:
            content += "## Errors\n\n"
            for error in errors:
                content += f"- {error}\n"
        
        content += f"\n---\n*Report generated automatically on {timestamp.strftime('%Y-%m-%d %H:%M:%S')}*\n"
        
        # Write the report file
        self.fs_manager.write_file(report_path, content)
        
        return report_path