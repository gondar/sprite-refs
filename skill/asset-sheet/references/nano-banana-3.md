# Nano Banana 3 (`gemini-nano-banana-3`): how to call it and what it is good at

The house default image model since 2026-12-15 (owner's direction: Nano Banana over GPT, the price matches).
Google released it on 2026-12-08. We reach it through APIYI, like every other image model.
Upstream docs: https://docs.apiyi.com/en/api-capabilities/nano-banana-3/overview.md (append `.md` to any page
there for plain text; `text-to-image`, `image-edit` and `advanced` sit beside `overview`).

This file has identical copies in `image-generation/references/` and `asset-sheet/references/`
(source of truth: `gondar/sprite-refs`). Change both.

## Before the first call: the token

- **Group:** Nano Banana 3 is served only in APIYI's `NanoBanana3` group (0.6x), not in `default`.
  Our key has `NanoBanana3` added as a fallback group (2026-12-14).
- **Billing mode:** the token's billing mode must be *pay-as-you-go priority*. The model has no per-request price.
- **Errors you will see:**
  - `Current group default has no available channels for model gemini-nano-banana-3`: the token lacks the group.
    Only the owner can fix that, in the APIYI console.
  - `403 GetModelFixedPrice not found`: the token is on per-request billing.
- **Auth:** the cloud proxy injects the key for `api.apiyi.com`. Send `Authorization: Bearer $APIYI_API_KEY`;
  in the sandbox use any dummy value (`APIYI_API_KEY=dummy`) and the proxy replaces it.

## The call

Gemini native, synchronous: there is no task id. A client that disconnects loses the image, and the call is still billed.

```
POST https://api.apiyi.com/v1beta/models/gemini-nano-banana-3:generateContent
{"contents":[{"parts":[{"text":"<prompt>"}, {"inlineData":{"mimeType":"image/png","data":"<b64>"}} ...]}],
 "generationConfig":{"responseModalities":["IMAGE"],
   "imageConfig":{"imageSize":"1K|2K|4K|8K","aspectRatio":"1:1", "background":"TRANSPARENT"}}}
```

- **Script:** use `scripts/gen_image.py` from the asset-sheet or sprite-pipeline skill (they are identical). It logs
  every call to `jobs/jobs.jsonl` with its cost. Example:
  `gen_image.py --model gemini-nano-banana-3 --size 2K --aspect 1:1 [--background transparent] [--ref IMG ...]
  [--thinking high] --prompt-file p.txt --out o.png`.
- **Timeouts:** 360 s for a normal call, 900 s for 8K. The script sets both.
- **Reading the response:** the image is base64 in `candidates[0].content.parts[].inlineData.data`.
  - The parts vary in number and order, so never hard-code an index.
  - Keep the LAST `inlineData` that is not a `thought`.
  - Read the `mimeType` from the response. A plain call comes back as JPEG; a transparent one as PNG.
- **Every request part holds either `text` or `inlineData`, never both.**
- **Allowed input mime types:** `image/png`, `image/jpeg`, `image/webp`, `image/heic`, `image/heif`.
  `image/jpg` returns 400.
- **Never send `imageConfig.imageOutputOptions`.** Only the Vertex route knows it; on the AI Studio route it
  returns 400 `Unknown name "imageOutputOptions"`.
- **Set `aspectRatio` explicitly.** If you leave it out, the model picks one.
  - 14 ratios: `1:1 1:4 4:1 1:8 8:1 2:3 3:2 3:4 4:3 4:5 5:4 9:16 16:9 21:9`.
  - Measured: `4:3` at 4K returned 4672×3504.
- **Thinking is on by default** (medium). `thinkingConfig.thinkingLevel: "high"` costs more thinking tokens; use it
  for dense or text-heavy layouts.
- **OpenAI-compatible `/v1/chat/completions`** returns a basic image as a markdown data URL. Edits, transparency and
  sizes need the native call above.

## Price (token-billed, measured on our calls)

List prices are Google's: input $1.50, text/thinking out $7.50, image out $30 per 1M tokens, then x0.6 for the group.
Image tokens per output: 1K 1120 · 2K 1680 · 4K 3780 · 8K 11340. Thinking adds about 500–2000 tokens per call.

| Output | Measured tokens (image + thinking) | Cost at 0.6x |
|---|---|---|
| 1K, 1:1, one object | 1120 + 582 | ≈ $0.023 |
| 1K, transparent icon | 1120 + 707 | ≈ $0.023 |
| 2K, 3×3 asset sheet, transparent | 1680 + 2034 | ≈ $0.039 |
| 2K, edit of that sheet (sheet as input) | 1680 + 777 | ≈ $0.035 |
| 4K, 4×3 character pose sheet + 1 reference | 3780 + 1518 | ≈ $0.076 |

