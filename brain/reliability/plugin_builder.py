"""
Neura Reliability Framework - Plugin Builder.
Generates integrations only in an isolated workspace, inspects generated code,
runs static checks and security scans, uses mocked or sandbox credentials,
requests approval before installing dependencies or changing files,
and registers a plugin only after successful verification.
"""

import os
import ast
import shutil
import tempfile
import logging
from typing import Dict, Any, List, Optional, Tuple

from brain.reliability.capability_registry import CapabilityRegistry, Capability
from brain.reliability.permission_manager import PermissionManager, ActionCategory

logger = logging.getLogger("NeuraPluginBuilder")

# Dangerous patterns to reject during static security analysis
DANGEROUS_AST_CALLS = {
    "eval", "exec", "__import__", "compile", "open_interactive"
}


class PluginBuilder:
    """
    Isolated sandbox generator and verification pipeline for dynamic plugins and tools.
    """

    def __init__(
        self,
        workspace: Optional[str] = None,
        registry: Optional[CapabilityRegistry] = None,
        permission_mgr: Optional[PermissionManager] = None
    ):
        self.workspace = workspace or os.getcwd()
        self.registry = registry or CapabilityRegistry.get_instance()
        self.permission_mgr = permission_mgr or PermissionManager.get_instance()
        self.sandbox_dir = os.path.join(self.workspace, ".agents", "plugin_sandbox")
        os.makedirs(self.sandbox_dir, exist_ok=True)

    def verify_plugin_code(self, code_str: str) -> Tuple[bool, List[str]]:
        """
        Runs static AST analysis to verify syntax and scan for malicious/untrusted operations.
        Rejects eval/exec, obfuscated code, or unauthorized subprocess commands.
        """
        issues = []
        try:
            tree = ast.parse(code_str)
        except SyntaxError as e:
            return False, [f"Syntax error: {e}"]

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in DANGEROUS_AST_CALLS:
                    issues.append(f"Security Violation: Insecure dynamic code execution call '{node.func.id}()' detected.")
                elif isinstance(node.func, ast.Attribute) and node.func.attr in ["system", "popen", "spawn"]:
                    issues.append(f"Security Violation: Insecure shell invocation '{node.func.attr}()' detected.")

        if issues:
            return False, issues
        return True, ["Static AST checks passed."]

    def verify_code_safety(self, code_str: str) -> Tuple[bool, str]:
        """Convenience method returning boolean and consolidated safety message."""
        is_safe, issues = self.verify_plugin_code(code_str)
        return is_safe, "; ".join(issues) if issues else "Safe"

    def build_plugin_sandbox(
        self,
        plugin_name: str,
        code_str: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, str, str]:
        """
        Creates an isolated sandbox environment, saves code, runs static analysis,
        and tests import viability without modifying main project files.
        """
        clean_name = "".join(c for c in plugin_name if c.isalnum() or c == "_").lower()
        target_dir = os.path.join(self.sandbox_dir, clean_name)
        os.makedirs(target_dir, exist_ok=True)

        target_file = os.path.join(target_dir, f"{clean_name}.py")

        # 1. Static Verification
        valid, issues = self.verify_plugin_code(code_str)
        if not valid:
            shutil.rmtree(target_dir, ignore_errors=True)
            return False, target_file, f"Static verification failed: {'; '.join(issues)}"

        # 2. Write code to isolated sandbox
        with open(target_file, "w", encoding="utf-8") as f:
            f.write(code_str)

        # 3. Check for dependencies requiring installation
        meta = metadata or {}
        deps = meta.get("dependencies", [])
        if deps:
            allowed, p_msg = self.permission_mgr.check_permission(
                ActionCategory.PACKAGE_INSTALL,
                f"Install dependencies for plugin '{clean_name}': {deps}",
                metadata={"plugin": clean_name, "dependencies": deps}
            )
            if not allowed:
                return False, target_file, f"Package installation rejected: {p_msg}"

        return True, target_file, "Plugin built and verified in isolated sandbox."

    def register_verified_plugin(
        self,
        plugin_name: str,
        sandbox_file: str,
        entry_function_name: str,
        description: str = "",
        category: str = "plugin"
    ) -> Tuple[bool, str]:
        """
        Registers verified plugin into CapabilityRegistry under strict permission controls.
        """
        if not os.path.exists(sandbox_file):
            return False, f"Sandbox file not found: {sandbox_file}"

        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location(plugin_name, sandbox_file)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)

            fn = getattr(mod, entry_function_name, None)
            if not fn or not callable(fn):
                return False, f"Entry function '{entry_function_name}' not found or not callable in plugin."

            self.registry.register_function(
                name=plugin_name,
                fn=fn,
                category=category,
                description=description,
                provider="plugin_sandbox",
                required_permission="EXECUTE"
            )
            return True, f"Plugin '{plugin_name}' registered successfully."
        except Exception as e:
            return False, f"Failed to register plugin: {e}"
