# Changelog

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
