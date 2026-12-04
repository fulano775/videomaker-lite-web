
import streamlit as st
import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw
import tempfile
import os

st.set_page_config(page_title="VideoMaker Lite", page_icon="🎬")

st.title("🎬 VideoMaker Lite")
st.write("Creá videos a partir de tus imágenes.")

st.info("Esta versión utiliza movimientos de cámara, zoom y títulos. No anima personajes mediante IA.")

files = st.file_uploader(
    "Subí tus imágenes",
    type=["png", "jpg", "jpeg"],
    accept_multiple_files=True
)

if files:
    images = [Image.open(f).convert("RGB") for f in files]

    seconds = st.slider("Duración por imagen", 1, 8, 3)
    effect = st.selectbox(
        "Movimiento",
        ["Zoom suave", "Paneo horizontal", "Sin movimiento"]
    )
    title = st.text_input("Título del video")

    if st.button("🎥 Generar video"):
        fps = 24
        width, height = 854, 480
        temp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        temp.close()

        try:
            with imageio.get_writer(
                temp.name,
                fps=fps,
                codec="libx264",
                quality=7,
                macro_block_size=16
            ) as writer:

                total = len(images) * seconds * fps
                progress = st.progress(0)
                current = 0

                for img in images:
                    iw, ih = img.size
                    scale = max(width / iw, height / ih)
                    bw, bh = int(iw * scale), int(ih * scale)
                    base = img.resize((bw, bh))

                    for frame_number in range(seconds * fps):
                        p = frame_number / max(1, seconds * fps - 1)

                        if effect == "Zoom suave":
                            zoom = 1 + 0.10 * p
                            nw, nh = int(bw * zoom), int(bh * zoom)
                            resized = base.resize((nw, nh))
                            x = (nw - width) // 2
                            y = (nh - height) // 2
                        else:
                            resized = base
                            max_x = max(0, bw - width)
                            max_y = max(0, bh - height)

                            if effect == "Paneo horizontal":
                                x = int(max_x * p)
                            else:
                                x = max_x // 2

                            y = max_y // 2

                        frame = resized.crop(
                            (x, y, x + width, y + height)
                        ).convert("RGB")

                        if title.strip():
                            draw = ImageDraw.Draw(frame)
                            draw.text(
                                (25, height - 55),
                                title,
                                fill="white",
                                stroke_width=2,
                                stroke_fill="black"
                            )

                        writer.append_data(np.array(frame))
                        current += 1
                        progress.progress(current / total)

            video = open(temp.name, "rb").read()

            st.success("¡Video terminado!")
            st.video(video)

            st.download_button(
                "⬇️ Descargar MP4",
                data=video,
                file_name="videomaker_lite.mp4",
                mime="video/mp4"
            )

        except Exception as error:
            st.error(f"Error al generar el video: {error}")

        finally:
            if os.path.exists(temp.name):
                os.remove(temp.name)
