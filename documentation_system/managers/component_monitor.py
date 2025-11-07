"""
Component Monitor for the Documentation System

This module provides the ComponentMonitor class that manages component
registration, status tracking, and progress monitoring for system components.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from pathlib import Path

from ..models import Component
from .filesystem_manager import FileSystemManager


class ComponentMonitor:
    """
    Manages component registration, status tracking, and progress monitoring.
    
    Handles component lifecycle from registration through development to
    full functionality, including test result tracking and progress estimation.
    """
    
    def __init__(self, filesystem_manager: FileSystemManager):
        """
        Initialize the ComponentMonitor.
        
        Args:
            filesystem_manager: FileSystemManager instance for file operations
        """
        self.fs_manager = filesystem_manager
        self.components_file = "docs-meta/02_functional_components.md"
        self._components_cache: Dict[str, Component] = {}
        self._load_components()
    
    def register_component(self, name: str, purpose: str, files: Optional[List[str]] = None,
                          dependencies: Optional[List[str]] = None, 
                          api_interface: str = "") -> Component:
        """
        Register a new component in the system.
        
        Args:
            name: Name of the component
            purpose: Description of component's purpose
            files: List of files that implement this component
            dependencies: List of dependencies (internal/external)
            api_interface: Description of the component's API/interface
            
        Returns:
            Component: The created component instance
        """
        # Check if component already exists
        existing = self.get_component_by_name(name)
        if existing:
            raise ValueError(f"Component '{name}' already exists")
        
        component = Component(
            name=name,
            purpose=purpose,
            files=files or [],
            dependencies=dependencies or [],
            api_interface=api_interface,
            status="In Development"
        )
        
        self._components_cache[name] = component
        self._update_components_file()
        
        return component
    
    def update_component_status(self, name: str, status: str, 
                              test_results: Optional[str] = None) -> Optional[Component]:
        """
        Update the status of a component.
        
        Args:
            name: Name of the component to update
            status: New status ("Fully Functional", "Partially Functional", "In Development")
            test_results: Optional test results to record
            
        Returns:
            Component: Updated component instance or None if not found
            
        Raises:
            ValueError: If status is not valid
        """
        if status not in ["Fully Functional", "Partially Functional", "In Development"]:
            raise ValueError(f"Invalid status: {status}")
        
        if name not in self._components_cache:
            return None
        
        component = self._components_cache[name]
        component.status = status
        component.tested_date = datetime.now()
        
        if test_results:
            component.test_results = test_results
        
        # Set progress to 100% if fully functional
        if status == "Fully Functional":
            component.progress_percentage = 100
            component.eta = None  # No ETA needed for completed components
        
        self._update_components_file()
        return component
    
    def update_component_info(self, name: str, **kwargs) -> Optional[Component]:
        """
        Update component information with new data.
        
        Args:
            name: Name of the component to update
            **kwargs: Fields to update (purpose, files, dependencies, etc.)
            
        Returns:
            Component: Updated component instance or None if not found
        """
        if name not in self._components_cache:
            return None
        
        component = self._components_cache[name]
        
        # Update fields that are provided
        for field, value in kwargs.items():
            if hasattr(component, field):
                setattr(component, field, value)
        
        # Validate status if updated
        if 'status' in kwargs:
            valid_statuses = ["Fully Functional", "Partially Functional", "In Development"]
            if kwargs['status'] not in valid_statuses:
                raise ValueError(f"Invalid status: {kwargs['status']}")
        
        self._update_components_file()
        return component
    
    def update_test_results(self, name: str, test_results: str, 
                           passed: bool = True) -> Optional[Component]:
        """
        Update test results for a component.
        
        Args:
            name: Name of the component
            test_results: Description of test results
            passed: Whether tests passed (affects status)
            
        Returns:
            Component: Updated component instance or None if not found
        """
        component = self.update_component_info(
            name, 
            test_results=test_results,
            tested_date=datetime.now()
        )
        
        if component and passed and component.status == "In Development":
            # If tests pass and component was in development, mark as functional
            component.status = "Fully Functional"
            component.progress_percentage = 100
            self._update_components_file()
        
        return component
    
    def update_progress(self, name: str, progress_percentage: int, 
                       eta: Optional[datetime] = None) -> Optional[Component]:
        """
        Update progress tracking for a component in development.
        
        Args:
            name: Name of the component
            progress_percentage: Completion percentage (0-100)
            eta: Estimated completion date
            
        Returns:
            Component: Updated component instance or None if not found
            
        Raises:
            ValueError: If progress_percentage is not between 0 and 100
        """
        if not 0 <= progress_percentage <= 100:
            raise ValueError("Progress percentage must be between 0 and 100")
        
        component = self.update_component_info(
            name,
            progress_percentage=progress_percentage,
            eta=eta
        )
        
        # Auto-update status based on progress
        if component and progress_percentage == 100:
            component.status = "Fully Functional"
            component.eta = None
            self._update_components_file()
        
        return component
    
    def add_dependency(self, name: str, dependency: str) -> Optional[Component]:
        """
        Add a dependency to a component.
        
        Args:
            name: Name of the component
            dependency: Dependency to add
            
        Returns:
            Component: Updated component instance or None if not found
        """
        if name not in self._components_cache:
            return None
        
        component = self._components_cache[name]
        if dependency not in component.dependencies:
            component.dependencies.append(dependency)
            self._update_components_file()
        
        return component
    
    def add_file(self, name: str, file_path: str) -> Optional[Component]:
        """
        Add a file to a component's file list.
        
        Args:
            name: Name of the component
            file_path: Path to the file to add
            
        Returns:
            Component: Updated component instance or None if not found
        """
        if name not in self._components_cache:
            return None
        
        component = self._components_cache[name]
        if file_path not in component.files:
            component.files.append(file_path)
            self._update_components_file()
        
        return component
    
    def get_components_by_status(self, status: str) -> List[Component]:
        """
        Get all components with a specific status.
        
        Args:
            status: Status to filter by
            
        Returns:
            List[Component]: List of components with the specified status
        """
        return [c for c in self._components_cache.values() if c.status == status]
    
    def get_components_in_development(self) -> List[Component]:
        """
        Get all components currently in development.
        
        Returns:
            List[Component]: List of components in development
        """
        return self.get_components_by_status("In Development")
    
    def get_functional_components(self) -> List[Component]:
        """
        Get all fully functional components.
        
        Returns:
            List[Component]: List of fully functional components
        """
        return self.get_components_by_status("Fully Functional")
    
    def get_partially_functional_components(self) -> List[Component]:
        """
        Get all partially functional components.
        
        Returns:
            List[Component]: List of partially functional components
        """
        return self.get_components_by_status("Partially Functional")
    
    def get_components_needing_tests(self, days: int = 30) -> List[Component]:
        """
        Get components that haven't been tested recently.
        
        Args:
            days: Number of days to consider as "recent" (default: 30)
            
        Returns:
            List[Component]: List of components needing tests
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        return [
            c for c in self._components_cache.values()
            if not c.tested_date or c.tested_date < cutoff_date
        ]
    
    def get_overdue_components(self) -> List[Component]:
        """
        Get components that are past their estimated completion date.
        
        Returns:
            List[Component]: List of overdue components
        """
        now = datetime.now()
        return [
            c for c in self._components_cache.values()
            if c.eta and c.eta < now and c.status != "Fully Functional"
        ]
    
    def get_component_by_name(self, name: str) -> Optional[Component]:
        """
        Get a specific component by name.
        
        Args:
            name: Name of the component to retrieve
            
        Returns:
            Component: Component instance or None if not found
        """
        return self._components_cache.get(name)
    
    def get_all_components(self) -> List[Component]:
        """
        Get all components in the system.
        
        Returns:
            List[Component]: List of all components
        """
        return list(self._components_cache.values())
    
    def remove_component(self, name: str) -> bool:
        """
        Remove a component from the system.
        
        Args:
            name: Name of the component to remove
            
        Returns:
            bool: True if component was removed, False if not found
        """
        if name in self._components_cache:
            del self._components_cache[name]
            self._update_components_file()
            return True
        return False
    
    def _load_components(self):
        """Load components from the components file into cache."""
        # TODO: Implement loading from markdown file
        # For now, start with empty cache
        self._components_cache = {}
    
    def _update_components_file(self):
        """Update the components markdown file with current components."""
        content = self._generate_components_markdown()
        
        # Ensure the docs-meta directory exists
        docs_meta_path = Path("docs-meta")
        if not docs_meta_path.exists():
            docs_meta_path.mkdir(parents=True, exist_ok=True)
        
        # Write the updated content
        self.fs_manager.write_file(self.components_file, content)
    
    def _generate_components_markdown(self) -> str:
        """
        Generate markdown content for the components file.
        
        Returns:
            str: Formatted markdown content
        """
        now = datetime.now().strftime("%Y-%m-%d")
        
        content = f"""# Functional Components - {now}

## ✅ Fully Functional
"""
        
        # Add fully functional components
        functional_components = self.get_functional_components()
        
        if not functional_components:
            content += "- No fully functional components yet.\n"
        else:
            for component in functional_components:
                content += f"### {component.name}\n"
                content += f"- **Purpose:** {component.purpose}\n"
                if component.files:
                    content += f"- **Files:** {', '.join(component.files)}\n"
                if component.dependencies:
                    content += f"- **Dependencies:** {', '.join(component.dependencies)}\n"
                if component.api_interface:
                    content += f"- **API/Interface:** {component.api_interface}\n"
                if component.tested_date:
                    content += f"- **Tested:** {component.tested_date.strftime('%Y-%m-%d')}"
                    if component.test_results:
                        content += f" - {component.test_results}"
                    content += "\n"
                content += "\n"
        
        content += "\n## 🔄 Partially Functional\n"
        
        # Add partially functional components
        partial_components = self.get_partially_functional_components()
        
        if not partial_components:
            content += "- No partially functional components.\n"
        else:
            for component in partial_components:
                content += f"### {component.name}\n"
                content += f"- **What works:** {component.purpose}\n"
                if component.test_results:
                    content += f"- **What doesn't work:** {component.test_results}\n"
                content += f"- **TODO:** Complete implementation and testing\n"
                if component.progress_percentage:
                    content += f"- **Progress:** {component.progress_percentage}%\n"
                content += "\n"
        
        content += "\n## 🏗️ In Development\n"
        
        # Add components in development
        dev_components = self.get_components_in_development()
        
        if not dev_components:
            content += "- No components currently in development.\n"
        else:
            for component in dev_components:
                content += f"### {component.name}\n"
                if component.progress_percentage:
                    content += f"- **Progress:** {component.progress_percentage}% completion\n"
                if component.eta:
                    content += f"- **ETA:** {component.eta.strftime('%Y-%m-%d')}\n"
                content += f"- **Notes:** {component.purpose}\n"
                if component.files:
                    content += f"- **Files:** {', '.join(component.files)}\n"
                content += "\n"
        
        return content