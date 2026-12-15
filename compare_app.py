#!/usr/bin/env python3
"""Compact Streamlit comparison viewer for Skydive Lightroom Benchmark (Track 1 & Track 2)."""

from __future__ import annotations

import base64
import html
import io
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent
OUTPUTS_DIR = ROOT / "Outputs"
CACHE_DIR = ROOT / ".viewer_cache"
WEB_CONTENT_DIR = ROOT / "web_assets" / "content_jpg"
WEB_TRACK3_DIR = ROOT / "web_assets" / "track3_jpg"
RAW_EXTS = {".dng", ".cr2", ".cr3", ".nef", ".arw", ".raf", ".orf", ".rw2", ".pef"}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def ensure_viewable(rel_path: str, max_dim: int = 2048) -> Path | None:
    p = ROOT / rel_path
    # Prefer pre-converted web JPEGs for RAW inputs (works natively on Linux / Streamlit Cloud)
    if p.suffix.lower() in RAW_EXTS:
        for web_dir in (WEB_CONTENT_DIR, WEB_TRACK3_DIR):
            cand = web_dir / f"{p.stem}.jpg"
            if cand.exists() and cand.stat().st_size > 1000:
                return cand
        if not p.exists() or not shutil.which("sips"):
            return None
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cached = CACHE_DIR / f"{p.stem}_{int(p.stat().st_mtime)}_{max_dim}.jpg"
        if cached.exists() and cached.stat().st_size > 1000:
            return cached
        res = subprocess.run(
            [
                "sips",
                "-s",
                "format",
                "jpeg",
                "-s",
                "formatOptions",
                "92",
                "-Z",
                str(max_dim),
                str(p),
                "--out",
                str(cached),
            ],
            capture_output=True,
        )
        if res.returncode == 0 and cached.exists() and cached.stat().st_size > 1000:
            return cached
        return None

    return p if p.exists() else None


@st.cache_data(show_spinner=False)
def _load_image_bytes_or_pil(path_str: str, mtime: float) -> bytes | Image.Image:
    """Return original bytes when EXIF orientation is upright so Streamlit serves full native resolution."""
    with Image.open(path_str) as im:
        exif = im.getexif()
        orientation = exif.get(274, 1) if exif else 1
        if orientation == 1 and im.format in {"JPEG", "PNG", "WEBP"}:
            return Path(path_str).read_bytes()
        return ImageOps.exif_transpose(im).convert("RGB")


def get_image(rel_path: str | None) -> bytes | Image.Image | None:
    if not rel_path:
        return None
    vp = ensure_viewable(rel_path, max_dim=2048)
    if vp is None or not vp.exists():
        return None
    return _load_image_bytes_or_pil(str(vp), vp.stat().st_mtime)


@st.cache_data(show_spinner=False)
def _prep_wipe_pair(
    before_path: str,
    before_mtime: float,
    after_path: str,
    after_mtime: float,
    max_edge: int = 1800,
) -> tuple[str, str, int, int]:
    im_b = ImageOps.exif_transpose(Image.open(before_path)).convert("RGB")
    im_a = ImageOps.exif_transpose(Image.open(after_path)).convert("RGB")
    if max(im_a.size) > max_edge:
        im_a.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
    aw, ah = im_a.size
    bw, bh = im_b.size
    if abs((bw / bh) - (aw / ah)) > 0.05:
        im_b = ImageOps.fit(im_b, (aw, ah), method=Image.Resampling.LANCZOS)
    else:
        im_b = im_b.resize((aw, ah), Image.Resampling.LANCZOS)

    def to_uri(im: Image.Image) -> str:
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=90)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    return to_uri(im_b), to_uri(im_a), aw, ah


