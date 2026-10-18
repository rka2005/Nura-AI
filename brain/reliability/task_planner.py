"""
Neura Reliability Framework - Task Planner.
Converts user requests into validated executable steps with dependencies, retries,
fallback options, and completion criteria.
"""

import time
import uuid
from enum import Enum
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from brain.reliability.capability_registry import CapabilityRegistry, HealthStatus

class StepStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    FALLBACK = "FALLBACK"

@dataclass
class RetryPolicy:
    max_retries: int = 2
    delay_sec: float = 1.0
    backoff_multiplier: float = 2.0
    retry_on_exceptions: List[str] = field(default_factory=lambda: ["TimeoutError", "ConnectionError", "OSError"])

@dataclass
class TaskStep:
    step_id: str
    tool_name: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)  # step_ids that must complete before this step
    retry_policy: RetryPolicy = field(default_factory=RetryPolicy)
    fallback_step_id: Optional[str] = None
    completion_criteria: Optional[str] = None              # Condition or output assertion
    timeout_sec: float = 30.0
    status: StepStatus = StepStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    started_at: Optional[float] = None
    completed_at: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["status"] = self.status.value if isinstance(self.status, StepStatus) else str(self.status)
        return d

@dataclass
class TaskPlan:
    plan_id: str
    goal: str
    steps: List[TaskStep] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "goal": self.goal,
            "created_at": self.created_at,
            "steps": [s.to_dict() for s in self.steps],
            "metadata": self.metadata,
        }

    def validate_dag(self) -> Tuple[bool, str]:
        """Validates that step dependencies form a Directed Acyclic Graph with no circular loops."""
        step_ids = {s.step_id for s in self.steps}
        for s in self.steps:
            for dep in s.dependencies:
                if dep not in step_ids:
                    return False, f"Step '{s.step_id}' depends on non-existent step '{dep}'."

        # Detect cycles using depth-first search
        visited = set()
        rec_stack = set()

        adj = {s.step_id: s.dependencies for s in self.steps}

        def _dfs(node):
            visited.add(node)
            rec_stack.add(node)
            for neighbor in adj.get(node, []):
                if neighbor not in visited:
                    if _dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            rec_stack.remove(node)
            return False

        for sid in step_ids:
            if sid not in visited:
                if _dfs(sid):
                    return False, f"Circular dependency cycle detected involving step '{sid}'."

        return True, "DAG validated successfully."


class TaskPlanner:
    """
    Synthesizes and validates structured task plans from natural language requests.
    """

    def __init__(self, registry: Optional[CapabilityRegistry] = None):
        self.registry = registry or CapabilityRegistry.get_instance()

    def plan_task(self, user_goal: str, context: Optional[Dict[str, Any]] = None) -> TaskPlan:
        """
        Creates a structured execution plan for a user goal.
        Matches appropriate capabilities and establishes order and fallback paths.
        """
        context = context or {}
        plan_id = f"plan_{int(time.time()*1000)}_{uuid.uuid4().hex[:6]}"
        steps: List[TaskStep] = []

        q_lower = user_goal.lower()

        # 1. Image or Poster generation and editing
        if any(w in q_lower for w in ["generate image", "create image", "generate poster", "create poster", "poster of", "edit image", "draw", "picture of"]):
            steps.append(TaskStep(
                step_id="step_gen_img",
                tool_name="image_generation",
                parameters={"prompt": user_goal, "context": context},
                timeout_sec=45.0,
                completion_criteria="output_image_exists",
                fallback_step_id="step_gen_img_fallback"
            ))
            steps.append(TaskStep(
                step_id="step_gen_img_fallback",
                tool_name="image_generation_local",
                parameters={"prompt": user_goal, "context": context},
                timeout_sec=20.0,
                dependencies=[]
            ))

        # 2. Music or audio generation
        elif any(w in q_lower for w in ["generate music", "compose music", "compose song", "create song", "create a song", "song about", "music for", "lyrics"]):
            steps.append(TaskStep(
                step_id="step_gen_lyrics",
                tool_name="music_lyrics_generation",
                parameters={"prompt": user_goal},
                timeout_sec=25.0
            ))
            steps.append(TaskStep(
                step_id="step_gen_audio",
                tool_name="music_audio_synthesis",
                parameters={"goal": user_goal},
                dependencies=["step_gen_lyrics"],
                timeout_sec=40.0
            ))

        # 3. Video assembly from images
        elif any(w in q_lower for w in ["assemble video", "create video", "compile video", "video from"]):
            steps.append(TaskStep(
                step_id="step_assemble_video",
                tool_name="video_assembly",
                parameters={"prompt": user_goal, "context": context},
                timeout_sec=60.0
            ))

        # 4. Presentation deck generation
        elif any(w in q_lower for w in ["presentation", "slide deck", "slides"]):
            steps.append(TaskStep(
                step_id="step_gen_presentation",
                tool_name="presentation_deck",
                parameters={"deck_title": user_goal, "context": context},
                timeout_sec=30.0
            ))

        # 5. Document / Word report generation
        elif any(w in q_lower for w in ["document", "docx", "word document", "formal report"]):
            steps.append(TaskStep(
                step_id="step_gen_document",
                tool_name="document_generation",
                parameters={"title": user_goal, "context": context},
                timeout_sec=30.0
            ))

        # 6. Website analysis & technical inspection
        elif any(w in q_lower for w in ["analyze website", "analyze this website", "website analysis", "inspect website", "features of website", "website features", "school website"]):
            steps.append(TaskStep(
                step_id="step_analyze_website",
                tool_name="website_analysis",
                parameters={"target_url": context.get("target"), "query": user_goal, "context": context},
                timeout_sec=60.0
            ))

        # 7. Project test & analysis
        elif any(w in q_lower for w in ["test project", "test this project", "project test", "inspect code", "project analysis"]):
            steps.append(TaskStep(
                step_id="step_inspect_structure",
                tool_name="project_analysis",
                parameters={"target_path": context.get("target_name")},
                timeout_sec=40.0
            ))


        # 7. General single-action or conversational query
        else:
            steps.append(TaskStep(
                step_id="step_direct_exec",
                tool_name="conversational_or_tool_execution",
                parameters={"query": user_goal, "context": context},
                timeout_sec=30.0
            ))

        plan = TaskPlan(
            plan_id=plan_id,
            goal=user_goal,
            steps=steps,
            metadata={"context": context}
        )
        valid, msg = plan.validate_dag()
        if not valid:
            raise ValueError(f"Invalid TaskPlan generated: {msg}")

        return plan
