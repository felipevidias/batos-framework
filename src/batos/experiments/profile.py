"""Wall-time and memory profiling for a full BA-TOS workflow."""

import json
from pathlib import Path
import threading
import time
from typing import Any

import psutil

from batos.experiments.config import load_yaml_mapping
from batos.workflows.full import run_full_pipeline


def profile_workflow(
    config_path: str | Path,
    output_path: str | Path | None = None,
    sample_interval: float = 0.10,
    verbose: bool = True,
) -> Path:
    """Run a workflow while sampling resident memory in the current process."""
    if sample_interval <= 0:
        raise ValueError("sample_interval must be positive")

    config_path = Path(config_path)
    config = load_yaml_mapping(config_path)
    process = psutil.Process()
    baseline_rss = int(process.memory_info().rss)
    peak_rss = baseline_rss
    stop_event = threading.Event()

    def monitor() -> None:
        nonlocal peak_rss
        while not stop_event.wait(sample_interval):
            try:
                peak_rss = max(peak_rss, int(process.memory_info().rss))
            except psutil.Error:
                return

    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    started = time.perf_counter()

    try:
        result = run_full_pipeline(config, verbose=verbose)
    finally:
        elapsed = time.perf_counter() - started
        peak_rss = max(peak_rss, int(process.memory_info().rss))
        stop_event.set()
        thread.join(timeout=max(1.0, sample_interval * 4))

    payload: dict[str, Any] = {
        "config": str(config_path),
        "elapsed_seconds": elapsed,
        "baseline_rss_bytes": baseline_rss,
        "peak_rss_bytes": peak_rss,
        "peak_delta_bytes": max(0, peak_rss - baseline_rss),
        "final_labels": str(result.final_labels_path),
        "run_manifest": str(result.manifest_path),
    }

    profile_path = Path(
        output_path or result.output_dir / "performance_profile.json"
    )
    profile_path.parent.mkdir(parents=True, exist_ok=True)
    profile_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )

    if verbose:
        print(f"[profile] elapsed = {elapsed:.3f} s")
        print(f"[profile] peak RSS = {peak_rss / (1024 ** 2):.2f} MiB")
        print(f"[profile] wrote = {profile_path}")

    return profile_path
