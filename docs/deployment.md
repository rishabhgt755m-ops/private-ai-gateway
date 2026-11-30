# Deployment and operations

This project is a single-node Windows 11 / WSL2 / Docker Desktop lab. **Do not run these commands blindly on a host shared by other projects.** Confirm the Compose project and running services before starting or stopping anything.

## Requirements

- NVIDIA GPU and current compatible Windows driver; WSL2 Ubuntu with Docker Desktop WSL integration
- Docker Compose, sufficient disk space for local models, and a suitable Windows-host WireGuard configuration
- Local `.env` containing a generated `WEBUI_SECRET_KEY`; never commit it
- An authorised Ollama model download and model licence review
- For image publication: an AWS account with separately configured GitHub OIDC trust, a scoped IAM role, and private ECR repository

The provided `compose.yml` is a **machine-specific implementation record**, not a portable template. Its VPN binding and Caddy hostname require adaptation in a different environment; preserve the existing trusted-LAN intent and inspect exposure before modifying them. The source-controlled AWS workflow similarly references this deployment's IAM role; it is not automatically deployable in another account.

## Inspect, then start

From the repository root in WSL2:

```bash
docker compose config --quiet
docker compose ps -a
docker compose up -d ollama open-webui
docker compose exec -T ollama ollama list
```

For the complete observability and proxy stack, check the intended Windows WireGuard interface and port bindings before running `docker compose up -d`. This can start additional services and is **not** a safe default on a shared machine. Avoid overlapping ports and existing container names from other projects.

The local development variant `compose.local.yml` publishes development-only loopback ports. Do not confuse this with the network-isolated secure Compose configuration or expose these development ports to the wider network.

Do not run `docker compose down -v` as normal teardown: it destroys named volumes containing models, WebUI state, Grafana state and Caddy certificate material.

## Access checks

In the approved trusted-LAN pilot, a Windows-host WireGuard peer provides a route to the Caddy HTTPS listener. Browser access is then protected by Open WebUI or Grafana authentication. Independently verify both the **VPN-on succeeds** and **VPN-off fails** conditions from a separate approved device. The service is not documented as accessible through the public internet. Internal CA trust must be configured separately; a `curl -k` response is only a connectivity test, not certificate-trust validation.

## Monitoring

Prometheus scrapes internal services, including cAdvisor and the custom GPU exporter. Grafana dashboards are provisioned in `monitoring/grafana/`. Review exporter availability and actual metrics before relying on an alert. A documented GPU-temperature alert was exercised in the lab; external notification delivery was not established.

## Incident analyser and ECR release

The analyser reads bounded JSONL records from `/data/input/events.jsonl` and writes private Markdown reports. Its `compose.analyser.yml` requires an `ANALYSER_IMAGE` reference. The image must be approved and available to the local Docker daemon, and the analyser container must share a network with Ollama for successful local inference. The default Compose analyser file alone does **not** guarantee that network attachment.

The CI workflow validates Python, builds and Trivy-scans the analyser, and on main-branch pushes assumes an AWS role using OIDC before publishing a Git-SHA-tagged private ECR image. A local operator must authenticate separately, pull the approved image and execute a controlled job. There is no automatic continuous deployment, health-gated rollout or rollback.

The Phase 6 model-backed verification used a temporary, non-root container on the Ollama network, synthetic input in a separate private directory, and an isolated report mount. Do not replace these with live, unreviewed logs simply to reproduce the result.

## Safety, costs and recovery

Use only scoped AWS IAM permissions for the project's private ECR role and validate the account before running cloud commands. Private ECR image storage can produce ongoing charges; budgets are alerts, not spending caps. Avoid deleting shared IAM providers, roles, ECR repositories or resources used by other projects.

The laptop, Windows services, WSL2, Docker Desktop and containers form a multi-layer recovery path. Individual Compose service startup was demonstrated; **full unattended Windows reboot recovery remains unverified**. Preserve models, volumes, release identifiers and private evidence before making disruptive changes.

## Documentation

See [architecture](architecture.md), [security controls](security.md), [measured validation](validation-results.md) and [design decisions](design-decisions.md). This guide intentionally avoids private network keys, actual credentials and personal machine paths.
