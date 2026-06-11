"""
Cluster Auto-Discovery - OpenMosix-style for Kubernetes

Automatically discovers:
- Kubernetes nodes with Ollama
- Available LLM models
- Resource availability (CPU, RAM, GPU)
- Load balancing for distributed LLM inference
"""

import asyncio
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum
import subprocess
import json


class NodeStatus(str, Enum):
    """Node health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    OFFLINE = "offline"


@dataclass
class OllamaNode:
    """Represents a node running Ollama"""
    name: str
    ip: str
    port: int = 11434
    models: List[str] = None
    status: NodeStatus = NodeStatus.HEALTHY
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    gpu_available: bool = False
    current_load: int = 0  # Number of active requests


class ClusterDiscovery:
    """
    Auto-discovers Ollama nodes in Kubernetes cluster
    OpenMosix-style: zero configuration, automatic load balancing
    """

    def __init__(self, namespace: str = "serveradmin"):
        """
        Initialize cluster discovery

        Args:
            namespace: Kubernetes namespace to scan
        """
        self.namespace = namespace
        self.nodes: Dict[str, OllamaNode] = {}
        self._discovery_interval = 30  # seconds

    async def discover(self) -> List[OllamaNode]:
        """
        Auto-discover all Ollama nodes in cluster
        Returns list of discovered nodes
        """
        # Get all pods with label app=ollama
        try:
            result = subprocess.run(
                [
                    "kubectl", "get", "pods",
                    "-n", self.namespace,
                    "-l", "app=ollama",
                    "-o", "json"
                ],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode != 0:
                print(f"Warning: Could not discover nodes: {result.stderr}")
                return []

            pods_data = json.loads(result.stdout)
            discovered_nodes = []

            for pod in pods_data.get("items", []):
                node = await self._analyze_pod(pod)
                if node:
                    discovered_nodes.append(node)
                    self.nodes[node.name] = node

            print(f"✓ Discovered {len(discovered_nodes)} Ollama nodes")
            return discovered_nodes

        except Exception as e:
            print(f"Discovery error: {e}")
            return []

    async def _analyze_pod(self, pod_data: Dict) -> Optional[OllamaNode]:
        """Analyze a pod to extract Ollama node information"""
        try:
            metadata = pod_data.get("metadata", {})
            spec = pod_data.get("spec", {})
            status_data = pod_data.get("status", {})

            # Get pod IP
            pod_ip = status_data.get("podIP")
            if not pod_ip:
                return None

            # Get pod name
            pod_name = metadata.get("name")

            # Check if pod is running
            phase = status_data.get("phase")
            if phase != "Running":
                return None

            # Create node
            node = OllamaNode(
                name=pod_name,
                ip=pod_ip,
                status=NodeStatus.HEALTHY
            )

            # Discover available models
            node.models = await self._discover_models(node)

            # Get resource usage
            node.cpu_usage, node.memory_usage = await self._get_resource_usage(pod_name)

            # Check for GPU
            node.gpu_available = await self._check_gpu(pod_name)

            return node

        except Exception as e:
            print(f"Error analyzing pod: {e}")
            return None

    async def _discover_models(self, node: OllamaNode) -> List[str]:
        """Discover available models on a node"""
        try:
            # Port-forward to pod
            result = subprocess.run(
                [
                    "kubectl", "exec",
                    "-n", self.namespace,
                    node.name,
                    "--", "ollama", "list"
                ],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                # Parse ollama list output
                lines = result.stdout.strip().split("\n")[1:]  # Skip header
                models = []
                for line in lines:
                    if line.strip():
                        model_name = line.split()[0]
                        models.append(model_name)
                return models

        except Exception as e:
            print(f"Could not discover models on {node.name}: {e}")

        return []

    async def _get_resource_usage(self, pod_name: str) -> tuple[float, float]:
        """Get CPU and memory usage of a pod"""
        try:
            result = subprocess.run(
                [
                    "kubectl", "top", "pod",
                    pod_name,
                    "-n", self.namespace
                ],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                # Parse kubectl top output
                lines = result.stdout.strip().split("\n")
                if len(lines) > 1:
                    parts = lines[1].split()
                    cpu = parts[1].rstrip("m")  # Remove 'm' suffix
                    memory = parts[2].rstrip("Mi")  # Remove 'Mi' suffix
                    return float(cpu) / 1000, float(memory)

        except Exception:
            pass

        return 0.0, 0.0

    async def _check_gpu(self, pod_name: str) -> bool:
        """Check if pod has GPU access"""
        try:
            result = subprocess.run(
                [
                    "kubectl", "exec",
                    "-n", self.namespace,
                    pod_name,
                    "--", "nvidia-smi"
                ],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False

    def select_best_node(self, model_required: str) -> Optional[OllamaNode]:
        """
        Select best node for inference (OpenMosix-style load balancing)

        Selection criteria:
        1. Has required model
        2. Lowest current load
        3. Best resources (GPU > CPU)
        4. Healthy status
        """
        candidates = []

        for node in self.nodes.values():
            if node.status != NodeStatus.HEALTHY:
                continue

            if model_required not in node.models:
                continue

            candidates.append(node)

        if not candidates:
            return None

        # Sort by load, then GPU availability, then CPU usage
        candidates.sort(
            key=lambda n: (
                n.current_load,
                not n.gpu_available,  # GPU nodes first
                n.cpu_usage
            )
        )

        return candidates[0]

    async def migrate_task(self, task_id: str, from_node: str, to_node: str):
        """
        Migrate a running LLM task from one node to another
        (OpenMosix-style process migration)
        """
        # This would involve:
        # 1. Save current inference state
        # 2. Cancel on source node
        # 3. Resume on target node
        # TODO: Implement stateful migration
        pass

    async def auto_heal(self):
        """
        Automatic healing - redistribute load if node fails
        (OpenMosix-style automatic recovery)
        """
        for node_name, node in self.nodes.items():
            # Check node health
            is_healthy = await self._health_check(node)

            if not is_healthy and node.status == NodeStatus.HEALTHY:
                # Node just went down
                print(f"⚠️  Node {node_name} is DOWN - migrating workload")
                node.status = NodeStatus.OFFLINE

                # Redistribute its tasks to other nodes
                # TODO: Implement task redistribution

            elif is_healthy and node.status == NodeStatus.OFFLINE:
                # Node came back online
                print(f"✓ Node {node_name} is back ONLINE")
                node.status = NodeStatus.HEALTHY

    async def _health_check(self, node: OllamaNode) -> bool:
        """Check if node is healthy"""
        try:
            result = subprocess.run(
                [
                    "kubectl", "exec",
                    "-n", self.namespace,
                    node.name,
                    "--", "curl", "-s",
                    f"http://localhost:{node.port}/api/tags"
                ],
                capture_output=True,
                timeout=3
            )
            return result.returncode == 0
        except Exception:
            return False

    async def continuous_discovery(self):
        """
        Continuous discovery loop (background task)
        Re-discovers nodes every N seconds
        """
        while True:
            await self.discover()
            await self.auto_heal()
            await asyncio.sleep(self._discovery_interval)


# Example usage
if __name__ == "__main__":
    async def main():
        discovery = ClusterDiscovery(namespace="serveradmin")

        print("🔍 Discovering Ollama nodes in cluster...")
        nodes = await discovery.discover()

        print(f"\n📊 Discovered Nodes:\n")
        for node in nodes:
            gpu_icon = "🎮" if node.gpu_available else "  "
            print(f"{gpu_icon} {node.name}")
            print(f"   IP: {node.ip}")
            print(f"   Models: {', '.join(node.models)}")
            print(f"   CPU: {node.cpu_usage:.1f}% | RAM: {node.memory_usage:.0f}MB")
            print(f"   Load: {node.current_load} tasks")
            print()

        # Select best node for inference
        best_node = discovery.select_best_node("codellama:7b-instruct-q4_K_M")
        if best_node:
            print(f"✓ Best node for inference: {best_node.name}")

    asyncio.run(main())
