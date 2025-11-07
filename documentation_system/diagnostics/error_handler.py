"""
Error handling and recovery mechanisms for the Documentation System

This module implements graceful degradation, automatic retry logic,
and comprehensive error logging capabilities.
"""

import time
import logging
import functools
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, List, Optional, Type, Union
from enum import Enum
from pathlib import Path

from .diagnostic_engine import DiagnosticEngine, ErrorSeverity


class RetryStrategy(Enum):
    """Enumeration for retry strategies"""
    EXPONENTIAL_BACKOFF = "exponential_backoff"
    LINEAR_BACKOFF = "linear_backoff"
    FIXED_INTERVAL = "fixed_interval"
    NO_RETRY = "no_retry"


class ErrorRecoveryAction(Enum):
    """Enumeration for error recovery actions"""
    RETRY = "retry"
    FALLBACK = "fallback"
    SKIP = "skip"
    FAIL = "fail"
    DEGRADE = "degrade"


class ErrorContext:
    """Context information for error handling"""
    
    def __init__(self, operation: str, component: str, 
                 attempt: int = 1, max_attempts: int = 3,
                 context_data: Dict[str, Any] = None):
        self.operation = operation
        self.component = component
        self.attempt = attempt
        self.max_attempts = max_attempts
        self.context_data = context_data or {}
        self.start_time = datetime.now()
        self.errors = []
        
    def add_error(self, error: Exception, timestamp: datetime = None):
        """Add an error to the context"""
        self.errors.append({
            "error": error,
            "timestamp": timestamp or datetime.now(),
            "attempt": self.attempt
        })
    
    def get_total_duration(self) -> timedelta:
        """Get total duration of operation attempts"""
        return datetime.now() - self.start_time


class ErrorLogger:
    """Comprehensive error logging system"""
    
    def __init__(self, log_file: str = "docs-meta/error_log.txt"):
        self.log_file = Path(log_file)
        self.logger = logging.getLogger(f"{__name__}.ErrorLogger")
        self._setup_logging()
        
    def _setup_logging(self):
        """Setup logging configuration"""
        # Create log directory if it doesn't exist
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Configure file handler
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(logging.ERROR)
        
        # Configure formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        # Add handler to logger
        self.logger.addHandler(file_handler)
        self.logger.setLevel(logging.ERROR)
    
    def log_error(self, error: Exception, context: ErrorContext, 
                  severity: ErrorSeverity = ErrorSeverity.MINOR):
        """Log an error with full context"""
        error_info = {
            "timestamp": datetime.now().isoformat(),
            "operation": context.operation,
            "component": context.component,
            "attempt": context.attempt,
            "max_attempts": context.max_attempts,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "severity": severity.value,
            "context_data": context.context_data,
            "total_duration": str(context.get_total_duration())
        }
        
        # Log to file
        self.logger.error(f"Error in {context.component}.{context.operation}: {error_info}")
        
        # Also log to console for critical errors
        if severity == ErrorSeverity.CRITICAL:
            console_logger = logging.getLogger("console")
            console_logger.error(
                f"CRITICAL ERROR in {context.component}.{context.operation}: {str(error)}"
            )
    
    def log_recovery_action(self, context: ErrorContext, action: ErrorRecoveryAction, 
                           details: str = ""):
        """Log a recovery action taken"""
        recovery_info = {
            "timestamp": datetime.now().isoformat(),
            "operation": context.operation,
            "component": context.component,
            "action": action.value,
            "details": details,
            "attempt": context.attempt
        }
        
        self.logger.info(f"Recovery action for {context.component}.{context.operation}: {recovery_info}")


