# Requirements Document

## Introduction

Dirigent AI is a meta-tool that enables users to create complex AI orchestrations through natural language. The system consists of a Kiro "Dirigent" agent that analyzes user "vibes" (high-level goals) and dynamically generates complete YAML configurations for specialized CrewAI agent teams. A Python "Skeleton" application loads these configurations and executes them without requiring manual programming of individual agents.

## Glossary

- **Dirigent_Agent**: The main Kiro agent responsible for analyzing user vibes and generating YAML configurations
- **Skeleton_Runner**: The universal Python application that loads and executes generated YAML configurations
- **Vibe**: A high-level user goal or request expressed in natural language
- **Tool_Registry**: A dictionary mapping tool names to their CrewAI tool instances
- **Crew_Config**: The YAML configuration file that defines agents, tasks, and their relationships

## Requirements

### Requirement 1

**User Story:** As a user, I want to provide a natural language "vibe" describing my goal, so that the system can automatically create and execute a specialized AI agent team.

#### Acceptance Criteria

1. WHEN a user provides a vibe input, THE Skeleton_Runner SHALL load the vibe from a text file or CLI input
2. THE Skeleton_Runner SHALL call the Dirigent_Agent with the vibe prompt
3. THE Dirigent_Agent SHALL analyze the vibe and generate a valid YAML configuration
4. THE Skeleton_Runner SHALL parse the YAML and create CrewAI agents and tasks
5. THE Skeleton_Runner SHALL execute the generated crew using crew.kickoff()

### Requirement 2

**User Story:** As a system architect, I want the Dirigent_Agent to generate consistent YAML configurations, so that the Skeleton_Runner can reliably parse and execute them.

#### Acceptance Criteria

1. THE Dirigent_Agent SHALL output only valid YAML without additional text or explanations
2. THE Dirigent_Agent SHALL include required fields: role, goal, backstory for each agent
3. THE Dirigent_Agent SHALL assign appropriate tools from the Tool_Registry to agents
4. THE Dirigent_Agent SHALL create sequential tasks with description, expected_output, and agent_role
5. THE generated YAML SHALL be parseable by PyYAML library

### Requirement 3

**User Story:** As a developer, I want a universal Skeleton_Runner that works with any generated configuration, so that I don't need to modify code for different use cases.

#### Acceptance Criteria

1. THE Skeleton_Runner SHALL maintain a Tool_Registry of available CrewAI tools
2. THE Skeleton_Runner SHALL dynamically create Agent instances from YAML specifications
3. THE Skeleton_Runner SHALL dynamically create Task instances from YAML specifications
4. THE Skeleton_Runner SHALL correctly assign tools from Tool_Registry to agents based on YAML configuration
5. THE Skeleton_Runner SHALL remain unchanged regardless of the specific use case or vibe

### Requirement 4

**User Story:** As a user, I want to demonstrate system flexibility with different use cases, so that I can verify the same skeleton handles diverse scenarios.

#### Acceptance Criteria

1. THE system SHALL successfully process a gamebook creation vibe
2. THE system SHALL successfully process a real estate search vibe
3. THE generated crews SHALL produce appropriate outputs for their respective domains
4. THE Skeleton_Runner SHALL use the same codebase for both demonstrations
5. THE only difference between use cases SHALL be the input vibe and generated YAML configuration

### Requirement 5

**User Story:** As a system administrator, I want proper error handling and validation, so that the system fails gracefully with informative messages.

#### Acceptance Criteria

1. WHEN invalid YAML is generated, THE Skeleton_Runner SHALL provide clear error messages
2. WHEN a requested tool is not in Tool_Registry, THE system SHALL handle the error gracefully
3. WHEN the Dirigent_Agent is unreachable, THE Skeleton_Runner SHALL provide appropriate feedback
4. THE system SHALL validate YAML structure before attempting to create agents
5. THE system SHALL log all operations for debugging purposes