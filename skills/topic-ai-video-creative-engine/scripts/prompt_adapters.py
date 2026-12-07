#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多模型提示词方言适配器层 (Multi-Model Prompt Adapters v1.0)

职责:
将统一分镜中间表示 (UnifiedShotIR) 编译为不同 AI 生图模型、AI 视频模型以及剧本工程轨
可直接消费的生产级提示词，严格遵守各模型真实语法与禁忌，杜绝劣化词与工程参数污染。

支持的生图模型适配器 (Image Adapters):
- flux (FLUX.1 / FLUX.2): 密集光学与材质自然语言，严禁 `--ar` 等后缀 flag
- midjourney (Midjourney v7): 精简核心词 + `--ar --style raw --no --v 7`
- nano_banana (Gemini Image): 四段式蓝图 (Subject + Action + Context + Art Style) + 多图参考
- gpt_image (GPT-Image): 纯对话式空间逻辑描述

支持的视频模型适配器 (Video Adapters):
- seedance (Seedance 2.0 / 2.5): `@Image 1` 多模态锚点、双引号口型对白、`[0:00 - 0:05]` 时间轴
- minimax (MiniMax H3 / Hailuo 2.3): 原生 `[Push in]` / `[Tracking shot]` 括号运镜，清洗废词
- kling (Kling 3.0 / Turbo): 分离 `prompt` 与 `negative_prompt`，支持 `[Role]: "台词"`
- veo (Google Veo 3.0 / 3.1): 音画一体电话描述法，自动剥离 `then / next / after that`
- wan (Wan 2.1 / 2.2): 专业运镜术语 + ComfyUI 推荐参数 + 分离 `negative_prompt`
"""

import re
from typing import Any, Dict, List


# 现代模型普遍排斥的劣化废词（Buzzwords）与工程混音参数正则
_BUZZWORD_PATTERNS = [
    r"\b8k\b", r"\b4k master\b", r"\bmasterpiece\b", r"\bmasterwork\b",
    r"\bhyper-?detailed\b", r"\bhyper-?realistic\b", r"\bunreal engine 5\b",
    r"\bphotorealistic\b",
]
_ENGINEERING_NOISE_PATTERNS = [
    r"-?\d+\s*dB", r"A\d\s*轨道", r"侧链闪避", r"配乐\s*A\d",
]
_PARAM_TRANSLATIONS = {
    r"f/1\.[48]|f/2\.[08]|大光圈": "shallow depth of field with creamy bokeh",
    r"快门\s*1/\d+|shutter": "natural 180-degree motion blur",
    r"ISO\s*\d+|噪点": "subtle organic film grain",
}
_VEO_TEMPORAL_WORDS = [r"\bthen\b", r"\bnext\b", r"\bafter that\b", r"\bfinally\b"]

# MiniMax 括号运镜指令映射表
_MINIMAX_CAMERA_MAP = [
    (["push in", "push-in", "推镜头", "前推"], "[Push in]"),
    (["pull out", "pull-back", "拉远", "后拉"], "[Pull out]"),
    (["pan left", "左摇"], "[Pan left]"),
    (["pan right", "右摇"], "[Pan right]"),
    (["tilt up", "上仰", "仰拍"], "[Tilt up]"),
    (["tilt down", "下俯", "俯拍"], "[Tilt down]"),
    (["track", "follow", "跟拍", "滑轨"], "[Tracking shot]"),
    (["shake", "handheld", "手持", "震颤"], "[Shake]"),
    (["zoom in", "变焦推"], "[Zoom in]"),
    (["static", "locked", "固定"], "[Static shot]"),
]


def sanitize_visual_text(text: str) -> str:
    """清洗视觉文本中的劣化废词、工程混音参数，并将工程光学词转为物理画面感"""
    if not text:
        return ""
    cleaned = text
    for pat, repl in _PARAM_TRANSLATIONS.items():
        cleaned = re.sub(pat, repl, cleaned, flags=re.IGNORECASE)
    for pat in _BUZZWORD_PATTERNS + _ENGINEERING_NOISE_PATTERNS:
        cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE)
    # 折叠多余空格与标点
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    cleaned = re.sub(r",\s*,+", ",", cleaned)
    return cleaned.strip(" ,.;")


def _extract_minimax_bracket_cmd(camera_movement: str) -> str:
    """将通用运镜描述映射为 MiniMax H3 / Hailuo 原生括号运镜指令"""
    low = camera_movement.lower()
    for keywords, cmd in _MINIMAX_CAMERA_MAP:
        if any(kw in low for kw in keywords):
            return cmd
    return "[Tracking shot]" if "motion" in low or "move" in low else "[Static shot]"


def _strip_mj_flags(text: str) -> str:
    """彻底剥离 `--ar`、`--v`、`--style` 等 Midjourney 后缀参数并清理残留多余标点与空格"""
    stripped = re.sub(r"--[a-zA-Z0-9_-]+(?:\s+[^\s,.;-]+)?", "", text)
    stripped = re.sub(r",\s*,+", ",", stripped)
    stripped = re.sub(r"\s{2,}", " ", stripped)
    stripped = re.sub(r"\s+([,.;])", r"\1", stripped)
    return stripped.strip(" ,")


def _normalize_camera_motion_en(camera_movement: str) -> str:
    """从含中文混排的运镜描述中抽取或映射纯英文电影运镜术语，提升国外模型语义对齐度"""
    if not camera_movement:
        return "smooth cinematic tracking shot"
    # 如果本身不含中文字符，直接返回
    if not re.search(r"[\u4e00-\u9fff]", camera_movement):
        return camera_movement
    # 提取括号内或英文专业术语短语
    en_phrases = re.findall(r"[A-Za-z][A-Za-z0-9\s/-]{2,}", camera_movement)
    clean_en = [p.strip() for p in en_phrases if len(p.strip()) >= 3]
    if clean_en:
        return ", ".join(clean_en)
    # 无英文短语时按关键字映射
    low = camera_movement.lower()
    for keywords, cmd in _MINIMAX_CAMERA_MAP:
        if any(kw in low for kw in keywords):
            return cmd.strip("[]").lower()
    return "dynamic cinematic camera movement"


def _shorten_for_midjourney(text: str, max_words: int = 55) -> str:
    """精简描述词数以保持 Midjourney v7 前排核心 token 权重"""
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).rstrip(",.")


def compile_image_prompt(ir: Dict[str, Any], model: str = "flux") -> Dict[str, Any]:
    """
    将 UnifiedShotIR 编译为指定生图模型的标准 Payload。
    支持: flux, midjourney, nano_banana, gpt_image
    """
    m = model.lower().strip()
    shot_size = sanitize_visual_text(ir.get("shot_size", "medium shot"))
    angle = sanitize_visual_text(ir.get("camera_angle", "eye-level"))
    subject = sanitize_visual_text(ir.get("subject", ""))
    action = sanitize_visual_text(ir.get("action", ""))
    env = sanitize_visual_text(ir.get("environment", ""))
    lighting = sanitize_visual_text(ir.get("lighting", ""))
    optics = sanitize_visual_text(ir.get("optics", ""))
    medium = sanitize_visual_text(ir.get("medium", ""))
    neg = sanitize_visual_text(ir.get("negative_constraints", ""))
    ar = ir.get("aspect_ratio", "16:9")
    refs: List[str] = ir.get("reference_assets", [])

    if "midjourney" in m or m == "mj":
        core = _shorten_for_midjourney(
            f"{shot_size}, {angle}, {subject}, {action}, {env}, {lighting}, {optics}, {medium}"
        )
        no_clause = f" --no {neg}" if neg else ""
        prompt = f"{core} --ar {ar} --style raw{no_clause} --v 7"
        return {"model": "midjourney_v7", "prompt": prompt, "api_params": {"aspect_ratio": ar}}

    if "nano" in m or "gemini" in m:
        ref_note = f" Using character/style reference from {', '.join(refs)}." if refs else ""
        prompt = (
            f"Subject: {subject}.{ref_note} "
            f"Action: {action}. "
            f"Context: {shot_size}, {angle}, set in {env} with {lighting}. "
            f"Art Style: {medium}, {optics}."
        )
        return {
            "model": "nano_banana",
            "prompt": _strip_mj_flags(prompt),
            "api_params": {"aspect_ratio": ar, "reference_images": refs},
        }

    if "gpt" in m:
        prompt = (
            f"Create a {ar} {medium} image framed as a {shot_size} from {angle} angle. "
            f"Focus on {subject} while {action}. "
            f"The environment is {env}, illuminated by {lighting}, captured with {optics}."
        )
        return {"model": "gpt_image", "prompt": _strip_mj_flags(prompt), "api_params": {"aspect_ratio": ar}}

    # 默认: Flux (FLUX.1 / FLUX.2) —— 严禁 `--ar`，使用密集物理与光学自然语言
    prompt = _strip_mj_flags(
        f"{shot_size}, {angle}. {subject}, {action}. Set in {env}. "
        f"Lighting: {lighting}. Camera & Optics: {optics}. Medium: {medium}."
    )
    return {
        "model": "flux",
        "prompt": prompt,
        "negative_prompt": neg,
        "api_params": {"aspect_ratio": ar},
    }


def compile_video_prompt(ir: Dict[str, Any], model: str = "seedance") -> Dict[str, Any]:
    """
    将 UnifiedShotIR 编译为指定视频模型的生产级 Payload。
    支持: seedance (2.0/2.5), minimax (H3/Hailuo), kling (3.0), veo (3.0/3.1), wan (2.1/2.2)
    """
    m = model.lower().strip()
    shot_size = sanitize_visual_text(ir.get("shot_size", "medium shot"))
    angle = sanitize_visual_text(ir.get("camera_angle", "eye-level"))
    raw_move = sanitize_visual_text(ir.get("camera_movement", "smooth tracking"))
    move = _normalize_camera_motion_en(raw_move)
    subject = sanitize_visual_text(ir.get("subject", ""))
    action = sanitize_visual_text(ir.get("action", ""))
    env = sanitize_visual_text(ir.get("environment", ""))
    lighting = sanitize_visual_text(ir.get("lighting", ""))
    optics = sanitize_visual_text(ir.get("optics", ""))
    medium = sanitize_visual_text(ir.get("medium", ""))
    neg = sanitize_visual_text(ir.get("negative_constraints", ""))
    ar = ir.get("aspect_ratio", "16:9")
    dur = int(ir.get("duration_sec", 5))
    dialogue = (ir.get("dialogue") or "").strip()
    ambient = sanitize_visual_text(ir.get("ambient_audio", ""))
    refs: List[str] = ir.get("reference_assets", [])

    # 1. ByteDance Seedance 2.0 / 2.5
    if "seedance" in m:
        img_ref = next((r for r in refs if "@Image" in r), "")
        # 若使用 @Image 参考图，避免文字冗余描写外貌以免 token 冲突
        subj_phrase = f"Refer to the character in {img_ref}" if img_ref else subject
        timeline = f"[0:00 - 0:0{min(dur, 9)}] " if dur <= 9 else f"[0:00 - 0:{dur:02d}] "
        dial_phrase = f' The character speaks clearly, saying "{dialogue}".' if dialogue else ""
        audio_phrase = f" Audio: {ambient}." if ambient else ""
        prompt = (
            f"{timeline}{subj_phrase}. {shot_size}, {angle}, {move}. "
            f"{action} inside {env}.{dial_phrase}{audio_phrase} "
            f"{lighting}, {optics}, {medium}."
        )
        return {
            "model": "seedance_2.5",
            "prompt": _strip_mj_flags(prompt),
            "api_params": {"duration_sec": dur, "aspect_ratio": ar, "references": refs},
        }

    # 2. MiniMax H3 (Hailuo 3.0) / Hailuo 2.3
    if "minimax" in m or "hailuo" in m or "h3" in m:
        bracket_cmd = _extract_minimax_bracket_cmd(raw_move)
        dial_phrase = f' Character says "{dialogue}".' if dialogue else ""
        prompt = (
            f"{subject}, {action} in {env} {bracket_cmd}. "
            f"{shot_size}, {lighting}, {medium}, realistic physical weight and natural micro-expressions."
            f"{dial_phrase}"
        )
        return {
            "model": "minimax_h3",
            "prompt": _strip_mj_flags(prompt),
            "api_params": {"duration_sec": min(dur, 15), "aspect_ratio": ar, "references": refs},
        }

    # 3. Kling 3.0 / Turbo
    if "kling" in m:
        dial_phrase = f' [Lead]: "{dialogue}"' if dialogue else ""
        prompt = (
            f"{shot_size}, {angle}, {move}. {subject}, {action}. "
            f"{env}, {lighting}, {optics}, {medium}, realistic cloth and contact physics.{dial_phrase}"
        )
        return {
            "model": "kling_3.0",
            "prompt": _strip_mj_flags(prompt),
            "negative_prompt": neg,
            "api_params": {"duration_sec": min(dur, 10), "aspect_ratio": ar},
        }

    # 4. Google Veo 3.0 / 3.1 (严禁 then / next，采用电话描述法自然融入声音)
    if "veo" in m:
        veo_action = action
        for pat in _VEO_TEMPORAL_WORDS:
            veo_action = re.sub(pat, "while", veo_action, flags=re.IGNORECASE)
        dial_phrase = f' We hear the character say, "{dialogue}".' if dialogue else ""
        if ambient:
            audio_phrase = f" {ambient.capitalize()}." if any(w in ambient.lower() for w in ["sound", "ambien", "audio"]) else f" Ambient sound of {ambient}."
        else:
            audio_phrase = ""
        prompt = (
            f"A {shot_size} from {angle} angle, camera performing {move}. "
            f"{subject} is in {env}, {veo_action}. "
            f"Illuminated by {lighting}, filmed with {optics} in {medium}.{dial_phrase}{audio_phrase}"
        )
        return {
            "model": "veo_3.1",
            "prompt": _strip_mj_flags(prompt),
            "api_params": {"duration_sec": min(dur, 8), "aspect_ratio": ar},
        }

    # 5. Wan 2.1 / 2.2 (开源生态与 ComfyUI 管线)
    prompt = (
        f"{shot_size}, {angle}, {move}. {subject}, {action}, {env}. "
        f"{lighting}, {optics}, {medium}."
    )
    return {
        "model": "wan_2.2",
        "prompt": _strip_mj_flags(prompt),
        "negative_prompt": neg,
        "api_params": {"steps": 25, "cfg": 7.5, "aspect_ratio": ar, "recommended_pipeline": "FLUX_to_Wan_I2V"},
    }


def compile_script_payload(ir: Dict[str, Any]) -> Dict[str, Any]:
    """分离输出供后期剪辑/混音脚本 (`audio_stem_mixer.py`) 使用的工程元数据，绝不污染模型提示词"""
    return {
        "shot_id": ir.get("shot_id", "SHOT_01"),
        "duration_sec": ir.get("duration_sec", 5),
        "director_style": ir.get("director_style", ""),
        "dialogue": ir.get("dialogue", ""),
        "subtitle_fx": ir.get("subtitle_fx", ""),
        "audio_mix_notes": ir.get("audio_mix_notes", "BGM 自动侧链闪避 -10dB，人声响度保持 -14 LUFS"),
    }


def run_adapter_tests() -> bool:
    """运行多模型适配器物理单元测试"""
    sample_ir = {
        "shot_id": "TEST_01",
        "shot_size": "medium close-up",
        "camera_angle": "eye-level",
        "camera_movement": "slow push-in",
        "subject": "a small girl in a yellow raincoat",
        "action": "tilting her head and blinking curiously, then smiling",
        "environment": "sunlit rainy garden with shallow puddles",
        "lighting": "soft morning diffused sunlight, 8k, masterpiece",
        "medium": "hand-drawn 2D watercolor animation",
        "optics": "85mm prime lens, f/1.4",
        "aspect_ratio": "16:9",
        "fps": "24fps",
        "negative_constraints": "3D CGI render, plastic skin",
        "duration_sec": 5,
        "dialogue": "Look at the frog!",
        "ambient_audio": "gentle rain patter on leaves",
        "reference_assets": ["@Image 1"],
        "audio_mix_notes": "A3 轨道侧链闪避 -10dB",
    }

    # 1. 验证 Flux 剥离了 --ar 且无 8k/masterpiece/dB 污染
    flux_res = compile_image_prompt(sample_ir, "flux")
    assert "--ar" not in flux_res["prompt"] and "8k" not in flux_res["prompt"].lower()
    assert "-10db" not in flux_res["prompt"].lower() and "bokeh" in flux_res["prompt"]

    # 2. 验证 Midjourney 包含 --ar 和 --no 且词数受控
    mj_res = compile_image_prompt(sample_ir, "midjourney")
    assert "--ar 16:9" in mj_res["prompt"] and "--no 3D CGI render, plastic skin" in mj_res["prompt"]

    # 3. 验证 Seedance 使用 @Image 1 并包裹双引号对白
    sd_res = compile_video_prompt(sample_ir, "seedance")
    assert "@Image 1" in sd_res["prompt"] and '"Look at the frog!"' in sd_res["prompt"]

    # 4. 验证 MiniMax H3 使用原生 [Push in] 且无 8k/masterpiece
    mm_res = compile_video_prompt(sample_ir, "minimax_h3")
    assert "[Push in]" in mm_res["prompt"] and "8k" not in mm_res["prompt"].lower()

    # 5. 验证 Kling 保留了独立 negative_prompt 且无 4k master
    kl_res = compile_video_prompt(sample_ir, "kling")
    assert "negative_prompt" in kl_res and "3D CGI render" in kl_res["negative_prompt"]
    assert "4k master" not in kl_res["prompt"].lower()

    # 6. 验证 Veo 剔除了 then
    veo_res = compile_video_prompt(sample_ir, "veo")
    assert " then " not in f" {veo_res['prompt'].lower()} "

    # 7. 验证 Wan 输出推荐参数
    wan_res = compile_video_prompt(sample_ir, "wan")
    assert wan_res["api_params"]["steps"] == 25 and "negative_prompt" in wan_res

    print("✅ [prompt_adapters] 全部 7 项生图/视频模型方言适配器单元测试通过！")
    return True


if __name__ == "__main__":
    run_adapter_tests()
