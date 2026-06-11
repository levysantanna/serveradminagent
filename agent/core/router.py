"""
Decision Router - Intelligent task routing based on complexity

Routes tasks to either:
- Local LLM (Ollama) for simple, routine operations
- Claude Code API for complex analysis and debugging
"""

import re
from typing import Dict, Literal
from dataclasses import dataclass
from enum import Enum


class TaskComplexity(str, Enum):
    """Task complexity levels"""
    SIMPLE = "simple"        # Local LLM can handle
    MODERATE = "moderate"    # Try local, fallback to Claude
    COMPLEX = "complex"      # Requires Claude Code
    CRITICAL = "critical"    # Requires Claude + human approval


@dataclass
class TaskClassification:
    """Result of task classification"""
    complexity: TaskComplexity
    confidence: float  # 0.0 to 1.0
    reasoning: str
    recommended_agent: Literal["local", "claude", "hybrid"]
    recommended_model: str  # Specific model name
    estimated_tokens: int


class TaskRouter:
    """
    Intelligent router that classifies task complexity
    and decides which agent to use
    """

    # Available models by tier
    MODELS = {
        "fast": "phi3.5:3.8b-mini-instruct-q4_K_M",      # Ultra-fast, simple tasks
        "balanced": "deepseek-coder:6.7b-instruct-q4_K_M",  # Best for sysadmin
        "fallback": "codellama:7b-instruct-q4_K_M",      # If DeepSeek unavailable
    }

    # Keywords indicating simple tasks
    SIMPLE_KEYWORDS = [
        "list", "show", "get", "check", "status", "describe",
        "restart", "start", "stop", "scale", "logs", "events",
        "pods", "services", "deployments", "nodes",
    ]

    # Keywords indicating complex tasks
    COMPLEX_KEYWORDS = [
        "why", "analyze", "debug", "troubleshoot", "investigate",
        "root cause", "performance", "slow", "incident", "postmortem",
        "optimize", "refactor", "security", "audit", "compliance",
        "migration", "architecture", "design",
    ]

    # Critical operations requiring human approval
    CRITICAL_KEYWORDS = [
        "delete", "remove", "drop", "destroy", "terminate",
        "production", "prod", "critical", "all namespaces",
    ]

    def __init__(self):
        """Initialize the router"""
        self.classification_cache = {}

    def classify_task(self, task: str) -> TaskClassification:
        """
        Classify a task based on its complexity

        Args:
            task: Natural language task description

        Returns:
            TaskClassification with complexity level and routing decision
        """
        # Check cache
        if task in self.classification_cache:
            return self.classification_cache[task]

        task_lower = task.lower()

        # Count keyword matches
        simple_score = sum(1 for kw in self.SIMPLE_KEYWORDS if kw in task_lower)
        complex_score = sum(1 for kw in self.COMPLEX_KEYWORDS if kw in task_lower)
        critical_score = sum(1 for kw in self.CRITICAL_KEYWORDS if kw in task_lower)

        # Check for question words (often indicates analysis needed)
        question_words = ["why", "how", "what caused", "what's wrong", "analyze"]
        has_question = any(qw in task_lower for qw in question_words)

        # Check for multiple services/resources (indicates complexity)
        resource_mentions = len(re.findall(r'\b(pod|service|deployment|node|namespace)\b', task_lower))

        # Classify
        if critical_score > 0:
            complexity = TaskComplexity.CRITICAL
            agent = "claude"
            model = "claude-code-api"
            confidence = 0.95
            reasoning = f"Critical operation detected: requires human approval"

        elif complex_score >= 2 or (has_question and complex_score >= 1):
            complexity = TaskComplexity.COMPLEX
            agent = "claude"
            model = "claude-code-api"
            confidence = 0.85
            reasoning = f"Complex analysis required: {complex_score} complex indicators"

        elif complex_score == 1 or (simple_score > 0 and resource_mentions > 2):
            complexity = TaskComplexity.MODERATE
            agent = "hybrid"
            model = self.MODELS["balanced"]  # DeepSeek Coder
            confidence = 0.7
            reasoning = f"Moderate complexity: will try local first, fallback to Claude"

        elif simple_score >= 2 or (simple_score == 1 and not has_question):
            complexity = TaskComplexity.SIMPLE
            agent = "local"
            model = self.MODELS["fast"]  # Phi-3.5 Mini (fastest)
            confidence = 0.9
            reasoning = f"Simple operation: {simple_score} simple indicators"

        else:
            # Default to moderate if unclear
            complexity = TaskComplexity.MODERATE
            agent = "hybrid"
            model = self.MODELS["balanced"]
            confidence = 0.6
            reasoning = "Unclear complexity: using hybrid approach"

        # Estimate token usage
        estimated_tokens = self._estimate_tokens(task, complexity)

        result = TaskClassification(
            complexity=complexity,
            confidence=confidence,
            reasoning=reasoning,
            recommended_agent=agent,
            recommended_model=model,
            estimated_tokens=estimated_tokens
        )

        # Cache result
        self.classification_cache[task] = result

        return result

    def _estimate_tokens(self, task: str, complexity: TaskComplexity) -> int:
        """Estimate token usage for this task"""
        base_tokens = len(task.split()) * 1.3  # Rough estimate

        multipliers = {
            TaskComplexity.SIMPLE: 1.5,
            TaskComplexity.MODERATE: 3.0,
            TaskComplexity.COMPLEX: 10.0,
            TaskComplexity.CRITICAL: 15.0,
        }

        return int(base_tokens * multipliers[complexity])

    def should_use_local(self, classification: TaskClassification) -> bool:
        """Determine if local LLM should be used"""
        return classification.recommended_agent in ["local", "hybrid"]

    def should_use_claude(self, classification: TaskClassification) -> bool:
        """Determine if Claude Code should be used"""
        return classification.recommended_agent in ["claude"]

    def requires_approval(self, classification: TaskClassification) -> bool:
        """Determine if human approval is required"""
        return classification.complexity == TaskComplexity.CRITICAL


# Example usage
if __name__ == "__main__":
    router = TaskRouter()

    test_tasks = [
        "list all pods in default namespace",
        "restart nginx deployment",
        "why is my API so slow?",
        "analyze the incident from 2 hours ago",
        "delete all pods in production",
        "check logs of postgres pod",
        "troubleshoot connection timeout errors across 3 services",
    ]

    print("Task Router Classification Examples:\n")
    print("=" * 80)

    for task in test_tasks:
        result = router.classify_task(task)
        print(f"\nTask: {task}")
        print(f"  Complexity: {result.complexity.value}")
        print(f"  Agent: {result.recommended_agent}")
        print(f"  Model: {result.recommended_model}")
        print(f"  Confidence: {result.confidence:.0%}")
        print(f"  Reasoning: {result.reasoning}")
        print(f"  Est. Tokens: {result.estimated_tokens}")

        if result.complexity == TaskComplexity.CRITICAL:
            print(f"  ⚠️  REQUIRES HUMAN APPROVAL")