def render_wipe_box(before_rel: str, after_rel: str, img_h: int, uid: str) -> None:
    vp_b = ensure_viewable(before_rel, max_dim=2048)
    vp_a = ensure_viewable(after_rel, max_dim=2048)
    if not vp_b or not vp_a:
        st.caption("缺少输入或输出图")
        return

    b_uri, a_uri, aw, ah = _prep_wipe_pair(
        str(vp_b), vp_b.stat().st_mtime, str(vp_a), vp_a.stat().st_mtime
    )
    safe_id = f"wipe_{uid}"
    widget_html = f"""
    <!doctype html>
    <html>
    <head><meta charset="utf-8">
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      html, body {{
        width: 100%; height: 100%; overflow: hidden; background: transparent;
        display: flex; align-items: center; justify-content: center;
      }}
      .wrap {{
        position: relative;
        height: {img_h}px;
        max-width: 100%;
        aspect-ratio: {aw} / {ah};
        border-radius: 6px;
        overflow: hidden;
        user-select: none;
        background: #111;
      }}
      .wrap:fullscreen {{
        width: 100vw;
        height: 100vh;
        max-width: 100vw;
        max-height: 100vh;
        aspect-ratio: auto;
        border-radius: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #0b0d12;
      }}
      .stage {{
        position: relative;
        width: 100%;
        height: 100%;
      }}
      .wrap:fullscreen .stage {{
        width: auto;
        height: min(94vh, calc(96vw * {ah} / {aw}));
        aspect-ratio: {aw} / {ah};
      }}
      .stage img {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: contain;
        pointer-events: none;
      }}
      .after-layer {{
        position: absolute;
        inset: 0;
        clip-path: inset(0 0 0 50%);
      }}
      .line {{
        position: absolute;
        top: 0; bottom: 0; left: 50%;
        width: 2px;
        background: rgba(255,255,255,0.92);
        box-shadow: 0 0 6px rgba(0,0,0,0.85);
        pointer-events: none;
      }}
      .knob {{
        position: absolute;
        top: 50%; left: 50%;
        transform: translate(-50%, -50%);
        width: 30px; height: 30px;
        border-radius: 50%;
        background: rgba(15, 23, 42, 0.84);
        border: 2px solid #fff;
        color: #fff;
        display: flex; align-items: center; justify-content: center;
        font: 700 12px/1 sans-serif;
        pointer-events: none;
      }}
      .tag {{
        position: absolute;
        top: 7px;
        padding: 2px 7px;
        border-radius: 999px;
        font: 600 11px/1.2 -apple-system, BlinkMacSystemFont, sans-serif;
        color: #fff;
        background: rgba(0,0,0,0.58);
        pointer-events: none;
      }}
      .tag.l {{ left: 8px; }}
      .tag.r {{ right: 8px; }}
      .fs-btn {{
        position: absolute;
        right: 8px;
        bottom: 8px;
        z-index: 5;
        border: 1px solid rgba(255,255,255,0.35);
        background: rgba(15,23,42,0.72);
        color: #fff;
        border-radius: 6px;
        padding: 3px 7px;
        font: 600 11px/1.2 -apple-system, sans-serif;
        cursor: pointer;
      }}
      .fs-btn:hover {{ background: rgba(15,23,42,0.95); }}
      input[type=range] {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        opacity: 0;
        cursor: ew-resize;
        z-index: 3;
      }}
    </style>
    </head>
    <body>
      <div class="wrap" id="{safe_id}">
        <div class="stage">
          <img src="{b_uri}" alt="Input">
          <div class="after-layer"><img src="{a_uri}" alt="Output"></div>
          <div class="line"></div>
          <div class="knob">⇆</div>
          <span class="tag l">输入 Input</span>
          <span class="tag r">输出 Output</span>
          <input type="range" min="0" max="100" value="50" oninput="
            const v = this.value;
            const root = document.getElementById('{safe_id}');
            root.querySelector('.after-layer').style.clipPath = 'inset(0 0 0 ' + v + '%)';
            root.querySelector('.line').style.left = v + '%';
            root.querySelector('.knob').style.left = v + '%';
          ">
          <button class="fs-btn" title="全屏对比" onclick="
            const el = document.getElementById('{safe_id}');
            if (!document.fullscreenElement) el.requestFullscreen();
            else document.exitFullscreen();
          ">⤢ 全屏</button>
        </div>
      </div>
    </body>
    </html>
    """
    if hasattr(st, "iframe"):
        st.iframe(widget_html, width="stretch", height=img_h + 6)
    else:
        components.html(widget_html, height=img_h + 6)


