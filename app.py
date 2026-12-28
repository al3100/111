"""Streamlit: cambia l'outfit da una foto e un prompt testuale.

L'interfaccia gira su Streamlit; la generazione usa lo Space ufficiale
Qwen/Qwen-Image-Edit-2511 su Hugging Face ZeroGPU.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any

import streamlit as st
from gradio_client import Client, handle_file
from PIL import Image

from core import PRESETS, SCOPES, build_prompt, extract_result_path, output_dimensions


SPACE_ID = "Qwen/Qwen-Image-Edit-2511"


def secret_token() -> str | None:
    token = os.getenv("HF_TOKEN")
    if token:
        return token
    try:
        return st.secrets.get("HF_TOKEN")
    except Exception:
        return None


def save_upload(uploaded_file: Any, directory: Path) -> Path:
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
        suffix = ".jpg"
    path = directory / f"person{suffix}"
    path.write_bytes(uploaded_file.getvalue())
    return path


def run_edit(
    image_path: Path,
    prompt: str,
    *,
    token: str,
    steps: int,
    seed: int,
    randomize_seed: bool,
) -> Path:
    with Image.open(image_path) as image:
        width, height = output_dimensions(image.width, image.height)

    client = Client(SPACE_ID, token=token)
    result = client.predict(
        images=[{"image": handle_file(str(image_path)), "caption": None}],
        prompt=prompt,
        seed=seed,
        randomize_seed=randomize_seed,
        true_guidance_scale=4.0,
        num_inference_steps=steps,
        height=height,
        width=width,
        rewrite_prompt=False,
        api_name="/infer",
    )
    return extract_result_path(result)


st.set_page_config(page_title="Cambia outfit con un prompt", page_icon="👕")
st.title("👕 Cambia outfit con un prompt")
st.write(
    "Carica una foto e descrivi i vestiti che vuoi far indossare alla persona. "
    "Non serve una seconda foto del capo."
)
st.warning(
    "La foto viene inviata allo Space ufficiale Qwen su Hugging Face. "
    "Usa solo immagini tue o di persone che ti hanno dato il consenso."
)

uploaded_file = st.file_uploader(
    "Foto della persona",
    type=["jpg", "jpeg", "png", "webp"],
)
if uploaded_file:
    st.image(uploaded_file, caption="Foto originale", use_container_width=True)

preset_label = st.selectbox("Stile predefinito", list(PRESETS))
scope_label = st.selectbox("Cosa vuoi cambiare?", list(SCOPES))

default_description = PRESETS[preset_label]
outfit_description = st.text_area(
    "Descrivi il nuovo outfit",
    value=default_description,
    placeholder=(
        "Esempio: red leather jacket, black t-shirt, dark jeans and "
        "white sneakers"
    ),
    help=(
        "L'inglese di solito funziona meglio con questo modello. "
        "Descrivi capi, colori, materiali e stile."
    ),
)

try:
    final_prompt = build_prompt(outfit_description, scope_label)
except ValueError:
    final_prompt = ""

with st.expander("Prompt finale inviato al modello"):
    st.code(final_prompt or "Descrivi prima il nuovo outfit.", language="text")

quality_label = st.select_slider(
    "Qualità / velocità",
    options=["Veloce (20 step)", "Bilanciata (30 step)", "Alta (40 step)"],
    value="Bilanciata (30 step)",
)
steps = {
    "Veloce (20 step)": 20,
    "Bilanciata (30 step)": 30,
    "Alta (40 step)": 40,
}[quality_label]

randomize_seed = st.checkbox("Seed casuale", value=True)
seed = st.number_input(
    "Seed",
    min_value=0,
    max_value=2_147_483_647,
    value=42,
    step=1,
    disabled=randomize_seed,
)

configured_token = secret_token()
entered_token = ""
if configured_token:
    st.caption("Token Hugging Face già configurato nei secrets dell'app.")
else:
    entered_token = st.text_input(
        "Token Hugging Face gratuito",
        type="password",
        help=(
            "Serve perché lo Space ufficiale usa la quota ZeroGPU del tuo "
            "account. Il token non viene salvato dall'app."
        ),
    )
    st.caption(
        "Puoi crearne uno gratuito dalle impostazioni del tuo account "
        "Hugging Face. In alternativa, chi pubblica l'app può inserirlo "
        "nei secrets di Streamlit."
    )

consent = st.checkbox(
    "Dichiaro di poter usare questa foto e, se la persona non sono io, "
    "di avere il suo consenso."
)

if st.button("Cambia outfit", type="primary", disabled=not consent):
    token = configured_token or entered_token.strip()

    if not uploaded_file:
        st.error("Carica prima una foto.")
    elif not final_prompt:
        st.error("Descrivi il nuovo outfit.")
    elif not token:
        st.error("Inserisci un token Hugging Face gratuito.")
    else:
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                image_path = save_upload(uploaded_file, Path(temp_dir))
                with st.spinner(
                    "Generazione in corso: la GPU gratuita può avere coda..."
                ):
                    result_path = run_edit(
                        image_path,
                        final_prompt,
                        token=token,
                        steps=steps,
                        seed=int(seed),
                        randomize_seed=randomize_seed,
                    )
                result_bytes = result_path.read_bytes()

            st.success("Outfit generato.")
            st.image(result_bytes, caption="Risultato", use_container_width=True)
            st.download_button(
                "Scarica risultato",
                data=result_bytes,
                file_name="outfit-prompt.png",
                mime="image/png",
            )
        except Exception as exc:
            st.error(
                "Generazione non riuscita. Potrebbe essere finita la quota "
                "ZeroGPU gratuita, il token potrebbe non essere valido o lo "
                f"Space potrebbe essere in coda. Dettaglio: {exc}"
            )

st.caption(
    "Consigli: foto nitida, persona ben visibile, prompt specifico e una "
    "modifica alla volta. Volto, mani e dettagli piccoli possono comunque "
    "cambiare leggermente."
)
