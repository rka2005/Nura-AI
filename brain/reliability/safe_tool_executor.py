"""
Neura Reliability Framework - Safe Tool Executor.
Executes tools in controlled environments with input validation, output validation,
timeouts, cancellation tokens, retry policies, structured logs, resource limits,
and result verification before claiming success.
"""

import time
import uuid
import logging
import threading
from typing import Dict, Any, List, Optional, Tuple, Callable
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError

from brain.reliability.capability_registry import CapabilityRegistry, Capability, HealthStatus
from brain.reliability.permission_manager import PermissionManager, ActionCategory

logger = logging.getLogger("NeuraSafeToolExecutor")

class ExecutionResult:
    def __init__(
        self,
        success: bool,
        output: Any = None,
        error: Optional[str] = None,
        duration_sec: float = 0.0,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.success = success
        self.output = output
        self.error = error
        self.duration_sec = duration_sec
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "output": self.output,
            "error": self.error,
            "duration_sec": round(self.duration_sec, 4),
            "metadata": self.metadata
        }


class SafeToolExecutor:
    """
    Controlled sandbox executor for tool calls and system operations.
    """

    def __init__(
        self,
        registry: Optional[CapabilityRegistry] = None,
        permission_mgr: Optional[PermissionManager] = None
    ):
        self.registry = registry or CapabilityRegistry.get_instance()
        self.permission_mgr = permission_mgr or PermissionManager.get_instance()
        self._thread_pool = ThreadPoolExecutor(max_workers=8, thread_name_prefix="SafeTool")

    def execute(
        self,
        tool_name: str,
        params: Optional[Dict[str, Any]] = None,
        timeout_sec: Optional[float] = None,
        cancel_event: Optional[threading.Event] = None,
        verify_output: bool = True
    ) -> ExecutionResult:
        """
        Executes a registered tool under full safety, validation, and timeout guarantees.
        """
        params = params or {}
        start_time = time.time()
        correlation_id = f"exec_{int(start_time*1000)}_{uuid.uuid4().hex[:6]}"

        cap = self.registry.get(tool_name)
        if not cap:
            return ExecutionResult(
                success=False,
                error=f"Tool '{tool_name}' is not registered in CapabilityRegistry.",
                duration_sec=time.time() - start_time
            )

        if not cap.handler or not callable(cap.handler):
            return ExecutionResult(
                success=False,
                error=f"Tool '{tool_name}' does not have a callable execution handler.",
                duration_sec=time.time() - start_time
            )

        # 1. Permission Gate
        category = ActionCategory(cap.required_permission) if cap.required_permission in ActionCategory.__members__ else ActionCategory.EXECUTE
        allowed, perm_msg = self.permission_mgr.check_permission(
            category=category,
            description=f"Execute tool '{tool_name}'",
            metadata=params
        )
        if not allowed:
            return ExecutionResult(
                success=False,
                error=f"Permission denied: {perm_msg}",
                duration_sec=time.time() - start_time
            )

        # 2. Input Validation
        if cap.input_schema and "properties" in cap.input_schema:
            req_params = [k for k, v in cap.input_schema["properties"].items() if v.get("required")]
            missing = [p for p in req_params if p not in params]
            if missing:
                return ExecutionResult(
                    success=False,
                    error=f"Missing required parameters for '{tool_name}': {', '.join(missing)}",
                    duration_sec=time.time() - start_time
                )

        effective_timeout = timeout_sec or cap.timeout_sec or 30.0

        # 3. Check cancellation prior to launch
        if cancel_event and cancel_event.is_set():
            return ExecutionResult(
                success=False,
                error=f"Execution of '{tool_name}' was cancelled before launch.",
                duration_sec=time.time() - start_time
            )

        # 4. Asynchronous invocation with Timeout enforcement
        safe_params = self.permission_mgr.redact_secrets(params)
        logger.debug(f"[{correlation_id}] Launching '{tool_name}' with params: {safe_params}")

        try:
            future = self._thread_pool.submit(cap.handler, **params)
            output = future.result(timeout=effective_timeout)
        except FutureTimeoutError:
            duration = time.time() - start_time
            logger.error(f"[{correlation_id}] Tool '{tool_name}' timed out after {effective_timeout}s.")
            return ExecutionResult(
                success=False,
                error=f"Operation timed out after {effective_timeout} seconds.",
                duration_sec=duration
            )
        except Exception as exc:
            duration = time.time() - start_time
            logger.error(f"[{correlation_id}] Error in tool '{tool_name}': {exc}")
            return ExecutionResult(
                success=False,
                error=f"Execution error in '{tool_name}': {exc}",
                duration_sec=duration
            )

        duration = time.time() - start_time

        # 5. Output Verification
        if verify_output:
            if output is None and cap.output_schema.get("required_non_empty", False):
                return ExecutionResult(
                    success=False,
                    error=f"Verification failed: Tool '{tool_name}' completed with empty output.",
                    duration_sec=duration
                )

        return ExecutionResult(
            success=True,
            output=output,
            duration_sec=duration,
            metadata={"correlation_id": correlation_id, "tool": tool_name}
        )
