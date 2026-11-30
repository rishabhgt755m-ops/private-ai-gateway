# Architecture and data flows

## Two distinct boundaries

**Private processing boundary.** Inference, the web interface, metrics collection and analyser log processing take place on the local host. The analyser sends only reduced incident summaries to the local Ollama endpoint. Model installation and software maintenance can involve outbound network access; this does not imply that all machine traffic stays offline.

**Image-delivery boundary.** GitHub Actions builds and scans a Python analyser container, exchanges a GitHub OIDC identity token for short-lived AWS role credentials, and publishes a Git-SHA-tagged image to private Amazon ECR. The operator pulls an approved image onto the local host. ECR is an image registry, **not an inference server**.

![System overview](diagrams/architecture.svg)

## Runtime host and network

The reference machine runs Windows 11 and an RTX 4060 Laptop GPU. Ubuntu runs under WSL2; Docker Desktop provides the container runtime. GPU-backed Ollama and Open WebUI are separate services. Open WebUI uses Docker-internal service discovery to reach Ollama, which does not publish a host API port in the secure Compose deployment.

WireGuard terminates on Windows. The approved Android-peer trial uses a trusted local network, not an internet-exposed tunnel. Caddy publishes a host-local diagnostic HTTPS listener and a separate binding to the configured VPN interface address. Only the Caddy-facing path is intended for external client requests. Open WebUI requires application authentication independently of the WireGuard peer identity.

Grafana is routed under Caddy's `/grafana/` path and has its own authentication. Prometheus scrapes cAdvisor and a custom Python GPU exporter. The GPU exporter was used instead of assuming that NVIDIA DCGM exporter would function on this GeForce/WSL2 combination.

The Python analyser parses bounded structured events, detects HTTP 4xx/5xx bursts and repeated authentication failures, and sends allowlisted incident summaries to Ollama. Reports are private Markdown files with unverified hypotheses and explicit evidence limitations. It is a manually executed bounded job, not a continuously deployed remediation agent.

## Image delivery flow

See [editable Mermaid source](diagrams/ci-cd.mmd). Pull-request validation runs tests and a container build/scan. Publishing to ECR happens only on an approved push to `main`, using GitHub OIDC to request short-lived role credentials. Git-SHA image tags link releases to source commits. The local host performs its own separately authorised ECR pull and operator-controlled analyser execution.

## Boundaries and limitations

Docker networking, Windows firewall rules, WireGuard peer authorisation, Caddy TLS and application login are separate controls. A Compose network configuration alone does not prove client isolation. Localhost access is retained for host diagnostics. The LAN-based Android test confirmed VPN-on/VPN-off behaviour under the observed conditions, but did not test every host interface or IPv6 path.

Neither remote cloud inference nor automatic deployment/rollback is part of this implementation. Windows-to-WSL forwarding and complete post-reboot recovery remain documented limitations.
