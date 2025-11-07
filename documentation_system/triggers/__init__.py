"""
Triggers module for the Documentation System

This module contains classes that handle automatic update triggers
and event handling for the documentation system.
"""

from .update_triggers import UpdateTriggers, EventType, UpdateEvent
from .document_updaters import (
    DocumentUpdaterManager, UpdateContext, BaseDocumentUpdater,
    ProblemsDocumentUpdater, ComponentsDocumentUpdater, RunManualUpdater,
    CodeOrientationUpdater, SystemDescriptionUpdater
)
from .archive_maintenance import (
    ArchiveManager, DocumentFreshnessChecker, TableOfContentsUpdater,
    MaintenanceSystem, ArchiveItem, MaintenanceReport
)

__all__ = [
    "UpdateTriggers", "EventType", "UpdateEvent",
    "DocumentUpdaterManager", "UpdateContext", "BaseDocumentUpdater",
    "ProblemsDocumentUpdater", "ComponentsDocumentUpdater", "RunManualUpdater",
    "CodeOrientationUpdater", "SystemDescriptionUpdater",
    "ArchiveManager", "DocumentFreshnessChecker", "TableOfContentsUpdater",
    "MaintenanceSystem", "ArchiveItem", "MaintenanceReport"
]