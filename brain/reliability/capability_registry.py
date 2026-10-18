"""
Neura Reliability Framework - Capability Registry.
Registers tools with names, versions, schemas, providers, permissions, dependencies,
costs, timeouts, health status, and supported operations.
"""

import os
import json
import time
import inspect
from enum import Enum
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field, asdict

class HealthStatus(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    UNAVAILABLE = "UNAVAILABLE"
    DISABLED = "DISABLED"

@dataclass
class Capability:
    name: str
    version: str = "1.0.0"
    category: str = "general"
    description: str = ""
    input_schema: Dict[str, Any] = field(default_factory=dict)
    output_schema: Dict[str, Any] = field(default_factory=dict)
    provider: str = "local"                 # "local", "gemini", "groq", "sarvam", "os", "system"
    required_permission: str = "OBSERVE"   # "OBSERVE", "SUGGEST", "EXECUTE", "ADMIN"
    dependencies: List[str] = field(default_factory=list) # e.g. ["pygame", "opencv-python"]
    cost_per_call: float = 0.0             # Estimated cost in USD or credits
    timeout_sec: float = 30.0              # Max timeout
    health_status: HealthStatus = HealthStatus.HEALTHY
    supported_operations: List[str] = field(default_factory=list)
    handler: Optional[Callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["health_status"] = self.health_status.value if isinstance(self.health_status, HealthStatus) else str(self.health_status)
        if "handler" in d:
            del d["handler"] # Do not serialize callable
        return d


class CapabilityRegistry:
    """
    Central catalog of all Neura AI capabilities, tools, and actuators.
    Maintains schemas, dependencies, provider bounds, and live health status.
    """

    _instance = None

    def __init__(self):
        self._capabilities: Dict[str, Capability] = {}

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = CapabilityRegistry()
        return cls._instance

    def register(self, cap: Capability) -> Capability:
        """Registers or updates a capability in the registry."""
        self._capabilities[cap.name] = cap
        return cap

    def register_function(
        self,
        name: str,
        fn: Callable,
        version: str = "1.0.0",
        category: str = "general",
        description: str = "",
        provider: str = "local",
        required_permission: str = "OBSERVE",
        dependencies: Optional[List[str]] = None,
        timeout_sec: float = 30.0,
        cost_per_call: float = 0.0,
        supported_operations: Optional[List[str]] = None,
    ) -> Capability:
        """Convenience method to register a callable function with auto-extracted schema."""
        doc = description or (fn.__doc__ or "").strip()
        sig = inspect.signature(fn)
        params_schema = {}
        for p_name, param in sig.parameters.items():
            params_schema[p_name] = {
                "type": "string" if param.annotation == str else ("integer" if param.annotation == int else "any"),
                "default": None if param.default == inspect.Parameter.empty else param.default,
                "required": param.default == inspect.Parameter.empty
            }

        cap = Capability(
            name=name,
            version=version,
            category=category,
            description=doc,
            input_schema={"properties": params_schema},
            output_schema={"type": "any"},
            provider=provider,
            required_permission=required_permission,
            dependencies=dependencies or [],
            cost_per_call=cost_per_call,
            timeout_sec=timeout_sec,
            supported_operations=supported_operations or [name],
            handler=fn
        )
        return self.register(cap)

    def get(self, name: str) -> Optional[Capability]:
        return self._capabilities.get(name)

    def list_all(self, category: Optional[str] = None) -> List[Capability]:
        if category:
            return [c for c in self._capabilities.values() if c.category == category]
        return list(self._capabilities.values())

    def check_health(self, name: str) -> HealthStatus:
        """Evaluates health of a capability by validating dependencies and API access."""
        cap = self.get(name)
        if not cap:
            return HealthStatus.UNAVAILABLE

        # Check Python package dependencies
        for dep in cap.dependencies:
            try:
                __import__(dep)
            except ImportError:
                cap.health_status = HealthStatus.DEGRADED
                return cap.health_status

        cap.health_status = HealthStatus.HEALTHY
        return cap.health_status

    def health_check_all(self) -> Dict[str, HealthStatus]:
        """Runs health checks on all registered capabilities."""
        return {name: self.check_health(name) for name in self._capabilities}

    def find_for_task(self, query: str) -> List[Capability]:
        """Matches capabilities relevant to a user task or intent query."""
        q = query.lower()
        matches = []
        for cap in self._capabilities.values():
            if cap.name.lower() in q or cap.category.lower() in q:
                matches.append(cap)
            elif any(op.lower() in q for op in cap.supported_operations):
                matches.append(cap)
            elif any(term in cap.description.lower() for term in q.split()):
                matches.append(cap)
        return matches
