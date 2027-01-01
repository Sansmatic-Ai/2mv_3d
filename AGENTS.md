# Agent Guidelines — 2mv_3d

This repository implements the **2mv-Turbo** CPU 3D asset factory using
`tencent/Hunyuan3D-2mv` (`hunyuan3d-dit-v2-mv-turbo`) plus FlashVDM, ported from
the `wb-in/Hy_3d` workflow and rebranded for `Sansmatic-Ai/2mv_3d`.

## Safe Rules for AI Agents Working in This Repo
1. **2mv-Turbo (`local-cpu-2mv-turbo.yml`):** Use `local-cpu-2mv-turbo.yml` (local CPU, primary) or `generate-3d.yml` (HF ZeroGPU, optional textured PBR).
2. **Never commit secrets or API tokens** to any file in this repo.
3. **Respect push cooldown:** Wait **20–30 seconds** between consecutive pushes to `main`.
4. **Never delete `download/` or `input/` files manually** unless you are certain they are no longer needed; the workflows manage cleanup/resume state.
5. **DEFAULT source image standard (`input/<name>.png`):** Always use the official **4×2 Multi-View Dragon Template** (`docs/templates/default_multiview_4x2_template.png` & `docs/DEFAULT_MULTIVIEW_TEMPLATE.md`) — 2 rows × 4 columns on clean light cool-grey `#EDF0F4` studio background, top row `FRONT VIEW | LEFT PROFILE | RIGHT PROFILE | BACK VIEW` (exact equal height, 0° tilt, clear gap above labels), bottom row `TOP VIEW | BOTTOM VIEW | 3/4 PERSPECTIVE | DETAIL CALLOUTS`. Uploading images to `input/` auto-triggers `local-cpu-2mv-turbo.yml` (balanced defaults `steps=8`, `octree=320`, `crop_sheet_views=true`).
6. **Recommended 2mv-Turbo workflow (`local-cpu-2mv-turbo.yml`):**
   - Defaults: `num_inference_steps="8"`, `octree_resolution="320"`, `num_chunks="8000"`, `guidance_scale="5.0"`, `dtype="bfloat16"`, `enable_flashvdm=true`, `crop_sheet_views=true`.
   - Do not cache duplicate `.ckpt` files alongside `.safetensors` — that exceeds GitHub Actions' 10 GB repo cache limit.
   - Keep the CPU `torch.backends.cuda.sdp_kernel` and `MCSurfaceExtractor.run` float32 cast patches inside `run_2mv_turbo_cpu.py`.
7. **Output naming:** Generated models are `download/<name>_2mv_turbo.glb`, and `download/models.json` is synced automatically after each wave.

## Generation Limit (mandatory)
- At most **6 new models per run**. `guard.py` blocks larger runs before 2mv-Turbo loads.
- Do not raise, bypass or remove the limit unless the repo owner asks.
- If blocked, tell the owner the message. Do not delete files to get past it.
- Start runs by hand. No loops, parallel runs or extra accounts.
