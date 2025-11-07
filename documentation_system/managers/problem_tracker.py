"""
Problem Tracker for the Documentation System

This module provides the ProblemTracker class that manages the lifecycle of
problems from discovery through resolution, including categorization and
section management.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from pathlib import Path
import uuid

from ..models import Problem
from .filesystem_manager import FileSystemManager


class ProblemTracker:
    """
    Manages problem lifecycle and categorization for the documentation system.
    
    Handles adding, updating, resolving, and categorizing problems, as well as
    moving problems between different sections based on their status and severity.
    """
    
    def __init__(self, filesystem_manager: FileSystemManager):
        """
        Initialize the ProblemTracker.
        
        Args:
            filesystem_manager: FileSystemManager instance for file operations
        """
        self.fs_manager = filesystem_manager
        self.problems_file = "docs-meta/01_current_problems.md"
        self._problems_cache: Dict[str, Problem] = {}
        self._load_problems()
    
    def add_problem(self, name: str, description: str, severity: str, 
                   impact: str, attempted_solutions: Optional[List[str]] = None) -> Problem:
        """
        Add a new problem to the tracking system.
        
        Args:
            name: Brief name/title of the problem
            description: Detailed description of the problem
            severity: Severity level ("Critical", "Minor", "Investigation")
            impact: Description of what the problem affects
            attempted_solutions: List of solutions that have been attempted
            
        Returns:
            Problem: The created problem instance
            
        Raises:
            ValueError: If severity is not valid
        """
        if severity not in ["Critical", "Minor", "Investigation"]:
            raise ValueError(f"Invalid severity: {severity}. Must be Critical, Minor, or Investigation")
        
        problem_id = str(uuid.uuid4())[:8]  # Short UUID for readability
        
        problem = Problem(
            id=problem_id,
            name=name,
            description=description,
            severity=severity,
            impact=impact,
            attempted_solutions=attempted_solutions or [],
            status="Active",
            discovered=datetime.now()
        )
        
        self._problems_cache[problem_id] = problem
        self._update_problems_file()
        
        return problem
    
    def update_problem(self, problem_id: str, **kwargs) -> Optional[Problem]:
        """
        Update an existing problem with new information.
        
        Args:
            problem_id: ID of the problem to update
            **kwargs: Fields to update (name, description, severity, impact, etc.)
            
        Returns:
            Problem: Updated problem instance or None if not found
        """
        if problem_id not in self._problems_cache:
            return None
        
        problem = self._problems_cache[problem_id]
        
        # Update fields that are provided
        for field, value in kwargs.items():
            if hasattr(problem, field):
                setattr(problem, field, value)
        
        # Validate severity if updated
        if 'severity' in kwargs and kwargs['severity'] not in ["Critical", "Minor", "Investigation"]:
            raise ValueError(f"Invalid severity: {kwargs['severity']}")
        
        self._update_problems_file()
        return problem
    
    def resolve_problem(self, problem_id: str, solution: str) -> Optional[Problem]:
        """
        Mark a problem as resolved with the provided solution.
        
        Args:
            problem_id: ID of the problem to resolve
            solution: Description of the solution that resolved the problem
            
        Returns:
            Problem: Resolved problem instance or None if not found
        """
        if problem_id not in self._problems_cache:
            return None
        
        problem = self._problems_cache[problem_id]
        problem.status = "Resolved"
        problem.solution = solution
        problem.resolved_date = datetime.now()
        
        self._update_problems_file()
        return problem
    
    def categorize_problem(self, problem_id: str, new_severity: str) -> Optional[Problem]:
        """
        Change the severity category of a problem.
        
        Args:
            problem_id: ID of the problem to recategorize
            new_severity: New severity level ("Critical", "Minor", "Investigation")
            
        Returns:
            Problem: Updated problem instance or None if not found
            
        Raises:
            ValueError: If new_severity is not valid
        """
        if new_severity not in ["Critical", "Minor", "Investigation"]:
            raise ValueError(f"Invalid severity: {new_severity}")
        
        return self.update_problem(problem_id, severity=new_severity)
    
    def move_to_investigating(self, problem_id: str) -> Optional[Problem]:
        """
        Move a problem to the investigating status.
        
        Args:
            problem_id: ID of the problem to move
            
        Returns:
            Problem: Updated problem instance or None if not found
        """
        return self.update_problem(problem_id, status="Investigating")
    
    def get_problems_by_status(self, status: str) -> List[Problem]:
        """
        Get all problems with a specific status.
        
        Args:
            status: Status to filter by ("Active", "Resolved", "Investigating")
            
        Returns:
            List[Problem]: List of problems with the specified status
        """
        return [p for p in self._problems_cache.values() if p.status == status]
    
    def get_problems_by_severity(self, severity: str) -> List[Problem]:
        """
        Get all problems with a specific severity.
        
        Args:
            severity: Severity to filter by ("Critical", "Minor", "Investigation")
            
        Returns:
            List[Problem]: List of problems with the specified severity
        """
        return [p for p in self._problems_cache.values() if p.severity == severity]
    
    def get_recently_resolved(self, days: int = 7) -> List[Problem]:
        """
        Get problems resolved within the specified number of days.
        
        Args:
            days: Number of days to look back (default: 7)
            
        Returns:
            List[Problem]: List of recently resolved problems
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        return [
            p for p in self._problems_cache.values() 
            if p.status == "Resolved" and p.resolved_date and p.resolved_date >= cutoff_date
        ]
    
    def get_old_resolved_problems(self, days: int = 7) -> List[Problem]:
        """
        Get resolved problems older than the specified number of days.
        
        Args:
            days: Number of days threshold (default: 7)
            
        Returns:
            List[Problem]: List of old resolved problems ready for archiving
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        return [
            p for p in self._problems_cache.values() 
            if p.status == "Resolved" and p.resolved_date and p.resolved_date < cutoff_date
        ]
    
    def archive_old_problems(self, days: int = 7) -> List[Problem]:
        """
        Archive resolved problems older than the specified number of days.
        
        Args:
            days: Number of days threshold (default: 7)
            
        Returns:
            List[Problem]: List of archived problems
        """
        old_problems = self.get_old_resolved_problems(days)
        
        if not old_problems:
            return []
        
        # Remove from cache
        for problem in old_problems:
            if problem.id in self._problems_cache:
                del self._problems_cache[problem.id]
        
        # Update the problems file
        self._update_problems_file()
        
        # TODO: Move to archive folder (will be implemented in archive system)
        
        return old_problems
    
    def get_problem(self, problem_id: str) -> Optional[Problem]:
        """
        Get a specific problem by ID.
        
        Args:
            problem_id: ID of the problem to retrieve
            
        Returns:
            Problem: Problem instance or None if not found
        """
        return self._problems_cache.get(problem_id)
    
    def get_problem_by_name(self, name: str) -> Optional[Problem]:
        """
        Get a specific problem by name.
        
        Args:
            name: Name of the problem to retrieve
            
        Returns:
            Problem: Problem instance or None if not found
        """
        for problem in self._problems_cache.values():
            if problem.name == name:
                return problem
        return None
    
    def resolve_problem_by_name(self, name: str, solution: str) -> Optional[Problem]:
        """
        Resolve a problem by name.
        
        Args:
            name: Name of the problem to resolve
            solution: Description of the solution
            
        Returns:
            Problem: Resolved problem instance or None if not found
        """
        problem = self.get_problem_by_name(name)
        if problem:
            return self.resolve_problem(problem.id, solution)
        return None
    
    def get_all_problems(self) -> List[Problem]:
        """
        Get all problems in the system.
        
        Returns:
            List[Problem]: List of all problems
        """
        return list(self._problems_cache.values())
    
    def _load_problems(self):
        """Load problems from the problems file into cache."""
        # TODO: Implement loading from markdown file
        # For now, start with empty cache
        self._problems_cache = {}
    
    def _update_problems_file(self):
        """Update the problems markdown file with current problems."""
        content = self._generate_problems_markdown()
        
        # Ensure the docs-meta directory exists
        docs_meta_path = Path("docs-meta")
        if not docs_meta_path.exists():
            docs_meta_path.mkdir(parents=True, exist_ok=True)
        
        # Write the updated content
        self.fs_manager.write_file(self.problems_file, content)
    
    def _generate_problems_markdown(self) -> str:
        """
        Generate markdown content for the problems file.
        
        Returns:
            str: Formatted markdown content
        """
        now = datetime.now().strftime("%Y-%m-%d")
        
        content = f"""# Current Problems - {now}

