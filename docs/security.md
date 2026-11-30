# Security model and verification limits

This repository describes controls implemented for a single-node private AI engineering lab. It is **not** a security certification or an assertion of production readiness.

## Access layers

1. **Windows-host WireGuard.** The approved peer test was scoped to devices on a trusted local Wi-Fi network. Public-internet VPN ingress was intentionally not configured.
2. **Caddy HTTPS.** The proxy uses a local certificate authority. A diagnostic `curl -k` success shows HTTPS response availability but does not establish trusted-client certificate validation.
3. **Application authentication.** Open WebUI and Grafana enforce their own logins. VPN peer access alone is not an application login.
4. **Container boundaries.** Ollama, Open WebUI, Grafana and monitoring backends are not published directly through host ports in the secure Compose configuration. Internal Docker networks are not a replacement for testing host firewall and forwarding behaviour.

## Data minimisation

The analyser parses an allowlist of timestamps and HTTP status codes from bounded JSONL log records. It does not pass request headers, credentials or request bodies into incident summaries. The summary is sent only to the internal Ollama API address specified in code. Reports label model output as unverified hypotheses; automated remediation is not implemented.

A synthetic-secret exclusion test passed. That establishes behavior for the tested fixture, **not** universal prevention of leakage from every possible input or future code change. Original operational logs, real credentials and internal analysis reports are not published.

## Software supply chain

GitHub Actions runs Python tests, builds the analyser image, scans it with Trivy and, on `main`, uses GitHub OIDC to authenticate to an AWS IAM role and publish to private ECR. The checked-in Trivy policy fails on **fixable CRITICAL** findings; it ignores unfixed findings and does not establish a vulnerability-free image. Git-SHA tagging improves release traceability. Local image pulls use a separately managed operator identity; no unattended deployment or rollback exists.

## Verified and unverified boundaries

- **Observed:** Android on the trusted LAN with WireGuard on loaded the service; with Android WireGuard off, access failed. Local WSL HTTPS endpoints responded.
- **Configuration inspected:** Ollama and monitoring services do not publish host ports in secure Compose.
- **Not established:** Public-internet VPN connectivity, full cross-interface and IPv6 exposure assessment, unattended recovery after Windows reboot, broad penetration testing, or proof against all classes of data leakage.

The public repository intentionally omits personal deployment credentials, trust-policy source documents, private operational logs and engineering journals. Network addresses and deployment-specific values in the implementation are examples of this **specific** lab configuration, not reusable defaults or publicly routable service endpoints.