class RetryHandler:
    """Handles automatic retry logic with various strategies"""
    
    def __init__(self, strategy: RetryStrategy = RetryStrategy.EXPONENTIAL_BACKOFF,
                 max_attempts: int = 3, base_delay: float = 1.0,
                 max_delay: float = 60.0, backoff_multiplier: float = 2.0):
        self.strategy = strategy
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.backoff_multiplier = backoff_multiplier
    
    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay before next retry attempt"""
        if self.strategy == RetryStrategy.NO_RETRY:
            return 0
        elif self.strategy == RetryStrategy.FIXED_INTERVAL:
            return self.base_delay
        elif self.strategy == RetryStrategy.LINEAR_BACKOFF:
            return min(self.base_delay * attempt, self.max_delay)
        elif self.strategy == RetryStrategy.EXPONENTIAL_BACKOFF:
            delay = self.base_delay * (self.backoff_multiplier ** (attempt - 1))
            return min(delay, self.max_delay)
        else:
            return self.base_delay
    
    def should_retry(self, error: Exception, attempt: int) -> bool:
        """Determine if operation should be retried"""
        if attempt >= self.max_attempts:
            return False
        
        # Don't retry certain types of errors
        non_retryable_errors = (
            KeyboardInterrupt,
            SystemExit,
            MemoryError,
            SyntaxError,
            TypeError,  # Usually indicates programming error
            AttributeError  # Usually indicates programming error
        )
        
        if isinstance(error, non_retryable_errors):
            return False
        
        return True


def with_error_handling(
    component: str,
    operation: str = None,
    retry_strategy: RetryStrategy = RetryStrategy.EXPONENTIAL_BACKOFF,
    max_attempts: int = 3,
    fallback_function: Callable = None,
    critical_failure: bool = False,
    degrade_on_failure: bool = False
):
    """
    Decorator for adding comprehensive error handling to functions.
    
    Args:
        component: Name of the component this function belongs to
        operation: Name of the operation (defaults to function name)
        retry_strategy: Strategy for retrying failed operations
        max_attempts: Maximum number of retry attempts
        fallback_function: Function to call if all retries fail
        critical_failure: Whether failure should be treated as critical
        degrade_on_failure: Whether to degrade gracefully on failure
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            op_name = operation or func.__name__
            context = ErrorContext(op_name, component, max_attempts=max_attempts)
            retry_handler = RetryHandler(retry_strategy, max_attempts)
            error_logger = ErrorLogger()
            
            last_error = None
            
            for attempt in range(1, max_attempts + 1):
                context.attempt = attempt
                
                try:
                    result = func(*args, **kwargs)
                    
                    # Log successful recovery if this wasn't the first attempt
                    if attempt > 1:
                        error_logger.log_recovery_action(
                            context, ErrorRecoveryAction.RETRY,
                            f"Operation succeeded on attempt {attempt}"
                        )
                    
                    return result
                    
                except Exception as e:
                    last_error = e
                    context.add_error(e)
                    
                    # Determine error severity
                    severity = ErrorSeverity.CRITICAL if critical_failure else ErrorSeverity.MINOR
                    error_logger.log_error(e, context, severity)
                    
                    # Check if we should retry
                    if attempt < max_attempts and retry_handler.should_retry(e, attempt):
                        delay = retry_handler.calculate_delay(attempt)
                        if delay > 0:
                            time.sleep(delay)
                        continue
                    else:
                        break
            
            # All retries failed, try recovery actions
            if fallback_function:
                try:
                    error_logger.log_recovery_action(
                        context, ErrorRecoveryAction.FALLBACK,
                        "Attempting fallback function"
                    )
                    return fallback_function(*args, **kwargs)
                except Exception as fallback_error:
                    error_logger.log_error(fallback_error, context, ErrorSeverity.CRITICAL)
            
            # Handle final failure
            if degrade_on_failure:
                error_logger.log_recovery_action(
                    context, ErrorRecoveryAction.DEGRADE,
                    "Degrading gracefully after failure"
                )
                return None  # or some default value
            else:
                error_logger.log_recovery_action(
                    context, ErrorRecoveryAction.FAIL,
                    f"Operation failed after {max_attempts} attempts"
                )
                raise last_error
        
        return wrapper
    return decorator


class GracefulDegradation:
    """Handles graceful degradation for non-critical component failures"""
    
    def __init__(self):
        self.degraded_components = set()
        self.degradation_reasons = {}
        self.fallback_handlers = {}
        
    def register_fallback(self, component: str, fallback_handler: Callable):
        """Register a fallback handler for a component"""
        self.fallback_handlers[component] = fallback_handler
    
    def degrade_component(self, component: str, reason: str):
        """Mark a component as degraded"""
        self.degraded_components.add(component)
        self.degradation_reasons[component] = {
            "reason": reason,
            "timestamp": datetime.now(),
            "fallback_available": component in self.fallback_handlers
        }
    
    def restore_component(self, component: str):
        """Restore a degraded component"""
        self.degraded_components.discard(component)
        self.degradation_reasons.pop(component, None)
    
    def is_degraded(self, component: str) -> bool:
        """Check if a component is currently degraded"""
        return component in self.degraded_components
    
    def get_degradation_status(self) -> Dict[str, Any]:
        """Get current degradation status"""
        return {
            "degraded_components": list(self.degraded_components),
            "degradation_details": self.degradation_reasons.copy(),
            "total_degraded": len(self.degraded_components)
        }
    
    def execute_with_fallback(self, component: str, primary_function: Callable, 
                             *args, **kwargs):
        """Execute function with fallback if component is degraded"""
        if not self.is_degraded(component):
            try:
                return primary_function(*args, **kwargs)
            except Exception as e:
                # Component failed, degrade it
                self.degrade_component(component, f"Function failure: {str(e)}")
        
        # Use fallback if available
        if component in self.fallback_handlers:
            try:
                return self.fallback_handlers[component](*args, **kwargs)
            except Exception as fallback_error:
                raise Exception(
                    f"Both primary function and fallback failed for {component}. "
                    f"Primary: {str(e) if 'e' in locals() else 'degraded'}, "
                    f"Fallback: {str(fallback_error)}"
                )
        else:
            raise Exception(f"Component {component} is degraded and no fallback available")