def main() -> None:
    st.set_page_config(page_title="Skydive 效果对比", page_icon="🎞️", layout="wide")

    st.markdown(
        """
        <style>
          header[data-testid="stHeader"] { height: 2.2rem; background: transparent; }
          .block-container { padding-top: 2.8rem !important; padding-bottom: 1.5rem; max-width: 100%; }
          .row-id { font-size: 12px; font-weight: 700; opacity: 0.78; margin: 2px 0; }
          .col-hdr { font-size: 12px; font-weight: 600; text-align: center; opacity: 0.65; margin-bottom: 4px; }
          .prompt-box {
            font-size: 13px; line-height: 1.55; padding: 10px 12px; border-radius: 8px;
            background: rgba(127, 127, 127, 0.10); border: 1px solid rgba(127, 127, 127, 0.20);
          }
          hr { margin: 0.55rem 0 !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Compact top control bar
    c_title, c_mode, c_only, c_h, c_ref = st.columns(
        [2.0, 2.0, 1.2, 2.1, 0.8], vertical_alignment="center"
    )
    c_title.markdown("#### 🎞️ Skydive 修图对比")
    compare_mode = c_mode.radio(
        "对比模式",
        ["并排对比", "左右拉动对比"],
        index=1,
        horizontal=True,
        label_visibility="collapsed",
    )
    only_done = c_only.checkbox("仅显示已出图", value=True)
    img_h = c_h.select_slider("图片高度 (px)", [240, 320, 400, 500, 600], value=500)
    if c_ref.button("🔄 刷新", width="stretch"):
        st.cache_data.clear()
        st.rerun()

    st.markdown(
        f"""
        <style>
          div[data-testid="stFullScreenFrame"]:not(:has(button[aria-label="Close fullscreen"])) div[data-testid="stImage"] img {{
            max-height: {img_h}px !important;
            width: auto !important;
            max-width: 100% !important;
            object-fit: contain;
            margin: 0 auto;
            display: block;
            border-radius: 6px;
          }}
          div[data-testid="stFullScreenFrame"]:has(button[aria-label="Close fullscreen"]) div[data-testid="stImage"] img {{
            max-height: 92vh !important;
            max-width: 96vw !important;
            width: auto !important;
            height: auto !important;
            object-fit: contain;
            margin: 0 auto;
            display: block;
          }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    t1_pairs = load_json(ROOT / "Track1_Reference" / "pairs.json").get("pairs", [])
    t2_tasks = load_json(ROOT / "Track2_TextInstruction" / "instructions.json").get("tasks", [])

    t1_done = sum((OUTPUTS_DIR / "Track1_Reference" / f"{p['task_id']}.jpg").exists() for p in t1_pairs)
    t2_done = sum((OUTPUTS_DIR / "Track2_TextInstruction" / f"{t['task_id']}.jpg").exists() for t in t2_tasks)

    tab1, tab2 = st.tabs([
        f"Track 1 · 参考图调色 ({t1_done}/{len(t1_pairs)})",
        f"Track 2 · 文本指令调色 ({t2_done}/{len(t2_tasks)})",
    ])

    is_wipe = compare_mode == "左右拉动对比"

    # ---- Track 1 ----
    with tab1:
        rows = [
            p for p in t1_pairs
            if (not only_done) or (OUTPUTS_DIR / "Track1_Reference" / f"{p['task_id']}.jpg").exists()
        ]
        if not rows:
            st.info("暂无已出图结果。")
        elif is_wipe:
            h1, h2 = st.columns([1.0, 1.0], gap="small")
            h1.markdown("<div class='col-hdr'>参考图 Reference</div>", unsafe_allow_html=True)
            h2.markdown("<div class='col-hdr'>输入 Input ⇆ 输出 Output（左右拖动对比）</div>", unsafe_allow_html=True)
            for p in rows:
                tid = p["task_id"]
                out_rel = f"Outputs/Track1_Reference/{tid}.jpg"
                has_out = (ROOT / out_rel).exists()
                st.markdown(f"<div class='row-id'>{html.escape(tid)}</div>", unsafe_allow_html=True)
                c1, c2 = st.columns([1.0, 1.0], gap="small", vertical_alignment="center")
                im_ref = get_image(p["reference_file"])
                if im_ref is not None:
                    c1.image(im_ref, width="stretch")
                with c2:
                    if has_out:
                        render_wipe_box(p["content_file"], out_rel, img_h, uid=tid)
                    else:
                        st.caption("未出图")
                st.divider()
        else:
            h1, h2, h3 = st.columns(3, gap="small")
            h1.markdown("<div class='col-hdr'>参考图 Reference</div>", unsafe_allow_html=True)
            h2.markdown("<div class='col-hdr'>输入图 Input</div>", unsafe_allow_html=True)
            h3.markdown("<div class='col-hdr'>输出图 Output</div>", unsafe_allow_html=True)
            for p in rows:
                tid = p["task_id"]
                out_rel = f"Outputs/Track1_Reference/{tid}.jpg"
                has_out = (ROOT / out_rel).exists()
                st.markdown(f"<div class='row-id'>{html.escape(tid)}</div>", unsafe_allow_html=True)
                c1, c2, c3 = st.columns(3, gap="small", vertical_alignment="center")
                im_ref = get_image(p["reference_file"])
                im_in = get_image(p["content_file"])
                if im_ref is not None:
                    c1.image(im_ref, width="stretch")
                if im_in is not None:
                    c2.image(im_in, width="stretch")
                if has_out:
                    im_out = get_image(out_rel)
                    if im_out is not None:
                        c3.image(im_out, width="stretch")
                else:
                    c3.caption("未出图")
                st.divider()

    # ---- Track 2 ----
    with tab2:
        rows = [
            t for t in t2_tasks
            if (not only_done) or (OUTPUTS_DIR / "Track2_TextInstruction" / f"{t['task_id']}.jpg").exists()
        ]
        if not rows:
            st.info("暂无已出图结果。")
        elif is_wipe:
            h1, h2 = st.columns([1.0, 1.6], gap="small")
            h1.markdown("<div class='col-hdr'>指令 Instruction</div>", unsafe_allow_html=True)
            h2.markdown("<div class='col-hdr'>输入 Input ⇆ 输出 Output（左右拖动对比）</div>", unsafe_allow_html=True)
            for t in rows:
                tid = t["task_id"]
                out_rel = f"Outputs/Track2_TextInstruction/{tid}.jpg"
                has_out = (ROOT / out_rel).exists()
                c1, c2 = st.columns([1.0, 1.6], gap="small", vertical_alignment="center")
                c1.markdown(
                    f"<div class='row-id'>{html.escape(tid)}</div><div class='prompt-box'>{html.escape(t.get('prompt_zh', ''))}</div>",
                    unsafe_allow_html=True,
                )
                with c2:
                    if has_out:
                        render_wipe_box(t["content_file"], out_rel, img_h, uid=tid)
                    else:
                        st.caption("未出图")
                st.divider()
        else:
            h1, h2, h3 = st.columns([1.15, 1.4, 1.4], gap="small")
            h1.markdown("<div class='col-hdr'>指令 Instruction</div>", unsafe_allow_html=True)
            h2.markdown("<div class='col-hdr'>输入图 Input</div>", unsafe_allow_html=True)
            h3.markdown("<div class='col-hdr'>输出图 Output</div>", unsafe_allow_html=True)
            for t in rows:
                tid = t["task_id"]
                out_rel = f"Outputs/Track2_TextInstruction/{tid}.jpg"
                has_out = (ROOT / out_rel).exists()
                c1, c2, c3 = st.columns([1.15, 1.4, 1.4], gap="small", vertical_alignment="center")
                c1.markdown(
                    f"<div class='row-id'>{html.escape(tid)}</div><div class='prompt-box'>{html.escape(t.get('prompt_zh', ''))}</div>",
                    unsafe_allow_html=True,
                )
                im_in = get_image(t["content_file"])
                if im_in is not None:
                    c2.image(im_in, width="stretch")
                if has_out:
                    im_out = get_image(out_rel)
                    if im_out is not None:
                        c3.image(im_out, width="stretch")
                else:
                    c3.caption("未出图")
                st.divider()


if __name__ == "__main__":
    main()
