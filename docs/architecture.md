# Architecture

The main design question was whether I could build a private, GPU-backed AI service with an explicit access path, enough telemetry to understand its behaviour, and a separate image-delivery process-without moving inference or operational logs to a cloud model.

![System architecture](diagrams/architecture.svg)

## Local inference and access

The reference host runs Windows 11 with Ubuntu under WSL2 and Docker Desktop. Docker runs Ollama with NVIDIA GPU access, Open WebUI, Caddy, and the monitoring services. The secure Compose file does not publish the Ollama API or Open WebUI port directly to the Windows host. Open WebUI talks to Ollama across Docker networking.

An approved Android peer reaches the Windows-host WireGuard interface **from the same trusted LAN**. Caddy provides internal-CA HTTPS and forwards requests to Open WebUI or, under `/grafana/`, to Grafana. Both applications retain their own login requirements; being a WireGuard peer is not the same as being an authenticated application user.

Caddy has a VPN-interface binding and a separate localhost diagnostic binding. The latter responded to `curl -k` but did not render Open WebUI correctly in one Windows Edge session. The working browser route during the evidence capture was the VPN-interface binding. Its numeric address remains in the source implementation but is omitted from the public documentation because it is host-specific.

## Observability

Prometheus scrapes cAdvisor and a custom Python GPU exporter. Grafana provisions a dashboard and temperature alert rules. The exporter calls `nvidia-smi` for GPU utilisation, memory used, temperature and driver-reported power. This was chosen as a practical alternative to assuming DCGM compatibility on a GeForce laptop GPU under WSL2.

The captured dashboard showed GPU metrics. Its container CPU and memory panels displayed **No data** during the final screenshots and are documented as incomplete; the monitoring stack should not be described as fully populated.

## Incident-analysis path

The Python analyser reads bounded structured JSONL records, extracts allowlisted event fields, identifies 4xx/5xx bursts and authentication failures, and sends a compact incident description to a local Ollama model. It writes a private Markdown report with model hypotheses clearly distinguished from observed event counts. The controlled Phase 6 integration used 11 synthetic events and generated three incident groups. There is no automatic remediation.

## CI and image delivery

![Image-delivery diagram](diagrams/ci-cd.svg)

The pipeline runs Python checks, builds the analyser image and scans it with Trivy. A `main`-branch push additionally uses GitHub's OIDC token to obtain scoped temporary AWS credentials and pushes a commit-SHA-tagged image to **private ECR**. A local operator independently authenticates, selects and runs that image. ECR is an image registry, not a cloud inference endpoint.

The [editable source](diagrams/ci-cd.mmd) describes the same pipeline. The deployment is not continuous or automatic: image publication and local execution are distinct actions.

## Scope

The setup is a Windows laptop, one GPU and a trusted-LAN peer pilot. It does not implement high availability, public remote access, automated rollout/rollback, unattended reboot recovery or a general-purpose production logging pipeline.
