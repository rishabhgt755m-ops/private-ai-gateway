# Deployment and operations

The source-controlled files describe a real, host-specific Windows 11 / WSL2 / Docker Desktop lab. Reproducing the architecture requires local setup and careful review; this is **not** a one-command cloud deployment.

## Prerequisites

- Windows 11 with suitable NVIDIA drivers, WSL2 Ubuntu and Docker Desktop integration
- Compatible NVIDIA GPU with sufficient VRAM and storage for the chosen Ollama models
- Windows-host WireGuard tunnel configured for an explicitly authorised local peer
- A local, untracked `.env` containing a unique `WEBUI_SECRET_KEY` (not an Open WebUI login password)
- For CI image delivery, separately created private ECR repository, scoped AWS IAM role and GitHub OIDC trust

The tracked Docker Compose configuration contains a VPN-interface bind address specific to the original machine. Caddy's TLS site name and Grafana root URL depend on that same configuration. Do **not** deploy it unchanged on an internet-facing host. Do not publish peer keys, CA private keys, tokens or `.env` files.

## Local inspection

From the repository root in Ubuntu WSL2:

```bash
docker compose config --quiet
docker compose ps -a
```

For a controlled start of the existing private stack, inspect the intended port bindings, volumes, service definitions and active neighbouring projects first. The original session started only the necessary services rather than restarting all of Docker Desktop or unrelated containers. Use `docker compose up -d <approved-service-names>` only after confirming which components need to run.

The development Compose variant publishes separate localhost ports and is **not** equivalent to the secure gateway. Caddy's localhost diagnostic binding returned HTTP 200 in one test but showed a blank browser page. Use only a verified access path when capturing UI evidence.

## Monitoring and reports

Prometheus scrapes the configured internal services. Grafana has provisioned dashboards and alert rules. Check that the relevant scrape targets are healthy and inspect charts individually; GPU charts working does not imply that every container metric panel is populated.

The analyser reads bounded event data and writes private reports. Its Compose profile requires an explicit `ANALYSER_IMAGE` reference. The successful integration test used a temporary non-root container attached to the Ollama network, synthetic input and a private report mount. The Compose file alone does not guarantee the same network attachment and successful inference in another environment.

## CI image release

A PR runs Python checks and the image build/scan. A push to `main` additionally initiates OIDC-based AWS authentication and private ECR image publication. The local deployment is manual. **Even a documentation-only merge to `main` can trigger this workflow**, so review that effect before merging. No unattended image pull or rollback is configured.

## Cost and recovery

Private ECR images may incur storage charges; IAM roles and GitHub OIDC are not themselves a substitute for reviewing billed resources. Review ECR images, repository retention, AWS billing and any assets shared with other projects before removing cloud resources. Do not remove shared infrastructure to clean up this lab.

Avoid `docker compose down -v` when preserving models, WebUI chats, Grafana storage or Caddy CA material: removing volumes can destroy persistent state. Full cold-boot recovery on Windows remains unverified.
