# MMORPG Forest & Environment Asset Batch (40 assets)

40 stylized 4×2 orthographic turnaround sheets for **2mv-Turbo** live in `forest_env/`:

- `01`–`14`: forest trees (oak, birch, maple, willow, cherry blossom, pine, spruce, redwood, cypress, palm, acacia, mangrove, dead gnarled, bonsai)
- `15`–`26`: rocks & terrain (granite, mossy, snow, sandstone mesa, volcanic basalt, river cobbles, cliff pillar, natural arch, basalt columns, cairn, crystal vein, menhir)
- `27`–`40`: forest props & flora (hollow stump, mossy log, giant mushroom, fern, bamboo, thorn bush, mossy treant statue, forest shrine, wooden bridge, stone well, fence, campfire ring, lantern post, watchtower ruin)

## Regenerate sheets
```bash
python3 batch_queue/generate_forest_env_sheets.py
```

## Build all 40 (6 per run, respecting `guard.py`)
1. Warm the Actions cache once: **Actions → Local CPU 3D (2mv-Turbo) → Run workflow** with `cache_only: true`.
2. Run **Actions → Forest & Environment Batch (40 assets, 6 per run) → Run workflow** with `auto_chain: true`.

The batch workflow stages up to 6 unbuilt sheets into `input/`, dispatches `Local CPU 3D (2mv-Turbo)`, waits for the wave, and chains the next batch until all 40 models exist in `download/<name>_2mv_turbo.glb`.

You can also stage batches manually by copying up to 6 sheets from `batch_queue/forest_env/` into `input/` on `main`.
