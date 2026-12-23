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
**Extensions → Unlimited-SVG → Vectorize image (cloud)…**. If it does not, check that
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
  `git pull` instead. Your settings (token, Space URL) are kept, because Inkscape stores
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

Open **Extensions → Unlimited-SVG → Vectorize image (cloud)…** and go to the **Account**
tab (**Cuenta** if Inkscape is in Spanish).

| Field | What to put in it |
|---|---|
| **Hugging Face token** | Your `hf_…` token. |
| **Space URL** | The server that runs the model. Leave the default, `https://baidu-unlimited-svg.hf.space`, unless you have your own instance (see [Using another endpoint](#using-another-endpoint)). |

**Check that it works:** click **Apply** with the **Account** tab open. The drawing is not
changed. The extension shows:

- **Hugging Face account**: your user name, if the token is valid.
- **The Space identifies the request as**: the account the GPU time is charged to. If it
  says *anonymous*, the token is not reaching ZeroGPU and you are using the IP quota.

Inkscape remembers both fields between sessions.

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
3. Open **Extensions → Unlimited-SVG → Vectorize image (cloud)…** and go to the
   **Vectorize** tab.
4. Set the **Temperature**: 0–0.3 for logos, diagrams and charts; 0.5–0.8 for photos.
5. Click **Apply** and wait. Inkscape is blocked while it works, without a progress bar.
   A simple image takes seconds; a complex one can take several minutes.

The result is placed **above each image**, as a group named `Unlimited-SVG: <image name>`,
with the same position, size, rotation and scale as the original. Ungroup it or enter the
group to edit the shapes. When it finishes, a message shows how many tokens and GPU calls
it used, and warns you if the SVG was cut short.

If nothing is selected, the extension uses the image chosen in the **File** field and
places the result at the top-left corner of the current layer.

### Vectorize tab options

| Option | Default | What it does |
|---|---|---|
| **Temperature** | 0.0 | How freely the model draws. Low values give clean, predictable shapes; higher values work better for photos. |
| **Maximum total tokens** | 8192 | The maximum size of the SVG. If the message says the SVG is incomplete, raise it (up to 30000). |
| **Tokens per GPU call** | 2048 | How much each GPU call generates. Each call reserves GPU time according to this value. Lower it if Hugging Face rejects the requested duration. |
| **Clip to the image outline** | On | Clips the result to the image's outline, hiding anything the model draws in the padding. |
| **Hide the original image** | Off | Hides the source image after vectorizing. It is not deleted. |
| **File** | — | An image file to vectorize when nothing is selected. |

## Using another endpoint

The official Space belongs to Baidu, not to this project. **Baidu can change its API,
limit it, or take it down at any time**, and the extension would stop working. That is why
**Space URL** can be changed in the **Account** tab. You can point it at your own instance:

1. Open the official Space and choose **⋮ → Duplicate this Space**.
2. Pick the hardware: ZeroGPU, or a paid GPU billed by Hugging Face. Check Hugging Face's
   current pricing and conditions for each option.
3. Put your Space's URL in **Space URL**. It looks like `https://<user>-<space-name>.hf.space`.
   If you make the Space private, your token must have access to it. A read token from the
   same account does.

Any endpoint you use must expose **the same API as the official Space**:

| Endpoint | Used for |
|---|---|
| `POST /gradio_api/upload` | Uploading the image |
| `POST /gradio_api/call/v2/generate` with `image_path`, `temperature`, `max_tokens`, `partial_svg` | Starting the generation |
| `GET /gradio_api/call/generate/{event_id}` (streamed) | Receiving the SVG |
| `GET /api/whoami` | Only for the token check |

The OpenAI-compatible server that Baidu documents for vLLM uses a different API, and the
extension **does not support it** yet.

## Limitations

- **Access**: it needs an internet connection and a Hugging Face account and token to work
  properly. Without a token, the anonymous quota runs out after one or two images.
- **Quota**: every call uses GPU time from your daily ZeroGPU quota. Complex images take
  several calls. If the quota runs out halfway through an image, the extension inserts the
  part of the SVG it has received.
- **Third-party service**: the default endpoint is Baidu's Space. Its availability, speed,
  limits and API do not depend on this project.
- **Privacy**: your images are uploaded to the Space you configure, which by default is
  Baidu's on Hugging Face. Do not use it with images you cannot share with third parties,
  or point it at your own instance.
- **Token storage**: a token typed into the **Account** tab is stored as plain text in
  Inkscape's preferences.
- **Inkscape blocks while it works**: there is no progress bar.

## Troubleshooting

| Message | What to do |
|---|---|
| *The Hugging Face GPU quota (ZeroGPU) has run out* | Add your token, wait until the quota renews (the message says when), or use a PRO account. |
| *The request asks for more GPU time than this account allows* | Lower **Tokens per GPU call**, or add your token. |
| *Hugging Face rejected the token (401)* | The token is wrong, revoked or expired. Create a new one. |
| *The Space identifies the request as: anonymous* | The token is not reaching ZeroGPU. Check that it is a **Read** token and that it is in the **Account** tab or the token file. |
| *Cannot find the image file* | The image is linked to a file that has moved. Save the document next to the image or embed it (**Extensions → Images → Embed Images**). |
| *Could not connect to …* | Check your internet connection and **Space URL**. The Space may be down or restarting. |

## Command line

The client in `unlimited_svg/hf_client.py` also works on its own. It needs Pillow
(`pip install pillow`) and uses the same token sources (`--token`, `HF_TOKEN` or the token
file):

```bash
python3 unlimited_svg/hf_client.py --whoami                 # check the token
python3 unlimited_svg/hf_client.py photo.png photo.svg --temperature 0.5
```

On Windows, use `py` instead of `python3`.

## How it works

- The image is prepared on your computer. Transparency is flattened onto white, and the
  image is centred on a grey 2048 × 2048 square, which is what the model expects. It is then
  uploaded to the Space and sent to its `/generate` endpoint.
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
