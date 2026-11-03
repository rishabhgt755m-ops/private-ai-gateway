import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer

QUERY = [
    "utilization.gpu",
    "memory.used",
    "memory.total",
    "temperature.gpu",
    "power.draw",
]

METRICS = [
    ("gateway_gpu_utilization_percent", "GPU utilization percentage"),
    ("gateway_gpu_memory_used_bytes", "GPU memory used in bytes"),
    ("gateway_gpu_memory_total_bytes", "Total GPU memory in bytes"),
    ("gateway_gpu_temperature_celsius", "GPU temperature in Celsius"),
    ("gateway_gpu_power_watts", "GPU power consumption in watts"),
]


def collect_metrics():
    result = subprocess.run(
        [
            "nvidia-smi",
            "--query-gpu=" + ",".join(QUERY),
            "--format=csv,noheader,nounits",
        ],
        capture_output=True,
        text=True,
        timeout=10,
        check=True,
    )

    lines = result.stdout.strip().splitlines()
    if not lines:
        raise ValueError("No GPU data returned")

    values = [value.strip() for value in lines[0].split(",")]
    if len(values) != len(METRICS):
        raise ValueError("Unexpected GPU data format")

    output = []
    for (name, description), value in zip(METRICS, values):
        if value.upper() == "N/A":
            continue

        number = float(value)
        if name.endswith("_bytes"):
            number *= 1024 * 1024

        output.append(f"# HELP {name} {description}")
        output.append(f"# TYPE {name} gauge")
        output.append(f"{name} {number}")

    return "\n".join(output) + "\n"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            self.send_error(404)
            return

        try:
            body = collect_metrics().encode()
            status = 200
        except (subprocess.SubprocessError, ValueError, OSError) as error:
            print(f"GPU collection failed: {error}", flush=True)
            body = b""
            status = 503

        self.send_response(status)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 9835), Handler).serve_forever()
