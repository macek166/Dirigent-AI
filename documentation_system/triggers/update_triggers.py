"""
Update Triggers for the Documentation System

This module provides the UpdateTriggers class that handles automatic update
triggers and event handling for the documentation system. It processes
different types of events and manages an event queue for handling multiple
simultaneous updates.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable, Literal
from dataclasses import dataclass, field
from enum import Enum
import logging
from pathlib import Path

from ..models import Problem, Component
from ..managers.document_manager import DocumentManager
from ..managers.problem_tracker import ProblemTracker
from ..managers.component_monitor import ComponentMonitor
from .document_updaters import DocumentUpdaterManager, UpdateContext
from .archive_maintenance import MaintenanceSystem


class EventType(Enum):
    """Enumeration of event types that can trigger documentation updates."""
    CODE_SUCCESS = "code_success"
    ERROR_DETECTED = "error_detected"
    SCHEDULED_MAINTENANCE = "scheduled_maintenance"
    COMPONENT_UPDATED = "component_updated"
    PROBLEM_RESOLVED = "problem_resolved"
    NEW_IMPLEMENTATION = "new_implementation"
    CONFIGURATION_CHANGED = "configuration_changed"


@dataclass
class UpdateEvent:
    """
    Represents an event that triggers a documentation update.
    
    Attributes:
        event_type: Type of event that occurred
        timestamp: When the event occurred
        data: Event-specific data payload
        priority: Priority level (1=highest, 10=lowest)
        source: Source component or system that generated the event
        processed: Whether the event has been processed
        retry_count: Number of times processing has been attempted
        max_retries: Maximum number of retry attempts
    """
    event_type: EventType
    timestamp: datetime = field(default_factory=datetime.now)
    data: Dict[str, Any] = field(default_factory=dict)
    priority: int = 5
    source: str = "unknown"
    processed: bool = False
    retry_count: int = 0
    max_retries: int = 3
    
    def __lt__(self, other):
        """Enable priority queue ordering (lower priority number = higher priority)."""
        return self.priority < other.priority


class UpdateTriggers:
    """
    Handles automatic update triggers and event processing for the documentation system.
    
    This class manages an event queue system for handling multiple simultaneous updates,
    processes different types of events, and coordinates with the DocumentManager to
    update appropriate documentation files.
    """
    
    def __init__(self, document_manager: DocumentManager):
        """
        Initialize the UpdateTriggers system.
        
        Args:
            document_manager: DocumentManager instance for coordinating updates
        """
        self.document_manager = document_manager
        self.problem_tracker = document_manager.problem_tracker
        self.component_monitor = document_manager.component_monitor
        
        # Initialize document updater manager and maintenance system
        self.updater_manager = DocumentUpdaterManager(document_manager)
        self.maintenance_system = MaintenanceSystem(document_manager)
        
        # Event queue and processing
        self.event_queue: asyncio.PriorityQueue = asyncio.PriorityQueue()
        self.processing_active = False
        self.event_handlers: Dict[EventType, Callable] = {}
        self.failed_events: List[UpdateEvent] = []
        
        # Statistics and monitoring
        self.events_processed = 0
        self.events_failed = 0
        self.last_maintenance = datetime.now()
        
        # Configuration
        self.batch_size = 10  # Maximum events to process in one batch
        self.processing_interval = 1.0  # Seconds between processing cycles
        self.maintenance_interval = timedelta(hours=24)  # Daily maintenance
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Register default event handlers
        self._register_default_handlers()
    
    async def add_event(self, event: UpdateEvent) -> None:
        """
        Add an event to the processing queue.
        
        Args:
            event: UpdateEvent to be processed
        """
        await self.event_queue.put((event.priority, event.timestamp, event))
        self.logger.info(f"Added event: {event.event_type.value} from {event.source}")
    
    async def start_processing(self) -> None:
        """
        Start the event processing loop.
        
        This method runs continuously, processing events from the queue
        and handling scheduled maintenance tasks.
        """
        self.processing_active = True
        self.logger.info("Started event processing")
        
        while self.processing_active:
            try:
                # Process events in batches
                await self._process_event_batch()
                
                # Check for scheduled maintenance
                await self._check_maintenance()
                
                # Wait before next processing cycle
                await asyncio.sleep(self.processing_interval)
                
            except Exception as e:
                self.logger.error(f"Error in processing loop: {e}")
                await asyncio.sleep(5.0)  # Wait longer on error
    
    async def stop_processing(self) -> None:
        """Stop the event processing loop."""
        self.processing_active = False
        self.logger.info("Stopped event processing")
    
    def register_event_handler(self, event_type: EventType, handler: Callable) -> None:
        """
        Register a custom event handler for a specific event type.
        
        Args:
            event_type: Type of event to handle
            handler: Callable that processes the event
        """
        self.event_handlers[event_type] = handler
        self.logger.info(f"Registered handler for {event_type.value}")
    
    async def on_code_success(self, event_data: Dict[str, Any]) -> None:
        """
        Handle successful code execution events.
        
        Args:
            event_data: Dictionary containing success information
                - component_name: Name of the component that succeeded
                - description: Description of what was successful
                - files_affected: List of files that were modified
                - test_results: Optional test results
        """
        event = UpdateEvent(
            event_type=EventType.CODE_SUCCESS,
            data=event_data,
            priority=3,
            source=event_data.get("component_name", "unknown")
        )
        await self.add_event(event)
    
    async def on_error_detected(self, error_data: Dict[str, Any]) -> None:
        """
        Handle error detection events.
        
        Args:
            error_data: Dictionary containing error information
                - error_message: Description of the error
                - error_type: Type/category of error
                - severity: Error severity (Critical, Minor, Investigation)
                - component_affected: Component where error occurred
                - stack_trace: Optional stack trace
                - attempted_solutions: List of attempted solutions
        """
        event = UpdateEvent(
            event_type=EventType.ERROR_DETECTED,
            data=error_data,
            priority=1,  # High priority for errors
            source=error_data.get("component_affected", "unknown")
        )
        await self.add_event(event)
    
    async def on_scheduled_maintenance(self) -> None:
        """Handle scheduled maintenance tasks."""
        event = UpdateEvent(
            event_type=EventType.SCHEDULED_MAINTENANCE,
            data={"maintenance_type": "weekly", "timestamp": datetime.now()},
            priority=5,
            source="scheduler"
        )
        await self.add_event(event)
    
    async def on_component_updated(self, component_data: Dict[str, Any]) -> None:
        """
        Handle component update events.
        
        Args:
            component_data: Dictionary containing component information
                - component_name: Name of the updated component
                - status: New status of the component
                - changes: Description of changes made
                - test_results: Optional test results
        """
        event = UpdateEvent(
            event_type=EventType.COMPONENT_UPDATED,
            data=component_data,
            priority=4,
            source=component_data.get("component_name", "unknown")
        )
        await self.add_event(event)
    
    async def on_problem_resolved(self, problem_data: Dict[str, Any]) -> None:
        """
        Handle problem resolution events.
        
        Args:
            problem_data: Dictionary containing problem resolution information
                - problem_id: ID of the resolved problem
                - solution: Description of the solution
                - resolution_date: When the problem was resolved
        """
        event = UpdateEvent(
            event_type=EventType.PROBLEM_RESOLVED,
            data=problem_data,
            priority=2,
            source="problem_tracker"
        )
        await self.add_event(event)
    
    async def on_new_implementation(self, implementation_data: Dict[str, Any]) -> None:
        """
        Handle new implementation events.
        
        Args:
            implementation_data: Dictionary containing implementation information
                - component_name: Name of the new component
                - files_created: List of files created
                - description: Description of the implementation
                - dependencies: List of dependencies
        """
        event = UpdateEvent(
            event_type=EventType.NEW_IMPLEMENTATION,
            data=implementation_data,
            priority=3,
            source=implementation_data.get("component_name", "unknown")
        )
        await self.add_event(event)
    
    async def on_configuration_changed(self, config_data: Dict[str, Any]) -> None:
        """
        Handle configuration change events.
        
        Args:
            config_data: Dictionary containing configuration change information
                - config_type: Type of configuration changed
                - changes: Description of changes
                - files_affected: List of configuration files affected
        """
        event = UpdateEvent(
            event_type=EventType.CONFIGURATION_CHANGED,
            data=config_data,
            priority=4,
            source="configuration"
        )
        await self.add_event(event)
    
    def get_queue_status(self) -> Dict[str, Any]:
        """
        Get current status of the event queue and processing statistics.
        
        Returns:
            Dict containing queue status information
        """
        return {
            "queue_size": self.event_queue.qsize(),
            "processing_active": self.processing_active,
            "events_processed": self.events_processed,
            "events_failed": self.events_failed,
            "failed_events_count": len(self.failed_events),
            "last_maintenance": self.last_maintenance.isoformat(),
            "registered_handlers": list(self.event_handlers.keys())
        }
    
    def get_failed_events(self) -> List[UpdateEvent]:
        """
        Get list of events that failed processing.
        
        Returns:
            List of failed UpdateEvent instances
        """
        return self.failed_events.copy()
    
    async def retry_failed_events(self) -> int:
        """
        Retry processing of failed events.
        
        Returns:
            Number of events that were retried
        """
        retry_count = 0
        failed_events_copy = self.failed_events.copy()
        self.failed_events.clear()
        
        for event in failed_events_copy:
            if event.retry_count < event.max_retries:
                event.retry_count += 1
                await self.add_event(event)
                retry_count += 1
            else:
                # Event has exceeded max retries, keep it in failed list
                self.failed_events.append(event)
        
        self.logger.info(f"Retried {retry_count} failed events")
        return retry_count
    
    async def _process_event_batch(self) -> None:
        """Process a batch of events from the queue."""
        processed_count = 0
        
        while processed_count < self.batch_size and not self.event_queue.empty():
            try:
                # Get event from queue with timeout
                priority, timestamp, event = await asyncio.wait_for(
                    self.event_queue.get(), timeout=0.1
                )
                
                # Process the event
                success = await self._process_single_event(event)
                
                if success:
                    event.processed = True
                    self.events_processed += 1
                else:
                    # Add to failed events if not already at max retries
                    if event.retry_count < event.max_retries:
                        event.retry_count += 1
                        await self.add_event(event)
                    else:
                        self.failed_events.append(event)
                        self.events_failed += 1
                
                processed_count += 1
                
            except asyncio.TimeoutError:
                # No events available, break out of loop
                break
            except Exception as e:
                self.logger.error(f"Error processing event batch: {e}")
                break
    
    async def _process_single_event(self, event: UpdateEvent) -> bool:
        """
        Process a single event.
        
        Args:
            event: UpdateEvent to process
            
        Returns:
            bool: True if processing was successful, False otherwise
        """
        try:
            self.logger.info(f"Processing event: {event.event_type.value} from {event.source}")
            
            # Get the appropriate handler
            handler = self.event_handlers.get(event.event_type)
            if not handler:
                self.logger.warning(f"No handler registered for event type: {event.event_type.value}")
                return False
            
            # Execute the handler
            if asyncio.iscoroutinefunction(handler):
                await handler(event)
            else:
                handler(event)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error processing event {event.event_type.value}: {e}")
            return False
    
    async def _check_maintenance(self) -> None:
        """Check if scheduled maintenance should be performed."""
        if datetime.now() - self.last_maintenance >= self.maintenance_interval:
            await self.on_scheduled_maintenance()
            self.last_maintenance = datetime.now()
    
    def _register_default_handlers(self) -> None:
        """Register default event handlers for all event types."""
        self.event_handlers = {
            EventType.CODE_SUCCESS: self._handle_code_success,
            EventType.ERROR_DETECTED: self._handle_error_detected,
            EventType.SCHEDULED_MAINTENANCE: self._handle_scheduled_maintenance,
            EventType.COMPONENT_UPDATED: self._handle_component_updated,
            EventType.PROBLEM_RESOLVED: self._handle_problem_resolved,
            EventType.NEW_IMPLEMENTATION: self._handle_new_implementation,
            EventType.CONFIGURATION_CHANGED: self._handle_configuration_changed,
        }
    
    def _handle_code_success(self, event: UpdateEvent) -> None:
        """Handle code success events by updating component status."""
        try:
            data = event.data
            component_name = data.get("component_name")
            
            if component_name:
                # Update component through ComponentMonitor
                self.component_monitor.update_component_status(
                    component_name, "Fully Functional"
                )
                
                # Create update context and update relevant documents
                context = UpdateContext(
                    trigger_type="code_success",
                    timestamp=event.timestamp,
                    data=data,
                    merge_strategy="merge"
                )
                
                # Update components document
                self.updater_manager.update_document("components", context)
                
                # Also check if this resolves any problems
                self.updater_manager.update_document("problems", context)
                
                self.logger.info(f"Updated component {component_name} status to Fully Functional")
            
        except Exception as e:
            self.logger.error(f"Error handling code success event: {e}")
            raise
    
    def _handle_error_detected(self, event: UpdateEvent) -> None:
        """Handle error detection events by creating problem entries."""
        try:
            data = event.data
            
            # Create a new problem from the error data
            problem = Problem(
                id=f"error_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                name=data.get("error_message", "Unknown Error")[:50],
                description=data.get("error_message", ""),
                severity=data.get("severity", "Investigation"),
                impact=f"Affects {data.get('component_affected', 'unknown component')}",
                attempted_solutions=data.get("attempted_solutions", [])
            )
            
            # Add problem through ProblemTracker
            self.problem_tracker.add_problem(problem)
            
            # Create update context and update problems document
            context = UpdateContext(
                trigger_type="error_detected",
                timestamp=event.timestamp,
                data=data,
                merge_strategy="merge"
            )
            
            self.updater_manager.update_document("problems", context)
            
            self.logger.info(f"Created problem entry for error: {problem.name}")
            
        except Exception as e:
            self.logger.error(f"Error handling error detection event: {e}")
            raise
    
    def _handle_scheduled_maintenance(self, event: UpdateEvent) -> None:
        """Handle scheduled maintenance events."""
        try:
            # Determine maintenance type
            maintenance_type = event.data.get("maintenance_type", "weekly")
            
            if maintenance_type == "weekly":
                # Run full weekly maintenance
                report = self.maintenance_system.run_weekly_maintenance(
                    archive_threshold_days=7,
                    freshness_threshold_days=7
                )
            else:
                # Run quick maintenance
                report = self.maintenance_system.run_quick_maintenance()
            
            # Log maintenance results
            self.logger.info(f"Maintenance completed: "
                           f"archived {len(report.archived_items)} items, "
                           f"updated {len(report.updated_documents)} documents, "
                           f"found {len(report.stale_documents)} stale documents, "
                           f"duration: {report.duration_seconds:.2f}s")
            
            if report.errors:
                self.logger.warning(f"Maintenance errors: {'; '.join(report.errors)}")
            
        except Exception as e:
            self.logger.error(f"Error handling scheduled maintenance: {e}")
            raise
    
    def _handle_component_updated(self, event: UpdateEvent) -> None:
        """Handle component update events."""
        try:
            data = event.data
            component_name = data.get("component_name")
            new_status = data.get("status")
            
            if component_name and new_status:
                # Update component status
                self.component_monitor.update_component_status(component_name, new_status)
                
                # Create update context and update documents
                context = UpdateContext(
                    trigger_type="component_updated",
                    timestamp=event.timestamp,
                    data=data,
                    merge_strategy="merge"
                )
                
                # Update components document
                self.updater_manager.update_document("components", context)
                
                # Update code orientation if this is a significant change
                self.updater_manager.update_document("code_orientation", context)
                
                self.logger.info(f"Updated component {component_name} to status {new_status}")
            
        except Exception as e:
            self.logger.error(f"Error handling component update event: {e}")
            raise
    
    def _handle_problem_resolved(self, event: UpdateEvent) -> None:
        """Handle problem resolution events."""
        try:
            data = event.data
            problem_id = data.get("problem_id")
            solution = data.get("solution")
            
            if problem_id:
                # Resolve problem through ProblemTracker
                self.problem_tracker.resolve_problem(problem_id, solution)
                
                # Create update context and update problems document
                context = UpdateContext(
                    trigger_type="problem_resolved",
                    timestamp=event.timestamp,
                    data=data,
                    merge_strategy="merge"
                )
                
                self.updater_manager.update_document("problems", context)
                
                self.logger.info(f"Resolved problem {problem_id}")
            
        except Exception as e:
            self.logger.error(f"Error handling problem resolution event: {e}")
            raise
    
    def _handle_new_implementation(self, event: UpdateEvent) -> None:
        """Handle new implementation events."""
        try:
            data = event.data
            component_name = data.get("component_name")
            
            if component_name:
                # Register new component
                component = Component(
                    name=component_name,
                    purpose=data.get("description", ""),
                    files=data.get("files_created", []),
                    dependencies=data.get("dependencies", []),
                    status="In Development"
                )
                
                self.component_monitor.register_component(component)
                
                # Create update context and update relevant documents
                context = UpdateContext(
                    trigger_type="new_implementation",
                    timestamp=event.timestamp,
                    data=data,
                    merge_strategy="merge"
                )
                
                # Update multiple documents for new implementations
                self.updater_manager.update_document("components", context)
                self.updater_manager.update_document("code_orientation", context)
                self.updater_manager.update_document("system_description", context)
                
                self.logger.info(f"Registered new component: {component_name}")
            
        except Exception as e:
            self.logger.error(f"Error handling new implementation event: {e}")
            raise
    
    def _handle_configuration_changed(self, event: UpdateEvent) -> None:
        """Handle configuration change events."""
        try:
            data = event.data
            config_type = data.get("config_type")
            
            # Create update context for configuration changes
            context = UpdateContext(
                trigger_type="configuration_changed",
                timestamp=event.timestamp,
                data=data,
                merge_strategy="merge"
            )
            
            # Update run manual if configuration changed
            if config_type in ["system", "installation", "environment"]:
                self.updater_manager.update_document("run_manual", context)
                self.logger.info(f"Updated run manual for configuration change: {config_type}")
            
        except Exception as e:
            self.logger.error(f"Error handling configuration change event: {e}")
            raise
    
