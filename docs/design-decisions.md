# Design decisions and trade-offs

## A locally hosted inference plane

The AI workload runs on a personal RTX 4060 laptop rather than AWS GPU infrastructure. This provides a practical way to exercise GPU passthrough, model sizing, containerisation and observability without paying for continuously running cloud accelerators. The trade-off is limited VRAM and a single laptop as a failure domain.

## Docker Desktop and WSL2

Windows 11 and Docker Desktop's WSL2 backend were retained as the runtime environment. Containerised Ollama and Open WebUI keep application wiring reproducible. Windows, WSL2 and Docker introduce distinct networking and restart boundaries, so working container health does not by itself prove external reachability or reboot recovery.

## LAN-scoped WireGuard rather than public ingress

Remote-client testing was deliberately limited to an authorised WireGuard peer on the same trusted LAN. This avoids opening public-facing router or firewall paths for a home lab. It also means mobile-data access is not a supported or demonstrated capability. The direct Caddy VPN binding was retained after Windows forwarding complications; full reboot behaviour remains a limitation.

## Caddy and application authentication

Caddy provides an HTTPS entry point and routes to Open WebUI and Grafana, which require their own logins. Ollama is not directly host-published because its API is not an independent user-authenticated front end. Internal CA certificates need explicit trust provisioning on clients.

## Observability suited to the hardware

Prometheus, Grafana, cAdvisor and a small Python GPU exporter provide useful operating signals. A custom exporter was chosen over assuming DCGM compatibility with a consumer laptop GPU in WSL2. The collected signals are not an enterprise-grade telemetry or alerting system.

## A bounded analyser rather than autonomous remediation

Structured log input is limited, parsed to allowlisted fields and grouped into simple incidents. Ollama supplies a cautious narrative; the report clearly treats it as an unverified hypothesis. The service does not ingest arbitrary raw log contents into a cloud model, autonomously act on the system, or run as a complex agent.

## Cloud used for artefacts, not inference

GitHub Actions and private Amazon ECR provide build, testing, security scanning and release traceability. OIDC reduces the need for static AWS keys in GitHub Actions. Git-SHA-tagged releases can be selected by an operator. This remains **continuous integration and image publishing**, not full automatic continuous deployment or rollback.

## Outside the implemented scope

High availability, Kubernetes, public internet access, automated rollback, model training/fine-tuning and advanced GPU workload arbitration were not implemented. These are possible future engineering directions, not features claimed by this repository.
