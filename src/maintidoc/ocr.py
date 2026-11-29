# -*- coding: utf-8 -*-
"""Module d'OCR local avec support RapidOCR (PP-OCRv4) et EasyOCR pour benchmarking."""
import io
import time
from dataclasses import dataclass
from typing import Optional
import numpy as np
from PIL import Image, ImageOps


@dataclass
class OCRResult:
    engine: str
    text: str
    mean_confidence: float
    elapsed_sec: float
    num_lines: int


_RAPID_INSTANCE = None
_EASY_INSTANCE = None


def preprocess_scan_image(pil_img: Image.Image) -> np.ndarray:
    """Prétraitement léger d'un scan : conversion RGB, amélioration de contraste."""
    rgb = ImageOps.autocontrast(pil_img.convert("RGB"), cutoff=1)
    return np.array(rgb)


def run_rapidocr(pil_img: Image.Image) -> OCRResult:
    global _RAPID_INSTANCE
    if _RAPID_INSTANCE is None:
        from rapidocr import RapidOCR
        _RAPID_INSTANCE = RapidOCR()
    img_np = preprocess_scan_image(pil_img)
    t0 = time.perf_counter()
    res = _RAPID_INSTANCE(img_np)
    dt = time.perf_counter() - t0
    texts = list(res.txts) if getattr(res, "txts", None) else []
    scores = list(res.scores) if getattr(res, "scores", None) else []
    mean_conf = float(np.mean(scores)) if scores else 0.0
    return OCRResult(
        engine="rapidocr",
        text="\n".join(texts),
        mean_confidence=round(mean_conf, 4),
        elapsed_sec=round(dt, 4),
        num_lines=len(texts),
    )


def run_easyocr(pil_img: Image.Image) -> OCRResult:
    global _EASY_INSTANCE
    if _EASY_INSTANCE is None:
        import easyocr
        _EASY_INSTANCE = easyocr.Reader(["fr", "en"], gpu=False, verbose=False)
    img_np = preprocess_scan_image(pil_img)
    t0 = time.perf_counter()
    res = _EASY_INSTANCE.readtext(img_np, detail=1, paragraph=False)
    dt = time.perf_counter() - t0
    texts = [item[1] for item in res if len(item) >= 3]
    scores = [float(item[2]) for item in res if len(item) >= 3]
    mean_conf = float(np.mean(scores)) if scores else 0.0
    return OCRResult(
        engine="easyocr",
        text="\n".join(texts),
        mean_confidence=round(mean_conf, 4),
        elapsed_sec=round(dt, 4),
        num_lines=len(texts),
    )


def run_ocr(pil_img: Image.Image, engine: str = "rapidocr") -> OCRResult:
    eng = engine.lower().strip()
    if eng == "rapidocr":
        return run_rapidocr(pil_img)
    if eng == "easyocr":
        return run_easyocr(pil_img)
    raise ValueError(f"Moteur OCR non supporté : {engine}")
