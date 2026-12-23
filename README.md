# Unlimited-SVG para Inkscape

Extensión de Inkscape 1.4 que redibuja imágenes (PNG, JPG…) como SVG editable con
[baidu/Unlimited-SVG](https://github.com/baidu/Unlimited-SVG). El modelo se ejecuta en
la nube, en el Space oficial de Hugging Face (`baidu/Unlimited-SVG`, GPU ZeroGPU), así
que no hace falta GPU local.

## Instalación (enlace simbólico)

```bash
ln -s "$PWD/unlimited_svg" \
  "$HOME/Library/Application Support/org.inkscape.Inkscape/config/inkscape/extensions/unlimited_svg"
```

Reinicia Inkscape. Aparece en **Extensiones → Unlimited-SVG → Vectorizar imagen (nube)…** (en inglés: *Vectorize image (cloud)…*).
Como es un enlace, los cambios en esta carpeta se aplican al reiniciar Inkscape.

## Uso

1. Selecciona una o varias imágenes en el lienzo. Si no hay ninguna seleccionada, elige un archivo en el campo *Archivo*.
2. Ajusta la *temperatura*: 0–0,3 para logos, diagramas y gráficos; 0,5–0,8 para fotos.
3. Pulsa *Aplicar*. El resultado se coloca encima de cada imagen, como un grupo
   `Unlimited-SVG: …` y con el mismo tamaño y posición.

Mientras se genera, Inkscape se queda bloqueado. Una imagen compleja puede tardar varios minutos.

## Token de Hugging Face

Sin token se usa la cuota anónima de ZeroGPU, que va por IP y se agota tras 1–2 imágenes.
Con un token (de tipo *read*, en <https://huggingface.co/settings/tokens>), el tiempo de GPU
se descuenta de tu cuenta. La extensión busca el token en este orden:

1. El campo *Token* de la pestaña **Cuenta**. Inkscape lo guarda en texto plano en sus preferencias.
2. Las variables de entorno `HF_TOKEN` o `HUGGING_FACE_HUB_TOKEN`. Las apps abiertas desde el Dock no ven las variables de tu shell.
3. El archivo `~/.cache/huggingface/token`, que crea `hf auth login`. Es la opción recomendada.

Si pulsas *Aplicar* con la pestaña **Cuenta** abierta, la extensión solo comprueba el token:
muestra tu cuenta y si el Space cobra la GPU a tu cuenta o a tu IP.

## Desde la terminal

```bash
python3 unlimited_svg/hf_client.py --whoami          # comprobar el token
python3 unlimited_svg/hf_client.py foto.png foto.svg --temperature 0.5
```

Necesita Pillow (`pip install pillow`).

## Cómo funciona

- La imagen se prepara en tu ordenador: la transparencia se aplana sobre blanco y la imagen se centra en un cuadrado
  gris de 2048×2048. Después se sube al Space y se llama a su endpoint Gradio `/generate`.
- Cada llamada reserva como mucho unos 120 s de GPU. Los SVG largos se terminan en varias
  llamadas enviando lo generado hasta ese momento (`partial_svg`), hasta llegar a *Máximo de tokens en total*.
- El cuadrado del SVG se hace coincidir con el cuadrado relleno alrededor de la imagen, así que el
  resultado queda alineado con la imagen original, incluso si está girada o escalada. Los ids se
  renombran para que varios resultados no choquen entre sí.

## Idiomas

La extensión está en **inglés** (idioma base) y **español**. Sigue el idioma de la interfaz
de Inkscape (*Preferencias → Interfaz → Idioma*). Desde la terminal sigue `LANGUAGE` o `LANG`.

- Los textos del menú y de los mensajes son las cadenas en inglés de `unlimited_svg.inx` y las
  llamadas `_("…")` en Python.
- Las traducciones están en `po/<idioma>.po`. Los catálogos compilados (`.mo`) están en
  `unlimited_svg/locale/<idioma>/LC_MESSAGES/`, que es donde Inkscape los busca gracias a
  `translationdomain="unlimited_svg"` en el `.inx`.

Para cambiar textos o añadir un idioma (no hace falta tener gettext instalado):

```bash
python3 tools/i18n_tool.py pot       # regenera po/unlimited_svg.pot
cp po/unlimited_svg.pot po/eu.po     # nuevo idioma (p. ej. euskera): traduce los msgstr
python3 tools/i18n_tool.py compile   # genera los .mo y avisa de textos que faltan o sobran
```

Reinicia Inkscape después de compilar.

## Limitaciones

- Depende de un Space de Baidu que puede cambiar o desaparecer. La URL se puede configurar en la pestaña
  **Cuenta**, por ejemplo para apuntar a tu propio Space duplicado, que debe tener la misma API.
- Si se acaba la cuota a mitad de una imagen, se inserta el SVG parcial recibido.
