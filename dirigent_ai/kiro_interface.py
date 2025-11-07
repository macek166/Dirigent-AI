"""
Kiro Interface - Communication layer for Dirigent Agent integration

This module provides the communication interface with the Kiro Dirigent Agent,
including timeout handling, retry mechanisms, and error recovery.
"""

import asyncio
import logging
from typing import Any, Dict, List

from dirigent_ai.config import CONFIG


class KiroAgentError(Exception):
    """Custom exception for Kiro agent communication errors."""
    pass


class KiroInterface:
    """
    Interface for communicating with the Kiro Dirigent Agent.
    
    Handles vibe prompt transmission, YAML response reception,
    timeout management, and retry logic.
    """
    
    def __init__(self, 
                 timeout: int = 30,
                 max_retries: int = 3,
                 retry_delay: float = 1.0):
        """
        Initialize Kiro interface.
        
        Args:
            timeout: Maximum time to wait for agent response (seconds)
            max_retries: Maximum number of retry attempts
            retry_delay: Base delay between retries (seconds)
        """
        self.logger = logging.getLogger(__name__)
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        # Communication settings
        self.agent_endpoint = None  # Will be configured when available
        self.session_id = None
        
        self.logger.info("Kiro interface initialized with timeout=%d, max_retries=%d", 
                        timeout, max_retries)
    
    def _validate_vibe_prompt(self, vibe_prompt: str) -> None:
        """
        Validate vibe prompt before sending to agent.
        
        Args:
            vibe_prompt: The vibe content to validate
            
        Raises:
            ValueError: If vibe prompt is invalid
        """
        if not vibe_prompt or not vibe_prompt.strip():
            raise ValueError("Vibe prompt cannot be empty")
        
        if len(vibe_prompt) > CONFIG.yaml_max_size:
            raise ValueError(f"Vibe prompt too long: {len(vibe_prompt)} > {CONFIG.yaml_max_size}")
        
        self.logger.debug("Vibe prompt validation passed")
    
    def _validate_yaml_response(self, yaml_response: str) -> None:
        """
        Validate YAML response from agent.
        
        Args:
            yaml_response: The YAML content to validate
            
        Raises:
            KiroAgentError: If YAML response is invalid
        """
        if not yaml_response or not yaml_response.strip():
            raise KiroAgentError("Received empty YAML response from agent")
        
        # Basic YAML structure validation
        yaml_lines = yaml_response.strip().split('\n')
        if not any(line.strip().startswith('agents:') for line in yaml_lines):
            raise KiroAgentError("YAML response missing 'agents:' section")
        
        if not any(line.strip().startswith('tasks:') for line in yaml_lines):
            raise KiroAgentError("YAML response missing 'tasks:' section")
        
        self.logger.debug("YAML response validation passed")
    
    async def _send_vibe_to_agent(self, vibe_prompt: str) -> str:
        """
        Send vibe prompt to Kiro agent and receive YAML response.
        
        Args:
            vibe_prompt: Natural language vibe description
            
        Returns:
            YAML configuration string from agent
            
        Raises:
            KiroAgentError: If communication fails
        """
        self.logger.info("Sending vibe to Kiro Dirigent Agent")
        
        try:
            # TODO: Implement actual Kiro agent communication
            # This is a placeholder that simulates agent communication
            
            # Simulate network delay
            await asyncio.sleep(0.5)
            
            # For now, return a sample YAML based on vibe content
            sample_yaml = self._generate_sample_yaml(vibe_prompt)
            
            self.logger.info("Received YAML response from Dirigent Agent")
            return sample_yaml
            
        except asyncio.TimeoutError:
            raise KiroAgentError(f"Agent communication timed out after {self.timeout} seconds")
        except Exception as e:
            raise KiroAgentError(f"Failed to communicate with agent: {str(e)}")
    
    def _generate_sample_yaml(self, vibe_prompt: str) -> str:
        """
        Generate sample YAML configuration based on vibe content.
        
        This is a temporary implementation until actual Kiro agent integration.
        
        Args:
            vibe_prompt: The vibe content to analyze
            
        Returns:
            Sample YAML configuration
        """
        # Import here to avoid circular imports
        from dirigent_ai.tool_registry import TOOL_REGISTRY
        
        # Get available tools
        available_tools = TOOL_REGISTRY.list_available_tools()
        
        # Analyze vibe for keywords to determine appropriate configuration
        vibe_lower = vibe_prompt.lower()
        
        if 'gamebook' in vibe_lower or 'story' in vibe_lower or 'narrative' in vibe_lower:
            return self._get_gamebook_yaml(available_tools)
        elif 'real estate' in vibe_lower or 'property' in vibe_lower or 'house' in vibe_lower:
            return self._get_real_estate_yaml(available_tools)
        else:
            return self._get_generic_yaml(available_tools)
    
    def _get_gamebook_yaml(self, available_tools: List[str]) -> str:
        """Generate sample YAML for gamebook creation."""
        # Select appropriate tools based on availability
        research_tools = []
        writing_tools = []
        
        if 'web_search' in available_tools:
            research_tools.append('web_search')
        if 'website_scraper' in available_tools:
            research_tools.append('website_scraper')
        if 'file_reader' in available_tools:
            writing_tools.append('file_reader')
        if 'doc_writer' in available_tools:
            writing_tools.append('doc_writer')
        
        return f"""agents:
  - name: research_analyst
    role: Gamebook Research Specialist
    goal: Research existing gamebook formats and storytelling techniques
    backstory: You are an expert in interactive fiction and gamebook design with extensive knowledge of Choose Your Own Adventure books, Fighting Fantasy series, and modern interactive storytelling.
    tools: {research_tools}
    
  - name: story_creator
    role: Interactive Story Writer
    goal: Create engaging narrative content with branching storylines
    backstory: You are a creative writer specializing in interactive fiction, skilled at crafting compelling characters and multiple story paths that engage readers.
    tools: {writing_tools}
    
  - name: structure_designer
    role: Gamebook Structure Architect
    goal: Organize story content into proper gamebook format with numbered sections
    backstory: You are an expert at structuring interactive narratives, creating logical flow between story sections and managing complex branching paths.
    tools: {writing_tools}

tasks:
  - description: Research popular gamebook formats, storytelling techniques, and structural elements used in successful interactive fiction
    expected_output: A comprehensive research report covering gamebook design principles, popular formats, and best practices for interactive storytelling
    agent_name: research_analyst
    
  - description: Create an engaging gamebook story with multiple branching paths, interesting characters, and meaningful choices that affect the narrative outcome
    expected_output: A complete story manuscript with clearly marked decision points and multiple possible endings
    agent_name: story_creator
    dependencies: [research_analyst]
    
  - description: Structure the story content into proper gamebook format with numbered sections, clear navigation instructions, and logical flow between story segments
    expected_output: A fully formatted gamebook with numbered sections, choice options, and proper cross-references between story paths
    agent_name: structure_designer
    dependencies: [story_creator]"""
    
    def _get_real_estate_yaml(self, available_tools: List[str]) -> str:
        """Generate sample YAML for real estate search."""
        # Select appropriate tools based on availability
        research_tools = []
        analysis_tools = []
        writing_tools = []
        
        if 'web_search' in available_tools:
            research_tools.append('web_search')
            analysis_tools.append('web_search')
        if 'website_scraper' in available_tools:
            research_tools.append('website_scraper')
        if 'file_reader' in available_tools:
            analysis_tools.append('file_reader')
            writing_tools.append('file_reader')
        if 'doc_writer' in available_tools:
            writing_tools.append('doc_writer')
        
        return f"""agents:
  - name: market_researcher
    role: Real Estate Market Analyst
    goal: Research current real estate market conditions and property listings
    backstory: You are a real estate market expert with deep knowledge of property values, market trends, and location analysis.
    tools: {research_tools}
    
  - name: property_evaluator
    role: Property Assessment Specialist
    goal: Evaluate and analyze property listings based on specified criteria
    backstory: You are a property evaluation expert skilled at assessing real estate value, location benefits, and investment potential.
    tools: {analysis_tools}
    
  - name: report_generator
    role: Real Estate Report Writer
    goal: Compile property analysis into structured CSV format
    backstory: You are a data analyst specializing in real estate reporting, expert at organizing property information into clear, actionable formats.
    tools: {writing_tools}

tasks:
  - description: Search for current real estate listings in the specified area, gathering comprehensive property information including prices, features, and location details
    expected_output: A detailed list of available properties with complete information including address, price, square footage, bedrooms, bathrooms, and key features
    agent_name: market_researcher
    
  - description: Analyze each property listing against specified criteria, evaluating factors like value for money, location benefits, and investment potential
    expected_output: A comprehensive evaluation of each property with scores and recommendations based on the specified criteria
    agent_name: property_evaluator
    dependencies: [market_researcher]
    
  - description: Compile all property information and evaluations into a structured CSV file with clear columns and standardized data format
    expected_output: A well-formatted CSV file containing all property listings with evaluation scores, organized for easy analysis and comparison
    agent_name: report_generator
    dependencies: [property_evaluator]"""
    
    def _get_generic_yaml(self, available_tools: List[str]) -> str:
        """Generate generic YAML for general tasks."""
        # Select appropriate tools based on availability
        research_tools = []
        writing_tools = []
        
        if 'web_search' in available_tools:
            research_tools.append('web_search')
        if 'website_scraper' in available_tools:
            research_tools.append('website_scraper')
        if 'file_reader' in available_tools:
            research_tools.append('file_reader')
            writing_tools.append('file_reader')
        if 'doc_writer' in available_tools:
            writing_tools.append('doc_writer')
        
        return f"""agents:
  - name: research_agent
    role: Research Specialist
    goal: Gather and analyze relevant information for the given task
    backstory: You are a skilled researcher with expertise in finding, evaluating, and synthesizing information from various sources.
    tools: {research_tools}
    
  - name: content_creator
    role: Content Development Specialist
    goal: Create high-quality content based on research findings
    backstory: You are an experienced content creator skilled at transforming research into engaging, well-structured deliverables.
    tools: {writing_tools}

tasks:
  - description: Research the topic thoroughly, gathering relevant information and insights from reliable sources
    expected_output: A comprehensive research summary with key findings, insights, and relevant data points
    agent_name: research_agent
    
  - description: Create well-structured content based on the research findings, ensuring clarity and usefulness for the intended audience
    expected_output: A polished document or report that effectively communicates the research findings in an accessible format
    agent_name: content_creator
    dependencies: [research_agent]"""
    
    async def call_agent_with_retry(self, vibe_prompt: str) -> str:
        """
        Call Kiro agent with retry logic and timeout handling.
        
        Args:
            vibe_prompt: Natural language vibe description
            
        Returns:
            YAML configuration string from agent
            
        Raises:
            KiroAgentError: If all retry attempts fail
        """
        self._validate_vibe_prompt(vibe_prompt)
        
        last_error = None
        
        for attempt in range(self.max_retries + 1):
            try:
                self.logger.info("Attempt %d/%d to contact Kiro agent", 
                               attempt + 1, self.max_retries + 1)
                
                # Use asyncio.wait_for for timeout handling
                yaml_response = await asyncio.wait_for(
                    self._send_vibe_to_agent(vibe_prompt),
                    timeout=self.timeout
                )
                
                self._validate_yaml_response(yaml_response)
                
                self.logger.info("Successfully received valid YAML from Kiro agent")
                return yaml_response
                
            except (KiroAgentError, asyncio.TimeoutError) as e:
                last_error = e
                self.logger.warning("Attempt %d failed: %s", attempt + 1, str(e))
                
                if attempt < self.max_retries:
                    delay = self.retry_delay * (2 ** attempt)  # Exponential backoff
                    self.logger.info("Retrying in %.1f seconds...", delay)
                    await asyncio.sleep(delay)
                else:
                    break
        
        # All attempts failed
        error_msg = f"Failed to get response from Kiro agent after {self.max_retries + 1} attempts"
        if last_error:
            error_msg += f". Last error: {str(last_error)}"
        
        self.logger.error(error_msg)
        raise KiroAgentError(error_msg)
    
    def call_agent(self, vibe_prompt: str) -> str:
        """
        Synchronous wrapper for calling Kiro agent.
        
        Args:
            vibe_prompt: Natural language vibe description
            
        Returns:
            YAML configuration string from agent
            
        Raises:
            KiroAgentError: If communication fails
        """
        try:
            return asyncio.run(self.call_agent_with_retry(vibe_prompt))
        except KeyboardInterrupt:
            self.logger.info("Agent call interrupted by user")
            raise KiroAgentError("Agent call interrupted by user")
    
    def get_connection_status(self) -> Dict[str, Any]:
        """
        Get current connection status and configuration.
        
        Returns:
            Dictionary containing connection status information
        """
        return {
            'timeout': self.timeout,
            'max_retries': self.max_retries,
            'retry_delay': self.retry_delay,
            'agent_endpoint': self.agent_endpoint,
            'session_id': self.session_id,
            'status': 'placeholder_mode'  # Will change when real integration is implemented
        }


# Global Kiro interface instance
KIRO_INTERFACE = KiroInterface()