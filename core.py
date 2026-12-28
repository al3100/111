"""Funzioni indipendenti dall'interfaccia Streamlit."""

from __future__ import annotations

from pathlib import Path
from typing import Any


SCOPES = {
    "Intero outfit": "Replace the person's entire outfit",
    "Solo parte superiore": "Replace only the person's upper-body clothing",
    "Solo parte inferiore": "Replace only the person's lower-body clothing",
    "Solo scarpe e accessori": "Replace only the person's shoes and accessories",
}

PRESETS = {
    "Personalizzato": "",
    "Elegante": (
        "a tailored navy suit, white dress shirt, dark tie and polished "
        "black leather shoes"
    ),
    "Business casual": (
        "a beige blazer, plain white t-shirt, dark tailored trousers and "
        "clean white sneakers"
    ),
    "Streetwear": (
        "an oversized black hoodie, baggy cargo trousers and chunky "
        "white-and-black sneakers"
    ),
    "Sportivo": (
        "a modern breathable running outfit with a blue athletic top, "
        "black shorts and running shoes"
    ),
    "Estivo": (
        "a light linen shirt, beige shorts and brown leather sandals"
    ),
    "Invernale": (
        "a long dark wool coat, warm knitted sweater, black trousers, "
        "scarf and winter boots"
    ),
    "Cerimonia": (
        "an elegant formal evening outfit with refined fabrics and "
        "matching formal shoes"
    ),
}


def build_prompt(outfit_description: str, scope_label: str) -> str:
    """Costruisce un'istruzione inglese focalizzata solo sull'outfit."""
    outfit_description = " ".join(outfit_description.strip().split())
    if not outfit_description:
        raise ValueError("Descrivi il nuovo outfit.")

    action = SCOPES[scope_label]
    return (
        f"{action} with: {outfit_description}. "
        "Keep the exact same person, face, identity, hairstyle, body shape, "
        "skin tone, pose, hands, expression, background, lighting, camera "
        "angle and framing. Change only the requested clothing. Make the "
        "new garments fit naturally with realistic fabric folds, shadows "
        "and proportions. Photorealistic result, no extra people, no text, "
        "no watermark."
    )


def output_dimensions(
    width: int,
    height: int,
    *,
    max_side: int = 1024,
    min_side: int = 256,
    multiple: int = 16,
) -> tuple[int, int]:
    """Mantiene le proporzioni entro i limiti accettati dallo Space."""
    if width <= 0 or height <= 0:
        raise ValueError("Dimensioni immagine non valide.")

    scale = min(max_side / max(width, height), 1.0)
    scaled_width = width * scale
    scaled_height = height * scale

    # Se un lato è molto corto, ingrandisci quel tanto che basta per
    # raggiungere il minimo richiesto senza superare il massimo.
    shortest = min(scaled_width, scaled_height)
    if shortest < min_side:
        upscale = min_side / shortest
        if max(scaled_width, scaled_height) * upscale <= max_side:
            scaled_width *= upscale
            scaled_height *= upscale

    def normalize(value: float) -> int:
        rounded = round(value / multiple) * multiple
        return max(min_side, min(max_side, rounded))

    return normalize(scaled_width), normalize(scaled_height)


def extract_result_path(result: Any) -> Path:
    """Trova il percorso immagine nelle risposte annidate di Gradio."""
    if isinstance(result, Path):
        return result

    if isinstance(result, str):
        return Path(result)

    if isinstance(result, dict):
        # In una Gallery il percorso è normalmente in image.path.
        for key in ("image", "path", "url", "name"):
            if key in result:
                try:
                    return extract_result_path(result[key])
                except (TypeError, ValueError):
                    pass
        for value in result.values():
            try:
                return extract_result_path(value)
            except (TypeError, ValueError):
                continue

    if isinstance(result, (list, tuple)):
        for value in result:
            # Salta il seed numerico restituito insieme alla Gallery.
            if isinstance(value, (int, float)):
                continue
            try:
                return extract_result_path(value)
            except (TypeError, ValueError):
                continue

    raise ValueError(f"Risposta non riconosciuta: {result!r}")
