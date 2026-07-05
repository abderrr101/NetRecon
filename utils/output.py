import json
import os
from datetime import datetime

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")


def _ensure_dir():
    os.makedirs(RESULTS_DIR, exist_ok=True)


def _stamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def save_json(data, prefix="scan"):
    _ensure_dir()
    path = os.path.join(RESULTS_DIR, f"{prefix}_{_stamp()}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, default=str)
    return path


def save_txt(data, prefix="scan"):
    _ensure_dir()
    path = os.path.join(RESULTS_DIR, f"{prefix}_{_stamp()}.txt")
    lines = [f"=== {prefix} ===", f"date: {datetime.now().isoformat()}", ""]
    lines.extend(_to_lines(data))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def _to_lines(data, indent=0):
    lines = []
    pad = "  " * indent
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                lines.append(f"{pad}{key}:")
                lines.extend(_to_lines(value, indent + 1))
            else:
                lines.append(f"{pad}{key}: {value}")
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                lines.extend(_to_lines(item, indent))
                lines.append("")
            else:
                lines.append(f"{pad}- {item}")
    else:
        lines.append(f"{pad}{data}")
    return lines


def save_all(data, prefix="scan"):
    return {"json": save_json(data, prefix), "txt": save_txt(data, prefix)}
