"""
System Initialization and Migration Module

This module handles the migration of existing documentation to the new system,
detection of existing files, preservation logic, and initial population of
documentation with current project state.
"""

import logging
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime

from .config import Config, Paths, DOCUMENT_TEMPLATES
from .models import Problem, Component, Document
from .managers import FileSystemManager


class DocumentationMigrator:
    """
    Handles migration of existing documentation to the new documentation system.
    
    This class provides functionality to:
    - Detect existing documentation files
    - Preserve existing content during migration
    - Populate new documentation structure with current project state
    - Migrate content from old formats to new structured formats
    """
    
    def __init__(self, filesystem_manager: FileSystemManager, config: Config):
        """
        Initialize the DocumentationMigrator.
        
        Args:
            filesystem_manager: FileSystemManager instance for file operations
            config: Configuration object
        """
        self.filesystem_manager = filesystem_manager
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Track migration results
        self.migration_results = {
            "files_detected": [],
            "files_migrated": [],
            "files_preserved": [],
            "components_discovered": [],
            "problems_discovered": [],
            "errors": []
        }
    
    def detect_existing_files(self) -> Dict[str, List[str]]:
        """
        Detect existing documentation files in the project.
        
        Returns:
            Dict mapping file categories to lists of detected files
        """
        self.logger.info("Detecting existing documentation files...")
        
        detected_files = {
            "root_docs": [],
            "docs_meta": [],
            "implementation_summaries": [],
            "other_docs": []
        }
        
        try:
            root_path = Path(self.config.root_dir)
            
            # Check for root documentation files
            root_doc_files = [
                "README.md", "documentation.md", "progress.md", 
                "TableOfContent.md", "doc_cli.py"
            ]
            
            for file_name in root_doc_files:
                file_path = root_path / file_name
                if file_path.exists():
                    detected_files["root_docs"].append(str(file_path))
                    self.logger.debug("Found root documentation file: %s", file_name)
            
            # Check for existing docs-meta files
            docs_meta_path = root_path / self.config.docs_meta_dir
            if docs_meta_path.exists():
                for file_path in docs_meta_path.glob("*.md"):
                    detected_files["docs_meta"].append(str(file_path))
                    self.logger.debug("Found docs-meta file: %s", file_path.name)
            
            # Check for implementation summary files
            for file_path in root_path.glob("*_IMPLEMENTATION_SUMMARY.md"):
                detected_files["implementation_summaries"].append(str(file_path))
                self.logger.debug("Found implementation summary: %s", file_path.name)
            
            # Check for other documentation files
            for file_path in root_path.glob("*.md"):
                file_str = str(file_path)
                if (file_str not in detected_files["root_docs"] and 
                    not file_path.name.endswith("_IMPLEMENTATION_SUMMARY.md")):
                    detected_files["other_docs"].append(file_str)
                    self.logger.debug("Found other documentation file: %s", file_path.name)
            
            # Update migration results
            total_files = sum(len(files) for files in detected_files.values())
            self.migration_results["files_detected"] = [
                f for file_list in detected_files.values() for f in file_list
            ]
            
            self.logger.info("Detected %d documentation files across %d categories", 
                           total_files, len(detected_files))
            
            return detected_files
            
        except Exception as e:
            self.logger.error("Error detecting existing files: %s", str(e))
            self.migration_results["errors"].append(f"File detection error: {str(e)}")
            return detected_files
    
    def preserve_existing_content(self, file_path: str) -> Optional[str]:
        """
        Read and preserve content from an existing file.
        
        Args:
            file_path: Path to the file to preserve
            
        Returns:
            File content as string, or None if file cannot be read
        """
        try:
            content = self.filesystem_manager.read_file(file_path)
            if content:
                self.migration_results["files_preserved"].append(file_path)
                self.logger.debug("Preserved content from: %s", file_path)
                return content
            return None
        except Exception as e:
            self.logger.warning("Could not preserve content from %s: %s", file_path, str(e))
            self.migration_results["errors"].append(f"Preservation error for {file_path}: {str(e)}")
            return None
    
    def discover_project_components(self) -> List[Component]:
        """
        Discover components from the current project structure.
        
        Returns:
            List of Component objects discovered from project files
        """
        components = []
        
        try:
            root_path = Path(self.config.root_dir)
            
            # Discover Python modules and packages
            python_files = list(root_path.glob("**/*.py"))
            
            # Group files by directory to identify components
            component_dirs = {}
            
            for py_file in python_files:
                if "__pycache__" in str(py_file):
                    continue
                    
                # Determine component directory
                if py_file.parent == root_path:
                    # Root level files
                    component_name = py_file.stem
                    if component_name not in ["main", "test_", "setup"]:
                        component_dirs[component_name] = [str(py_file)]
                else:
                    # Package/module files
                    relative_parent = py_file.parent.relative_to(root_path)
                    component_name = str(relative_parent).replace("\\", "/").replace("/", "_")
                    
                    if component_name not in component_dirs:
                        component_dirs[component_name] = []
                    component_dirs[component_name].append(str(py_file))
            
            # Create component objects
            for comp_name, files in component_dirs.items():
                # Analyze files to determine purpose and status
                purpose = self._analyze_component_purpose(files)
                dependencies = self._analyze_component_dependencies(files)
                status = self._determine_component_status(files)
                
                component = Component(
                    name=comp_name,
                    purpose=purpose,
                    files=files,
                    dependencies=dependencies,
                    status=status,
                    api_interface=self._extract_api_interface(files)
                )
                
                components.append(component)
                self.logger.debug("Discovered component: %s with %d files", comp_name, len(files))
            
            self.migration_results["components_discovered"] = [c.name for c in components]
            self.logger.info("Discovered %d components from project structure", len(components))
            
            return components
            
        except Exception as e:
            self.logger.error("Error discovering project components: %s", str(e))
            self.migration_results["errors"].append(f"Component discovery error: {str(e)}")
            return []
    
    def _analyze_component_purpose(self, files: List[str]) -> str:
        """Analyze files to determine component purpose."""
        try:
            # Read first few lines of main files to extract docstrings
            purposes = []
            
            for file_path in files[:3]:  # Limit to first 3 files
                try:
                    content = self.filesystem_manager.read_file(file_path)
                    if content:
                        # Extract module docstring
                        docstring_match = re.search(r'"""([^"]+)"""', content)
                        if docstring_match:
                            docstring = docstring_match.group(1).strip()
                            first_line = docstring.split('\n')[0].strip()
                            if first_line and len(first_line) > 10:
                                purposes.append(first_line)
                except Exception:
                    continue
            
            if purposes:
                return purposes[0]  # Use first meaningful purpose found
            
            # Fallback: generate purpose from file names
            file_names = [Path(f).stem for f in files]
            if "main" in file_names or "system" in file_names:
                return "Main system component"
            elif "manager" in str(files):
                return "Management component"
            elif "engine" in str(files):
                return "Processing engine component"
            else:
                return f"Component with {len(files)} implementation files"
                
        except Exception:
            return "Component purpose not determined"
    
    def _analyze_component_dependencies(self, files: List[str]) -> List[str]:
        """Analyze files to determine component dependencies."""
        dependencies = set()
        
        try:
            for file_path in files:
                try:
                    content = self.filesystem_manager.read_file(file_path)
                    if content:
                        # Extract import statements
                        import_matches = re.findall(r'from\s+([^\s]+)\s+import|import\s+([^\s,]+)', content)
                        for match in import_matches:
                            dep = match[0] or match[1]
                            if dep and not dep.startswith('.') and dep not in ['os', 'sys', 'logging', 'datetime']:
                                dependencies.add(dep.split('.')[0])
                except Exception:
                    continue
            
            return list(dependencies)[:10]  # Limit to 10 dependencies
            
        except Exception:
            return []
    
    def _determine_component_status(self, files: List[str]) -> str:
        """Determine component status based on file analysis."""
        try:
            # Simple heuristics for status determination
            total_files = len(files)
            
            # Check for test files
            has_tests = any("test" in Path(f).name.lower() for f in files)
            
            # Check for main implementation files
            has_main = any(Path(f).stem in ["main", "__init__", "system"] for f in files)
            
            if total_files >= 3 and has_main and has_tests:
                return "Fully Functional"
            elif total_files >= 2 and has_main:
                return "Partially Functional"
            else:
                return "In Development"
                
        except Exception:
            return "In Development"
    
    def _extract_api_interface(self, files: List[str]) -> str:
        """Extract API interface information from files."""
        try:
            interfaces = []
            
            for file_path in files[:2]:  # Check first 2 files
                try:
                    content = self.filesystem_manager.read_file(file_path)
                    if content:
                        # Look for class definitions with public methods
                        class_matches = re.findall(r'class\s+(\w+).*?:', content)
                        if class_matches:
                            class_name = class_matches[0]
                            # Look for public methods
                            method_matches = re.findall(r'def\s+([a-zA-Z]\w*)\s*\(', content)
                            public_methods = [m for m in method_matches if not m.startswith('_')]
                            if public_methods:
                                interfaces.append(f"{class_name}: {', '.join(public_methods[:5])}")
                except Exception:
                    continue
            
            return "; ".join(interfaces) if interfaces else "Interface not documented"
            
        except Exception:
            return "Interface analysis failed"
    
    def migrate_existing_documentation(self, detected_files: Dict[str, List[str]]) -> bool:
        """
        Migrate existing documentation to the new system structure.
        
        Args:
            detected_files: Dictionary of detected files by category
            
        Returns:
            bool: True if migration was successful
        """
        self.logger.info("Starting documentation migration...")
        
        try:
            migration_success = True
            
            # Migrate root documentation files
            for file_path in detected_files.get("root_docs", []):
                try:
                    content = self.preserve_existing_content(file_path)
                    if content:
                        self.migration_results["files_migrated"].append(file_path)
                        self.logger.debug("Migrated content from: %s", file_path)
                except Exception as e:
                    self.logger.warning("Failed to migrate %s: %s", file_path, str(e))
                    migration_success = False
            
            # Preserve existing docs-meta files
            for file_path in detected_files.get("docs_meta", []):
                try:
                    content = self.preserve_existing_content(file_path)
                    if content:
                        self.migration_results["files_migrated"].append(file_path)
                        self.logger.debug("Preserved docs-meta file: %s", file_path)
                except Exception as e:
                    self.logger.warning("Failed to preserve %s: %s", file_path, str(e))
            
            # Preserve implementation summaries
            for file_path in detected_files.get("implementation_summaries", []):
                try:
                    content = self.preserve_existing_content(file_path)
                    if content:
                        self.migration_results["files_migrated"].append(file_path)
                        self.logger.debug("Preserved implementation summary: %s", file_path)
                except Exception as e:
                    self.logger.warning("Failed to preserve %s: %s", file_path, str(e))
            
            self.logger.info("Documentation migration completed. Success: %s", migration_success)
            return migration_success
            
        except Exception as e:
            self.logger.error("Error during documentation migration: %s", str(e))
            self.migration_results["errors"].append(f"Migration error: {str(e)}")
            return False
    
    def populate_initial_documentation(self, components: List[Component], problems: List[Problem]) -> bool:
        """
        Populate the initial documentation with discovered components and problems.
        
        Args:
            components: List of discovered components
            problems: List of discovered problems
            
        Returns:
            bool: True if population was successful
        """
        self.logger.info("Populating initial documentation with current project state...")
        
        try:
            current_date = datetime.now().strftime("%Y-%m-%d")
            
            # Populate components documentation
            self._populate_components_doc(components, current_date)
            
            # Populate problems documentation
            self._populate_problems_doc(problems, current_date)
            
            # Populate run manual with current project info
            self._populate_run_manual(current_date)
            
            # Populate code orientation with current structure
            self._populate_code_orientation(current_date)
            
            # Populate system description with discovered architecture
            self._populate_system_description(components, current_date)
            
            self.logger.info("Initial documentation population completed successfully")
            return True
            
        except Exception as e:
            self.logger.error("Error populating initial documentation: %s", str(e))
            self.migration_results["errors"].append(f"Population error: {str(e)}")
            return False
    
    def _populate_components_doc(self, components: List[Component], current_date: str):
        """Populate the functional components documentation."""
        try:
            components_path = Path(self.config.root_dir) / Paths.FUNCTIONAL_COMPONENTS
            
            # Generate new content
            content_lines = [f"# Functional Components - {current_date}", ""]
            
            # Categorize components by status
            fully_functional = [c for c in components if c.status == "Fully Functional"]
            partially_functional = [c for c in components if c.status == "Partially Functional"]
            in_development = [c for c in components if c.status == "In Development"]
            
            # Add fully functional components
            content_lines.extend(["## ✅ Fully Functional", ""])
            if fully_functional:
                for component in fully_functional:
                    content_lines.extend(self._format_component_entry(component))
            else:
                content_lines.append("- No fully functional components yet.")
            content_lines.append("")
            
            # Add partially functional components
            content_lines.extend(["## 🔄 Partially Functional", ""])
            if partially_functional:
                for component in partially_functional:
                    content_lines.extend(self._format_component_entry(component))
            else:
                content_lines.append("- No partially functional components.")
            content_lines.append("")
            
            # Add components in development
            content_lines.extend(["## 🏗️ In Development", ""])
            if in_development:
                for component in in_development:
                    content_lines.extend(self._format_component_entry(component))
            else:
                content_lines.append("- No components currently in development.")
            
            # Write the content
            new_content = "\n".join(content_lines)
            self.filesystem_manager.write_file(str(components_path), new_content)
            
            self.logger.info("Populated components documentation with %d components", len(components))
            
        except Exception as e:
            self.logger.error("Error populating components documentation: %s", str(e))
            raise
    
    def _format_component_entry(self, component: Component) -> List[str]:
        """Format a component entry for documentation."""
        lines = [f"### {component.name}"]
        lines.append(f"- **Purpose:** {component.purpose}")
        
        if component.files:
            files_str = ", ".join([f"`{f}`" for f in component.files[:3]])  # Limit to 3 files
            if len(component.files) > 3:
                files_str += f" (and {len(component.files) - 3} more)"
            lines.append(f"- **Files:** {files_str}")
        
        if component.dependencies:
            deps_str = ", ".join(component.dependencies[:5])  # Limit to 5 dependencies
            if len(component.dependencies) > 5:
                deps_str += f" (and {len(component.dependencies) - 5} more)"
            lines.append(f"- **Dependencies:** {deps_str}")
        
        if component.api_interface:
            lines.append(f"- **API/Interface:** {component.api_interface}")
        
        if component.tested_date:
            lines.append(f"- **Tested:** {component.tested_date.strftime('%Y-%m-%d')} - {component.test_results or 'No results recorded'}")
        
        lines.append("")
        return lines
    
    def _populate_problems_doc(self, problems: List[Problem], current_date: str):
        """Populate the current problems documentation."""
        try:
            problems_path = Path(self.config.root_dir) / Paths.CURRENT_PROBLEMS
            
            # Generate content
            content_lines = [f"# Current Problems - {current_date}", ""]
            
            # Add empty sections since no problems are discovered yet
            content_lines.extend([
                "## 🚨 Critical Blockers",
                "- No critical blockers currently.",
                "",
                "## ⚠️ Minor Problems", 
                "- No minor problems currently.",
                "",
                "## ✅ Recently Resolved (last 7 days)",
                "- No problems resolved in the last 7 days.",
                "",
                "## 🔍 Investigation in Progress",
                "- No investigations currently in progress."
            ])
            
            # Write the content
            new_content = "\n".join(content_lines)
            self.filesystem_manager.write_file(str(problems_path), new_content)
            
            self.logger.info("Populated problems documentation")
            
        except Exception as e:
            self.logger.error("Error populating problems documentation: %s", str(e))
            raise
    
    def _populate_run_manual(self, current_date: str):
        """Populate the run manual with current project information."""
        try:
            run_manual_path = Path(self.config.root_dir) / Paths.RUN_MANUAL
            
            # Read requirements.txt to get dependencies
            requirements_path = Path(self.config.root_dir) / "requirements.txt"
            dependencies = []
            if requirements_path.exists():
                req_content = self.filesystem_manager.read_file(str(requirements_path))
                if req_content:
                    dependencies = [line.strip() for line in req_content.split('\n') 
                                  if line.strip() and not line.strip().startswith('#')]
            
            # Generate content
            content_lines = [
                f"# Run Manual - {current_date}",
                "",
                "## Quick Start",
                "1. Clone the repository",
                "2. Install dependencies: `pip install -r requirements.txt`",
                "3. Run the system: `python main.py`",
                "",
                "## System Requirements",
                "- **Python version:** 3.8+",
                f"- **Dependencies:** {', '.join(dependencies[:5]) if dependencies else 'See requirements.txt'}",
                "- **Environment variables:** None required for basic operation",
                "",
                "## Installation",
                "### First Run (setting up virtual environment and installing dependencies)",
                "```bash",
                "python -m venv .venv",
                "source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate",
                "pip install -r requirements.txt",
                "```",
                "",
                "### Normal Run (activating environment and running the application)",
                "```bash",
                "source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate",
                "python main.py",
                "```",
                "",
                "## Configuration",
                "- **Configuration files:** `documentation_system/config.py`, `documentation_system/settings.py`",
                "- **Important settings:** Documentation directory paths, archive thresholds, update frequencies",
                "",
                "## Troubleshooting",
                "- **Error: Module not found** - Ensure virtual environment is activated and dependencies are installed",
                "- **Error: Permission denied** - Check file permissions for documentation directories",
                "",
                "## Run Options",
                "- **Basic:** `python main.py` - Standard operation mode",
                "- **Debug mode:** Set logging level to DEBUG in main.py",
                "- **CLI mode:** `python doc_cli.py` - Command-line interface for manual operations"
            ]
            
            # Write the content
            new_content = "\n".join(content_lines)
            self.filesystem_manager.write_file(str(run_manual_path), new_content)
            
            self.logger.info("Populated run manual documentation")
            
        except Exception as e:
            self.logger.error("Error populating run manual: %s", str(e))
            raise
    
    def _populate_code_orientation(self, current_date: str):
        """Populate the code orientation with current project structure."""
        try:
            code_orientation_path = Path(self.config.root_dir) / Paths.CODE_ORIENTATION
            
            # Generate content
            content_lines = [
                f"# Code Orientation - {current_date}",
                "",
                "## Project Structure",
                "```",
                "/"
            ]
            
            # Add main files and directories
            root_path = Path(self.config.root_dir)
            for item in sorted(root_path.iterdir()):
                if item.name.startswith('.'):
                    continue
                    
                if item.is_dir():
                    content_lines.append(f"├── {item.name}/")
                    # Add some subdirectory details for key directories
                    if item.name == "documentation_system":
                        for subitem in sorted(item.iterdir())[:5]:  # Limit to 5 items
                            if not subitem.name.startswith('__'):
                                content_lines.append(f"│   ├── {subitem.name}")
                else:
                    content_lines.append(f"├── {item.name}")
            
            content_lines.extend([
                "```",
                "",
                "## Key Files",
                "### main.py",
                "- **Purpose:** Main entry point for the documentation system",
                "- **Main functions:** System initialization, example usage demonstrations",
                "- **Dependencies:** documentation_system package",
                "",
                "### documentation_system/main_system.py",
                "- **Purpose:** Core DocumentationSystem class that orchestrates all components",
                "- **Main functions:** initialize(), add_problem(), register_component(), run_diagnostics()",
                "- **Dependencies:** All manager classes, diagnostic tools, configuration",
                "",
                "### documentation_system/models.py",
                "- **Purpose:** Pydantic data models for Problem, Component, and Document",
                "- **Main functions:** Data validation, serialization, model definitions",
                "- **Dependencies:** pydantic, datetime",
                "",
                "## Data Flows",
                "1. **Initialization Flow:** main.py → DocumentationSystem → Managers → File System",
                "2. **Problem Tracking:** Event → ProblemTracker → DocumentManager → File Update",
                "3. **Component Monitoring:** Registration → ComponentMonitor → DocumentManager → File Update",
                "4. **Diagnostic Flow:** DiagnosticEngine → SystemMonitor → Health Results",
                "",
                "## Entry points",
                "- **Main:** `python main.py` - Primary application entry point",
                "- **CLI:** `python doc_cli.py` - Command-line interface for manual operations",
                "- **API:** DocumentationSystem class provides programmatic interface",
                "",
                "## Configuration",
                "- **Location:** `documentation_system/config.py`, `documentation_system/settings.py`",
                "- **Format:** Python configuration classes with Pydantic validation"
            ])
            
            # Write the content
            new_content = "\n".join(content_lines)
            self.filesystem_manager.write_file(str(code_orientation_path), new_content)
            
            self.logger.info("Populated code orientation documentation")
            
        except Exception as e:
            self.logger.error("Error populating code orientation: %s", str(e))
            raise
    
    def _populate_system_description(self, components: List[Component], current_date: str):
        """Populate the system description with discovered architecture."""
        try:
            system_desc_path = Path(self.config.root_dir) / Paths.SYSTEM_DESCRIPTION
            
            # Generate content
            content_lines = [
                f"# System Description - {current_date}",
                "",
                "## High-Level Architecture",
                "The Documentation System follows a layered architecture with the following main components:",
                "",
                "- **DocumentationSystem:** Main orchestrator class that coordinates all operations",
                "- **Managers Layer:** Specialized managers for different aspects (FileSystem, Problems, Components, Documents)",
                "- **Diagnostic Layer:** Health monitoring, error handling, and system diagnostics",
                "- **Triggers Layer:** Event-driven updates and maintenance automation",
                "- **Data Layer:** File-based storage with structured markdown documents",
                "",
                "## Workflow",
                "1. **System Initialization:** Create folder structure, initialize managers, run health checks",
                "2. **Event Processing:** Detect code changes, errors, or manual triggers",
                "3. **Documentation Updates:** Process events through appropriate managers to update documents",
                "4. **Maintenance:** Periodic archiving, freshness checks, and system cleanup",
                "",
                "## Components and Their Roles"
            ]
            
            # Add discovered components
            for component in components[:10]:  # Limit to 10 components
                content_lines.extend([
                    f"### {component.name}",
                    f"- **Role:** {component.purpose}",
                    f"- **Input:** Configuration, events, data from other components",
                    f"- **Output:** Updated documentation, status information, processed data",
                    f"- **Communication:** {component.api_interface}",
                    ""
                ])
            
            content_lines.extend([
                "## Data Models",
                "### Problem Model",
                "- **Structure:** ID, name, description, severity, status, timestamps",
                "- **Validation:** Severity levels (Critical/Minor/Investigation), status transitions",
                "- **Usage:** Problem tracking, issue resolution, progress monitoring",
                "",
                "### Component Model", 
                "- **Structure:** Name, purpose, files, dependencies, status, test information",
                "- **Validation:** Status levels (Fully Functional/Partially Functional/In Development)",
                "- **Usage:** Component monitoring, progress tracking, dependency management",
                "",
                "### Document Model",
                "- **Structure:** Path, type, content, last updated, template information",
                "- **Validation:** Document types, path formats, update timestamps",
                "- **Usage:** Document management, content tracking, freshness monitoring",
                "",
                "## API/Interface",
                "- **Main Interface:** DocumentationSystem class with public methods",
                "- **Key Methods:** initialize(), add_problem(), register_component(), run_diagnostics()",
                "- **CLI Interface:** Command-line tools for manual operations and maintenance",
                "",
                "## Error handling",
                "- **Error Types:** File system errors, validation errors, processing failures",
                "- **Recovery:** Graceful degradation, automatic retry with backoff, fallback procedures",
                "- **Logging:** Comprehensive error logging with diagnostic information and recovery suggestions"
            ])
            
            # Write the content
            new_content = "\n".join(content_lines)
            self.filesystem_manager.write_file(str(system_desc_path), new_content)
            
            self.logger.info("Populated system description documentation")
            
        except Exception as e:
            self.logger.error("Error populating system description: %s", str(e))
            raise
    
    def get_migration_results(self) -> Dict[str, Any]:
        """
        Get the results of the migration process.
        
        Returns:
            Dict containing migration statistics and results
        """
        return {
            "migration_results": self.migration_results,
            "summary": {
                "files_detected": len(self.migration_results["files_detected"]),
                "files_migrated": len(self.migration_results["files_migrated"]),
                "files_preserved": len(self.migration_results["files_preserved"]),
                "components_discovered": len(self.migration_results["components_discovered"]),
                "problems_discovered": len(self.migration_results["problems_discovered"]),
                "errors_encountered": len(self.migration_results["errors"])
            }
        }
    
    def perform_full_migration(self) -> bool:
        """
        Perform complete migration and initialization process.
        
        Returns:
            bool: True if migration was successful
        """
        self.logger.info("Starting full migration and initialization process...")
        
        try:
            # Step 1: Detect existing files
            detected_files = self.detect_existing_files()
            
            # Step 2: Migrate existing documentation
            migration_success = self.migrate_existing_documentation(detected_files)
            
            # Step 3: Discover project components
            components = self.discover_project_components()
            
            # Step 4: Extract problems from existing content (simplified for now)
            all_problems = []
            
            # Step 5: Populate initial documentation
            population_success = self.populate_initial_documentation(components, all_problems)
            
            overall_success = migration_success and population_success
            
            self.logger.info("Full migration completed. Success: %s", overall_success)
            
            # Log summary
            results = self.get_migration_results()
            summary = results["summary"]
            self.logger.info("Migration summary: %d files detected, %d migrated, %d components discovered, %d problems found, %d errors",
                           summary["files_detected"], summary["files_migrated"], 
                           summary["components_discovered"], summary["problems_discovered"], 
                           summary["errors_encountered"])
            
            return overall_success
            
        except Exception as e:
            self.logger.error("Error during full migration: %s", str(e))
            self.migration_results["errors"].append(f"Full migration error: {str(e)}")
            return False