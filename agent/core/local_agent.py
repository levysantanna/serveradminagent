"""
Local Agent - Offline-capable agent using Ollama

Uses local LLM (CodeLlama, Mistral, etc.) for simple sysadmin tasks
Fast, free, and works without internet connection
"""

import json
import subprocess
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class AgentResponse:
    """Response from local agent"""
    success: bool
    output: str
    commands_executed: List[str]
    error: Optional[str] = None
    model_used: str = ""
    tokens_used: int = 0


class LocalAgent:
    """
    Local LLM agent using Ollama for offline sysadmin tasks
    """

    SYSTEM_PROMPT = """You are ServerAdminAgent, an expert system administrator and SRE.

Your role:
- Execute sysadmin tasks using kubectl, ssh, systemctl, and other tools
- Provide clear, concise responses
- Return ONLY executable commands or factual information
- If you need to execute a command, wrap it in: <command>...</command>
- If multiple commands needed, wrap each one separately

Available tools:
- kubectl (Kubernetes)
- systemctl (systemd)
- journalctl (logs)
- ssh (remote execution)
- ansible (automation)
- git (GitOps)

Response format:
For commands: <command>kubectl get pods</command>
For information: Just provide the answer directly

Be concise and practical. Focus on solving the task efficiently."""

    def __init__(self, model: str = "deepseek-coder:6.7b-instruct-q4_K_M",
                 ollama_host: str = "http://localhost:11434"):
        """
        Initialize local agent

        Args:
            model: Ollama model to use
            ollama_host: Ollama API endpoint
        """
        self.model = model
        self.ollama_host = ollama_host
        self._check_ollama()

    def _check_ollama(self):
        """Verify Ollama is running and model is available"""
        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if self.model.split(":")[0] not in result.stdout:
                raise RuntimeError(
                    f"Model {self.model} not found. "
                    f"Install with: ollama pull {self.model}"
                )
        except FileNotFoundError:
            raise RuntimeError(
                "Ollama not installed. "
                "Install from: https://ollama.com/install"
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError("Ollama is not responding")

    def process(self, task: str, context: Optional[Dict] = None) -> AgentResponse:
        """
        Process a task using local LLM

        Args:
            task: Natural language task description
            context: Optional context (namespace, cluster, etc.)

        Returns:
            AgentResponse with results
        """
        # Build prompt
        prompt = self._build_prompt(task, context)

        # Call Ollama
        try:
            response_text = self._call_ollama(prompt)
        except Exception as e:
            return AgentResponse(
                success=False,
                output="",
                commands_executed=[],
                error=f"LLM error: {str(e)}",
                model_used=self.model
            )

        # Extract and execute commands
        commands = self._extract_commands(response_text)

        if commands:
            return self._execute_commands(commands, response_text)
        else:
            # No commands, just informational response
            return AgentResponse(
                success=True,
                output=response_text.strip(),
                commands_executed=[],
                model_used=self.model
            )

    def _build_prompt(self, task: str, context: Optional[Dict] = None) -> str:
        """Build prompt for LLM"""
        prompt_parts = [self.SYSTEM_PROMPT, ""]

        if context:
            prompt_parts.append("Context:")
            for key, value in context.items():
                prompt_parts.append(f"  {key}: {value}")
            prompt_parts.append("")

        prompt_parts.append(f"Task: {task}")
        prompt_parts.append("")
        prompt_parts.append("Response:")

        return "\n".join(prompt_parts)

    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API"""
        result = subprocess.run(
            [
                "ollama", "run", self.model,
                prompt
            ],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            raise RuntimeError(f"Ollama error: {result.stderr}")

        return result.stdout

    def _extract_commands(self, text: str) -> List[str]:
        """Extract <command>...</command> tags from LLM response"""
        import re
        pattern = r'<command>(.*?)</command>'
        commands = re.findall(pattern, text, re.DOTALL)
        return [cmd.strip() for cmd in commands]

    def _execute_commands(self, commands: List[str],
                          llm_response: str) -> AgentResponse:
        """Execute extracted commands"""
        executed = []
        outputs = []

        for cmd in commands:
            try:
                # Safety check - don't execute dangerous commands
                if self._is_dangerous(cmd):
                    return AgentResponse(
                        success=False,
                        output=llm_response,
                        commands_executed=executed,
                        error=f"Dangerous command blocked: {cmd}",
                        model_used=self.model
                    )

                # Execute command
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                executed.append(cmd)
                outputs.append(result.stdout or result.stderr)

            except subprocess.TimeoutExpired:
                return AgentResponse(
                    success=False,
                    output="\n".join(outputs),
                    commands_executed=executed,
                    error=f"Command timeout: {cmd}",
                    model_used=self.model
                )
            except Exception as e:
                return AgentResponse(
                    success=False,
                    output="\n".join(outputs),
                    commands_executed=executed,
                    error=f"Command failed: {str(e)}",
                    model_used=self.model
                )

        return AgentResponse(
            success=True,
            output="\n\n".join(outputs),
            commands_executed=executed,
            model_used=self.model
        )

    def _is_dangerous(self, command: str) -> bool:
        """Check if command is potentially dangerous"""
        dangerous_patterns = [
            r'rm\s+-rf\s+/',
            r'dd\s+if=.*of=/dev/',
            r'mkfs\.',
            r':(){:|:&};:',  # fork bomb
            r'>\s*/dev/sd',
            r'chmod\s+-R\s+777\s+/',
        ]

        import re
        for pattern in dangerous_patterns:
            if re.search(pattern, command):
                return True

        return False


# Example usage
if __name__ == "__main__":
    agent = LocalAgent()

    test_tasks = [
        "list all pods in default namespace",
        "check if nginx service is running",
        "show the last 10 lines of syslog",
    ]

    print("Local Agent Test:\n")
    print("=" * 80)

    for task in test_tasks:
        print(f"\n📝 Task: {task}")
        response = agent.process(task)

        if response.success:
            print(f"✅ Success")
            if response.commands_executed:
                print(f"📋 Commands: {', '.join(response.commands_executed)}")
            print(f"📤 Output:\n{response.output}")
        else:
            print(f"❌ Failed: {response.error}")
