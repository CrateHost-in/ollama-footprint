# ollama-footprint

See which loaded models account for memory on a self-hosted Ollama server. Read a single snapshot without generating tokens or loading a model.

## Run with Python 3.10+

```sh
python3 footprint.py --file sample.json
python3 footprint.py
python3 footprint.py --host http://127.0.0.1:11434 --json
```

The first command uses synthetic data and works offline.

```text
TOTAL GiB   VRAM GiB   OTHER GiB   CONTEXT   MODEL
     6.00       4.00        2.00      8192   example-large
     2.00       0.00        2.00         -   example-small
2 loaded | 8.00 GiB total | 4.00 GiB VRAM
```

Rows are sorted by reported size. OTHER is size minus size_vram. The JSON mode keeps exact bytes for logging. A dash means the API omitted context length or returned zero.

## Compare two deployments

Save a snapshot while each server is handling the same workload.

```sh
curl -fsS http://127.0.0.1:11434/api/ps > snapshot.json
python3 footprint.py --file snapshot.json --json
```

Check that model names and context lengths match before comparing placement. Loaded-model totals can differ from process RSS or physical GPU allocations. Shared memory, runtime overhead and other processes affect the machine separately.

The client expects [Ollama /api/ps](https://docs.ollama.com/api/ps) with size and size_vram. Keep the endpoint private. For a remote host use an SSH tunnel. Avoid committing real snapshots containing internal model names.

Maintained by [CrateHost](https://cratehost.in/).

## Tests

Run `python -m unittest -v` from the repository root.
