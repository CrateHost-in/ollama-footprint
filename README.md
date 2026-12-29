# ollama-footprint

Inspect the models currently loaded by Ollama. The CLI reads one snapshot from `/api/ps` or a saved JSON file and sorts models by reported size. It makes no inference requests.

## Try the sample

Python 3.10+ is sufficient. Run from the repository root.

```sh
python3 footprint.py --file sample.json
```

The included snapshot uses synthetic data.

```text
TOTAL GiB   VRAM GiB   OTHER GiB   CONTEXT   MODEL
     6.00       4.00        2.00      8192   example-large
     2.00       0.00        2.00         -   example-small
2 loaded | 8.00 GiB total | 4.00 GiB VRAM
```

## Inspect a running server

```sh
python3 footprint.py
python3 footprint.py --host http://127.0.0.1:11434 --json
```

The default address is `http://127.0.0.1:11434`. For a remote server, forward the port through SSH and point the CLI at the local end of the tunnel.

## Compare two runs

Capture a snapshot during each workload. Use a different filename for each run.

```sh
curl -fsS http://127.0.0.1:11434/api/ps > snapshot.json
python3 footprint.py --file snapshot.json --json
```

Match model digests and context lengths before comparing results. The JSON output preserves byte counts.

| Column | Meaning |
| --- | --- |
| TOTAL | Model size reported by Ollama. |
| VRAM | Portion Ollama reports in video memory. |
| OTHER | TOTAL minus VRAM. Use OS metrics to measure actual host RAM use. |
| CONTEXT | Context length in tokens. A dash indicates a missing or zero value. |

An empty list means no models were loaded at capture time. The totals exclude unrelated processes and cannot establish how much memory remains available.

Run `python3 -m unittest -v` for offline tests.

[Ollama API](https://docs.ollama.com/api/ps) · [Compare two hosts](https://github.com/CrateHost-in/hosting-guides/blob/main/ollama.md) · [CrateHost Linux VPS](https://cratehost.in/vps)
