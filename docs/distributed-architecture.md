# Distributed Architecture - OpenMosix-inspired

ServerAdminAgent uses a distributed architecture inspired by **OpenMosix**, enabling automatic discovery, load balancing, and process migration across Kubernetes nodes.

## 🎯 Core Concepts (from OpenMosix)

### 1. **Auto-Discovery**
Nodes automatically discover each other without manual configuration.

```
┌─────────────────────────────────────────────┐
│  kubectl discovers pods with label:         │
│  app=ollama                                 │
│                                             │
│  No manual configuration needed!            │
└─────────────────────────────────────────────┘
```

### 2. **Process Migration**
LLM inference tasks migrate between nodes automatically based on load.

```
Node 1: High load (5 tasks)
   ↓
   Migrate task → Node 2: Low load (1 task)
```

### 3. **Load Balancing**
Incoming requests distributed to least-loaded node.

```
Request → Router → Selects best node:
  1. Has required model ✓
  2. Lowest load        ✓
  3. GPU available      ✓
  4. Healthy status     ✓
```

### 4. **Automatic Healing**
If a node fails, its workload automatically migrates.

```
Node 2 crashes ❌
   ↓
Tasks migrate → Node 1 ✓ + Node 3 ✓
```

## 🏗️ Architecture

### Deployment

```yaml
---
# DaemonSet: Runs Ollama on every node
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: ollama
  namespace: serveradmin
spec:
  selector:
    matchLabels:
      app: ollama
  template:
    metadata:
      labels:
        app: ollama
    spec:
      containers:
      - name: ollama
        image: ollama/ollama:latest
        ports:
        - containerPort: 11434
        resources:
          limits:
            nvidia.com/gpu: 1  # If GPU available
        volumeMounts:
        - name: models
          mountPath: /root/.ollama
      volumes:
      - name: models
        hostPath:
          path: /var/lib/ollama
          type: DirectoryOrCreate
---
# Service: Load balancer for Ollama pods
apiVersion: v1
kind: Service
metadata:
  name: ollama-lb
  namespace: serveradmin
spec:
  selector:
    app: ollama
  ports:
  - port: 11434
    targetPort: 11434
  type: ClusterIP
  sessionAffinity: None  # Round-robin
---
# ConfigMap: Pre-pull models
apiVersion: v1
kind: ConfigMap
metadata:
  name: ollama-models
  namespace: serveradmin
data:
  models.txt: |
    codellama:7b-instruct-q4_K_M
    mistral:7b-instruct-q4_K_M
    llama3:8b-instruct-q4_K_M
---
# Init job: Pull models to all nodes
apiVersion: batch/v1
kind: Job
metadata:
  name: ollama-init
  namespace: serveradmin
spec:
  template:
    spec:
      containers:
      - name: init
        image: ollama/ollama:latest
        command:
        - /bin/sh
        - -c
        - |
          cat /config/models.txt | while read model; do
            echo "Pulling $model..."
            ollama pull $model
          done
        volumeMounts:
        - name: config
          mountPath: /config
        - name: models
          mountPath: /root/.ollama
      volumes:
      - name: config
        configMap:
          name: ollama-models
      - name: models
        hostPath:
          path: /var/lib/ollama
      restartPolicy: OnFailure
```

### Discovery Flow

```
1. Agent starts
   ↓
2. Runs discovery.discover()
   ↓
3. kubectl get pods -l app=ollama
   ↓
4. For each pod:
   - Get IP
   - Check health (curl /api/tags)
   - List models (ollama list)
   - Check resources (kubectl top)
   - Check GPU (nvidia-smi)
   ↓
5. Build node registry
   ↓
6. Continuous loop every 30s:
   - Re-discover (detect new nodes)
   - Health check (detect failures)
   - Auto-heal (migrate workload)
```

### Load Balancing Algorithm

```python
def select_node(task, model_required):
    """
    OpenMosix-style selection
    """
    # Filter nodes
    candidates = [
        node for node in all_nodes
        if node.has_model(model_required)
        and node.is_healthy()
    ]

    # Sort by priority:
    # 1. Current load (fewer tasks = better)
    # 2. GPU availability (GPU > CPU)
    # 3. CPU usage (lower = better)
    candidates.sort(key=lambda n: (
        n.current_load,
        not n.has_gpu,
        n.cpu_usage
    ))

    return candidates[0]
```

### Process Migration (Future)

```python
async def migrate_task(task_id, from_node, to_node):
    """
    Migrate LLM inference between nodes
    """
    # 1. Get current state from source
    state = await from_node.get_task_state(task_id)

    # 2. Cancel on source
    await from_node.cancel_task(task_id)

    # 3. Resume on target
    await to_node.resume_task(task_id, state)

    # 4. Update registry
    registry.move_task(task_id, to_node)
```

## 🚀 Usage Examples

### Auto-Discovery

```python
from agent.core.cluster_discovery import ClusterDiscovery

# Initialize discovery
discovery = ClusterDiscovery(namespace="serveradmin")

# Discover all Ollama nodes (auto!)
nodes = await discovery.discover()

print(f"Found {len(nodes)} nodes:")
for node in nodes:
    print(f"  - {node.name}: {len(node.models)} models")
```

### Load-Balanced Inference

```python
# Select best node for model
node = discovery.select_best_node("codellama:7b-instruct-q4_K_M")

if node:
    # Execute on that node
    result = await execute_on_node(node, task)
else:
    print("No node available with this model")
```

### Continuous Monitoring

```python
# Run continuous discovery in background
asyncio.create_task(discovery.continuous_discovery())

# Discovery will:
# - Re-scan every 30s
# - Detect new nodes
# - Detect failed nodes
# - Auto-migrate workload
```

## 📊 Comparison: OpenMosix vs ServerAdminAgent

| Feature | OpenMosix | ServerAdminAgent |
|---------|-----------|------------------|
| **Auto-Discovery** | ✅ Nodes | ✅ K8s Pods |
| **Process Migration** | ✅ Automatic | 🚧 Planned |
| **Load Balancing** | ✅ By load | ✅ By load + GPU |
| **Transparent** | ✅ Kernel-level | ⚠️ Application-level |
| **Technology** | Kernel patches | Kubernetes + Python |
| **Scalability** | Limited | ✅ Cloud-native |

## 🎯 Advantages

1. **Zero Configuration**
   - No manual node registration
   - Auto-detects all Ollama instances
   - Works out of the box

2. **Fault Tolerant**
   - Nodes can come and go
   - Automatic workload redistribution
   - Self-healing cluster

3. **Efficient Resource Usage**
   - Tasks run on least-loaded nodes
   - GPU nodes prioritized
   - Prevents node overload

4. **Cloud Native**
   - Built on Kubernetes
   - Works with any k8s cluster
   - Scales horizontally

5. **Model Distribution**
   - Models replicated across nodes
   - No single point of failure
   - Faster inference (parallel)

## 🔮 Future Enhancements

### Stateful Migration
Save inference state and resume on another node.

### Smart Scheduling
Predict node load and pre-migrate tasks.

### Model Sharding
Split large models across multiple nodes.

### Federated Learning
Train models across distributed nodes.

### Edge Support
Include edge devices in the cluster.

---

**Inspired by OpenMosix (2002-2012)**
*"The best ideas never die, they evolve."*
