# Unlimited-SVG para Inkscape

*[Read in English](README.md)*

Extensión para Inkscape 1.4 que redibuja imágenes de mapa de bits (PNG, JPG…) como SVG
editable con [baidu/Unlimited-SVG](https://github.com/baidu/Unlimited-SVG). El modelo no
se ejecuta en tu ordenador, sino en la nube, en el Space de Baidu en Hugging Face
([`baidu/Unlimited-SVG`](https://huggingface.co/spaces/baidu/Unlimited-SVG)), así que no
necesitas GPU. Lo que sí necesitas es una **cuenta de Hugging Face y un token de solo lectura**.

## Inicio rápido

1. [Instala la extensión](#1-instala-la-extensión) y reinicia Inkscape.
2. [Crea una cuenta en Hugging Face](#2-crea-una-cuenta-en-hugging-face) (gratis).
3. [Crea un token de solo lectura](#3-crea-un-token-de-solo-lectura).
4. [Mete el token en la pestaña **Cuenta**](#4-configura-la-extensión-pestaña-cuenta) y compruébalo.
5. [Selecciona una imagen y pulsa **Aplicar**](#5-vectoriza-una-imagen).

## 1. Instala la extensión

La extensión es Python puro y funciona igual en **macOS, Windows y Linux**. Necesita
**Inkscape 1.4** y solo usa lo que ya trae Inkscape (Python, lxml y normalmente Pillow), así
que no hay que instalar nada más. Por ahora se ha probado en Inkscape 1.4.4 para macOS; si
encuentras problemas en otros sistemas, avísanos.

Instalarla consiste en poner la carpeta `unlimited_svg` dentro de la **carpeta de
extensiones de usuario** de Inkscape y reiniciar Inkscape.

### Paso 1: localiza tu carpeta de extensiones de usuario

Lo más seguro es preguntárselo a Inkscape: abre **Editar → Preferencias → Sistema** y mira
**Extensiones del usuario**. Estas son las rutas habituales:

| Sistema / tipo de instalación | Carpeta de extensiones de usuario |
|---|---|
| macOS | `~/Library/Application Support/org.inkscape.Inkscape/config/inkscape/extensions` |
| Windows | `%APPDATA%\inkscape\extensions` (es decir, `C:\Users\<tú>\AppData\Roaming\inkscape\extensions`) |
| Linux (paquete de la distribución, AppImage) | `~/.config/inkscape/extensions` |
| Linux (Flatpak) | `~/.var/app/org.inkscape.Inkscape/config/inkscape/extensions` |
| Linux (Snap) | `~/snap/inkscape/current/.config/inkscape/extensions` |

Si la carpeta todavía no existe, créala.

### Paso 2: instala desde una release (recomendado)

Descarga `unlimited_svg-<versión>.zip` de la
[última release](https://github.com/ikeralbeniz/Unlimited-SVG-Inkscape/releases/latest) y
descomprímelo en la carpeta de extensiones de usuario. Al terminar debe existir el archivo
`extensions/unlimited_svg/unlimited_svg.inx`. Asegúrate de que no queda una carpeta de más
por en medio.

**macOS** (Terminal):

```bash
EXT="$HOME/Library/Application Support/org.inkscape.Inkscape/config/inkscape/extensions"
mkdir -p "$EXT"
unzip ~/Downloads/unlimited_svg-0.1.0.zip -d "$EXT"
```

También puedes abrir la carpeta en el Finder (**Ir → Ir a la carpeta…** y pegar la ruta) y
hacer doble clic en el zip allí.

**Windows** (PowerShell):

```powershell
$ext = "$env:APPDATA\inkscape\extensions"
New-Item -ItemType Directory -Force $ext | Out-Null
Expand-Archive "$env:USERPROFILE\Downloads\unlimited_svg-0.1.0.zip" -DestinationPath $ext
```

También puedes escribir `%APPDATA%\inkscape\extensions` en la barra de direcciones del
Explorador de archivos y luego hacer clic derecho en el zip, elegir **Extraer todo…** y
seleccionar esa carpeta.

**Linux** (terminal; cambia `EXT` si usas Flatpak o Snap, según la tabla):

```bash
EXT="$HOME/.config/inkscape/extensions"
mkdir -p "$EXT"
unzip ~/Downloads/unlimited_svg-0.1.0.zip -d "$EXT"
```

En Linux, los paquetes de Inkscape de las distribuciones usan el Python del sistema. Si la
extensión dice *Hace falta Pillow (PIL)*, instálalo con tu gestor de paquetes, por ejemplo
`sudo apt install python3-pil` (Debian, Ubuntu) o `sudo dnf install python3-pillow`
(Fedora). Las versiones Flatpak, Snap y AppImage ya lo incluyen.

### Paso 3: reinicia Inkscape

Cierra Inkscape del todo (en macOS, **Inkscape → Salir de Inkscape** o ⌘Q, no solo la
ventana) y vuelve a abrirlo. La extensión aparece en
**Extensiones → Unlimited-SVG → Vectorizar imagen (nube)…**. Si no aparece, comprueba que
`unlimited_svg.inx` está directamente dentro de `extensions/unlimited_svg/`.

### Instalar desde el código fuente (para desarrollo)

Clona el repositorio y enlaza la carpeta `unlimited_svg` en la carpeta de extensiones de
usuario, para que `git pull` actualice la extensión. Reinicia Inkscape después de cada
cambio.

macOS y Linux (cambia `EXT` por tu carpeta de la tabla):

```bash
git clone https://github.com/ikeralbeniz/Unlimited-SVG-Inkscape.git
cd Unlimited-SVG-Inkscape
EXT="$HOME/Library/Application Support/org.inkscape.Inkscape/config/inkscape/extensions"
ln -s "$PWD/unlimited_svg" "$EXT/unlimited_svg"
```

Windows (Símbolo del sistema; una unión de directorios no necesita permisos de administrador):

```bat
git clone https://github.com/ikeralbeniz/Unlimited-SVG-Inkscape.git
cd Unlimited-SVG-Inkscape
mklink /J "%APPDATA%\inkscape\extensions\unlimited_svg" "%CD%\unlimited_svg"
```

### Actualizar o desinstalar

- **Actualizar**: borra la carpeta `unlimited_svg` de la carpeta de extensiones de usuario,
  descomprime la nueva versión en su lugar y reinicia Inkscape. Si la instalaste desde el
  código fuente, basta con `git pull`. Tu configuración (token, URL del Space) se conserva,
  porque Inkscape la guarda en sus preferencias y no en la carpeta de la extensión.
- **Desinstalar**: borra la carpeta `unlimited_svg` y reinicia Inkscape. Para quitar también
  el token de las preferencias de Inkscape, vacía el campo **Token de Hugging Face** de la
  pestaña **Cuenta** antes de borrar la carpeta.

## 2. Crea una cuenta en Hugging Face

Regístrate gratis en <https://huggingface.co/join> y confirma tu correo electrónico.

Para empezar basta con una cuenta gratuita. Una cuenta [PRO](https://huggingface.co/subscribe/pro)
tiene mucha más cuota de GPU (consulta [Para qué sirve el token](#para-qué-sirve-el-token)).

## 3. Crea un token de solo lectura

1. Entra en <https://huggingface.co/settings/tokens> y pulsa **Create new token**.
2. Elige el tipo **Read**. No elijas *Fine-grained* ni *Write*.
3. Ponle un nombre, por ejemplo `inkscape`, y pulsa **Create token**.
4. Copia el token en ese momento. Empieza por `hf_` y solo se muestra una vez.

No necesita ningún otro permiso. Con un token de solo lectura, nadie que lo consiga puede
cambiar nada en tu cuenta. Puedes revocarlo en esa misma página cuando quieras.

### Para qué sirve el token

El Space funciona con **ZeroGPU**, el conjunto de GPUs gratuitas y compartidas de Hugging
Face. Cada llamada reserva tiempo de GPU, que se descuenta de una **cuota diaria**:

| Cómo lo usas | Cuota que gasta |
|---|---|
| Sin token | La cuota anónima de tu dirección IP. Suele agotarse en una o dos imágenes. |
| Con el token de una cuenta gratuita | La cuota diaria de tu cuenta. |
| Con el token de una cuenta PRO | Una cuota diaria mucho mayor, y llamadas a la GPU más largas. |

El token solo sirve para identificarte ante Hugging Face, de modo que el tiempo de GPU se
descuente de tu cuenta y no de tu IP. Cuando se acaba la cuota, la extensión muestra el
mensaje de Hugging Face, que indica cuánto falta para que se renueve (unas 24 horas).

## 4. Configura la extensión (pestaña Cuenta)

Abre **Extensiones → Unlimited-SVG → Vectorizar imagen (nube)…** y ve a la pestaña
**Cuenta** (**Account** si Inkscape está en inglés).

| Campo | Qué poner |
|---|---|
| **Token de Hugging Face** | Tu token `hf_…`. |
| **URL del Space** | El servidor que ejecuta el modelo. Deja el valor por defecto, `https://baidu-unlimited-svg.hf.space`, salvo que tengas tu propia instancia (consulta [Usar otro endpoint](#usar-otro-endpoint)). |

**Comprueba que funciona:** pulsa **Aplicar** con la pestaña **Cuenta** abierta. El dibujo
no cambia. La extensión muestra:

- **Cuenta de Hugging Face**: tu nombre de usuario, si el token es válido.
- **El Space identifica la petición como**: la cuenta a la que se cobra el tiempo de GPU.
  Si pone *anónimo*, el token no está llegando a ZeroGPU y se está usando la cuota por IP.

Inkscape recuerda los dos campos entre sesiones.

### Otros sitios donde poner el token

Si dejas vacío **Token de Hugging Face**, la extensión busca un token aquí, en este orden:

1. Las variables de entorno `HF_TOKEN` o `HUGGING_FACE_HUB_TOKEN`. Las aplicaciones
   abiertas desde el Dock, el menú Inicio o un lanzador del escritorio no suelen ver las
   variables que defines en una terminal. En Windows puedes definirla para tu usuario con
   `setx HF_TOKEN hf_…` y reiniciar Inkscape.
2. El archivo del token. Lo crea `hf auth login` (del paquete `huggingface_hub`), o puedes
   crearlo tú con el token como único contenido:

   | Sistema | Archivo del token |
   |---|---|
   | macOS, Linux | `~/.cache/huggingface/token` |
   | Windows | `%USERPROFILE%\.cache\huggingface\token` |

   Las versiones Flatpak y Snap de Inkscape se ejecutan aisladas y puede que no vean este
   archivo. Con ellas, usa el campo **Token de Hugging Face**.

⚠️ Inkscape guarda lo que escribas en **Token de Hugging Face** **en texto plano** en su
archivo de preferencias (`preferences.xml`). Si eso te preocupa, usa el archivo del token.

## 5. Vectoriza una imagen

1. Importa o pega una imagen en el documento (**Archivo → Importar…**). Funcionan tanto
   las imágenes incrustadas como las enlazadas.
2. Selecciona una o varias imágenes en el lienzo.
3. Abre **Extensiones → Unlimited-SVG → Vectorizar imagen (nube)…** y ve a la pestaña
   **Vectorizar**.
4. Ajusta la **Temperatura**: 0–0,3 para logos, diagramas y gráficos; 0,5–0,8 para fotos.
5. Pulsa **Aplicar** y espera. Inkscape se queda bloqueado mientras trabaja, sin barra de
   progreso. Una imagen sencilla tarda segundos; una compleja puede tardar varios minutos.

El resultado se coloca **encima de cada imagen**, como un grupo llamado
`Unlimited-SVG: <nombre de la imagen>`, con la misma posición, tamaño, giro y escala que el
original. Desagrupa o entra en el grupo para editar las formas. Al terminar, un mensaje
indica cuántos tokens y llamadas a la GPU se han usado, y avisa si el SVG ha quedado
incompleto.

Si no hay nada seleccionado, la extensión usa la imagen elegida en el campo **Archivo** y
coloca el resultado en la esquina superior izquierda de la capa actual.

### Opciones de la pestaña Vectorizar

| Opción | Por defecto | Qué hace |
|---|---|---|
| **Temperatura** | 0,0 | Lo libre que dibuja el modelo. Los valores bajos dan formas limpias y predecibles; los altos funcionan mejor con fotos. |
| **Máximo de tokens en total** | 8192 | El tamaño máximo del SVG. Si el mensaje dice que el SVG ha quedado incompleto, súbelo (hasta 30000). |
| **Tokens por llamada a la GPU** | 2048 | Cuánto genera cada llamada a la GPU. Cada llamada reserva tiempo de GPU según este valor. Bájalo si Hugging Face rechaza la duración pedida. |
| **Recortar al contorno de la imagen** | Activado | Recorta el resultado al contorno de la imagen y oculta lo que el modelo dibuje en el relleno. |
| **Ocultar la imagen original** | Desactivado | Oculta la imagen original después de vectorizarla. No la borra. |
| **Archivo** | — | Un archivo de imagen para vectorizar cuando no hay nada seleccionado. |

## Usar otro endpoint

El Space oficial es de Baidu, no de este proyecto. **Baidu puede cambiar su API, limitarla
o retirarla en cualquier momento**, y la extensión dejaría de funcionar. Por eso la
**URL del Space** se puede cambiar en la pestaña **Cuenta**. Puedes apuntarla a tu propia
instancia:

1. Abre el Space oficial y elige **⋮ → Duplicate this Space**.
2. Elige el hardware: ZeroGPU o una GPU de pago facturada por Hugging Face. Consulta los
   precios y condiciones actuales de Hugging Face para cada opción.
3. Pon la URL de tu Space en **URL del Space**. Tiene la forma
   `https://<usuario>-<nombre-del-space>.hf.space`. Si haces el Space privado, tu token
   tiene que tener acceso a él; un token de lectura de la misma cuenta lo tiene.

Cualquier endpoint que uses debe ofrecer **la misma API que el Space oficial**:

| Endpoint | Para qué |
|---|---|
| `POST /gradio_api/upload` | Subir la imagen |
| `POST /gradio_api/call/v2/generate` con `image_path`, `temperature`, `max_tokens`, `partial_svg` | Iniciar la generación |
| `GET /gradio_api/call/generate/{event_id}` (en streaming) | Recibir el SVG |
| `GET /api/whoami` | Solo para comprobar el token |

El servidor compatible con OpenAI que Baidu documenta para vLLM usa otra API, y la
extensión **todavía no lo admite**.

## Limitaciones

- **Acceso**: necesita conexión a internet y una cuenta y un token de Hugging Face para
  funcionar bien. Sin token, la cuota anónima se agota en una o dos imágenes.
- **Cuota**: cada llamada gasta tiempo de GPU de tu cuota diaria de ZeroGPU. Las imágenes
  complejas necesitan varias llamadas. Si la cuota se acaba a mitad de una imagen, la
  extensión inserta la parte del SVG que ha recibido.
- **Servicio de terceros**: el endpoint por defecto es el Space de Baidu. Su
  disponibilidad, velocidad, límites y API no dependen de este proyecto.
- **Privacidad**: tus imágenes se suben al Space que configures, que por defecto es el de
  Baidu en Hugging Face. No lo uses con imágenes que no puedas compartir con terceros, o
  apúntalo a tu propia instancia.
- **Dónde se guarda el token**: un token escrito en la pestaña **Cuenta** se guarda en
  texto plano en las preferencias de Inkscape.
- **Inkscape se bloquea mientras trabaja**: no hay barra de progreso.

## Solución de problemas

| Mensaje | Qué hacer |
|---|---|
| *Se ha agotado la cuota de GPU de Hugging Face (ZeroGPU)* | Añade tu token, espera a que se renueve la cuota (el mensaje dice cuándo) o usa una cuenta PRO. |
| *La petición pide más tiempo de GPU del que permite esta cuenta* | Baja **Tokens por llamada a la GPU** o añade tu token. |
| *Hugging Face ha rechazado el token (401)* | El token es incorrecto, está revocado o ha caducado. Crea uno nuevo. |
| *El Space identifica la petición como: anónimo* | El token no llega a ZeroGPU. Comprueba que es de tipo **Read** y que está en la pestaña **Cuenta** o en el archivo del token. |
| *No encuentro el archivo de la imagen* | La imagen está enlazada a un archivo que se ha movido. Guarda el documento junto a la imagen o incrústala (**Extensiones → Imágenes → Incrustar imágenes**). |
| *No se pudo conectar con …* | Revisa tu conexión a internet y la **URL del Space**. Puede que el Space esté caído o reiniciándose. |

## Desde la terminal

El cliente `unlimited_svg/hf_client.py` también funciona por su cuenta. Necesita Pillow
(`pip install pillow`) y busca el token en los mismos sitios (`--token`, `HF_TOKEN` o el
archivo del token):

```bash
python3 unlimited_svg/hf_client.py --whoami                 # comprobar el token
python3 unlimited_svg/hf_client.py foto.png foto.svg --temperature 0.5
```

En Windows, usa `py` en lugar de `python3`.

## Cómo funciona

- La imagen se prepara en tu ordenador. La transparencia se aplana sobre blanco y la
  imagen se centra en un cuadrado gris de 2048 × 2048, que es lo que espera el modelo.
  Después se sube al Space y se envía a su endpoint `/generate`.
- Cada llamada reserva como mucho unos 120 s de GPU. Los SVG largos se terminan en varias
  llamadas enviando lo generado hasta ese momento (`partial_svg`), hasta llegar al
  **Máximo de tokens en total**.
- El lienzo cuadrado del SVG se hace coincidir con el cuadrado relleno alrededor de la
  imagen, así que el resultado queda alineado con la imagen original, aunque esté girada o
  escalada. Los ids llevan un prefijo para que varios resultados no choquen entre sí.

## Idiomas

La extensión está en **inglés** (el idioma base) y **español**. Sigue el idioma de la
interfaz de Inkscape (**Editar → Preferencias → Interfaz → Idioma**). Desde la terminal
sigue `LANGUAGE` o `LANG`.

Las traducciones están en `po/<idioma>.po`. Los catálogos compilados están en
`unlimited_svg/locale/<idioma>/LC_MESSAGES/`, que es donde Inkscape los busca porque el
`.inx` declara `translationdomain="unlimited_svg"`. No hace falta GNU gettext para cambiar
textos o añadir un idioma:

```bash
python3 tools/i18n_tool.py pot       # regenera po/unlimited_svg.pot
cp po/unlimited_svg.pot po/eu.po     # nuevo idioma (p. ej. euskera): rellena las líneas msgstr
python3 tools/i18n_tool.py compile   # genera los .mo y avisa de textos que faltan o sobran
```

Reinicia Inkscape después de compilar.

## Publicar una release

1. Actualiza `__version__` en `unlimited_svg/hf_client.py` y añade una sección para la
   nueva versión al principio de `CHANGELOG.md` (`## X.Y.Z — fecha`).
2. Haz el commit, y crea y sube la etiqueta:

   ```bash
   git tag v0.1.0
   git push origin main v0.1.0
   ```

3. El workflow **Release** (`.github/workflows/release.yml`) genera
   `unlimited_svg-X.Y.Z.zip` con `tools/build_release.py` y publica la release de GitHub,
   usando la sección de esa versión del CHANGELOG como notas. Falla si la etiqueta no
   coincide con `__version__`.

Para generar el zip en local: `python3 tools/build_release.py` (se guarda en `dist/`).

## Licencia

[MIT](LICENSE). El modelo Unlimited-SVG y el Space de Baidu tienen sus propias
condiciones; el modelo también se publica con licencia MIT.
