"""Report loaded Ollama models and their memory placement."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen


def summarize(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("models"), list):
        raise ValueError("Expected /api/ps JSON with a models array")
    rows = []
    for m in payload["models"]:
        if not isinstance(m, dict) or not isinstance(m.get("name"), str):
            raise ValueError("Missing model name")
        size, vram = m.get("size"), m.get("size_vram")
        if type(size) is not int or type(vram) is not int or not 0 <= vram <= size:
            raise ValueError("Expected 0 <= size_vram <= size in bytes")
        rows.append(
            dict(
                model=m["name"],
                total_bytes=size,
                vram_bytes=vram,
                non_vram_bytes=size - vram,
                context=m.get("context_length"),
            )
        )
    return dict(
        models=sorted(rows, key=lambda r: -r["total_bytes"]),
        total_bytes=sum(r["total_bytes"] for r in rows),
        vram_bytes=sum(r["vram_bytes"] for r in rows),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--file", type=Path)
    g.add_argument("--host", default="http://127.0.0.1:11434")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        if a.file:
            data = json.loads(a.file.read_bytes())
        else:
            if urlsplit(a.host).scheme not in ("http", "https"):
                raise ValueError("Use an HTTP or HTTPS endpoint")
            with urlopen(a.host.rstrip("/") + "/api/ps", timeout=5) as response:
                data = json.load(response)
        result = summarize(data)
    except (OSError, ValueError) as e:
        p.exit(1, f"Cannot read Ollama snapshot: {e}\n")
    if a.json:
        print(json.dumps(result))
        return
    print("TOTAL GiB   VRAM GiB   OTHER GiB   CONTEXT   MODEL")
    for row in result["models"]:
        print(
            f"{row['total_bytes'] / 2**30:9.2f} {row['vram_bytes'] / 2**30:10.2f} {row['non_vram_bytes'] / 2**30:11.2f} {str(row['context'] or '-'):>9}   {row['model']}"
        )
    print(
        f"{len(result['models'])} loaded | {result['total_bytes'] / 2**30:.2f} GiB total | {result['vram_bytes'] / 2**30:.2f} GiB VRAM"
    )


if __name__ == "__main__":
    main()
