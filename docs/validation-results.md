# Validation results

These are measurements and checks from defined lab sessions. They are not general availability, security or performance guarantees. The original raw evidence and private logs are kept separately from this public-facing package.

## GPU inference benchmark

**Environment:** NVIDIA RTX 4060 Laptop GPU (8 GB class), Windows 11/WSL2/Docker Desktop, GPU-backed Ollama. Models: `llama3.2:latest` (3B class) and `qwen2.5:7b` (7B class).

**Method:** One warm-up and three measured requests per model, sequential single-request inference, the same English infrastructure prompt, temperature 0, seed 42, context setting 4096 and maximum prediction setting 128. Generation throughput was calculated from Ollama's counters. `nvidia-smi` was sampled for device-level memory usage.

| Measurement | Llama 3.2 3B | Qwen 2.5 7B |
| --- | ---: | ---: |
| Generated tokens/s, measured runs | 97.06, 95.94, 94.40 | 48.40, 47.97, 49.12 |
| **Mean generation speed** | **95.80 tok/s** | **48.50 tok/s** |
| Mean Ollama total response duration | 1.36 s | 2.30 s |
| Mean wall-clock duration | 1.57 s | 2.54 s |
| Prompt tokens | 64 | 70 |
| Generated tokens per run | 128 | 110 |
| Highest sampled GPU device memory during measured runs | 2,553 MiB | 4,651 MiB |

![Measured generation throughput](benchmarks/figures/generation-throughput.svg)

The measured 3B generation rate was about **1.98×** the 7B rate. Different tokenisation and output lengths make elapsed-time comparison less controlled than tokens/s; the GPU memory number is a sampled **device** total rather than an isolated model allocation. Neither response quality nor concurrent-serving capacity was evaluated. The model warm-up is excluded from averages. The public data contains the measured throughput runs and separately recorded aggregate durations and peak observations; it does **not** manufacture individual per-run duration or VRAM values.

Source derivatives: [per-run throughput](benchmarks/benchmark-results.csv), [recorded aggregate results](benchmarks/aggregate-results.csv), [plot generator](benchmarks/generate_charts.py).

## Incident analyser with published image

A previously ECR-published analyser image was executed locally with 11 synthetic JSONL records. It identified three incident groups-a 5xx burst, 4xx burst and repeated authentication failures-and produced a private Markdown incident report. The status output recorded `report_created`, three incidents and successful local Ollama model integration. A deliberately inserted synthetic header secret did not appear in the tested report.

This establishes that a published container worked with a local model under those test conditions. The model output is an unverified hypothesis. One fixture is not comprehensive validation of redaction or incident-classification accuracy. The test container used a non-root UID selected for permission compatibility with the private report mount.

## LAN-based WireGuard check

On the approved Android device using the same Wi-Fi as the host, Open WebUI loaded with WireGuard on and did not load with WireGuard off. This supports the intended gateway access boundary for the tested peer/network combination. The mobile-data connection was not part of the implemented LAN-only VPN arrangement. Neither broader interface exposure nor IPv6/network-path exhaustiveness was tested.

## Windows browser access

Two Caddy HTTPS listeners returned HTTP 200 to `curl -k` on the Windows host. Nevertheless, the localhost listener showed a blank screen in an Edge browser during this session. The VPN-interface listener loaded the application login and supported a completed Qwen 2.5 7B response. Therefore an HTTP 200 is **not** counted as proof that the browser frontend rendered successfully. The localhost browser issue remains unexplained.

## Monitoring

The authenticated Grafana dashboard displayed GPU utilisation, GPU VRAM, temperature and NVIDIA driver-reported power. The captured container CPU and memory panels displayed **No data**. In the final idle check, native WSL `nvidia-smi` and the GPU exporter container both reported **0% utilisation, 57°C and 1.62 W**. This verifies that the exporter reproduces the driver's reported value, not that whole-GPU electricity usage was independently measured. The power-limit field was unavailable through the checked WSL query.

## CI and supply chain

An earlier Phase 5 verification recorded 39 passing automated Python tests and successful workflow runs for image build, Trivy scan, GitHub OIDC authentication and private ECR publication. Trivy's configured gate covers **fixable CRITICAL** findings and ignores unfixed findings; it does not prove that the image has no vulnerabilities. The later documentation PR's CI checks also passed in a recorded workflow run. Neither fact establishes continuous deployment to the laptop.


## Not established

Production TLS trust rollout, full Windows reboot recovery, public-internet VPN ingress, comprehensive secret detection, high availability, automatic rollbacks, production incident detection accuracy or model response quality. These are intentional limits or open verification gaps, not demonstrated capabilities.
