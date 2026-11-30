# Private AI Gateway | Local GPU Inference and Secure Access

Private AI Gateway is a self-hosted infrastructure project built to explore how a local AI service can be secured, monitored and delivered as a repeatable containerised workload. I wanted to go beyond getting a language model to run on my laptop. The focus was on the infrastructure around it: who can reach the service, how the GPU behaves, how incidents can be investigated, and how a small application image moves from source code to a local deployment.

The gateway runs Ollama and Open WebUI on an NVIDIA RTX 4060 Laptop GPU, using Docker Desktop and WSL2. A Windows-host WireGuard tunnel and Caddy provide a controlled HTTPS entry point for an authorised client on the same trusted LAN. Prometheus, Grafana, cAdvisor and a small custom exporter provide observability. A separate Python log analyser groups selected operational events and asks a **local** Ollama model to produce a cautious incident summary.

GitHub Actions validates and scans the analyser image, then publishes a Git-commit-tagged version to private Amazon ECR. I kept inference and incident processing on the laptop: **AWS stores the container image; it does not host the model or process the log events.**

## Architecture

![Private AI Gateway architecture](docs/diagrams/architecture.svg)

[Architecture and data flows](docs/architecture.md) | [Security boundaries](docs/security.md) | [Validation results](docs/validation-results.md) | [Deployment and operations](docs/deployment.md)

The project deliberately uses a LAN-scoped WireGuard pilot rather than exposing a VPN endpoint to the public internet. It is a single-node engineering lab, not a remotely accessible production service.

## What I built

| Area | Implementation |
| --- | --- |
| Local inference | Ollama and Open WebUI in Docker Desktop/WSL2, with GPU support for Llama 3.2 3B and Qwen 2.5 7B |
| Access | Windows-host WireGuard, Caddy HTTPS with internal CA, and application authentication |
| Service boundaries | Ollama and monitoring backends without directly published host ports in the secure Compose configuration |
| Monitoring | Prometheus, Grafana, cAdvisor, and a Python GPU exporter using NVIDIA telemetry |
| Incident analysis | Bounded JSONL parsing, event grouping, local-model narrative, and private Markdown reports |
| Delivery pipeline | GitHub Actions tests, Docker build, Trivy scan, GitHub OIDC to scoped AWS IAM, and private ECR |
| Release | Git-SHA-tagged images selected and pulled manually; no automatic deployment or rollback |

The separation between the local inference system and the image-delivery pipeline was an important design choice. It lets the analyser follow a CI/image-publishing workflow without turning AWS into an inference dependency.

## What the tests showed

| Exercise | Recorded result |
| --- | --- |
| Llama 3.2 3B inference | Mean **95.80 generated tokens/s** across three measured local runs |
| Qwen 2.5 7B inference | Mean **48.50 generated tokens/s** across three measured local runs |
| WireGuard access | Same-Wi-Fi Android client loaded Open WebUI with WireGuard on and failed to load it with WireGuard off |
| Local analyser integration | Published ECR analyser image created a report for three incident groups from 11 synthetic events, using a running Ollama model |
| CI and image publishing | 39 Python tests previously passed; successful image build, configured Trivy gate, OIDC role authentication and private ECR push |
| GPU observability | Dashboard displayed real utilisation, VRAM, temperature and NVIDIA driver-reported power measurements |

![Generation throughput benchmark](docs/benchmarks/figures/generation-throughput.svg)

The 3B model generated tokens about **1.98× as fast** under the chosen settings. Each model tokenised the prompt differently and generated a different number of output tokens. This is a small controlled benchmark, not a comparison of response quality or a production-capacity estimate.

The WireGuard result describes a **trusted-LAN test**, not internet-based access. The analyser's model output is treated as an unverified hypothesis rather than an automatic root-cause decision. Details and exceptions are in the [validation results](docs/validation-results.md).

## Evidence from the running system

**Local model response: Qwen 2.5 7B**

![Open WebUI local model response](docs/images/open-webui-qwen-inference.png)

**GPU telemetry: Grafana**

![Grafana GPU dashboard](docs/images/grafana-gpu-dashboard.png)

**CI workflow history: GitHub Actions**

![GitHub Actions workflow summary](docs/images/github-actions-workflows.png)

These screenshots are cropped/redacted from real captures to exclude personal information and unrelated browser activity. The Grafana power reading is a value **reported by the NVIDIA driver under WSL2**; it has not been independently validated as whole-GPU electrical power. The captured container CPU and memory panels showed no data, so they are not presented as working metrics.

## Repository and documentation

```text
analyser/                  Python log incident analyser
tests/                     Automated Python tests
compose.yml                Secure local Docker Compose configuration
compose.local.yml          Development-only loopback configuration
compose.analyser.yml       Operator-initiated analyser job
caddy/                     HTTPS reverse proxy configuration
monitoring/                Metrics, dashboards, alerts and GPU exporter
.github/workflows/ci.yml   Tests, Trivy scan and ECR image publishing
docs/                      Architecture, decisions, evidence and operations
```

- [Architecture](docs/architecture.md): Component relationships and local/cloud data flows.
- [Security boundaries](docs/security.md): Access controls, data handling and verification limits.
- [Design decisions](docs/design-decisions.md): Why the main components were chosen and what was intentionally excluded.
- [Validation results](docs/validation-results.md): Measured GPU results, incident integration and LAN access checks.
- [Deployment and operations](docs/deployment.md): Prerequisites, local operations, image delivery and safe cleanup.

## Running the project

This project is hardware- and host-specific: it requires a compatible GPU, Windows/WSL2/Docker Desktop setup, and an explicitly configured Windows WireGuard peer. The tracked Compose and Caddy files include deployment-specific private-network bindings; **do not deploy them unchanged onto an internet-facing host**. Image publishing also depends on separately configured IAM/OIDC resources and ECR permissions.

Start with the [operations guide](docs/deployment.md). No unattended Windows-reboot recovery, cross-host high availability, public-internet VPN ingress, production certificate-trust deployment, or automatic rollback is claimed. The dashboard and inference results describe the observed test sessions, not guarantees of continuous operation.
