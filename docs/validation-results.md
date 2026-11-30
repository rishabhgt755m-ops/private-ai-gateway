# Validation results

The following measurements and checks describe specific engineering-lab observations. Historical checkpoint results are distinguished from the fresh 30 November 2026 tests. They are not production performance or security guarantees.

## GPU inference benchmark

**Test environment:** NVIDIA RTX 4060 Laptop GPU (8,188 MiB reported), Windows 11, Ubuntu WSL2 and Docker Desktop, with Ollama running in a Linux container. The two installed models were `llama3.2:latest` (3B) and `qwen2.5:7b` (7B).

**Method:** Same English infrastructure-explanation prompt, temperature 0, seed 42, `num_ctx=4096`, `num_predict=128`, single non-streaming requests, one warm-up followed by three timed runs per model. Ollama API counters were used for generation throughput and service duration; `nvidia-smi` was sampled at approximately half-second intervals for GPU usage. Source material was stored privately; the [reviewed per-run dataset](benchmarks/benchmark-results.csv) and [chart script](benchmarks/generate_charts.py) are public-safe derivatives.

| Metric | Llama 3.2 3B | Qwen 2.5 7B |
| --- | ---: | ---: |
| Measured generation speed, mean | 95.80 tok/s | 48.50 tok/s |
| Generation speed, range | 94.40–97.06 tok/s | 47.97–49.12 tok/s |
| Mean Ollama total duration | 1.36 s | 2.30 s |
| Mean wall duration | 1.57 s | 2.54 s |
| Prompt tokens | 64 | 70 |
| Generated tokens/run | 128 | 110 |
| Highest observed GPU memory, measured runs | 2,553 MiB | 4,651 MiB |
| Measured runs | 3 | 3 |

The 3B model generated tokens approximately 1.98× as fast. The same text produced different token counts in each tokenizer and different completion lengths. Therefore, the duration numbers are not a like-for-like quality or exact fixed-output comparison. Sampled device GPU memory includes background allocations; true per-model peak was not measured. The first warm-up involved loading or replacing models and is excluded from means. No reliable time-to-first-token measurement was collected because requests were non-streaming. Quantisation metadata has not yet been retained in the public dataset.

## Published-image incident analyser integration

**30 November 2026:** A previously published private ECR image was executed locally as a temporary non-root container connected to the Ollama Docker network. Eleven synthetic JSONL records produced three incident groups: 5xx burst, 4xx burst and repeated authentication failures. The service returned `status=report_created`, `incidents=3` and `model_status=success`. A Markdown report was generated with mode `0600`, containing incident evidence and model-generated hypotheses; a synthetic secret in an HTTP request header was absent from the report.

The image declares a non-root default UID/GID. The controlled test explicitly overrode it with a different non-root host UID/GID to permit writing to the test's private bind mount. The result demonstrates successful synthetic-input integration with a running local model, not production detection accuracy, comprehensive redaction assurance or automatic deployment.

Earlier Phase 5 testing had already established image pulling and successful degraded-mode report generation when Ollama was unavailable.

## LAN-based VPN security test

**30 November 2026:** From a separate Android device on the same trusted Wi-Fi, the configured HTTPS gateway loaded with WireGuard enabled. With Android WireGuard disabled, the service failed to load. WSL-local HTTPS requests to both configured Caddy listeners returned HTTP 200 using `curl -k`.

This validates the expected access behavior **under those conditions**. It does not demonstrate internet/mobile-data VPN ingress, all-interface isolation, trusted root CA installation on Android, resistance to malicious peers or full Windows reboot recovery. The secure Compose configuration publishes no Ollama or Open WebUI host port.

## Earlier implementation checkpoints

Phase 5 recorded 39 passing Python unit tests, a successful GitHub Actions build/Trivy scan, GitHub OIDC role authentication, Git-SHA-tagged ECR publishing and a local pull/execution check. Trivy was configured to fail on fixable CRITICAL findings only; this is not a guarantee of zero vulnerabilities.

The previous monitoring phase recorded actual Prometheus/Grafana signals from a custom GPU exporter and a tested GPU-temperature alert. No claim is made here that email alert delivery or full system recovery was verified.

## Evidence limitations

The raw JSON responses, synthetic input and incident reports remain private. Public charts are derived from the small reviewed measured dataset. The code, configuration and prior test logs should not be treated as proof that every security or recovery scenario was executed. Further verification is required before making claims of unattended reboot recovery, wider remote VPN coverage or operational high availability.

## 30 November 2026 browser and monitoring follow-up

The Windows browser loaded the Open WebUI login and completed a Qwen 2.5 7B response when using the Caddy listener bound to the WireGuard interface. A separate localhost listener returned HTTP 200 to `curl -k` from both WSL and Windows, but showed an empty page in an Edge browser during the observed session. The cause was not isolated. Therefore the observed HTTP response from localhost is **not** presented as evidence of successful browser rendering.

After the Grafana service was started, the authenticated dashboard showed live GPU temperature, memory, utilisation and power series; the container CPU and container memory panels displayed **No data** during the captured window. These panels are not being described as verified working telemetry.

Both WSL and the GPU exporter container reported the same idle NVIDIA driver reading: **0% utilisation, 57°C, 1.62 W**. This confirms that the exporter was not applying an incorrect power conversion, but it does **not** independently verify total GPU electrical consumption. Power-limit telemetry was unavailable from that WSL query. The plotted power value remains driver-reported and should not be interpreted as a hardware-efficiency claim.

Reviewed original screenshots were cropped/redacted to exclude browser tabs, dates, usernames, account details and other personal context. The public repository should receive only the reviewed images, never unedited raw captures or private evidence bundles.
