"""Environment inspection utility for FinSahayakLM V2."""

import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


def parse_nvidia_smi_csv(csv_output: str) -> List[Dict[str, Any]]:
    """Parse multi-GPU CSV output from nvidia-smi."""
    gpus: List[Dict[str, Any]] = []
    for idx, raw_line in enumerate(csv_output.strip().splitlines()):
        line = raw_line.strip()
        if not line:
            continue
        parts = [x.strip() for x in line.split(",")]
        if len(parts) < 4:
            continue
        name, driver, mem_total, mem_free = parts[0], parts[1], parts[2], parts[3]
        gpus.append(
            {
                "index": idx,
                "name": name,
                "driver_version": driver,
                "vram_total_mib": int(mem_total),
                "vram_free_mib": int(mem_free),
            }
        )
    return gpus


def get_nvidia_smi_info() -> Dict[str, Any]:
    """Query nvidia-smi for all available GPUs, driver, and VRAM."""
    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,driver_version,memory.total,memory.free",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
        )
        gpus = parse_nvidia_smi_csv(result.stdout)
        return {
            "available": len(gpus) > 0,
            "gpu_count": len(gpus),
            "gpus": gpus,
        }
    except FileNotFoundError:
        return {
            "available": False,
            "gpu_count": 0,
            "gpus": [],
            "error": "nvidia-smi not found in PATH",
        }
    except Exception as exc:
        return {
            "available": False,
            "gpu_count": 0,
            "gpus": [],
            "error": str(exc),
        }


def get_pytorch_info() -> Dict[str, Any]:
    """Check if PyTorch and CUDA are available in the current Python environment."""
    try:
        import torch  # type: ignore

        cuda_ok = bool(torch.cuda.is_available())
        devices = []
        if cuda_ok:
            for i in range(torch.cuda.device_count()):
                devices.append(
                    {
                        "index": i,
                        "name": torch.cuda.get_device_name(i),
                    }
                )
        return {
            "installed": True,
            "version": torch.__version__,
            "cuda_available": cuda_ok,
            "cuda_version": torch.version.cuda,
            "device_count": len(devices),
            "devices": devices,
        }
    except ImportError as exc:
        return {
            "installed": False,
            "cuda_available": False,
            "device_count": 0,
            "devices": [],
            "error": str(exc),
        }


def collect_environment_report() -> Dict[str, Any]:
    """Collect full environment audit dictionary."""
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "os": {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
        },
        "python": {
            "version": platform.python_version(),
            "executable": sys.executable,
        },
        "gpu": get_nvidia_smi_info(),
        "pytorch": get_pytorch_info(),
    }


def main() -> None:
    report = collect_environment_report()
    out_path = Path("reports/phase-00-environment.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