- **An edit costs about the same as a new image.** You pay for the output image. The input image is cheap input
  tokens.
- **Packing is where it gets cheap.** A 1K image costs the same with 1 object or 64, so put many assets on one
  sheet (the asset-sheet skill).
- `gen_image.py` computes the cost from `usageMetadata` for this model.

## What it is good at (measured 2026-12-14)

- **Transparent background: `imageConfig.background: "TRANSPARENT"`.**
  - Returns an RGBA PNG.
  - On a 1K icon: 80 % of the pixels fully transparent, 19 % fully opaque, 1.2 % soft edge.
  - No key colour and no keying, and glow or pink no longer clash with a magenta key.
  - `cut_assets.py --key alpha` (or `auto`) cuts such a sheet directly.
  - Watch the soft edge: one character sheet had a 1 px pale halo outside the ink line. It showed on a dark
    background (soft-edge brightness 93 against the still's 17). Check every cut on the game's darkest background;
    if it shows, erode the alpha by 1 px or darken the edge pixels.
- **Changing ONE asset on a sheet.**
  - Send the sheet back with "Replace ONLY the drum (top-right item) with a tambourine in the same style, same
    size and same position. Keep the other eight items exactly as they are. Keep the transparent background."
  - The drum became a tambourine in place.
  - The other 8 cells changed by at most 0.7/255 on average, with no pixel off by more than 30, which is invisible.
  - This is the way to fix a single miss on a sheet: do not regenerate the whole sheet.
  - Only 9 items were tested, not a 64-item sheet.
- **Holding a character's identity across many poses.**
  - 12 poses of the Przybieżeli Lamb from one reference.
  - Head size varied ±1 % and height 3.8 %.
  - The ink line and wool matched the still better than the gpt-image GIF route.
- **8K output, stronger in-image text, multi-reference composition.** The APIYI docs claim these; we have not
  measured them yet.

### Advanced (from the APIYI docs, not yet tried here)

- **Layer decomposition:** prompt for 3–6 layers, at 2K with thinking `high`.
- **Upscale:** `imageConfig.task: "UPSCALE"` with a target `imageSize`, and no `aspectRatio`. 1K → 8K returns 400.
- **Layered SVG:** `task: "SVG_LAYERING"`, with `responseModalities: ["TEXT","IMAGE"]`, at 1K or 2K.
- **Mask edit:**
  - Mark the parts with `imageMetadata.referenceType` `BASE_IMAGE` / `MASK`.
  - The base must be OPAQUE, with a same-size PNG mask: white = edit, black = keep.
  - Base area must be about 481² to 2048².
  - Leave out size and ratio.
  - It will not work on a transparent sheet. On one, edit by instruction (above), or flatten the sheet first.

## What it is NOT good at

- **Motion sequences in one call.**
  - Asked for a 12-frame trot of the Lamb on one 4×3 sheet, it drew about four poses shuffled back and forth.
    Frames 6–11 repeated 0–5, and no hoof moved steadily backward for more than 2 frames.
  - The animation reviewer called it worse than the gpt-image GIF route; the foot lock cannot fix it.
  - Animation stays on `generate-game-gifs` (the default) and MiniMax-H3 (`sprite-pipeline`).
  - Nano Banana 3 makes the still, the design and the static assets those routes start from.

## Which model when (house rule, 2026-12-15)

| Job | Model |
|---|---|
| Designs, mockups, moodboards, style frames, characters, scenes, backgrounds | **`gemini-nano-banana-3`** (1K–2K for drafts, 4K for finals) |
| Asset sheets (props, icons, items) | **`gemini-nano-banana-3`**, transparent at 2K, or a key colour at 1K–2K |
| Fixing one asset or one detail on an existing image | **`gemini-nano-banana-3`** edit (send the image back) |
| Identity-locked edits (cutout overlays, poses from a still) | **`gemini-nano-banana-3`** |
| Anything that moves | `generate-game-gifs` (gpt-image GIF) → MiniMax-H3 (`sprite-pipeline`) |
| NB3 misses twice with a better prompt | `gpt-image-2` (`--stream 2`) or `nano-banana-pro` (`gemini-3-pro-image`); tell the person why |
| Cheap 1K bulk where NB3's thinking cost matters | `gemini-3.1-flash-image` / `gemini-nano-banana-2.1` |