## 🚨 Critical Blockers
"""
        
        # Add critical problems
        critical_problems = [p for p in self._problems_cache.values() 
                           if p.severity == "Critical" and p.status == "Active"]
        
        if not critical_problems:
            content += "- No critical blockers currently.\n"
        else:
            for problem in critical_problems:
                content += f"- [ ] {problem.name} - {problem.description}\n"
                content += f"  - **Discovered:** {problem.discovered.strftime('%Y-%m-%d %H:%M')}\n"
                content += f"  - **Impact:** {problem.impact}\n"
                if problem.attempted_solutions:
                    content += f"  - **Attempted Solutions:** {'; '.join(problem.attempted_solutions)}\n"
                content += "\n"
        
        content += "\n## ⚠️ Minor Problems\n"
        
        # Add minor problems
        minor_problems = [p for p in self._problems_cache.values() 
                         if p.severity == "Minor" and p.status == "Active"]
        
        if not minor_problems:
            content += "- No minor problems currently.\n"
        else:
            for problem in minor_problems:
                content += f"- [ ] {problem.name} - {problem.description}\n"
                content += f"  - **Priority:** Medium\n"
                if problem.attempted_solutions:
                    content += f"  - **Attempted Solutions:** {'; '.join(problem.attempted_solutions)}\n"
                content += "\n"
        
        content += "\n## ✅ Recently Resolved (last 7 days)\n"
        
        # Add recently resolved problems
        recent_resolved = self.get_recently_resolved(7)
        
        if not recent_resolved:
            content += "- No problems resolved in the last 7 days.\n"
        else:
            for problem in recent_resolved:
                content += f"- [x] {problem.name} - {problem.description}\n"
                if problem.resolved_date:
                    content += f"  - **Resolved:** {problem.resolved_date.strftime('%Y-%m-%d')}\n"
                if problem.solution:
                    content += f"  - **Solution:** {problem.solution}\n"
                content += "\n"
        
        content += "\n## 🔍 Investigation in Progress\n"
        
        # Add investigating problems
        investigating_problems = [p for p in self._problems_cache.values() 
                                if p.status == "Investigating"]
        
        if not investigating_problems:
            content += "- No investigations currently in progress.\n"
        else:
            for problem in investigating_problems:
                content += f"- [ ] {problem.name} - {problem.description}\n"
                content += f"  - **Status:** Investigation in progress\n"
                if problem.attempted_solutions:
                    content += f"  - **Investigation Notes:** {'; '.join(problem.attempted_solutions)}\n"
                content += "\n"
        
        return content