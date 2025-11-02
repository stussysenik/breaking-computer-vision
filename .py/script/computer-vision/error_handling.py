#!/usr/bin/env python3
"""
Comprehensive error handling and recovery system for the video processing pipeline.

This module provides graceful error handling, retry logic, and recovery mechanisms
for various failure scenarios in both video processing and computer vision workflows.
"""

import logging
import time
import traceback
import sys
from pathlib import Path
from typing import Dict, Any, Optional, Callable, Type, Union
from functools import wraps
from enum import Enum
import psutil
import gc

class ErrorSeverity(Enum):
    """Error severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ErrorCategory(Enum):
    """Error categories for different types of failures."""
    FILE_IO = "file_io"
    MEMORY = "memory"
    PROCESSING = "processing"
    NETWORK = "network"
    DEPENDENCY = "dependency"
    VALIDATION = "validation"
    UNKNOWN = "unknown"


class PipelineError(Exception):
    """Base exception for pipeline-specific errors."""

    def __init__(self, message: str, category: ErrorCategory = ErrorCategory.UNKNOWN,
                 severity: ErrorSeverity = ErrorSeverity.MEDIUM,
                 recoverable: bool = True, context: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.category = category
        self.severity = severity
        self.recoverable = recoverable
        self.context = context or {}
        self.timestamp = time.time()


class MemoryError(PipelineError):
    """Memory-related errors."""

    def __init__(self, message: str, context: Optional[Dict[str, Any]] = None):
        super().__init__(
            message,
            category=ErrorCategory.MEMORY,
            severity=ErrorSeverity.HIGH,
            recoverable=True,
            context=context
        )


class FileIOError(PipelineError):
    """File I/O related errors."""

    def __init__(self, message: str, file_path: Optional[Path] = None,
                 context: Optional[Dict[str, Any]] = None):
        context = context or {}
        if file_path:
            context['file_path'] = str(file_path)
        super().__init__(
            message,
            category=ErrorCategory.FILE_IO,
            severity=ErrorSeverity.MEDIUM,
            recoverable=True,
            context=context
        )


class ProcessingError(PipelineError):
    """Processing-related errors."""

    def __init__(self, message: str, stage: Optional[str] = None,
                 context: Optional[Dict[str, Any]] = None):
        context = context or {}
        if stage:
            context['stage'] = stage
        super().__init__(
            message,
            category=ErrorCategory.PROCESSING,
            severity=ErrorSeverity.HIGH,
            recoverable=False,
            context=context
        )


class DependencyError(PipelineError):
    """Dependency-related errors."""

    def __init__(self, message: str, dependency: Optional[str] = None,
                 context: Optional[Dict[str, Any]] = None):
        context = context or {}
        if dependency:
            context['dependency'] = dependency
        super().__init__(
            message,
            category=ErrorCategory.DEPENDENCY,
            severity=ErrorSeverity.CRITICAL,
            recoverable=False,
            context=context
        )


class ErrorHandler:
    """Centralized error handling and recovery system."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize error handler.

        Args:
            logger: Logger instance for error reporting
        """
        self.logger = logger or logging.getLogger(__name__)
        self.error_stats = {
            'total_errors': 0,
            'by_category': {},
            'by_severity': {},
            'recoverable': 0,
            'non_recoverable': 0
        }

    def handle_error(self, error: Exception, context: Optional[Dict[str, Any]] = None) -> bool:
        """
        Handle an error with appropriate recovery actions.

        Args:
            error: The exception that occurred
            context: Additional context information

        Returns:
            True if error was handled/recovered, False otherwise
        """
        # Categorize error if it's not a PipelineError
        if not isinstance(error, PipelineError):
            pipeline_error = self._categorize_error(error)
        else:
            pipeline_error = error

        # Update statistics
        self._update_stats(pipeline_error)

        # Log error
        self._log_error(pipeline_error, context)

        # Attempt recovery
        if pipeline_error.recoverable:
            return self._attempt_recovery(pipeline_error, context)
        else:
            self.logger.error(f"Non-recoverable error: {pipeline_error}")
            return False

    def _categorize_error(self, error: Exception) -> PipelineError:
        """Categorize a generic exception into a PipelineError."""
        error_msg = str(error)
        error_type = type(error).__name__

        # Memory errors
        if isinstance(error, (MemoryError, RuntimeError)) and 'memory' in error_msg.lower():
            return MemoryError(f"Memory error: {error_msg}", {'error_type': error_type})

        # File I/O errors
        if isinstance(error, (FileNotFoundError, PermissionError, OSError)):
            return FileIOError(f"File I/O error: {error_msg}", context={'error_type': error_type})

        # Network errors
        if 'network' in error_msg.lower() or 'connection' in error_msg.lower():
            return PipelineError(
                f"Network error: {error_msg}",
                category=ErrorCategory.NETWORK,
                severity=ErrorSeverity.MEDIUM,
                recoverable=True,
                context={'error_type': error_type}
            )

        # Default categorization
        return PipelineError(
            f"Processing error: {error_msg}",
            category=ErrorCategory.PROCESSING,
            severity=ErrorSeverity.HIGH,
            recoverable=False,
            context={'error_type': error_type}
        )

    def _update_stats(self, error: PipelineError):
        """Update error statistics."""
        self.error_stats['total_errors'] += 1

        # By category
        category = error.category.value
        self.error_stats['by_category'][category] = self.error_stats['by_category'].get(category, 0) + 1

        # By severity
        severity = error.severity.value
        self.error_stats['by_severity'][severity] = self.error_stats['by_severity'].get(severity, 0) + 1

        # Recoverability
        if error.recoverable:
            self.error_stats['recoverable'] += 1
        else:
            self.error_stats['non_recoverable'] += 1

    def _log_error(self, error: PipelineError, context: Optional[Dict[str, Any]] = None):
        """Log error with appropriate level and detail."""
        context = context or {}

        # Choose log level based on severity
        if error.severity == ErrorSeverity.CRITICAL:
            log_func = self.logger.critical
        elif error.severity == ErrorSeverity.HIGH:
            log_func = self.logger.error
        elif error.severity == ErrorSeverity.MEDIUM:
            log_func = self.logger.warning
        else:
            log_func = self.logger.info

        # Format error message
        msg_parts = [
            f"[{error.category.value.upper()}] {error.message}",
            f"Severity: {error.severity.value}",
            f"Recoverable: {error.recoverable}"
        ]

        if error.context:
            msg_parts.append(f"Context: {error.context}")

        if context:
            msg_parts.append(f"Additional Context: {context}")

        # Add traceback for debugging
        if error.severity in [ErrorSeverity.HIGH, ErrorSeverity.CRITICAL]:
            msg_parts.append(f"Traceback: {traceback.format_exc()}")

        log_func(" | ".join(msg_parts))

    def _attempt_recovery(self, error: PipelineError, context: Optional[Dict[str, Any]] = None) -> bool:
        """Attempt to recover from an error based on its category."""
        try:
            if error.category == ErrorCategory.MEMORY:
                return self._recover_from_memory_error(error)
            elif error.category == ErrorCategory.FILE_IO:
                return self._recover_from_file_io_error(error)
            elif error.category == ErrorCategory.PROCESSING:
                return self._recover_from_processing_error(error)
            elif error.category == ErrorCategory.NETWORK:
                return self._recover_from_network_error(error)
            else:
                return False

        except Exception as recovery_error:
            self.logger.error(f"Recovery attempt failed: {recovery_error}")
            return False

    def _recover_from_memory_error(self, error: PipelineError) -> bool:
        """Attempt to recover from memory errors."""
        self.logger.info("Attempting memory recovery...")

        # Force garbage collection
        gc.collect()

        # Get current memory usage
        process = psutil.Process()
        memory_info = process.memory_info()

        self.logger.info(f"Memory usage: {memory_info.rss / 1024 / 1024:.1f} MB")

        # If memory usage is very high, suggest reducing batch size
        if memory_info.rss > 4 * 1024 * 1024 * 1024:  # 4GB
            self.logger.warning("High memory usage detected. Consider reducing batch size.")

        return True

    def _recover_from_file_io_error(self, error: PipelineError) -> bool:
        """Attempt to recover from file I/O errors."""
        self.logger.info("Attempting file I/O recovery...")

        file_path = error.context.get('file_path')
        if file_path:
            path = Path(file_path)

            # Check if file exists
            if not path.exists():
                self.logger.error(f"File does not exist: {file_path}")
                return False

            # Check permissions
            if not os.access(path.parent, os.W_OK):
                self.logger.error(f"No write permission for directory: {path.parent}")
                return False

            # Try to create parent directories
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                self.logger.info(f"Created directory: {path.parent}")
                return True
            except Exception as e:
                self.logger.error(f"Failed to create directory: {e}")
                return False

        return False

    def _recover_from_processing_error(self, error: PipelineError) -> bool:
        """Attempt to recover from processing errors."""
        self.logger.info("Attempting processing recovery...")

        # For processing errors, we typically need to skip the current item
        stage = error.context.get('stage', 'unknown')
        self.logger.warning(f"Skipping processing stage: {stage}")

        return True

    def _recover_from_network_error(self, error: PipelineError) -> bool:
        """Attempt to recover from network errors."""
        self.logger.info("Attempting network recovery...")

        # Wait a bit and retry
        time.sleep(5)
        return True

    def get_error_summary(self) -> Dict[str, Any]:
        """Get summary of error statistics."""
        return self.error_stats.copy()


def retry_on_failure(max_retries: int = 3, delay: float = 1.0,
                    backoff_factor: float = 2.0,
                    exceptions: tuple = (Exception,),
                    category: Optional[ErrorCategory] = None):
    """
    Decorator for retrying functions on failure.

    Args:
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff_factor: Multiplier for delay after each retry
        exceptions: Tuple of exceptions to catch and retry on
        category: Error category for custom retry logic
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)

                except exceptions as e:
                    last_exception = e

                    if attempt == max_retries:
                        # Final attempt failed
                        error_handler = getattr(args[0], 'error_handler', None)
                        if error_handler:
                            error_handler.handle_error(e, {'function': func.__name__, 'attempt': attempt})
                        raise

                    # Log retry attempt
                    logging.getLogger(__name__).warning(
                        f"Attempt {attempt + 1}/{max_retries + 1} failed for {func.__name__}: {e}"
                    )

                    # Wait before retry
                    time.sleep(current_delay)
                    current_delay *= backoff_factor

            # This should never be reached
            raise last_exception

        return wrapper
    return decorator


