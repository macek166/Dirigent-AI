"""
Tool Registry System for Dirigent AI

Centralized management of CrewAI tools with validation and access methods.
"""

from typing import Dict, Any, List, Optional

# Import CrewAI tools with graceful fallback
try:
    from crewai_tools import SerperDevTool, WebsiteSearchTool, FileReadTool, FileWriterTool
    CREWAI_TOOLS_AVAILABLE = True
except ImportError as e:
    print(f"Warning: CrewAI tools not available: {e}")
    # Create placeholder classes for when CrewAI tools are not available
    class SerperDevTool:
        def __init__(self):
            raise ImportError("crewai_tools not installed. Run: pip install crewai-tools")
    
    class WebsiteSearchTool:
        def __init__(self):
            raise ImportError("crewai_tools not installed. Run: pip install crewai-tools")
    
    class FileReadTool:
        def __init__(self):
            raise ImportError("crewai_tools not installed. Run: pip install crewai-tools")
    
    class FileWriterTool:
        def __init__(self):
            raise ImportError("crewai_tools not installed. Run: pip install crewai-tools")
    
    CREWAI_TOOLS_AVAILABLE = False


class ToolRegistry:
    """Centralized tool registry for CrewAI tools with validation and access methods."""
    
    def __init__(self):
        """Initialize the tool registry with available CrewAI tools."""
        self._tools: Dict[str, Any] = {}
        self._initialize_default_tools()
    
    def _initialize_default_tools(self) -> None:
        """Initialize the registry with default CrewAI tools."""
        if not CREWAI_TOOLS_AVAILABLE:
            print("Warning: CrewAI tools not available. Install with: pip install crewai-tools")
            self._tools = {}
            return
        
        try:
            self._tools = {
                "web_search": SerperDevTool(),
                "website_scraper": WebsiteSearchTool(),
                "file_reader": FileReadTool(),
                "doc_writer": FileWriterTool(),
            }
            print(f"Successfully initialized {len(self._tools)} CrewAI tools")
        except Exception as e:
            # Handle cases where tools might not be available or configured
            print(f"Warning: Some tools could not be initialized: {e}")
            self._tools = {}
    
    def get_tool(self, tool_name: str) -> Optional[Any]:
        """
        Get a tool by name from the registry.
        
        Args:
            tool_name: Name of the tool to retrieve
            
        Returns:
            Tool instance if found, None otherwise
        """
        return self._tools.get(tool_name)
    
    def get_tools(self, tool_names: List[str]) -> List[Any]:
        """
        Get multiple tools by their names.
        
        Args:
            tool_names: List of tool names to retrieve
            
        Returns:
            List of tool instances (excludes None values for missing tools)
        """
        tools = []
        for name in tool_names:
            tool = self.get_tool(name)
            if tool is not None:
                tools.append(tool)
        return tools
    
    def validate_tools(self, tool_names: List[str]) -> Dict[str, bool]:
        """
        Validate that requested tools exist in the registry.
        
        Args:
            tool_names: List of tool names to validate
            
        Returns:
            Dictionary mapping tool names to their availability status
        """
        return {name: name in self._tools for name in tool_names}
    
    def list_available_tools(self) -> List[str]:
        """
        Get list of all available tool names.
        
        Returns:
            List of available tool names
        """
        return list(self._tools.keys())
    
    def add_tool(self, name: str, tool: Any) -> None:
        """
        Add a new tool to the registry.
        
        Args:
            name: Name for the tool
            tool: Tool instance to add
        """
        self._tools[name] = tool
    
    def remove_tool(self, name: str) -> bool:
        """
        Remove a tool from the registry.
        
        Args:
            name: Name of the tool to remove
            
        Returns:
            True if tool was removed, False if it didn't exist
        """
        if name in self._tools:
            del self._tools[name]
            return True
        return False


# Global tool registry instance
TOOL_REGISTRY = ToolRegistry()