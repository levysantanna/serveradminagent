# ServerAdminAgent 🤖

**Autonomous AI Agent for SRE, DevOps, and System Administration**

An intelligent, hybrid AI agent that combines local LLM inference (offline-capable) with Claude Code API for complex tasks, managing Kubernetes clusters, GitOps workflows, and infrastructure automation.

## 🎯 Vision

Replace repetitive sysadmin tasks with an intelligent agent that:
- ✅ **Works offline** for 90% of routine tasks (local LLM)
- 🧠 **Escalates to Claude Code** for complex incidents and analysis
- 🔄 **Self-heals** infrastructure issues automatically
- 📚 **Learns** from actions and builds runbooks
- 💰 **Cost-effective** by minimizing API calls

## 🆚 vs OpenCode.ai

| Feature | OpenCode.ai | ServerAdminAgent |
|---------|-------------|------------------|
| **Focus** | Code development | **SRE/DevOps/Sysadmin** |
| **Target** | Developers writing code | **Infrastructure operators** |
| **Distribution** | 75+ model providers | **Auto-discovered k8s pods** |
| **Scaling** | Client-side | **Kubernetes distributed** |
| **Use Case** | IDE code completion | **kubectl, ssh, ansible, GitOps** |
| **Auto-Discovery** | ❌ Manual config | **✅ Zero-config k8s discovery** |
| **Load Balancing** | ❌ Client picks | **✅ OpenMosix-style automatic** |
| **Offline** | ✅ Local models | **✅ Local models + distributed** |
| **Auto-Healing** | ❌ N/A | **✅ Infrastructure self-healing** |

**TL;DR**: OpenCode.ai is for **writing code**. ServerAdminAgent is for **managing infrastructure** with distributed AI across Kubernetes clusters.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│  Interface Layer                                │
│  CLI • Web UI • Slack • Telegram • API          │
└─────────────────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────┐
│  Decision Router (Complexity Classifier)        │
│  • Analyzes task complexity                     │
│  • Routes to: Local LLM or Claude Code          │
└─────────────────────────────────────────────────┘
         ↓ Simple              ↓ Complex
┌──────────────────┐    ┌─────────────────────────┐
│  Local Agent     │    │  Claude Code Agent      │
│  • Ollama        │    │  • Anthropic API        │
│  • CodeLlama 7B  │    │  • Full context         │
│  • Offline       │    │  • Advanced reasoning   │
│  • Fast & Free   │    │  • Root cause analysis  │
└──────────────────┘    └─────────────────────────┘
         ↓                      ↓
┌─────────────────────────────────────────────────┐
│  MCP Tools (Model Context Protocol)             │
│  • Kubernetes (kubectl, helm, k9s)              │
│  • GitOps (ArgoCD, Flux, Git)                   │
│  • SSH/Ansible                                  │
│  • Monitoring (Prometheus, Grafana, Loki)       │
│  • Cloud (AWS, GCP, Azure CLIs)                 │
└─────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────┐
│  Infrastructure (GitOps-managed)                │
│  • k3s multi-node clusters                      │
│  • ArgoCD for continuous deployment             │
│  • Git as single source of truth                │
└─────────────────────────────────────────────────┘
```

## ✨ Features

### 🎛️ Intelligent Task Routing

**Simple Tasks → Local LLM (Offline, Free)**
```bash
$ serveradmin "restart nginx pod in production"
✓ Using local agent (CodeLlama 7B)
✓ Executed: kubectl rollout restart deployment/nginx -n production
✓ Completed in 2.3s
```

**Complex Tasks → Claude Code (Online, Paid)**
```bash
$ serveradmin "analyze why API latency spiked 2 hours ago"
⚡ Task complexity: HIGH - escalating to Claude Code
🔍 Analyzing Prometheus metrics...
🔍 Checking pod logs...
🔍 Reviewing recent deployments...

Root Cause: Database connection pool exhausted
  - Deploy at 14:23 increased traffic 3x
  - Max connections: 100 (insufficient)
  - Solution: Scale DB connections to 300

✓ Applied fix via GitOps
✓ Created incident postmortem
```

### 🔄 Auto-Healing

- Detects pod crashes, OOMKills, and service degradation
- Analyzes logs with local LLM
- Applies fixes via GitOps
- Documents all actions

### 📚 Knowledge Base (RAG)

- Stores runbooks in ChromaDB
- Learns from every action
- Retrieves similar past incidents
- Suggests solutions based on history

### 🌐 GitOps Integration

- All changes go through Git
- ArgoCD auto-applies approved changes
- Complete audit trail
- Rollback capability

## 🚀 Quick Start

### Prerequisites

- **Local LLM**: Ollama with CodeLlama 7B (or any model)
- **Kubernetes**: k3s cluster (or any k8s)
- **Python**: 3.10+
- **Optional**: Claude API key (for complex tasks)

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/serveradminagent.git
cd serveradminagent

# Install dependencies
pip install -r requirements.txt

# Configure
cp config.example.yaml config.yaml
# Edit config.yaml with your settings

# Install Ollama (if not already installed)
curl -fsSL https://ollama.com/install.sh | sh
ollama pull codellama:7b-instruct-q4_K_M

# Run
./serveradmin --help
```

### Basic Usage