class ErrorRecoveryManager:
    """Main manager for error handling and recovery operations"""
    
    def __init__(self, diagnostic_engine: DiagnosticEngine = None):
        self.diagnostic_engine = diagnostic_engine or DiagnosticEngine()
        self.error_logger = ErrorLogger()
        self.graceful_degradation = GracefulDegradation()
        self.recovery_statistics = {
            "total_errors": 0,
            "successful_retries": 0,
            "fallback_uses": 0,
            "degradations": 0,
            "critical_failures": 0
        }
    
    def handle_error(self, error: Exception, context: ErrorContext, 
                    recovery_action: ErrorRecoveryAction = ErrorRecoveryAction.RETRY) -> bool:
        """
        Handle an error with appropriate recovery action.
        
        Returns:
            True if error was handled successfully, False otherwise
        """
        self.recovery_statistics["total_errors"] += 1
        
        # Analyze error using diagnostic engine
        error_analysis = self.diagnostic_engine.analyze_error(
            str(error), 
            context.context_data
        )
        
        # Determine severity
        severity = ErrorSeverity(error_analysis["severity"])
        
        # Log the error
        self.error_logger.log_error(error, context, severity)
        
        # Execute recovery action
        if recovery_action == ErrorRecoveryAction.RETRY:
            self.recovery_statistics["successful_retries"] += 1
            return True
        elif recovery_action == ErrorRecoveryAction.FALLBACK:
            self.recovery_statistics["fallback_uses"] += 1
            return True
        elif recovery_action == ErrorRecoveryAction.DEGRADE:
            self.graceful_degradation.degrade_component(
                context.component, 
                f"Error in {context.operation}: {str(error)}"
            )
            self.recovery_statistics["degradations"] += 1
            return True
        elif recovery_action == ErrorRecoveryAction.FAIL:
            if severity == ErrorSeverity.CRITICAL:
                self.recovery_statistics["critical_failures"] += 1
            return False
        else:  # SKIP
            return True
    
    def get_recovery_statistics(self) -> Dict[str, Any]:
        """Get error recovery statistics"""
        stats = self.recovery_statistics.copy()
        stats["degradation_status"] = self.graceful_degradation.get_degradation_status()
        stats["error_patterns"] = self.diagnostic_engine.get_error_statistics()
        return stats
    
    def create_error_report(self) -> str:
        """Create a comprehensive error report"""
        stats = self.get_recovery_statistics()
        
        report = f"""# Error Recovery Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- Total Errors: {stats['total_errors']}
- Successful Retries: {stats['successful_retries']}
- Fallback Uses: {stats['fallback_uses']}
- Component Degradations: {stats['degradations']}
- Critical Failures: {stats['critical_failures']}

## Degraded Components
"""
        
        degraded = stats['degradation_status']['degraded_components']
        if degraded:
            for component in degraded:
                details = stats['degradation_status']['degradation_details'][component]
                report += f"- **{component}**: {details['reason']} (since {details['timestamp']})\n"
        else:
            report += "No components currently degraded.\n"
        
        report += "\n## Error Pattern Analysis\n"
        pattern_stats = stats['error_patterns']
        if pattern_stats['pattern_matches']:
            for category, info in pattern_stats['pattern_matches'].items():
                report += f"- **{category}**: {info['count']} occurrences\n"
        else:
            report += "No error patterns detected.\n"
        
        return report


# Global error recovery manager instance
error_recovery_manager = ErrorRecoveryManager()