def handle_exceptions(error_handler: Optional[ErrorHandler] = None,
                     category: Optional[ErrorCategory] = None,
                     severity: ErrorSeverity = ErrorSeverity.MEDIUM,
                     recoverable: bool = True,
                     return_on_error: Any = None):
    """
    Decorator for handling exceptions in functions.

    Args:
        error_handler: Error handler instance
        category: Error category for unhandled exceptions
        severity: Default severity for unhandled exceptions
        recoverable: Default recoverability for unhandled exceptions
        return_on_error: Value to return if exception occurs and is handled
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)

            except Exception as e:
                # Use provided error handler or create a temporary one
                handler = error_handler or ErrorHandler()

                # Handle the error
                was_handled = handler.handle_error(
                    e,
                    {
                        'function': func.__name__,
                        'args': str(args)[:100],  # Limit length
                        'kwargs': str(kwargs)[:100]  # Limit length
                    }
                )

                if was_handled and return_on_error is not None:
                    return return_on_error
                elif not was_handled:
                    # Re-raise if not handled
                    raise

        return wrapper
    return decorator


class CircuitBreaker:
    """Circuit breaker pattern for preventing cascading failures."""

    def __init__(self, failure_threshold: int = 5, timeout: float = 60.0):
        """
        Initialize circuit breaker.

        Args:
            failure_threshold: Number of failures before opening circuit
            timeout: Time to wait before attempting to close circuit
        """
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN

    def __call__(self, func: Callable) -> Callable:
        """Decorator to apply circuit breaker to function."""
        @wraps(func)
        def wrapper(*args, **kwargs):
            if self.state == 'OPEN':
                if time.time() - self.last_failure_time > self.timeout:
                    self.state = 'HALF_OPEN'
                    logging.getLogger(__name__).info("Circuit breaker transitioning to HALF_OPEN")
                else:
                    raise PipelineError(
                        "Circuit breaker is OPEN",
                        category=ErrorCategory.PROCESSING,
                        severity=ErrorSeverity.HIGH,
                        recoverable=True
                    )

            try:
                result = func(*args, **kwargs)
                self._on_success()
                return result

            except Exception as e:
                self._on_failure()
                raise

        return wrapper

    def _on_success(self):
        """Handle successful function call."""
        self.failure_count = 0
        if self.state == 'HALF_OPEN':
            self.state = 'CLOSED'
            logging.getLogger(__name__).info("Circuit breaker closed")

    def _on_failure(self):
        """Handle failed function call."""
        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.failure_count >= self.failure_threshold:
            self.state = 'OPEN'
            logging.getLogger(__name__).warning(
                f"Circuit breaker opened after {self.failure_count} failures"
            )


def setup_global_error_handling():
    """Setup global error handling for the application."""
    def handle_exception(exc_type, exc_value, exc_traceback):
        """Global exception handler."""
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return

        logger = logging.getLogger(__name__)
        logger.critical(
            f"Uncaught exception: {exc_type.__name__}: {exc_value}",
            exc_info=(exc_type, exc_value, exc_traceback)
        )

    sys.excepthook = handle_exception


if __name__ == "__main__":
    # Test error handling functionality
    import argparse

    parser = argparse.ArgumentParser(description="Test error handling functionality")
    parser.add_argument("--test-memory", action="store_true", help="Test memory error handling")
    parser.add_argument("--test-file", action="store_true", help="Test file I/O error handling")
    parser.add_argument("--test-retry", action="store_true", help="Test retry functionality")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    error_handler = ErrorHandler()

    if args.test_memory:
        @handle_exceptions(error_handler)
        def memory_intensive_function():
            # This will likely cause a memory error
            big_list = [0] * 10**9  # Very large list
            return len(big_list)

        try:
            memory_intensive_function()
        except Exception as e:
            print(f"Handled memory error: {e}")

    elif args.test_file:
        @handle_exceptions(error_handler)
        def file_function():
            # Try to read a non-existent file
            with open("non_existent_file.txt", "r") as f:
                return f.read()

        try:
            file_function()
        except Exception as e:
            print(f"Handled file error: {e}")

    elif args.test_retry:
        @retry_on_failure(max_retries=3, delay=0.1)
        def failing_function(attempt=0):
            attempt += 1
            if attempt < 3:
                raise ValueError(f"Attempt {attempt} failed")
            return f"Success on attempt {attempt}"

        try:
            result = failing_function()
            print(f"Retry result: {result}")
        except Exception as e:
            print(f"Retry failed: {e}")

    else:
        print("Use --test-memory, --test-file, or --test-retry to test functionality")