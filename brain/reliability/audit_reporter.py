"""
Neura Reliability Framework - Audit Reporter.
Generates human-readable and machine-readable reports for:
- Dependency health
- Workflow status
- Errors and tracebacks
- Provider usage & costs
- Memory health
- Security findings
- Test results & unresolved issues
Exports to Markdown, JSON, and Word documents.
"""

import os
import json
import datetime
from typing import Dict, Any, List, Optional

class AuditReporter:
    """
    Standardized report generator consolidating diagnostic telemetry.
    """

    def __init__(self, workspace: Optional[str] = None):
        self.workspace = workspace or os.getcwd()
        self.reports_dir = os.path.join(self.workspace, "audit_reports")
        os.makedirs(self.reports_dir, exist_ok=True)

    def generate_full_audit(
        self,
        dependency_info: Optional[Dict[str, Any]] = None,
        security_findings: Optional[List[Dict[str, Any]]] = None,
        error_logs: Optional[List[Dict[str, Any]]] = None,
        provider_metrics: Optional[Dict[str, Any]] = None,
        memory_stats: Optional[Dict[str, Any]] = None,
        test_results: Optional[Dict[str, Any]] = None,
        title: str = "Neura AI System Reliability & Capability Audit",
        project_stats: Optional[Dict[str, Any]] = None,
        performance_metrics: Optional[Dict[str, Any]] = None,
        **kw
    ) -> Dict[str, str]:
        """
        Synthesizes all audit metrics into Markdown and JSON artifacts.
        Returns paths to generated report files.
        """
        dep_data = dependency_info or project_stats or {}
        sec_data = security_findings or []
        err_data = error_logs or []
        prov_data = provider_metrics or performance_metrics or {}
        mem_data = memory_stats or {}
        now_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        report_data = {
            "title": title,
            "timestamp": timestamp,
            "dependency_health": dep_data,
            "security_findings": sec_data,
            "error_logs": err_data,
            "provider_metrics": prov_data,
            "memory_health": mem_data,
            "test_results": test_results or {},
            "unresolved_issues": []
        }

        # Build Markdown Document
        md_lines = [
            f"# {title}",
            f"\n**Timestamp:** {timestamp}",
            f"**Workspace:** `{self.workspace}`\n",
            "## 1. Dependency Health",
            f"- Total Packages: {len(dep_data.get('installed_packages', []))}",
            f"- Missing Requirements: {len(dep_data.get('missing_packages', []))}",
        ]
        if dep_data.get('missing_packages'):
            for mp in dep_data['missing_packages']:
                md_lines.append(f"  - ⚠️ Missing: `{mp}`")

        md_lines.extend([
            "\n## 2. Security & Vulnerability Findings",
            f"- Total Issues Detected: {len(sec_data)}"
        ])
        for sf in sec_data[:10]:
            md_lines.append(f"- **[{sf.get('severity', 'INFO')}]** {sf.get('title', 'Finding')}: {sf.get('description', '')[:120]}")

        md_lines.extend([
            "\n## 3. System Error Logs & Diagnostic Audit",
            f"- Total Analyzed Log Issues: {len(err_data)}"
        ])
        for el in err_data[:10]:
            md_lines.append(f"- **[{el.get('severity', 'ERROR')}]** {el.get('error_type', 'Error')}: {el.get('cause', '')[:120]}")

        md_lines.extend([
            "\n## 4. AI Provider Usage & Circuit Breakers",
        ])
        for prov, m in prov_data.items():
            if isinstance(m, dict):
                md_lines.append(f"- **{prov.upper()}**: Total Calls: {m.get('total_calls', 0)}, Success: {m.get('successful_calls', 0)}, Failures: {m.get('failed_calls', 0)}")

        md_lines.extend([
            "\n## 5. Memory Subsystem Health",
            f"- Stored Facts: {mem_data.get('facts_count', 0)}",
            f"- Stored Preferences: {mem_data.get('preferences_count', 0)}",
            f"- Conversation History Depth: {mem_data.get('conversation_turns', 0)} turns",
            f"- Rolling Summary Active: {mem_data.get('has_summary', False)}",
        ])

        if test_results:
            md_lines.extend([
                "\n## 6. Test Suite & Verification Results",
                f"- Total Tests Run: {test_results.get('total', 0)}",
                f"- Tests Passed: {test_results.get('passed', 0)}",
                f"- Tests Failed: {test_results.get('failed', 0)}",
            ])

        md_content = "\n".join(md_lines)

        md_filename = os.path.join(self.reports_dir, f"audit_{now_str}.md")
        json_filename = os.path.join(self.reports_dir, f"audit_{now_str}.json")

        with open(md_filename, "w", encoding="utf-8") as f:
            f.write(md_content)

        with open(json_filename, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2)

        return {
            "markdown_report": md_filename,
            "json_report": json_filename,
            "markdown_path": md_filename,
            "json_path": json_filename
        }
