# Unlimited-SVG for Inkscape

*[Leer en español](README.es.md)*

An Inkscape 1.4 extension that redraws bitmap images (PNG, JPG…) as editable SVG
with [baidu/Unlimited-SVG](https://github.com/baidu/Unlimited-SVG). The model does not
run on your computer. It runs in the cloud, in Baidu's Hugging Face Space
([`baidu/Unlimited-SVG`](https://huggingface.co/spaces/baidu/Unlimited-SVG)), so you
do not need a GPU. You do need a **Hugging Face account and a read-only token**.

## Quick start

1. [Install the extension](#1-install-the-extension) and restart Inkscape.
2. [Create a Hugging Face account](#2-create-a-hugging-face-account) (free).
3. [Create a read-only token](#3-create-a-read-only-token).
4. [Enter the token in the **Account** tab](#4-configure-the-extension-account-tab) and check it.
5. [Select an image and click **Apply**](#5-vectorize-an-image).

## 1. Install the extension

The extension is plain Python and works the same on **macOS, Windows and Linux**. It
requires **Inkscape 1.4** and only uses what ships with Inkscape (Python, lxml and usually
Pillow), so you do not need to install anything else. So far it has been tested on
Inkscape 1.4.4 for macOS; please report problems on other systems.

Installing means putting the `unlimited_svg` folder inside Inkscape's **user extensions
folder** and restarting Inkscape.

### Step 1: find your user extensions folder

The surest way is to ask Inkscape: open **Edit → Preferences → System** and look at
**User extensions**. These are the usual locations:

| System / type of install | User extensions folder |
|---|---|
| macOS | `~/Library/Application Support/org.inkscape.Inkscape/config/inkscape/extensions` |
| Windows | `%APPDATA%\inkscape\extensions` (that is, `C:\Users\<you>\AppData\Roaming\inkscape\extensions`) |
| Linux (distribution package, AppImage) | `~/.config/inkscape/extensions` |
| Linux (Flatpak) | `~/.var/app/org.inkscape.Inkscape/config/inkscape/extensions` |
| Linux (Snap) | `~/snap/inkscape/current/.config/inkscape/extensions` |

If the folder does not exist yet, create it.

### Step 2: install from a release (recommended)

Download `unlimited_svg-<version>.zip` from the
[latest release](https://github.com/ikeralbeniz/Unlimited-SVG-Inkscape/releases/latest) and
unzip it into the user extensions folder. When you are done, the file
`extensions/unlimited_svg/unlimited_svg.inx` must exist. Make sure you do not end up with an
extra folder level in between.

**macOS** (Terminal):

```bash
EXT="$HOME/Library/Application Support/org.inkscape.Inkscape/config/inkscape/extensions"
mkdir -p "$EXT"
unzip ~/Downloads/unlimited_svg-0.1.0.zip -d "$EXT"
```

You can also open the folder in Finder (**Go → Go to Folder…**, paste the path) and
double-click the zip there.

**Windows** (PowerShell):

```powershell
$ext = "$env:APPDATA\inkscape\extensions"
New-Item -ItemType Directory -Force $ext | Out-Null
Expand-Archive "$env:USERPROFILE\Downloads\unlimited_svg-0.1.0.zip" -DestinationPath $ext
```

You can also type `%APPDATA%\inkscape\extensions` in File Explorer's address bar, then
right-click the zip, choose **Extract All…** and pick that folder.

**Linux** (terminal; change `EXT` for Flatpak or Snap, as in the table):

```bash
EXT="$HOME/.config/inkscape/extensions"
mkdir -p "$EXT"
unzip ~/Downloads/unlimited_svg-0.1.0.zip -d "$EXT"
```

On Linux, distribution packages of Inkscape use the system's Python. If the extension says
*Pillow (PIL) is required*, install it with your package manager, for example
`sudo apt install python3-pil` (Debian, Ubuntu) or `sudo dnf install python3-pillow`
(Fedora). Flatpak, Snap and AppImage builds include it.

### Step 3: restart Inkscape

Close Inkscape completely (on macOS, **Inkscape → Quit Inkscape** or ⌘Q, not only the
window) and open it again. The extension appears in
**Extensions → Unlimited-SVG → Vectorize image…**. If it does not, check that
`unlimited_svg.inx` is directly inside `extensions/unlimited_svg/`.

### Install from source (for development)

Clone the repository and link the `unlimited_svg` folder into the user extensions folder,
so that `git pull` updates the extension. Restart Inkscape after any change.

macOS and Linux (change `EXT` to your folder from the table):

```bash
git clone https://github.com/ikeralbeniz/Unlimited-SVG-Inkscape.git
cd Unlimited-SVG-Inkscape
EXT="$HOME/Library/Application Support/org.inkscape.Inkscape/config/inkscape/extensions"
ln -s "$PWD/unlimited_svg" "$EXT/unlimited_svg"
```

Windows (Command Prompt; a directory junction does not need administrator rights):

```bat
git clone https://github.com/ikeralbeniz/Unlimited-SVG-Inkscape.git
cd Unlimited-SVG-Inkscape
mklink /J "%APPDATA%\inkscape\extensions\unlimited_svg" "%CD%\unlimited_svg"
```

### Update or uninstall

- **Update**: delete the `unlimited_svg` folder from the user extensions folder, unzip the
  new version in its place and restart Inkscape. If you installed from source, run
  `git pull` instead. Your settings (token, server URL) are kept, because Inkscape stores
  them in its preferences, not in the extension folder.
- **Uninstall**: delete the `unlimited_svg` folder and restart Inkscape. To also remove the
  token from Inkscape's preferences, clear the **Hugging Face token** field in the
  **Account** tab before deleting the folder.

## 2. Create a Hugging Face account

Sign up for free at <https://huggingface.co/join> and confirm your email address.

A free account is enough to start. A [PRO](https://huggingface.co/subscribe/pro) account
gives you a much larger GPU quota (see [Why the token is needed](#why-the-token-is-needed)).

## 3. Create a read-only token

1. Go to <https://huggingface.co/settings/tokens> and click **Create new token**.
2. Choose the **Read** token type. Do not choose *Fine-grained* or *Write*.
3. Give it a name, such as `inkscape`, and click **Create token**.
4. Copy the token right away. It starts with `hf_` and is shown only once.

It does not need any other permission. With a read-only token, nobody who gets hold of it
can change anything in your account. You can revoke it on the same page at any time.

### Why the token is needed

The Space runs on **ZeroGPU**, Hugging Face's pool of shared free GPUs. Every call reserves
GPU time, which is counted against a **daily quota**:

| How you call it | Quota used |
|---|---|
| No token | Anonymous quota, per IP address. It usually runs out after one or two images. |
| Free account token | Your account's daily quota. |
| PRO account token | A much larger daily quota, and longer GPU calls. |

The token only identifies you to Hugging Face, so the GPU time is charged to your account
instead of your IP. When the quota runs out, the extension shows Hugging Face's message,
including how long until it renews (about 24 hours).

## 4. Configure the extension (Account tab)

Open **Extensions → Unlimited-SVG → Vectorize image…** and go to the **Account** tab
(**Cuenta** if Inkscape is in Spanish).

| Field | What to put in it |
|---|---|
| **Backend** | Where the model runs. Leave **Hugging Face Space** unless you run your own server (see [Using another endpoint](#using-another-endpoint)). |
| **Server URL** | The address of that backend. Leave the default, `https://baidu-unlimited-svg.hf.space`, to use Baidu's Space. |
| **Hugging Face token** | Your `hf_…` token. Used only with the **Hugging Face Space** backend. |
| **API key**, **Model name** | Only for an [OpenAI-compatible server](#option-b-your-own-openai-compatible-server-vllm-or-llamacpp). Leave them as they are otherwise. |

**Check that it works:** click **Apply** with the **Account** tab open. The drawing is not
changed. With the Hugging Face Space backend, the extension shows:

- **Hugging Face account**: your user name, if the token is valid.
- **The Space identifies the request as**: the account the GPU time is charged to. If it
  says *anonymous*, the token is not reaching ZeroGPU and you are using the IP quota.

With an OpenAI-compatible server, it shows the models the server offers, and warns you if
**Model name** is not among them.

Inkscape remembers all these fields between sessions.

### Other places for the token

If you leave **Hugging Face token** empty, the extension looks for a token here, in this
order:

1. The `HF_TOKEN` or `HUGGING_FACE_HUB_TOKEN` environment variables. Apps opened from the
   Dock, the Start menu or a desktop launcher usually do not see the variables you set in a
   terminal. On Windows you can set one for your user with `setx HF_TOKEN hf_…` and then
   restart Inkscape.
2. The token file. `hf auth login` (from the `huggingface_hub` package) creates it, or you
   can create it yourself with the token as its only content:

   | System | Token file |
   |---|---|
   | macOS, Linux | `~/.cache/huggingface/token` |
   | Windows | `%USERPROFILE%\.cache\huggingface\token` |

   The Flatpak and Snap versions of Inkscape run in a sandbox and may not see this file.
   With them, use the **Hugging Face token** field.

⚠️ Inkscape stores whatever you type in the **Hugging Face token** field **as plain text**
in its preferences file (`preferences.xml`). If that worries you, use the token file
instead.

## 5. Vectorize an image

1. Import or paste an image into your document (**File → Import…**). Embedded and linked
   images both work.
2. Select one or more images on the canvas.
3. Open **Extensions → Unlimited-SVG → Vectorize image…** and go to the
   **Vectorize** tab.
4. Set the **Temperature**: about 0.3 to 0.5 for logos, diagrams and charts, and 0.5 to 0.8
   for photos. Avoid 0: the model can get stuck repeating itself.
5. Click **Apply** and wait. Inkscape is blocked while it works, without a progress bar.
   A simple image takes seconds; a complex one can take several minutes.

The result is placed **above each image**, as a group named `Unlimited-SVG: <image name>`,
with the same position, size, rotation and scale as the original. Ungroup it or enter the
group to edit the shapes. When it finishes, a message shows how many tokens and GPU calls
it used, and tells you if the SVG is incomplete (see
[Complex images](#complex-images-incomplete-results)).

If nothing is selected, the extension uses the image chosen in the **File** field and
places the result at the top-left corner of the current layer.

### Vectorize tab options

| Option | Default | What it does |
|---|---|---|
| **Temperature** | 0.3 | How freely the model draws. Lower values give cleaner, more predictable shapes, but at 0 or nearly 0 the model can get stuck repeating itself. Higher values work better for photos. |
| **Maximum total tokens** | 8192 | How many new tokens one run may generate (up to 30000). Complex images need more. An incomplete result can be continued in a later run. |
| **Tokens per GPU call** | 2048 | Hugging Face Space only. How much each GPU call generates. Each call reserves GPU time according to this value. Lower it if Hugging Face rejects the requested duration. |
| **Clip to the image outline** | On | Clips the result to the image's outline, hiding anything the model draws in the padding. |
| **Hide the original image** | Off | Hides the source image after vectorizing. It is not deleted. |
| **Show progress in the web browser** | Off | Opens a local page (served from 127.0.0.1 only) that redraws the SVG received so far every 1.5 s, next to the original. Inkscape itself only receives the result at the end. The page closes its server when the extension finishes. |
| **File** | — | An image file to vectorize when nothing is selected. |

### Watching the progress (live preview)

While the extension runs, Inkscape waits and only shows the result at the end. To watch
the SVG being drawn, tick **Show progress in the web browser** in the **Vectorize** tab
(it is off by default). Then, when you click **Apply**:

1. Your default web browser opens a page with the original image on the left and the SVG
   received so far on the right. It refreshes every 1.5 seconds and shows how many KB have
   arrived and how long the run has taken. With several images selected, each one gets its
   own page.
2. At the end the page says how it went: **✔ Complete** (the result is now in Inkscape),
   **⚠ Incomplete** (continue it from Inkscape) or **⚠ Stopped with an error**. The last
   drawing stays on the page, which then reports that the extension has finished. You can
   close it.

What the page shows is the partial SVG made displayable: the shape being written at that
moment can look cut off, and it is completed as more text arrives.

The preview is the easiest way to judge a run early. If the drawing goes wrong, or the
same shape keeps growing without anything new appearing, cancel the run in Inkscape and
try again with another **Temperature**. Cancelling discards that run: nothing is inserted.

The page is served by the extension itself, only on `127.0.0.1` (your own computer, on a
random port), from a temporary folder that is deleted when the extension finishes. Nothing
is sent anywhere else. It works with both backends.

### Complex images: incomplete results

The model writes the SVG token by token, and a detailed image (a photo, a busy
illustration) can need tens of thousands of tokens. A run then stops before the SVG is
finished, either because it reached **Maximum total tokens** or because your GPU quota ran
out. **Nothing is lost**:

1. The extension inserts what it has so far, as a group labelled
   `Unlimited-SVG: <image name> (incomplete)`. The partial SVG is saved inside that group,
   so it survives saving and reopening the document.
2. To continue, **select that group** (not the image) and click **Apply** again. The
   extension resumes from where it stopped and replaces the group with the longer result.
   You can do this later, for example the next day when your quota has renewed.
3. Repeat until the group is no longer marked *(incomplete)*.

Keep the source image in the document: continuing needs it. If you select both the image
and its incomplete group, the extension continues the group instead of starting again.

**Repetition loops.** Sometimes the model gets stuck writing the same thing over and over,
for example the same coordinates inside one shape, and a simple logo uses up all its
tokens. This happens mostly at temperature 0. The extension notices when the text starts
repeating, stops the generation, removes the repetition and tells you. Raise
**Temperature** to about 0.3 and try again: continue the group, or select the image to
start over. An SVG that is cut off keeps the shape it was drawing, up to its last
complete command.

There is a hard limit: the model's context holds about **32,000 tokens**, including about
1,000 for the image. If an SVG reaches it, the extension tells you that it cannot be
continued. To get a complete result with fewer tokens:

- Crop the image to the part you need, or split it into pieces and vectorize each one.
- Reduce detail in an image editor first (fewer colours, less noise or texture). Inkscape
  filters do not help: the extension reads the image's original pixels.

Each run costs GPU time from your daily quota. On a free account, a complex image may take
several days of quota; a PRO account or [your own server](#using-another-endpoint) is
faster.

## Using another endpoint

The official Space belongs to Baidu, not to this project. **Baidu can change its API,
limit it, or take it down at any time**, and the extension would stop working with it. That
is why the **Account** tab lets you choose another **Backend** and **Server URL**. There are
two options.

### Option A: your own copy of the Space

1. Open the official Space and choose **⋮ → Duplicate this Space**.
2. Pick the hardware: ZeroGPU, or a paid GPU billed by Hugging Face. Check Hugging Face's
   current pricing and conditions for each option.
3. In the **Account** tab, keep **Backend** set to **Hugging Face Space** and put your
   Space's URL in **Server URL**. It looks like `https://<user>-<space-name>.hf.space`. If
   you make the Space private, your token must have access to it. A read token from the same
   account does.

A copy must keep **the same API as the official Space**:

| Endpoint | Used for |
|---|---|
| `POST /gradio_api/upload` | Uploading the image |
| `POST /gradio_api/call/v2/generate` with `image_path`, `temperature`, `max_tokens`, `partial_svg` | Starting the generation |
| `GET /gradio_api/call/generate/{event_id}` (streamed) | Receiving the SVG |
| `GET /api/whoami` | Only for the connection check |

### Option B: your own OpenAI-compatible server (vLLM or llama.cpp)

If you have a suitable NVIDIA GPU, you can run the model yourself with the `vllm serve`
setup from [Baidu's README](https://github.com/baidu/Unlimited-SVG). It is x86-64 Linux with
a BF16-capable GPU. The server can run on another machine on your network. There is no
quota, and your images do not leave your network.

Baidu's command serves the model as `Unlimited-SVG` at `http://127.0.0.1:10000/v1`. Then, in
the **Account** tab:

| Field | Value |
|---|---|
| **Backend** | **OpenAI-compatible server (vLLM, llama.cpp)** |
| **Server URL** | The server's `/v1` address, for example `http://127.0.0.1:10000/v1` |
| **API key** | Only if you started the server with `--api-key` |
| **Model name** | The `--served-model-name`, `Unlimited-SVG` in Baidu's command |

With this backend, each run is a single request of up to **Maximum total tokens**, and
**Tokens per GPU call** is ignored. The request matches Baidu's `infer_vllm.py`: the image
padded to 2048 × 2048 as PNG plus the `<image> SVG:` prompt. To continue an incomplete
result, the extension uses vLLM's `continue_final_message` option. This backend has been
tested against llama.cpp (below) but not yet against a real vLLM server, so please report any
problem.

#### llama.cpp on your own computer (macOS, Windows, Linux)

[llama.cpp](https://github.com/ggml-org/llama.cpp) runs on macOS, Windows and Linux, on the
CPU or on most GPUs. The model is small (3B parameters, of which about 0.5B work on each
token), so it is usable even without a GPU. The model files and the server command are the
same everywhere; only the installation changes. The server can run on the same computer
as Inkscape or on another one on your network.

**1. Install llama.cpp.** Use a recent version: reading images (`--mmproj`) is a fairly new
feature.

| System | How to install | Runs on |
|---|---|---|
| macOS, Apple Silicon (M1 to M4) | `brew install llama.cpp` | GPU (Metal) |
| macOS, Intel | `brew install llama.cpp` | CPU: start it with `--n-gpu-layers 0` |
| Windows 10/11 | `winget install llama.cpp`, or a zip from the [releases page](https://github.com/ggml-org/llama.cpp/releases): `cpu`, `cuda` (NVIDIA) or `vulkan` (AMD, Intel or NVIDIA) | CPU or GPU |
| Linux | [Homebrew](https://brew.sh) (`brew install llama.cpp`), an `ubuntu` zip from the releases page (CPU or Vulkan), or [build it](https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md) with CUDA or ROCm | CPU or GPU |
| Docker (any) | Image `ghcr.io/ggml-org/llama.cpp:server`, or `:server-cuda` / `:server-vulkan` | CPU or GPU |

**2. Download the model.** The same two files for every system, about 4 GB in total
(you can also download them with a web browser):

```bash
mkdir -p ~/models/unlimited-svg && cd ~/models/unlimited-svg
curl -LO https://huggingface.co/markldn/Unlimited-SVG-GGUF/resolve/main/Unlimited-SVG-Q8_0.gguf
curl -LO https://huggingface.co/markldn/Unlimited-SVG-GGUF/resolve/main/mmproj-Unlimited-SVG-F16.gguf
```

On Windows, run the same `curl` lines in PowerShell as `curl.exe -LO …`, in a folder such
as `%USERPROFILE%\models\unlimited-svg`.

**3. Start the server**, from the folder with the two files.

macOS and Linux:

```bash
llama-server -m Unlimited-SVG-Q8_0.gguf --mmproj mmproj-Unlimited-SVG-F16.gguf \
  --ctx-size 32768 --n-gpu-layers 999 --parallel 1 \
  --alias Unlimited-SVG --host 0.0.0.0 --port 10000 --api-key <choose-a-key>
```

Windows (PowerShell or Command Prompt, on one line):

```bat
llama-server -m Unlimited-SVG-Q8_0.gguf --mmproj mmproj-Unlimited-SVG-F16.gguf --ctx-size 32768 --n-gpu-layers 999 --parallel 1 --alias Unlimited-SVG --host 0.0.0.0 --port 10000 --api-key <choose-a-key>
```

| Option | Why |
|---|---|
| `--mmproj` | The image part of the model. Without it the server cannot see the image. |
| `--ctx-size 32768` | The model's full context. Complex images need tens of thousands of tokens. |
| `--n-gpu-layers 999` | Put the whole model on the GPU. Use `0` to run on the CPU only. |
| `--parallel 1` | One request at a time, with the whole context for it. |
| `--alias Unlimited-SVG` | The name to put in **Model name**. |
| `--host 0.0.0.0` | Accept other computers on your network. Leave it out to use the server only from the same computer (**Server URL** is then `http://127.0.0.1:10000/v1`). |
| `--api-key` | Stops anyone else on your network from using it. Put the same key in **API key**. |

Keep at least 8 GB of free memory (RAM, or video memory with a GPU). The server prints
`server is listening on http://0.0.0.0:10000` when it is ready.

**4. Allow it through the firewall** (only to use it from another computer). The first
time, macOS asks whether `llama-server` may accept incoming connections, and Windows
Defender Firewall asks something similar: allow it on private networks. On Linux, open
port 10000 if you use a firewall (`sudo ufw allow 10000/tcp`).

**5. Connect Inkscape.** In the **Account** tab use the values from the table above, with
the server's address in **Server URL**. Click **Apply** with the **Account** tab open: the
extension lists the server's models and says whether `Unlimited-SVG` is among them. From a
terminal, `curl -H "Authorization: Bearer <your-key>" http://<address>:10000/v1/models`
does the same check.

Only the Apple Silicon setup below has been tested with this extension. The other systems
use the same llama.cpp server and should work the same way, but they have not been tried
yet, and on a CPU it is slower. Please report how it goes.

##### Example: the setup tested on a MacBook Air M1

A MacBook Air M1 (2020) on the local network serves the model, and Inkscape runs on
another computer (an Intel iMac). The Mac has the address `192.168.1.132`.

1. On the MacBook: steps 1 to 3 above, with `brew install llama.cpp` and the macOS command.
   Allow incoming connections when macOS asks.
2. Keep the MacBook plugged in and awake while you use it. Starting the server as
   `caffeinate -i llama-server …` stops it from sleeping.
3. In Inkscape, on the iMac, in the **Account** tab:

   | Field | Value |
   |---|---|
   | **Backend** | **OpenAI-compatible server (vLLM, llama.cpp)** |
   | **Server URL** | `http://192.168.1.132:10000/v1` |
   | **API key** | The key given to `--api-key` |
   | **Model name** | `Unlimited-SVG` |

It writes about 45 to 60 tokens per second. A logo takes a few minutes, a complex
illustration longer. Use a temperature of about 0.3 to 0.5: at 0 or nearly 0 the model
tends to get stuck repeating itself (see *Repetition loops* above), and the results were
no better.

With `--parallel 1` the server handles **one request at a time**: if two people (or two
Inkscape windows) send images at once, the second one waits. If the server sends nothing for
5 minutes, the extension gives up, keeps what it received and tells you; continue the
result later.


## Limitations

- **Access**: with the default backend it needs an internet connection and a Hugging Face
  account and token to work properly. Without a token, the anonymous quota runs out after
  one or two images.
- **Quota**: every call uses GPU time from your daily ZeroGPU quota. Complex images take
  several calls, and sometimes several days of quota. If a run stops halfway, the partial
  result can be [continued later](#complex-images-incomplete-results).
- **Model context**: an SVG can have about 32,000 tokens at most. Very detailed images may
  never finish; crop or simplify them.
- **Third-party service**: the default endpoint is Baidu's Space. Its availability, speed,
  limits and API do not depend on this project.
- **Privacy**: your images are uploaded to the backend you configure, which by default is
  Baidu's Space on Hugging Face. Do not use it with images you cannot share with third
  parties, or use [your own server](#option-b-your-own-openai-compatible-server-vllm-or-llamacpp).
- **Token storage**: a token or API key typed into the **Account** tab is stored as plain
  text in Inkscape's preferences.
- **Inkscape blocks while it works**: there is no progress bar.

## Troubleshooting

| Message | What to do |
|---|---|
| *The Hugging Face GPU quota (ZeroGPU) has run out* | Add your token, wait until the quota renews (the message says when), or use a PRO account. |
| *The request asks for more GPU time than this account allows* | Lower **Tokens per GPU call**, or add your token. |
| *Hugging Face rejected the token (401)* | The token is wrong, revoked or expired. Create a new one. |
| *The Space identifies the request as: anonymous* | The token is not reaching ZeroGPU. Check that it is a **Read** token and that it is in the **Account** tab or the token file. |
| *Cannot find the image file* | The image is linked to a file that has moved. Save the document next to the image or embed it (**Extensions → Images → Embed Images**). |
| *Could not connect to …* | Check your internet connection and **Server URL**. The Space or server may be down or restarting. |
| *The SVG is incomplete* | Select the `(incomplete)` group and click **Apply** again. See [Complex images](#complex-images-incomplete-results). |
| *The model has used up its whole context* | The SVG cannot grow any more. Crop, split or simplify the image. |
| *Cannot continue …: its source image is no longer in the document* | Continuing needs the original image. Undo its deletion or import it again and vectorize it from scratch. |
| *Set 'Server URL' to your OpenAI-compatible server* | You chose the OpenAI-compatible backend but the URL is still Baidu's Space. Put your server's `/v1` address. |
| *The server rejected the API key (401)* | Check **API key** against the server's `--api-key`. |

## Command line

The client in `unlimited_svg/hf_client.py` also works on its own. It needs Pillow
(`pip install pillow`) and uses the same token sources (`--token`, `HF_TOKEN` or the token
file):

```bash
python3 unlimited_svg/hf_client.py --whoami                 # check the token
python3 unlimited_svg/hf_client.py photo.png photo.svg --temperature 0.5
python3 unlimited_svg/hf_client.py photo.png more.svg --resume photo.svg   # continue an incomplete SVG
python3 unlimited_svg/hf_client.py photo.png photo.svg \
  --backend openai --url http://127.0.0.1:10000/v1         # your own vLLM server
```

On Windows, use `py` instead of `python3`.

## How it works

- The image is prepared on your computer. Transparency is flattened onto white, and the
  image is centred on a grey 2048 × 2048 square, which is what the model expects. With the
  Hugging Face Space backend it is uploaded to the Space and sent to its `/generate`
  endpoint; with an OpenAI-compatible server it is sent as a chat completion.
- Each call reserves about 120 s of GPU time at most. Long SVGs are finished over several
  calls by sending what has been generated so far (`partial_svg`), up to
  **Maximum total tokens**.
- The SVG's square canvas is mapped onto the padded square around the image, so the result
  lines up with the original image, even when it is rotated or scaled. Ids are prefixed so
  that several results never collide.

## Languages

The extension is available in **English** (the source language) and **Spanish**. It
follows Inkscape's interface language (**Edit → Preferences → Interface → Language**). On
the command line it follows `LANGUAGE` or `LANG`.

Translations live in `po/<lang>.po`. The compiled catalogues are in
`unlimited_svg/locale/<lang>/LC_MESSAGES/`, which is where Inkscape looks for them because
the `.inx` declares `translationdomain="unlimited_svg"`. You do not need GNU gettext to
change texts or add a language:

```bash
python3 tools/i18n_tool.py pot       # regenerate po/unlimited_svg.pot
cp po/unlimited_svg.pot po/eu.po     # new language (e.g. Basque): fill in the msgstr lines
python3 tools/i18n_tool.py compile   # build the .mo files; reports missing or unused strings
```

Restart Inkscape after compiling.

## Publishing a release

1. Update `__version__` in `unlimited_svg/hf_client.py` and add a section for the new
   version at the top of `CHANGELOG.md` (`## X.Y.Z — date`).
2. Commit, then create and push the tag:

   ```bash
   git tag v0.1.0
   git push origin main v0.1.0
   ```

3. The **Release** workflow (`.github/workflows/release.yml`) builds
   `unlimited_svg-X.Y.Z.zip` with `tools/build_release.py` and publishes the GitHub release,
   using that version's CHANGELOG section as release notes. It fails if the tag does not
   match `__version__`.

To build the zip locally: `python3 tools/build_release.py` (it is written to `dist/`).

## License

[MIT](LICENSE). The Unlimited-SVG model and Baidu's Space have their own terms; the model is
also published under MIT.
