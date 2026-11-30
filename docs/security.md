# Security boundaries

This project implements several practical controls for a private engineering lab. The results below are **observations under tested conditions**, not a security certification.

## Network and application access

The Windows-host WireGuard configuration was deliberately scoped to a trusted local network. A separate Android device was able to load the gateway when its WireGuard tunnel was on; with Android WireGuard off on the same Wi-Fi, the page failed to load. This is evidence of the intended VPN-gated access path in that trial. It does not establish all-interface isolation, IPv6 isolation or public-internet remote access.

Caddy exposes the intended HTTPS entry point using an internal certificate authority. A successful HTTPS response using `curl -k` validates connectivity but **bypasses CA trust checks** and therefore is not proof of trusted client-side TLS configuration. Open WebUI and Grafana have separate application sign-ins.

The secure Compose implementation avoids host-publishing Ollama and observability service ports directly. Docker network boundaries must still be considered together with Windows firewall, WireGuard routing and any host-level forwarding rules.

## Incident data handling

The analyser uses bounded JSONL input and extracts selected structured fields instead of sending raw request bodies or headers to the model. Incident descriptions are sent to a local Ollama service. Reports remain private. A synthetic secret present in a request header did not appear in the tested report; that is a limited fixture result, **not** proof of universal leak prevention.

## Software supply chain

Python tests run before the image build. The GitHub Actions workflow uses Trivy with an enforced policy for **fixable CRITICAL** image findings; `ignore-unfixed` is enabled. That is not equivalent to a complete vulnerability-free scan. On `main` pushes, the workflow uses OIDC and a scoped AWS role to push a Git-SHA-tagged image to private ECR. An operator independently authenticates for local pulls and controls execution.

## What stays out of the public repository

The released documentation uses reviewed synthetic evidence rather than unredacted operational logs. Credentials, private keys, local certificates and unreviewed screenshots are never included. Existing tracked configuration contains a private-range VPN address and an AWS account identifier; neither is a credential, but both remain part of the public-release review. Prior Git history must be examined before publication.

## Limits

No broad penetration test, verified public-internet ingress, automatic reboot recovery, or comprehensive assessment of every network interface was performed. Windows-to-WSL routing has previously exhibited behaviour that depends on the listener/path. The existence of test results does not remove those limitations.
