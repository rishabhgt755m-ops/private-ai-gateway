# Private AI Gateway | Self-hosted GPU inference and secure image delivery

Private AI Gateway is a single-node infrastructure project that runs an AI service on a local NVIDIA GPU, controls browser access through WireGuard and HTTPS, monitors the services, and analyses bounded operational log samples with a local model. GitHub Actions and Amazon ECR deliver the analyser container image; **AWS does not host model inference or process the incident logs**.

The goal was to make a private AI workload observable and testable as infrastructure, while documenting the practical limits of running it on a Windows laptop with WSL2 and Docker Desktop.

## Architecture

![Private AI Gateway architecture](docs/diagrams/architecture.svg)

[Architecture and data flows](docs/architecture.md) · [Security and trust boundaries](docs/security.md) · [Validation results](docs/validation-results.md) · [Operations](docs/deployment.md)

The external client pilot was intentionally limited to an authorised WireGuard peer on the same trusted LAN. Internet-based VPN access was not configured or demonstrated.

## What I built

| Area | Implementation |
| --- | --- |
| Local inference | Ollama and Open WebUI in Docker Desktop/WSL2, accelerated by an RTX 4060 Laptop GPU with 8 GB VRAM |
| Access | Windows-host WireGuard tunnel; Caddy with internal-CA HTTPS; authenticated Open WebUI |
| Network isolation | No host-published Ollama, Open WebUI, Prometheus, Grafana or exporter ports in the secure Compose configuration |
| Observability | Prometheus, Grafana, cAdvisor and a custom Python GPU exporter, with a tested GPU-temperature alert |
| Incident analysis | Python parser and burst detection, local Ollama summary, bounded inputs, redacted evidence and private Markdown reports |
| Image delivery | GitHub Actions tests, Docker build, Trivy scan, short-lived AWS credentials via OIDC and Git-SHA-tagged private ECR images |
| Local release | Operator-controlled pull and analyser execution; no automatic deployment or rollback |

## Measured results

A controlled local comparison used the same prompt and generation settings, one warm-up and three measured runs for each model, with sequential single-request inference and a 4,096-token context setting.

| Model | Mean generation speed | Mean Ollama duration | Peak observed GPU memory during measured runs |
| --- | ---: | ---: | ---: |
| Llama 3.2 3B | **95.80 tokens/s** | 1.36 s | 2,553 MiB |
| Qwen 2.5 7B | **48.50 tokens/s** | 2.30 s | 4,651 MiB |

The 3B model generated tokens about 1.98× as fast under these test conditions. Token counts differed between models; GPU figures are sampled **device** memory, not isolated model allocations or guaranteed absolute peaks. These figures are not production capacity measurements.

[Benchmark methodology and raw-measurement summary](docs/validation-results.md#gpu-inference-benchmark) · [Reproducible plot script](docs/benchmarks/generate_charts.py)

## Verification highlights

- Local Ollama and Open WebUI operated successfully; the 7B model was observed at 100% GPU execution under the tested configuration.
- On 30 November 2026, a separate Android client on the same Wi-Fi reached Open WebUI with WireGuard **on** and failed to reach it with WireGuard **off**. Internet/mobile-data VPN access was outside the pilot scope.
- The ECR-published analyser image was pulled locally and, on 30 November, successfully executed against a running Ollama model with synthetic events: three incident categories, a private report, and exclusion of a synthetic secret.
- Earlier GitHub Actions verification established passing Python tests, image build, Trivy scan, OIDC role assumption and ECR publication. The scanner is not a guarantee that images contain no vulnerabilities.

These are bounded lab observations, not comprehensive security certification. [Detailed verification and limitations](docs/validation-results.md).

## Code and documentation

```text
analyser/                     Local Python incident analyser
tests/                        Unit tests
compose.yml                   Private-service Compose configuration
compose.local.yml             Local-only development configuration
compose.analyser.yml          Operator-controlled analyser job
caddy/                        HTTPS routing
monitoring/                   Prometheus, Grafana and GPU exporter
.github/workflows/ci.yml      Tests, scan and ECR image publishing
docs/                         Architecture, validation and operations
```

- [Architecture](docs/architecture.md) — host, VPN and container boundaries; inference and delivery paths.
- [Security](docs/security.md) — controls, threat boundaries and evidence limits.
- [Validation results](docs/validation-results.md) — benchmarks and repeatable test outcomes.
- [Design decisions](docs/design-decisions.md) — rationale, trade-offs and what was intentionally excluded.
- [Deployment and operations](docs/deployment.md) — prerequisites, safe local startup and image release procedure.

## Scope and limitations

This is a **single-node engineering reference implementation**, not a highly available enterprise service. The Windows host and laptop GPU remain single points of failure. The secure access pilot was LAN-scoped, with outstanding full-reboot and network-boundary verification limits. Model quality was not benchmarked, and the Python analyser produces hypotheses, not authoritative root-cause decisions. Deployments require an operator; automatic release and rollback were not built.

The project requires local hardware, Docker Desktop/WSL2, Windows-host WireGuard and separately prepared private AWS identity settings for image delivery. It is not a one-command production deployment. See the [operations guide](docs/deployment.md) before reproducing it.
