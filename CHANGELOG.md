# Changelog

## 0.2.0 — 2026-12-24

- The default **Temperature** is now 0.3 instead of 0, which could make the model repeat
  itself endlessly.
- Documentation: running llama.cpp on macOS, Windows and Linux, the tested MacBook Air M1
  setup, and the live preview.
- **Repetition loops are stopped.** When the model keeps writing the same text (common at
  temperature 0), the generation stops, the repetition is removed and the message suggests
  a higher temperature, instead of spending every token and returning an empty group.
- A truncated SVG keeps the shape it was drawing (up to its last complete path command)
  instead of dropping it.
- Optional live preview: **Show progress in the web browser** (off by default) opens a local
  page that draws the SVG while it is being generated.
- **Continue incomplete results.** When a complex image runs out of tokens or GPU quota,
  the partial SVG is saved inside its group, marked *(incomplete)*. Select the group and
  click **Apply** again, even days later, to resume from where it stopped.
- **OpenAI-compatible backend.** New **Backend** option in the **Account** tab to use your
  own `vllm serve` server (Baidu's documented setup) instead of the Hugging Face Space, with
  **Server URL**, **API key** and **Model name** fields. Tested with llama.cpp's
  `llama-server` on an Apple M1 (about 61 tokens/s); see the README for the setup. Not yet
  tested against a real vLLM server.
- The OpenAI-compatible backend gives up after 5 minutes without data, keeping the partial
  SVG, instead of leaving Inkscape waiting forever.
- Every result message now starts with ✔ *SVG complete* or ⚠ *SVG INCOMPLETE*, since
  Inkscape's own "completed, loading result" only means the script has finished.
- **`preserveAspectRatio="slice"`** is now handled: the result lines up with the visible
  part of the image and is clipped to the image box.
- Stops cleanly when the model's context (about 32,000 tokens) is full, instead of asking
  for one token at a time.
- The menu item is now **Vectorize image…**, since the model no longer has to run in the
  cloud.
- Command line: `--backend`, `--url`, `--api-key`, `--model` and `--resume`.
- Fixed: an embedded SVG image crashed the extension instead of showing a message.
- Fixed: with the Hugging Face Space, generation stopped after the first GPU call, because
  the Space reports streamed text chunks, not tokens. It now continues until the SVG is
  closed or **Maximum total tokens** is spent.
- Fixed: messages appeared in English when Inkscape's interface language was set to
  *System default*. The extension now follows Inkscape's language preference, then the
  system's interface language.

## 0.1.0 — 2026-12-23

First release.

- **Vectorize image (cloud)** extension for Inkscape 1.4. It redraws selected bitmap
  images, or an image file, as editable SVG with Baidu's Unlimited-SVG model, through its
  Hugging Face Space.
- Places the result above each image as a group, with the same position, size and
  transform, optionally clipped to the image outline. Ids are prefixed so several results
  never collide.
- Finishes long SVGs over several GPU calls, and inserts the partial SVG if the quota runs
  out halfway.
- **Account** tab for the Hugging Face token and the Space URL, with a token check. The
  token can also come from `HF_TOKEN` or `~/.cache/huggingface/token`.
- English and Spanish interface.
- `hf_client.py` command-line client.

Known limitations: it needs a Hugging Face account and token (the anonymous quota runs out
after one or two images); it depends on Baidu's Space unless you point it at your own
instance; Inkscape blocks while it works. Tested only on Inkscape 1.4.4 for macOS.