```bash
# Simple commands (local LLM)
serveradmin "list all pods in default namespace"
serveradmin "check logs of last nginx deployment"
serveradmin "restart postgres service"

# Complex analysis (Claude Code)
serveradmin --complex "debug why service X is slow"
serveradmin --complex "generate postmortem for incident #123"

# Interactive mode
serveradmin --interactive

# Watch mode (monitoring)
serveradmin --watch --alert-on "pod crashes"
```

## 📦 Use Cases

### Routine Operations (Local LLM)

- ✅ Restart services/pods
- ✅ Check resource usage (CPU, memory, disk)
- ✅ View logs and events
- ✅ Scale deployments
- ✅ List resources
- ✅ Execute kubectl/helm commands
- ✅ Run Ansible playbooks

### Complex Operations (Claude Code)

- 🔥 Incident response and root cause analysis
- 🔥 Performance troubleshooting
- 🔥 Security audit and compliance checks
- 🔥 Infrastructure refactoring suggestions
- 🔥 Multi-service debugging
- 🔥 Capacity planning
- 🔥 Postmortem generation

### Automation Examples

**Auto-scaling based on metrics:**
```bash
serveradmin --automate "scale deployment when CPU > 80%"
```

**Self-healing:**
```bash
serveradmin --watch --heal "restart pod if CrashLoopBackOff"
```

**Scheduled maintenance:**
```bash
serveradmin --cron "0 2 * * * clean old docker images"
```

## 🛠️ Technology Stack

**AI/LLM:**
- Ollama (local LLM runtime)
- CodeLlama 7B Q4 (primary local model)
- Claude Code API (complex tasks fallback)
- LangChain (orchestration)
- ChromaDB (vector store for RAG)

**Infrastructure:**
- Kubernetes (k3s)
- ArgoCD (GitOps)
- Prometheus + Grafana (monitoring)
- Loki (log aggregation)

**Languages & Tools:**
- Python 3.10+
- Click (CLI framework)
- FastAPI (REST API)
- Anthropic SDK
- Kubernetes Python client

## 📁 Project Structure

```
serveradminagent/
├── agent/
│   ├── core/
│   │   ├── router.py           # Task complexity classifier
│   │   ├── local_agent.py      # Ollama integration
│   │   ├── claude_agent.py     # Claude Code API client
│   │   └── memory.py           # RAG/ChromaDB
│   ├── tools/                  # MCP tools
│   │   ├── kubernetes.py
│   │   ├── gitops.py
│   │   ├── ssh.py
│   │   ├── ansible.py
│   │   └── monitoring.py
│   └── prompts/                # System prompts
│       ├── local_agent.txt
│       └── claude_agent.txt
├── infra/                      # Infrastructure as Code
│   ├── k3s/
│   │   ├── install.sh
│   │   └── cluster-config.yaml
│   ├── argocd/
│   │   └── applications/
│   └── monitoring/
│       ├── prometheus/
│       └── grafana/
├── examples/
│   ├── auto-healing.md
│   ├── incident-response.md
│   └── cost-optimization.md
├── docs/
│   ├── architecture.md
│   ├── deployment.md
│   └── contributing.md
├── tests/
│   ├── test_router.py
│   └── test_tools.py
├── serveradmin                 # Main CLI entrypoint
├── requirements.txt
├── setup.py
├── config.example.yaml
└── README.md
```

## 🎯 Roadmap

### MVP (v0.1.0) - Current
- [x] Project structure
- [ ] Basic router (complexity classifier)
- [ ] Ollama integration (local agent)
- [ ] Claude Code API integration
- [ ] 5 essential tools: kubectl, git, ssh, logs, metrics
- [ ] CLI interface
- [ ] Basic RAG with ChromaDB

### v0.2.0 - Auto-healing
- [ ] Watch mode for monitoring
- [ ] Auto-remediation for common issues
- [ ] GitOps integration (ArgoCD)
- [ ] Runbook generation

### v0.3.0 - Advanced Features
- [ ] Web UI
- [ ] Slack/Telegram integration
- [ ] Multi-cluster support
- [ ] Advanced incident response
- [ ] Cost optimization suggestions

### v1.0.0 - Production Ready
- [ ] Full test coverage
- [ ] Security hardening
- [ ] Multi-tenancy support
- [ ] Enterprise features (RBAC, audit logs)
- [ ] Comprehensive documentation

## 🤝 Contributing

We welcome contributions! This project aims to be the **"GitHub Copilot for SRE/DevOps"** - but open source and offline-capable.

See [CONTRIBUTING.md](docs/contributing.md) for guidelines.

## 📄 License

**GPLv3** - This project is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, version 3.

See [LICENSE](LICENSE) for full text.

**Why GPL?** We believe infrastructure tools should remain free and open source forever. GPL ensures that all derivatives and improvements benefit the entire community.

## 🙏 Acknowledgments

- **Anthropic** for Claude Code API
- **Ollama** for local LLM runtime
- **LangChain** for LLM orchestration
- **Kubernetes** community
- **GitOps** movement (ArgoCD, Flux)

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/serveradminagent/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/serveradminagent/discussions)
- **Discord**: [Join our server](#)

---

**Built with ❤️ by the DevOps community**

*Making infrastructure management intelligent, automated, and accessible.*
