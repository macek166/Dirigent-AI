"""
Core data models for the Documentation System

This module defines the Pydantic models for Problem, Component, and Document
classes that represent the core data structures used throughout the system.
"""

from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, validator


class Problem(BaseModel):
    """
    Model representing a problem or issue in the system.
    
    Tracks problems from discovery through resolution, including severity
    categorization and solution tracking.
    """
    id: str = Field(..., description="Unique identifier for the problem")
    name: str = Field(..., description="Brief name/title of the problem")
    description: str = Field(..., description="Detailed description of the problem")
    severity: Literal["Critical", "Minor", "Investigation"] = Field(
        ..., description="Severity level of the problem"
    )
    discovered: datetime = Field(
        default_factory=datetime.now, 
        description="Date and time when problem was discovered"
    )
    impact: str = Field(..., description="Description of what the problem affects")
    attempted_solutions: List[str] = Field(
        default_factory=list, 
        description="List of solutions that have been attempted"
    )
    status: Literal["Active", "Resolved", "Investigating"] = Field(
        default="Active", 
        description="Current status of the problem"
    )
    resolved_date: Optional[datetime] = Field(
        None, 
        description="Date when problem was resolved"
    )
    solution: Optional[str] = Field(
        None, 
        description="Description of the final solution"
    )

    @validator('resolved_date')
    def validate_resolved_date(cls, v, values):
        """Ensure resolved_date is set when status is Resolved"""
        if values.get('status') == 'Resolved' and v is None:
            return datetime.now()
        return v

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class Component(BaseModel):
    """
    Model representing a functional component of the system.
    
    Tracks component status, dependencies, testing information, and progress.
    """
    name: str = Field(..., description="Name of the component")
    purpose: str = Field(..., description="Description of component's purpose")
    files: List[str] = Field(
        default_factory=list, 
        description="List of files that implement this component"
    )
    dependencies: List[str] = Field(
        default_factory=list, 
        description="List of dependencies (internal/external)"
    )
    api_interface: str = Field(
        default="", 
        description="Description of the component's API/interface"
    )
    status: Literal["Fully Functional", "Partially Functional", "In Development"] = Field(
        default="In Development", 
        description="Current functional status"
    )
    tested_date: Optional[datetime] = Field(
        None, 
        description="Date when component was last tested"
    )
    test_results: Optional[str] = Field(
        None, 
        description="Results of the last test run"
    )
    progress_percentage: Optional[int] = Field(
        None, 
        ge=0, 
        le=100, 
        description="Completion percentage for components in development"
    )
    eta: Optional[datetime] = Field(
        None, 
        description="Estimated completion date"
    )

    @validator('progress_percentage')
    def validate_progress(cls, v, values):
        """Set progress to 100% for fully functional components"""
        if values.get('status') == 'Fully Functional' and v is None:
            return 100
        return v

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class Document(BaseModel):
    """
    Model representing a documentation file in the system.
    
    Tracks document metadata, content, and update information.
    """
    path: str = Field(..., description="File path relative to project root")
    type: Literal[
        "problems", 
        "components", 
        "run_manual", 
        "code_orientation", 
        "system_description"
    ] = Field(..., description="Type of document")
    last_updated: datetime = Field(
        default_factory=datetime.now, 
        description="Date and time of last update"
    )
    content: str = Field(default="", description="Document content")
    template_used: Optional[str] = Field(
        None, 
        description="Template file used to generate this document"
    )

    @validator('path')
    def validate_path(cls, v):
        """Ensure path is relative and uses forward slashes"""
        # Convert backslashes to forward slashes for consistency
        v = v.replace('\\', '/')
        # Remove leading slash if present to ensure relative path
        if v.startswith('/'):
            v = v[1:]
        return v

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }