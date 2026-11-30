# Design decisions

## Local inference rather than a cloud GPU

The goal was to run a useful AI workload on available GPU hardware while learning what it takes to operate that service. An RTX 4060 Laptop GPU provides a realistic 8 GB VRAM constraint without the recurring expense of a hosted GPU. The trade-offs are a single host, limited concurrency and model size, and dependence on Windows, WSL2 and Docker Desktop.

## A trusted-LAN WireGuard pilot

I intentionally kept the initial WireGuard peer test on the same Wi-Fi. This demonstrated an access boundary without opening public router or firewall paths. It is not a claim of access from arbitrary internet locations. Caddy was ultimately bound directly to the configured VPN-interface address after Windows forwarding complications; the original forwarding mechanism was not proven repaired.

## HTTPS plus application logins

WireGuard limits the intended network path, Caddy terminates HTTPS, and Open WebUI/Grafana manage application authentication. These are complementary controls. An internal CA simplifies the lab but requires explicit trust setup on client devices for a clean production-style TLS experience.

## Purpose-built GPU telemetry

Prometheus and Grafana were combined with a small exporter that calls `nvidia-smi`. This made GPU utilisation, memory and temperature observable on the laptop. Driver-reported power is retained as telemetry, not treated as independently validated hardware energy use. Container CPU/memory panels still require troubleshooting.

## A bounded incident analyser

The analyser detects simple patterns in a restricted event format and generates a hypothesis-based Markdown summary with a local LLM. It is intentionally not an autonomous remediation agent, general log ingestion service or proof of production detection accuracy.

## AWS only for image distribution

The delivery pipeline demonstrates tested Python code, image builds, Trivy gating, GitHub OIDC and commit-tagged ECR artefacts. Inference and incident logs stay local. I chose operator-controlled image pulls and runs rather than automatic deployment or rollback; those capabilities were not in scope.

## What is not implemented

There is no high availability, Kubernetes orchestration, public-internet VPN endpoint, model training/fine-tuning, unattended host recovery or automatic production rollout. These should not be inferred from the presence of containers, a VPN or a CI workflow.
