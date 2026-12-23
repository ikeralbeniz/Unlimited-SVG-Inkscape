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
**Extensiones → Unlimited-SVG → Vectorizar imagen…**. Si no aparece, comprueba que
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
  código fuente, basta con `git pull`. Tu configuración (token, URL del servidor) se conserva,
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

Abre **Extensiones → Unlimited-SVG → Vectorizar imagen…** y ve a la pestaña **Cuenta**
(**Account** si Inkscape está en inglés).

| Campo | Qué poner |
|---|---|
| **Backend** | Dónde se ejecuta el modelo. Deja **Space de Hugging Face** salvo que tengas tu propio servidor (consulta [Usar otro endpoint](#usar-otro-endpoint)). |
| **URL del servidor** | La dirección de ese backend. Deja el valor por defecto, `https://baidu-unlimited-svg.hf.space`, para usar el Space de Baidu. |
| **Token de Hugging Face** | Tu token `hf_…`. Solo se usa con el backend **Space de Hugging Face**. |
| **Clave de API**, **Nombre del modelo** | Solo para un [servidor compatible con OpenAI](#opción-b-tu-propio-servidor-compatible-con-openai-vllm-o-llamacpp). Si no, déjalos como están. |

**Comprueba que funciona:** pulsa **Aplicar** con la pestaña **Cuenta** abierta. El dibujo
no cambia. Con el backend Space de Hugging Face, la extensión muestra:

- **Cuenta de Hugging Face**: tu nombre de usuario, si el token es válido.
- **El Space identifica la petición como**: la cuenta a la que se cobra el tiempo de GPU.
  Si pone *anónimo*, el token no está llegando a ZeroGPU y se está usando la cuota por IP.

Con un servidor compatible con OpenAI, muestra los modelos que ofrece el servidor y avisa si
**Nombre del modelo** no está entre ellos.

Inkscape recuerda todos estos campos entre sesiones.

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
3. Abre **Extensiones → Unlimited-SVG → Vectorizar imagen…** y ve a la pestaña
   **Vectorizar**.
4. Ajusta la **Temperatura**: de 0,3 a 0,5 más o menos para logos, diagramas y gráficos, y
   de 0,5 a 0,8 para fotos. Evita el 0: el modelo puede quedarse atascado repitiéndose.
5. Pulsa **Aplicar** y espera. Inkscape se queda bloqueado mientras trabaja, sin barra de
   progreso. Una imagen sencilla tarda segundos; una compleja puede tardar varios minutos.

El resultado se coloca **encima de cada imagen**, como un grupo llamado
`Unlimited-SVG: <nombre de la imagen>`, con la misma posición, tamaño, giro y escala que el
original. Desagrupa o entra en el grupo para editar las formas. Al terminar, un mensaje
indica cuántos tokens y llamadas a la GPU se han usado, y avisa si el SVG ha quedado
incompleto (consulta [Imágenes complejas](#imágenes-complejas-resultados-incompletos)).

Si no hay nada seleccionado, la extensión usa la imagen elegida en el campo **Archivo** y
coloca el resultado en la esquina superior izquierda de la capa actual.

### Opciones de la pestaña Vectorizar

| Opción | Por defecto | Qué hace |
|---|---|---|
| **Temperatura** | 0,3 | Lo libre que dibuja el modelo. Los valores bajos dan formas más limpias y predecibles, pero con 0 o casi 0 el modelo puede quedarse atascado repitiéndose. Los altos funcionan mejor con fotos. |
| **Máximo de tokens en total** | 8192 | Cuántos tokens nuevos puede generar una ejecución (hasta 30000). Las imágenes complejas necesitan más. Un resultado incompleto se puede continuar en otra ejecución. |
| **Tokens por llamada a la GPU** | 2048 | Solo para el Space de Hugging Face. Cuánto genera cada llamada a la GPU. Cada llamada reserva tiempo de GPU según este valor. Bájalo si Hugging Face rechaza la duración pedida. |
| **Recortar al contorno de la imagen** | Activado | Recorta el resultado al contorno de la imagen y oculta lo que el modelo dibuje en el relleno. |
| **Ocultar la imagen original** | Desactivado | Oculta la imagen original después de vectorizarla. No la borra. |
| **Mostrar el progreso en el navegador** | Desactivado | Abre una página local (servida solo en 127.0.0.1) que redibuja cada 1,5 s el SVG recibido hasta ahora, junto a la original. Inkscape solo recibe el resultado al final. El servidor de la página se cierra cuando termina la extensión. |
| **Archivo** | — | Un archivo de imagen para vectorizar cuando no hay nada seleccionado. |

### Ver el progreso (vista previa en directo)

Mientras la extensión trabaja, Inkscape espera y solo muestra el resultado al final. Para
ver cómo se dibuja el SVG, marca **Mostrar el progreso en el navegador** en la pestaña
**Vectorizar** (viene desmarcada). Después, al pulsar **Aplicar**:

1. Tu navegador se abre con una página que muestra la imagen original a la izquierda y el
   SVG recibido hasta ahora a la derecha. Se actualiza cada 1,5 segundos e indica cuántos KB
   han llegado y cuánto tiempo lleva. Si seleccionas varias imágenes, cada una tiene su
   propia página.
2. Al terminar, la página dice cómo ha ido: **✔ Completo** (el resultado ya está en
   Inkscape), **⚠ Incompleto** (continúalo desde Inkscape) o **⚠ Se ha detenido por un
   error**. El último dibujo se queda en la página, que después avisa de que la extensión
   ha terminado. Puedes cerrarla.

Lo que muestra la página es el SVG parcial preparado para verse: la forma que se está
escribiendo en ese momento puede verse cortada, y se completa al llegar más texto.

La vista previa es la forma más fácil de juzgar una ejecución pronto. Si el dibujo va mal, o
la misma forma sigue creciendo sin que aparezca nada nuevo, cancela la ejecución en Inkscape
y vuelve a probar con otra **Temperatura**. Al cancelar se descarta esa ejecución: no se
inserta nada.

La página la sirve la propia extensión, solo en `127.0.0.1` (tu propio ordenador, en un
puerto al azar), desde una carpeta temporal que se borra cuando termina la extensión. No se
envía nada a ningún otro sitio. Funciona con los dos backends.

### Imágenes complejas: resultados incompletos

El modelo escribe el SVG token a token, y una imagen detallada (una foto, una ilustración
recargada) puede necesitar decenas de miles de tokens. Entonces la ejecución se detiene
antes de terminar el SVG, porque ha llegado al **Máximo de tokens en total** o porque se ha
acabado tu cuota de GPU. **No se pierde nada**:

1. La extensión inserta lo que lleva hecho, como un grupo llamado
   `Unlimited-SVG: <nombre de la imagen> (incompleto)`. El SVG parcial se guarda dentro de
   ese grupo, así que se conserva al guardar y volver a abrir el documento.
2. Para continuar, **selecciona ese grupo** (no la imagen) y vuelve a pulsar **Aplicar**.
   La extensión sigue desde donde se quedó y sustituye el grupo por el resultado más largo.
   Puedes hacerlo más tarde, por ejemplo al día siguiente, cuando se haya renovado tu cuota.
3. Repite hasta que el grupo ya no esté marcado como *(incompleto)*.

No borres la imagen original del documento: hace falta para continuar. Si seleccionas a la
vez la imagen y su grupo incompleto, la extensión continúa el grupo en lugar de empezar de
nuevo.

**Bucles de repetición.** A veces el modelo se queda atascado escribiendo lo mismo una y
otra vez, por ejemplo las mismas coordenadas dentro de una forma, y un logo sencillo agota
todos sus tokens. Pasa sobre todo con temperatura 0. La extensión detecta cuándo el texto
empieza a repetirse, detiene la generación, quita la repetición y te avisa. Sube la
**Temperatura** a 0,3 más o menos y vuelve a intentarlo: continúa el grupo, o selecciona la
imagen para empezar de nuevo. Un SVG cortado conserva la forma que estaba dibujando, hasta
su último comando completo.

Hay un límite fijo: el contexto del modelo admite unos **32.000 tokens**, de los que la
imagen ocupa unos 1.000. Si un SVG llega a ese límite, la extensión avisa de que no se puede
continuar. Para conseguir un resultado completo con menos tokens:

- Recorta la imagen a la parte que necesitas, o divídela en trozos y vectoriza cada uno.
- Reduce el detalle antes en un editor de imágenes (menos colores, menos ruido o textura).
  Los filtros de Inkscape no sirven: la extensión lee los píxeles originales de la imagen.

Cada ejecución gasta tiempo de GPU de tu cuota diaria. Con una cuenta gratuita, una imagen
compleja puede necesitar la cuota de varios días; una cuenta PRO o
[tu propio servidor](#usar-otro-endpoint) es más rápido.

## Usar otro endpoint

El Space oficial es de Baidu, no de este proyecto. **Baidu puede cambiar su API, limitarla
o retirarla en cualquier momento**, y la extensión dejaría de funcionar con él. Por eso la
pestaña **Cuenta** permite elegir otro **Backend** y otra **URL del servidor**. Hay dos
opciones.

### Opción A: tu propia copia del Space

1. Abre el Space oficial y elige **⋮ → Duplicate this Space**.
2. Elige el hardware: ZeroGPU o una GPU de pago facturada por Hugging Face. Consulta los
   precios y condiciones actuales de Hugging Face para cada opción.
3. En la pestaña **Cuenta**, deja **Backend** en **Space de Hugging Face** y pon la URL de
   tu Space en **URL del servidor**. Tiene la forma
   `https://<usuario>-<nombre-del-space>.hf.space`. Si haces el Space privado, tu token
   tiene que tener acceso a él; un token de lectura de la misma cuenta lo tiene.

La copia debe mantener **la misma API que el Space oficial**:

| Endpoint | Para qué |
|---|---|
| `POST /gradio_api/upload` | Subir la imagen |
| `POST /gradio_api/call/v2/generate` con `image_path`, `temperature`, `max_tokens`, `partial_svg` | Iniciar la generación |
| `GET /gradio_api/call/generate/{event_id}` (en streaming) | Recibir el SVG |
| `GET /api/whoami` | Solo para comprobar la conexión |

### Opción B: tu propio servidor compatible con OpenAI (vLLM o llama.cpp)

Si tienes una GPU NVIDIA adecuada, puedes ejecutar el modelo tú mismo con la configuración
de `vllm serve` del [README de Baidu](https://github.com/baidu/Unlimited-SVG): Linux x86-64
con una GPU que admita BF16. El servidor puede estar en otro ordenador de tu red. No hay
cuota y tus imágenes no salen de tu red.

El comando de Baidu sirve el modelo como `Unlimited-SVG` en `http://127.0.0.1:10000/v1`.
Después, en la pestaña **Cuenta**:

| Campo | Valor |
|---|---|
| **Backend** | **Servidor compatible con OpenAI (vLLM, llama.cpp)** |
| **URL del servidor** | La dirección `/v1` del servidor, por ejemplo `http://127.0.0.1:10000/v1` |
| **Clave de API** | Solo si arrancaste el servidor con `--api-key` |
| **Nombre del modelo** | El `--served-model-name`, `Unlimited-SVG` en el comando de Baidu |

Con este backend, cada ejecución es una sola petición de hasta **Máximo de tokens en
total**, y **Tokens por llamada a la GPU** no se usa. La petición es igual que la de
`infer_vllm.py` de Baidu: la imagen rellenada a 2048 × 2048 en PNG y el prompt
`<image> SVG:`. Para continuar un resultado incompleto, la extensión usa la opción
`continue_final_message` de vLLM. Este backend se ha probado con llama.cpp (abajo), pero aún
no con un vLLM real, así que avisa si encuentras algún problema.

#### llama.cpp en tu propio ordenador (macOS, Windows, Linux)

[llama.cpp](https://github.com/ggml-org/llama.cpp) funciona en macOS, Windows y Linux, con la
CPU o con la mayoría de las GPU. El modelo es pequeño (3B parámetros, de los que unos 0,5B
trabajan en cada token), así que se puede usar incluso sin GPU. Los archivos del modelo y el
comando del servidor son los mismos en todos los sistemas; solo cambia la instalación. El
servidor puede estar en el mismo ordenador que Inkscape o en otro de tu red.

**1. Instala llama.cpp.** Usa una versión reciente: leer imágenes (`--mmproj`) es una
función bastante nueva.

| Sistema | Cómo instalarlo | Funciona con |
|---|---|---|
| macOS, Apple Silicon (M1 a M4) | `brew install llama.cpp` | GPU (Metal) |
| macOS, Intel | `brew install llama.cpp` | CPU: arráncalo con `--n-gpu-layers 0` |
| Windows 10/11 | `winget install llama.cpp`, o un zip de la [página de releases](https://github.com/ggml-org/llama.cpp/releases): `cpu`, `cuda` (NVIDIA) o `vulkan` (AMD, Intel o NVIDIA) | CPU o GPU |
| Linux | [Homebrew](https://brew.sh) (`brew install llama.cpp`), un zip `ubuntu` de la página de releases (CPU o Vulkan), o [compilarlo](https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md) con CUDA o ROCm | CPU o GPU |
| Docker (cualquiera) | Imagen `ghcr.io/ggml-org/llama.cpp:server`, o `:server-cuda` / `:server-vulkan` | CPU o GPU |

**2. Descarga el modelo.** Los mismos dos archivos en todos los sistemas, unos 4 GB en total
(también puedes descargarlos con el navegador):

```bash
mkdir -p ~/models/unlimited-svg && cd ~/models/unlimited-svg
curl -LO https://huggingface.co/markldn/Unlimited-SVG-GGUF/resolve/main/Unlimited-SVG-Q8_0.gguf
curl -LO https://huggingface.co/markldn/Unlimited-SVG-GGUF/resolve/main/mmproj-Unlimited-SVG-F16.gguf
```

En Windows, ejecuta las mismas líneas en PowerShell como `curl.exe -LO …`, en una carpeta
como `%USERPROFILE%\models\unlimited-svg`.

**3. Arranca el servidor**, desde la carpeta con los dos archivos.

macOS y Linux:

```bash
llama-server -m Unlimited-SVG-Q8_0.gguf --mmproj mmproj-Unlimited-SVG-F16.gguf \
  --ctx-size 32768 --n-gpu-layers 999 --parallel 1 \
  --alias Unlimited-SVG --host 0.0.0.0 --port 10000 --api-key <elige-una-clave>
```

Windows (PowerShell o Símbolo del sistema, en una sola línea):

```bat
llama-server -m Unlimited-SVG-Q8_0.gguf --mmproj mmproj-Unlimited-SVG-F16.gguf --ctx-size 32768 --n-gpu-layers 999 --parallel 1 --alias Unlimited-SVG --host 0.0.0.0 --port 10000 --api-key <elige-una-clave>
```

| Opción | Para qué |
|---|---|
| `--mmproj` | La parte del modelo que ve la imagen. Sin ella el servidor no puede ver la imagen. |
| `--ctx-size 32768` | El contexto completo del modelo. Las imágenes complejas necesitan decenas de miles de tokens. |
| `--n-gpu-layers 999` | Carga el modelo entero en la GPU. Usa `0` para usar solo la CPU. |
| `--parallel 1` | Una petición cada vez, con todo el contexto para ella. |
| `--alias Unlimited-SVG` | El nombre que hay que poner en **Nombre del modelo**. |
| `--host 0.0.0.0` | Acepta otros ordenadores de tu red. Quítalo para usar el servidor solo desde el mismo ordenador (entonces la **URL del servidor** es `http://127.0.0.1:10000/v1`). |
| `--api-key` | Impide que lo use cualquier otro de tu red. Pon la misma clave en **Clave de API**. |

Deja libres al menos 8 GB de memoria (RAM, o memoria de vídeo si usas GPU). El servidor
escribe `server is listening on http://0.0.0.0:10000` cuando está listo.

**4. Permítelo en el cortafuegos** (solo para usarlo desde otro ordenador). La primera vez,
macOS pregunta si `llama-server` puede aceptar conexiones entrantes, y el Firewall de
Windows Defender pregunta algo parecido: permítelo en redes privadas. En Linux, abre el
puerto 10000 si usas cortafuegos (`sudo ufw allow 10000/tcp`).

**5. Conecta Inkscape.** En la pestaña **Cuenta** usa los valores de la tabla de arriba, con
la dirección del servidor en **URL del servidor**. Pulsa **Aplicar** con la pestaña
**Cuenta** abierta: la extensión lista los modelos del servidor y dice si `Unlimited-SVG`
está entre ellos. Desde un terminal,
`curl -H "Authorization: Bearer <tu-clave>" http://<dirección>:10000/v1/models` hace la
misma comprobación.

Con esta extensión solo se ha probado la configuración de Apple Silicon de abajo. Los demás
sistemas usan el mismo servidor de llama.cpp y deberían funcionar igual, pero aún no se han
probado, y con CPU va más lento. Cuéntanos qué tal te va.

##### Ejemplo: la configuración probada en un MacBook Air M1

Un MacBook Air M1 (2020) de la red local sirve el modelo, e Inkscape funciona en otro
ordenador (un iMac Intel). El Mac tiene la dirección `192.168.1.132`.

1. En el MacBook: los pasos 1 a 3 de arriba, con `brew install llama.cpp` y el comando de
   macOS. Permite las conexiones entrantes cuando macOS lo pregunte.
2. Mantén el MacBook enchufado y despierto mientras lo uses. Arrancar el servidor como
   `caffeinate -i llama-server …` evita que entre en reposo.
3. En Inkscape, en el iMac, en la pestaña **Cuenta**:

   | Campo | Valor |
   |---|---|
   | **Backend** | **Servidor compatible con OpenAI (vLLM, llama.cpp)** |
   | **URL del servidor** | `http://192.168.1.132:10000/v1` |
   | **Clave de API** | La clave que pusiste en `--api-key` |
   | **Nombre del modelo** | `Unlimited-SVG` |

Escribe unos 45 a 60 tokens por segundo. Un logo tarda unos minutos y una ilustración
compleja, más. Usa una temperatura de 0,3 a 0,5 más o menos: con 0 o casi 0 el modelo tiende
a quedarse atascado repitiéndose (ver *Bucles de repetición* arriba) y los resultados no
fueron mejores.

Con `--parallel 1` el servidor atiende **una petición a la vez**: si dos personas (o dos
ventanas de Inkscape) envían imágenes a la vez, la segunda espera. Si el servidor no envía
nada en 5 minutos, la extensión se rinde, conserva lo recibido y te avisa; continúa el
resultado más tarde.


## Limitaciones

- **Acceso**: con el backend por defecto necesita conexión a internet y una cuenta y un
  token de Hugging Face para funcionar bien. Sin token, la cuota anónima se agota en una o
  dos imágenes.
- **Cuota**: cada llamada gasta tiempo de GPU de tu cuota diaria de ZeroGPU. Las imágenes
  complejas necesitan varias llamadas, y a veces la cuota de varios días. Si una ejecución
  se detiene a medias, el resultado parcial se puede
  [continuar más tarde](#imágenes-complejas-resultados-incompletos).
- **Contexto del modelo**: un SVG puede tener como mucho unos 32.000 tokens. Puede que las
  imágenes muy detalladas no lleguen a terminarse; recórtalas o simplifícalas.
- **Servicio de terceros**: el endpoint por defecto es el Space de Baidu. Su
  disponibilidad, velocidad, límites y API no dependen de este proyecto.
- **Privacidad**: tus imágenes se suben al backend que configures, que por defecto es el
  Space de Baidu en Hugging Face. No lo uses con imágenes que no puedas compartir con
  terceros, o usa [tu propio servidor](#opción-b-tu-propio-servidor-compatible-con-openai-vllm-o-llamacpp).
- **Dónde se guarda el token**: un token o una clave de API escritos en la pestaña
  **Cuenta** se guardan en texto plano en las preferencias de Inkscape.
- **Inkscape se bloquea mientras trabaja**: no hay barra de progreso.

## Solución de problemas

| Mensaje | Qué hacer |
|---|---|
| *Se ha agotado la cuota de GPU de Hugging Face (ZeroGPU)* | Añade tu token, espera a que se renueve la cuota (el mensaje dice cuándo) o usa una cuenta PRO. |
| *La petición pide más tiempo de GPU del que permite esta cuenta* | Baja **Tokens por llamada a la GPU** o añade tu token. |
| *Hugging Face ha rechazado el token (401)* | El token es incorrecto, está revocado o ha caducado. Crea uno nuevo. |
| *El Space identifica la petición como: anónimo* | El token no llega a ZeroGPU. Comprueba que es de tipo **Read** y que está en la pestaña **Cuenta** o en el archivo del token. |
| *No encuentro el archivo de la imagen* | La imagen está enlazada a un archivo que se ha movido. Guarda el documento junto a la imagen o incrústala (**Extensiones → Imágenes → Incrustar imágenes**). |
| *No se pudo conectar con …* | Revisa tu conexión a internet y la **URL del servidor**. Puede que el Space o el servidor esté caído o reiniciándose. |
| *El SVG ha quedado incompleto* | Selecciona el grupo `(incompleto)` y vuelve a pulsar **Aplicar**. Consulta [Imágenes complejas](#imágenes-complejas-resultados-incompletos). |
| *El modelo ha agotado todo su contexto* | El SVG ya no puede crecer más. Recorta, divide o simplifica la imagen. |
| *No se puede continuar …: su imagen de origen ya no está en el documento* | Para continuar hace falta la imagen original. Deshaz su borrado, o impórtala de nuevo y vectorízala desde cero. |
| *Pon en «URL del servidor» la dirección de tu servidor compatible con OpenAI* | Has elegido el backend compatible con OpenAI pero la URL sigue siendo la del Space de Baidu. Pon la dirección `/v1` de tu servidor. |
| *El servidor ha rechazado la clave de API (401)* | Comprueba que **Clave de API** coincide con el `--api-key` del servidor. |

## Desde la terminal

El cliente `unlimited_svg/hf_client.py` también funciona por su cuenta. Necesita Pillow
(`pip install pillow`) y busca el token en los mismos sitios (`--token`, `HF_TOKEN` o el
archivo del token):

```bash
python3 unlimited_svg/hf_client.py --whoami                 # comprobar el token
python3 unlimited_svg/hf_client.py foto.png foto.svg --temperature 0.5
python3 unlimited_svg/hf_client.py foto.png mas.svg --resume foto.svg   # continuar un SVG incompleto
python3 unlimited_svg/hf_client.py foto.png foto.svg \
  --backend openai --url http://127.0.0.1:10000/v1         # tu propio servidor vLLM
```

En Windows, usa `py` en lugar de `python3`.

## Cómo funciona

- La imagen se prepara en tu ordenador. La transparencia se aplana sobre blanco y la
  imagen se centra en un cuadrado gris de 2048 × 2048, que es lo que espera el modelo.
  Con el backend Space de Hugging Face se sube al Space y se envía a su endpoint
  `/generate`; con un servidor compatible con OpenAI se envía como una petición de chat.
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
