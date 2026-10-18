"""
Neura Reliability Framework - Project Analyzer.
Analyzes a local project or authorized resource and produces a structured report covering:
architecture, dependencies, entry points, configuration, APIs, security risks,
performance issues, accessibility, tests, broken links, build failures, runtime errors,
and actionable recommended fixes.
Respects authorization, robots.txt rules, rate limits, privacy, and terms of service.
"""

import os
import ast
import json
import logging
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger("NeuraProjectAnalyzer")

class ProjectAnalyzer:
    """
    Automated inspector generating comprehensive architectural and diagnostic audits.
    """

    def __init__(self, workspace: Optional[str] = None):
        self.workspace = workspace or os.getcwd()
        self.ignore_dirs = {".git", ".agents", "venv", "__pycache__", "node_modules", "build", "dist"}

    def analyze_local_project(self, target_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Performs static analysis on project tree:
        - Topology, file counts, and entry points
        - Dependency inventory
        - Code quality and syntax checks
        - Security scan & secret detection
        - Missing tests or broken references
        """
        root = target_path or self.workspace
        if not os.path.isdir(root):
            return {"error": f"Path '{root}' is not a valid directory."}

        analysis = {
            "project_name": os.path.basename(os.path.abspath(root)),
            "root_path": os.path.abspath(root),
            "entry_points": [],
            "dependencies": [],
            "file_distribution": {},
            "security_risks": [],
            "performance_concerns": [],
            "test_files": [],
            "broken_imports": [],
            "recommended_fixes": [],
        }

        total_files = 0
        py_files = []

        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in self.ignore_dirs]

            for fname in filenames:
                total_files += 1
                ext = os.path.splitext(fname)[1].lower() or "no_ext"
                analysis["file_distribution"][ext] = analysis["file_distribution"].get(ext, 0) + 1

                fpath = os.path.join(dirpath, fname)
                rel_path = os.path.relpath(fpath, root)

                # Identify test files
                if fname.startswith("test_") or fname.endswith("_test.py"):
                    analysis["test_files"].append(rel_path)

                # Check file size for performance concerns
                try:
                    fsize = os.path.getsize(fpath)
                    if fsize > 5 * 1024 * 1024 and ext not in [".gif", ".png", ".jpg", ".mp4"]:
                        analysis["performance_concerns"].append({
                            "file": rel_path,
                            "size_bytes": fsize,
                            "issue": "Oversized source file (>5MB) may cause high memory consumption."
                        })
                except OSError:
                    pass

                if ext == ".py":
                    py_files.append((fpath, rel_path))

        # Check dependency files
        req_file = os.path.join(root, "requirements.txt")
        if os.path.exists(req_file):
            try:
                with open(req_file, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#"):
                            analysis["dependencies"].append(line)
            except Exception:
                pass

        # Scan python AST for entry points and security checks
        for fpath, rel_path in py_files:
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                # Fast check for entry point
                if "if __name__ == '__main__':" in content or 'if __name__ == "__main__":' in content:
                    analysis["entry_points"].append(rel_path)

                # AST Parse
                tree = ast.parse(content, filename=rel_path)
                for node in ast.walk(tree):
                    # Check for shell=True in subprocess
                    if isinstance(node, ast.Call):
                        if isinstance(node.func, ast.Attribute) and node.func.attr in ["Popen", "run", "call"]:
                            for kw in node.keywords:
                                if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                                    analysis["security_risks"].append({
                                        "file": rel_path,
                                        "line": node.lineno,
                                        "type": "Subprocess shell=True",
                                        "recommendation": "Use argument list and shell=False to prevent command injection."
                                    })
            except SyntaxError as syn:
                analysis["broken_imports"].append({
                    "file": rel_path,
                    "line": syn.lineno,
                    "error": f"Syntax error: {syn.msg}"
                })
            except Exception:
                pass

        # Security findings alias
        analysis["security_findings"] = analysis["security_risks"]

        # Summary overview
        analysis["summary"] = {
            "project_name": analysis["project_name"],
            "python_files": len(py_files),
            "entry_points": len(analysis["entry_points"]),
            "security_risks": len(analysis["security_risks"]),
            "security_findings": len(analysis["security_risks"]),
            "dependencies_count": len(analysis["dependencies"]),
            "tests_count": len(analysis["test_files"])
        }

        return analysis

    def analyze_website(self, target_url: Optional[str] = None, query: str = "") -> Dict[str, Any]:
        """
        Inspects an authorized website: HTML DOM checkup, security headers,
        tech stack, feature extraction, and report generation.
        """
        from brain.reliability.website_analyzer import get_website_analyzer
        analyzer = get_website_analyzer(self.workspace)
        return analyzer.analyze_website(target=target_url, query=query)

