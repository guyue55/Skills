#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多模型提示词方言适配器层 v2.0 (2026 Official Standards Alignment)

职责:
将统一分镜中间表示 (UnifiedShotIR) 编译为严格对齐 2026 官方指南与社区基准的
AI 生图提示词、AI 视频提示词（含单镜与多镜时间戳）以及独立后期工程轨。

生图模型 (Image Adapters):
- flux (FLUX.1 / FLUX.2): 自然语言完整句，严禁 `--ar`，附官方推荐 cfg 3.5-5.0 / steps 28-30
- midjourney (Midjourney v7): 精简核心词 + `--ar --style raw --no --v 7` (可选 `--exp`)
- nano_banana (Gemini Image): 对话式四段蓝图 + 多图参考
- gpt_image (GPT-Image): 纯对话式空间逻辑描述

视频模型 (Video Adapters):
- seedance (Seedance 2.0 / 2.5): `Subject 1` 资产锚定、`{"..."}` 对白、`Shot N:`、`No background music.`
- minimax (MiniMax H3 / Hailuo 3.0): 全模态 `References -> Scene -> Timeline -> Camera -> Audio/Constraints`
- kling (Kling 3.0): 原生多镜 `compile_multi_shot` (≤6镜)、`voice_style` 音色、独立 `negative_prompt`
- veo (Google Veo 3.1): 五段式 + `Audio:`/`SFX:` + 时间戳 `[00:00-00:02]` + `flf2v` 首尾帧模式
- wan (Alibaba Wan 2.2): 静音视觉模型、T2V/I2V 差分描述、`cfg=3.5`、`16`倍数分辨率、`4n+1` 帧数
"""

import re
from typing import Any, Dict, List

# 2026-12 交叉核验官方单次生成最长时长上限 (秒)
MODEL_MAX_DURATION_SEC: Dict[str, int] = {
    "seedance_2.0": 15,
    "seedance_2.5": 30,
    "seedance_2.6": 30,  # FORCE 发布会保守基准 4–30s（部分渠道宣称 45s，请以控制台实显为准）
    "kling_3.0": 15,
    "kling_4.5": 45,     # 2026-12-14 发布 Preview，3–45s
    "minimax_h3": 15,    # 4–15s（MiniMax H4 截至 2026-12 尚未发布）
    "veo_3.1": 8,        # 4/6/8s
    "veo_4": 30,         # 2026-04 发布，10–30s
    "wan_2.2": 8,        # 本地开源静音，5–8s
    "wan_2.7": 15,       # 云端 API，2026-04 发布，2–15s
}


def estimate_optimal_duration(ir: Dict[str, Any]) -> int:
    """
    智能评估单镜最佳时长（当用户未显式指定 duration_sec 时自动调用）：
    - 若存在 timeline_beats，优先取末拍 end 秒数
    - 若存在对白，按语速估算（中文≈4字/s，英文≈2.5词/s）+ 1s 气口余量
    - 无对白单动作默认采用更利落防拖沓的 4–5s，复杂多动作 6–8s
    """
    raw_beats = ir.get("timeline_beats")
    if isinstance(raw_beats, list):
        ends = [
            _safe_int(b.get("end"), 0, 0, 45)
            for b in raw_beats if isinstance(b, dict)
        ]
        if ends and max(ends) > 0:
            return max(3, max(ends))

    dialogue = (ir.get("dialogue") or "").strip()
    action = str(ir.get("action") or "")
    # 估算对白所需秒数
    cn_chars = len(re.findall(r"[\u4e00-\u9fff]", dialogue))
    en_words = len(re.findall(r"[A-Za-z]+", dialogue))
    dial_sec = (cn_chars / 4.0) + (en_words / 2.5) + (1.0 if dialogue else 0.0)

    # 动作复杂度估算（利落短镜基准 4s）
    act_words = len(action.split())
    act_sec = 4 if act_words <= 10 else (5 if act_words <= 22 else 6)
    return max(3, min(30, int(round(max(act_sec, dial_sec)))))


def _pacing_clause(pacing: str = "snappy") -> str:
    """返回节奏控制指令（默认 snappy 利落紧凑；fast/snappy 明确禁用慢动作防 AI 凑时长拖沓）"""
    p = (pacing or "snappy").lower().strip()
    if p == "fast":
        return "Fast real-time pacing, no slow motion, no bullet time, rapid consecutive exchanges, sharp momentum, crisp impact cuts."
    if p == "calm":
        return "Gentle calm pacing, unhurried natural breathing rhythm."
    return "Crisp real-time pacing, no slow motion, brisk responsive motion, no sluggish drag."


# 2026-12 主流视频模型审核严格度分级（soft-warning only，绝不硬拦或删改用户原意）
MODEL_MODERATION_TIER: Dict[str, str] = {
    "seedance_2.0": "strict",    # 多层输入/输出/音频版权与人脸分类器极严
    "seedance_2.5": "strict",
    "seedance_2.6": "strict",
    "veo_3.1": "strict",         # 企业级最严（personGeneration / 儿童 / 公众人物 / 暴力）
    "veo_4": "strict",
    "kling_3.0": "moderate",     # 对风格化动作较宽容，主要卡强 IP / 重度血腥
    "kling_4.5": "moderate",
    "minimax_h3": "moderate",    # 物理冲突容忍度较高，卡 1026/1027 输入输出敏感
    "wan_2.7": "moderate",       # 云端托管 API 合规层
    "wan_2.2": "none",           # 本地开源权重无云端审查，跳过版权/商标噪音
}

# 严格档专属：商业院线商标与高辨识度科幻兵器组合（替换后画质等价、零损失）
_STRICT_TRADEMARK_PATTERNS = [
    (r"\b(imax|dolby(?:\s+vision|\s+atmos)?|panavision|red\s+v-raptor)\b", "商业院线/硬件商标词易触发版权审核或被平台忽略 → 可改用: large-format 70mm, ultra-wide cinematic framing, massive scale"),
    (r"\b(plasma\s+(?:greatsword|sword|blade)|obsidian\s+(?:armor|battle\s+armor))\b", "高辨识度科幻兵器/战甲组合易撞车 IP（实测触发 Seedance 2.5 输出版权拦截）→ 可改用: forged steel greatsword glowing with pale cyan forge-light / dark bronze plate armor"),
]
# 严格 + 中等档：强版权 IP 作品与角色名（中英文）
_STRONG_IP_PATTERNS = [
    (r"\b(marvel|avengers|iron\s*man|spider-?man|batman|superman|star\s*wars|lightsaber|jedi|darth\s*vader|harry\s*potter|hogwarts|lord\s+of\s+the\s+rings|balrog|disney|pixar|ghibli|miyazaki|naruto|one\s*piece|dragon\s*ball|genshin|transformers|gundam|godzilla)\b", "强版权 IP/角色/作品名易触发版权拦截 → 请改用原创外形、材质、年代与光影描述"),
    (r"(漫威|复仇者联盟|钢铁侠|蜘蛛侠|蝙蝠侠|超人|星球大战|光剑|黑武士|哈利波特|指环王|迪士尼|皮克斯|吉卜力|宫崎骏|火影忍者|海贼王|七龙珠|原神|变形金刚|高达|奥特曼|哥斯拉)", "强版权中文 IP/角色/作品名易触发版权拦截 → 请改用原创外形、材质、年代与光影描述"),
]
# 严格 + 中等档：重度血腥与成人安全红线词（中英文）
_SAFETY_MODERATION_PATTERNS = [
    (r"\b(gore|gory|decapitat\w*|dismember\w*|behead\w*|blood\s+splatter|mutilat\w*|entrails|torture)\b", "重度血腥/肢解词汇易触发平台暴力拦截 → 可改用: sparks, shockwave, shattering debris, crimson ink-like accents"),
    (r"\b(nsfw|nude|nudity|explicit\s+sex|erotic|porn\w*)\b", "成人/裸露敏感词易触发平台安全拦截 → 请移除或改为合规服饰与光影描述"),
    (r"(斩首|断肢|肢解|开膛破肚|血肉横飞|酷刑|虐杀|裸体|全裸|色情|露点)", "重度血腥/裸露敏感词易触发平台安全拦截 → 可改用火花/水墨/尘土冲击等电影化表达或合规服饰描述"),
]


def check_moderation_risks(
    prompt_text: str,
    duration_sec: int = 0,
    beats: List[Dict[str, Any]] | None = None,
    pacing: str = "snappy",
    has_continuity_lock: bool = False,
    model_key: str = "",
) -> List[str]:
    """
    按模型审核严格度分级的软预警体检（绝不硬阻断或删改用户原意）：
    - none (wan_2.2 本地开源): 跳过全部云端版权/商标/安全词预警，仅保留节奏与一致性提醒；
    - moderate (kling/minimax/wan_2.7): 仅预警强 IP 与重度血腥/成人词；
    - strict (seedance/veo/未指定): 完整预警商标 + 高危组合 + 强 IP + 血腥/成人词，并附等价电影化替代词。
    """
    warnings: List[str] = []
    text = prompt_text or ""
    tier = MODEL_MODERATION_TIER.get(model_key, "strict")

    if tier != "none":
        active_patterns = _STRONG_IP_PATTERNS + _SAFETY_MODERATION_PATTERNS
        if tier == "strict":
            active_patterns = _STRICT_TRADEMARK_PATTERNS + active_patterns
        for pat, msg in active_patterns:
            m = re.search(pat, text, flags=re.IGNORECASE)
            if m:
                warnings.append(f"[风控预警·{tier}] 命中 '{m.group(0)}'：{msg}")
        if model_key.startswith("seedance") and warnings:
            warnings.append("[排障提示] 若 Seedance 仍返回 OutputVideoSensitiveContentDetected，请留存 Request ID，尝试关闭 generate_audio=False 或改投 kling_4.5 / minimax_h3。")
        elif model_key.startswith("veo") and re.search(r"\b(child|kid|toddler|baby|minor|celebrity)\b", text, flags=re.IGNORECASE):
            warnings.append("[参数提示·Veo] 画面含儿童/人物，请核对 Vertex AI 的 personGeneration 设置（默认 allow_adult，儿童需项目白名单）。")

    p = (pacing or "snappy").lower().strip()
    if p == "fast" and duration_sec >= 8:
        beat_list = [b for b in (beats or []) if isinstance(b, dict)]
        if not beat_list:
            warnings.append(
                f"[节奏预警] 你选择了 fast 快节奏且时长 {duration_sec}s，但未拆分 timeline_beats；AI 极易自动补慢动作凑时长。建议每 1.5–2s 写 1 个明确动作/交锋节拍。"
            )
        elif duration_sec / len(beat_list) > 2.2:
            warnings.append(
                f"[节奏预警] 当前 {duration_sec}s 仅有 {len(beat_list)} 个节拍（平均 {duration_sec / len(beat_list):.1f}s/拍），fast 打斗建议加密到 ≥{max(4, int(round(duration_sec / 1.8)))} 拍（每拍 1–2s 一次攻防碰撞）。"
            )

    if not has_continuity_lock and re.search(r"\b(whip[- ]?pan|rapid\s+orbit|360[- ]?degree|fast\s+pan)\b", text, flags=re.IGNORECASE):
        warnings.append(
            "[一致性预警] 检测到剧烈甩镜/环绕且未设置 continuity_lock；AI 易在转镜时丢弃并重绘背景柱子/建筑。建议补充 continuity_lock（固定建筑结构与地标位置），或改用场景参考图/首帧锚定（I2V/R2V）分镜拼接。"
        )
    return warnings


def _auto_scaffold_fast_beats(duration_sec: int, action: str) -> List[Dict[str, Any]]:
    """当用户仅给出快节奏一句话需求且未拆节拍时，自动按 ~2s 一拍生成动作推进骨架（区分远程/空战与近战）"""
    is_ranged_aerial = bool(re.search(r"\b(beam|blast|repulsor|laser|missile|rocket|shoot|firing|fire|ranged|hover|aerial|fly|flying)\b", action or "", flags=re.IGNORECASE))
    if is_ranged_aerial:
        phases = [
            f"high-speed aerial launch and opening ranged salvo: {action}",
            "agile mid-air strafing arc firing rapid palm energy beams while dodging sweeping attacks",
            "tight barrel-roll evasion around incoming hurled debris with continuous wrist-cannon suppressive fire",
            "elevated hover lock-on unleashing twin concentrated energy blasts driving sparks and smoke",
            "acrobatic drop-dive flank maneuver weaving past massive limbs at blinding speed",
            "decisive full-power ranged beam barrage erupting into a towering shockwave and crisp hold",
        ]
    else:
        phases = [
            f"explosive launch and initial engagement: {action}" if action else "explosive launch and initial high-speed clash",
            "rapid consecutive exchange with sharp dodges, strikes, and flying sparks",
            "high-momentum counter-maneuver breaking the opponent's guard",
            "heavy escalating impact shaking surrounding dust and debris",
            "dynamic aerial or lateral reposition with immediate follow-up strike",
            "decisive finishing clash driving an explosive shockwave into a sharp hold",
        ]
    step = 2
    beats: List[Dict[str, Any]] = []
    t = 0
    idx = 0
    while t < duration_sec:
        end = min(duration_sec, t + step)
        if duration_sec - end == 1:  # 避免末尾出现孤立 1s 碎拍
            end = duration_sec
        phase = phases[-1] if end == duration_sec else phases[min(idx, len(phases) - 2)]
        beats.append({"start": t, "end": end, "action": phase})
        t = end
        idx += 1
    return beats


def _continuity_clause(ir: Dict[str, Any]) -> str:
    """将可选连贯性字段（尾帧接力、180°轴线站位、视线匹配、光影色温锁）编译为可执行英文指令"""
    parts: List[str] = []
    if ir.get("chain_from_prev"):
        parts.append("Continuing seamlessly from the previous frame.")
    sp = (ir.get("screen_position") or "").strip().lower()
    if sp in ("left", "right", "center"):
        parts.append(f"Positioned strictly on screen-{sp}; camera stays on the same side of the 180-degree axis.")
    elif sp:
        parts.append(sanitize_visual_text(sp) + ".")
    el = (ir.get("eyeline") or "").strip().lower()
    if el in ("left", "right"):
        parts.append(f"Gaze fixed 10 degrees off-camera toward screen-{el}.")
    elif el == "camera":
        parts.append("Maintains steady eye contact with the camera lens.")
    elif el:
        parts.append(f"Eyeline: {sanitize_visual_text(el)}.")
    clock = sanitize_visual_text(ir.get("continuity_lock") or "")
    if clock:
        parts.append(f"Continuity lock: {clock}.")
    return " ".join(parts)


def _apply_duration_limit(requested_dur: int, model_key: str, auto_estimated: bool = False) -> Dict[str, Any]:
    """按官方上限钳制单次时长，并返回是否超限及用户可读提醒"""
    cap = MODEL_MAX_DURATION_SEC.get(model_key, 15)
    effective = max(1, min(requested_dur, cap))
    warning = (
        f"你要求的 {requested_dur}s 超过 {model_key} 单次上限 {cap}s，已按 {cap}s 配置（建议拆成多镜拼接，或改用 Kling 4.5 最高 45s）。"
        if requested_dur > cap else ""
    )
    return {
        "duration_sec": effective,
        "requested_duration_sec": requested_dur,
        "max_duration_sec": cap,
        "duration_auto_estimated": auto_estimated,
        "duration_warning": warning,
    }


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

_MINIMAX_CAMERA_MAP = [
    (["push in", "push-in", "推镜头", "前推"], "smooth push-in"),
    (["pull out", "pull-back", "拉远", "后拉"], "smooth dolly pull-out"),
    (["pan left", "左摇"], "pan left"),
    (["pan right", "右摇"], "pan right"),
    (["tilt up", "上仰", "仰拍"], "tilt up"),
    (["tilt down", "下俯", "俯拍"], "tilt down"),
    (["track", "follow", "跟拍", "滑轨"], "steady tracking shot"),
    (["shake", "handheld", "手持", "震颤"], "locked eye-level frame with subtle handheld micro-movement"),
    (["zoom in", "变焦推"], "crisp zoom in"),
    (["static", "locked", "固定"], "static locked-off frame"),
]


def _safe_int(val: Any, default: int, lo: int, hi: int) -> int:
    """安全转换整数并钳制在合法区间（排除 bool）"""
    if isinstance(val, bool) or val is None:
        return default
    try:
        return max(lo, min(hi, int(round(float(val)))))
    except (TypeError, ValueError):
        return default


def _format_mmss(seconds: int) -> str:
    """将秒数格式化为合法 MM:SS（如 65 -> 01:05）"""
    s = max(0, seconds)
    return f"{s // 60:02d}:{s % 60:02d}"


def _escape_dialogue(text: str) -> str:
    """清理台词内未转义的双引号，避免破坏对白语法"""
    return (text or "").strip().replace('"', "'")


def sanitize_visual_text(text: str) -> str:
    """清洗视觉文本中的劣化废词、工程混音参数，并将工程光学词转为画面物理描述"""
    if not text:
        return ""
    cleaned = str(text)
    for pat, repl in _PARAM_TRANSLATIONS.items():
        cleaned = re.sub(pat, repl, cleaned, flags=re.IGNORECASE)
    for pat in _BUZZWORD_PATTERNS + _ENGINEERING_NOISE_PATTERNS:
        cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE)
    # 合并因多个同义词命中导致的相邻重复短语
    for repl in _PARAM_TRANSLATIONS.values():
        cleaned = re.sub(rf"({re.escape(repl)})(\s*,?\s*\1)+", r"\1", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    cleaned = re.sub(r",\s*,+", ",", cleaned)
    return cleaned.strip(" ,.;")


def _strip_mj_flags(text: str) -> str:
    """剥离独立 `--ar`/`--v`/`--style`/`--exp`/`--no` 参数并清理残留标点（不误删 well--known）"""
    # 先移除 `--no ...` 直到下一个 `--` 参数或句末
    stripped = re.sub(r"(?:^|\s)--no\b[^-]*", " ", text)
    # 再移除其余独立 `--flag [value]`（前置必须是空白或行首）
    stripped = re.sub(r"(?:^|\s)--[a-zA-Z0-9_-]+(?:\s+[^\s,.;-]+)?", " ", stripped)
    stripped = re.sub(r",\s*,+", ",", stripped)
    stripped = re.sub(r"\s{2,}", " ", stripped)
    stripped = re.sub(r"\s+([,.;])", r"\1", stripped)
    stripped = re.sub(r":\s*,", ":", stripped)
    return stripped.strip(" ,")


def _normalize_camera_motion_en(camera_movement: str) -> str:
    """从含中文混排的运镜描述中抽取或映射纯英文电影运镜术语"""
    if not camera_movement:
        return "steady cinematic tracking shot"
    if not re.search(r"[\u4e00-\u9fff]", camera_movement):
        return camera_movement
    en_phrases = re.findall(r"[A-Za-z][A-Za-z0-9\s/-]{2,}", camera_movement)
    clean_en = [p.strip() for p in en_phrases if len(p.strip()) >= 3]
    if clean_en:
        return ", ".join(clean_en)
    low = camera_movement.lower()
    for keywords, desc in _MINIMAX_CAMERA_MAP:
        if any(kw in low for kw in keywords):
            return desc
    return "dynamic cinematic camera movement"


def _shorten_for_midjourney(text: str, max_words: int = 75) -> str:
    """按完整短语边界精简词数，杜绝半截句子（如 'across the'）"""
    if len(text.split()) <= max_words:
        return text
    segments = [s.strip() for s in text.split(",") if s.strip()]
    kept: List[str] = []
    word_count = 0
    for seg in segments:
        seg_words = len(seg.split())
        if word_count + seg_words > max_words and kept:
            break
        kept.append(seg)
        word_count += seg_words
    return ", ".join(kept)


def _music_clause(music_policy: str, label: str = "no_music") -> str:
    """按音乐策略输出官方推荐的显式约束语（未知值安全回退至无配乐）"""
    p = (music_policy or "none").lower().strip()
    if p == "ambient_only":
        return "Ambient atmosphere only, no musical score."
    if p == "cinematic_score":
        return "Subtle cinematic underscore matching the emotional arc."
    return "Non-diegetic music: N/A." if label == "minimax" else "No background music."


def _wan_safe_resolution(ar: str) -> str:
    """返回符合 Alibaba Wan 2.2 的 16 倍数安全分辨率"""
    return "704x1280" if ar == "9:16" else ("960x960" if ar == "1:1" else "1280x704")


def _wan_safe_frames(duration_sec: int, fps: int = 16) -> int:
    """按 Wan 2.2 的 4n+1 规则计算合法帧数 (如 49, 81)"""
    raw = max(17, min(duration_sec * fps, 129))
    n = max(4, round((raw - 1) / 4))
    return 4 * n + 1


def compile_image_prompt(ir: Dict[str, Any], model: str = "flux") -> Dict[str, Any]:
    """将 UnifiedShotIR 编译为指定生图模型的标准 Payload (FLUX / Midjourney v7 / Nano Banana / GPT-Image)"""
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
    ar = ir.get("aspect_ratio", "16:9") or "16:9"
    raw_refs = ir.get("reference_assets")
    refs: List[str] = [str(r) for r in raw_refs if r] if isinstance(raw_refs, list) else []

    if "midjourney" in m or m == "mj" or m.startswith(("mj_", "mj-")):
        # V8.2 为「字面执行者」，需显式写全镜头角度、光线、媒介（避免过于平淡）；V7 保持短句兼容
        mj_ver = "7" if re.search(r"(?:^|[_\-\s])v?7(?:$|[_\-\s\.])", m) else "8.2"
        if mj_ver == "8.2":
            core = (
                f"A {shot_size} from {angle} angle, {medium}. "
                f"{subject} {action}. Set in {env}. "
                f"Lighting: {lighting}. Optics: {optics}."
            )
            tip = "V8.2 为字面执行模式（原生 2K HD），请务必保留明确的光线、角度和媒介描述"
        else:
            parts = [p for p in (shot_size, angle, medium, subject, action, env, lighting, optics) if p]
            core = _shorten_for_midjourney(", ".join(parts))
            tip = "V7 兼容模式，可配合 --sref / --cref 锁风格与角色"
        no_clause = f" --no {neg}" if neg else ""
        exp_raw = ir.get("mj_exp")
        exp_clause = ""
        if exp_raw is not None:
            try:
                if not isinstance(exp_raw, bool):
                    exp_val = max(0, min(100, int(round(float(exp_raw)))))
                    exp_clause = f" --exp {exp_val}"
            except (TypeError, ValueError):
                exp_clause = ""
        prompt = f"{_strip_mj_flags(core)} --ar {ar} --style raw{exp_clause}{no_clause} --v {mj_ver}"
        return {"model": f"midjourney_v{mj_ver}", "prompt": prompt, "api_params": {"aspect_ratio": ar, "tip": tip}}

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

    # 默认: FLUX (官方推荐完整自然语言句，严禁 --ar，[dev] CFG 3.5-5.0 / steps 28-30)
    angle_phrase = angle if "angle" in angle.lower() else f"{angle} angle"
    prompt = _strip_mj_flags(
        f"A {shot_size} from {angle_phrase} depicting {subject}, {action}. "
        f"Set in {env}, illuminated by {lighting}. "
        f"Captured with {optics} in {medium}."
    )
    return {
        "model": "flux",
        "prompt": prompt,
        "negative_prompt": neg,
        "api_params": {"aspect_ratio": ar, "recommended_cfg": 4.0, "recommended_steps": 28},
    }


def _preflight_field(
    text: str,
    duration_sec: int,
    beats: List[Dict[str, Any]],
    pacing: str,
    has_continuity_lock: bool = False,
    model_key: str = "",
) -> Dict[str, Any]:
    """统一生成可选 preflight_warnings 字段，避免在正常输出中塞入空列表"""
    warnings = check_moderation_risks(
        text,
        duration_sec=duration_sec,
        beats=beats,
        pacing=pacing,
        has_continuity_lock=has_continuity_lock,
        model_key=model_key,
    )
    return {"preflight_warnings": warnings} if warnings else {}


def compile_video_prompt(ir: Dict[str, Any], model: str = "seedance") -> Dict[str, Any]:
    """
    将 UnifiedShotIR 编译为严格对齐 2026 官方标准的视频模型 Payload。
    支持: seedance (2.0/2.5), minimax (H3/Hailuo 3.0), kling (3.0), veo (3.1), wan (2.2)
    """
    m = model.lower().strip()
    # 检测未收录的未来大版本或已下线产品（如 seedance_3 / kling_5 / veo_5 / minimax_h4 / wan_3 / sora）
    known_future_miss = bool(re.search(r"(seedance[_ ]?[3-9]|kling[_ ]?[5-9]|veo[_ ]?[5-9]|(?:minimax|hailuo)[_ ]?h[4-9]|\bh[4-9]\b|wan[_ ]?[3-9]|sora)", m))
    if known_future_miss:
        shot_size = sanitize_visual_text(ir.get("shot_size", "medium shot"))
        angle = sanitize_visual_text(ir.get("camera_angle", "eye-level"))
        raw_move = sanitize_visual_text(ir.get("camera_movement", "steady tracking shot"))
        move = _normalize_camera_motion_en(raw_move)
        subject = sanitize_visual_text(ir.get("subject", ""))
        action = sanitize_visual_text(ir.get("action", ""))
        env = sanitize_visual_text(ir.get("environment", ""))
        lighting = sanitize_visual_text(ir.get("lighting", ""))
        medium = sanitize_visual_text(ir.get("medium", ""))
        neg = sanitize_visual_text(ir.get("negative_constraints", ""))
        ar = ir.get("aspect_ratio", "16:9") or "16:9"
        pacing = (ir.get("pacing") or "snappy").lower().strip()
        raw_dur = ir.get("duration_sec")
        auto_dur = raw_dur is None or isinstance(raw_dur, bool) or str(raw_dur).strip() in ("", "0", "auto")
        dur = estimate_optimal_duration(ir) if auto_dur else _safe_int(raw_dur, default=estimate_optimal_duration(ir), lo=1, hi=60)
        prompt_out = _strip_mj_flags(f"{shot_size}, {angle}, {move}. {subject}, {action}, {env}. {lighting}, {medium}. {_pacing_clause(pacing)}")
        return {
            "model": m,
            "prompt": prompt_out,
            "negative_prompt": neg,
            "api_params": {
                "mode": (ir.get("mode") or "t2v").lower().strip(),
                "pacing": pacing,
                "duration_sec": dur,
                "max_duration_sec": dur,
                "duration_auto_estimated": auto_dur,
                "aspect_ratio": ar,
                "freshness_required": True,
                "freshness_warning": (
                    "OpenAI Sora Web/App 已于 2026 年关停下线，建议改用 Kling 4.5 / Seedance 2.6 / Veo 4。"
                    if "sora" in m
                    else f"模型 '{model}' 为未收录的新版本或外部模型：请 AI 主动联网核验最新官方提示词语法、时长上限与音频支持，切勿硬套旧版规则。"
                ),
                **_preflight_field(
                    f"{subject} {action} {env} {lighting} {medium} {prompt_out}",
                    dur,
                    ir.get("timeline_beats") if isinstance(ir.get("timeline_beats"), list) else [],
                    pacing,
                    bool(sanitize_visual_text(ir.get("continuity_lock") or "")),
                    model_key=m,
                ),
            },
        }
    shot_size = sanitize_visual_text(ir.get("shot_size", "medium shot"))
    angle = sanitize_visual_text(ir.get("camera_angle", "eye-level"))
    raw_move = sanitize_visual_text(ir.get("camera_movement", "steady tracking shot"))
    move = _normalize_camera_motion_en(raw_move)
    subject = sanitize_visual_text(ir.get("subject", ""))
    action = sanitize_visual_text(ir.get("action", ""))
    env = sanitize_visual_text(ir.get("environment", ""))
    lighting = sanitize_visual_text(ir.get("lighting", ""))
    optics = sanitize_visual_text(ir.get("optics", ""))
    medium = sanitize_visual_text(ir.get("medium", ""))
    neg = sanitize_visual_text(ir.get("negative_constraints", ""))
    ar = ir.get("aspect_ratio", "16:9") or "16:9"
    raw_dur = ir.get("duration_sec")
    auto_dur = raw_dur is None or isinstance(raw_dur, bool) or str(raw_dur).strip() in ("", "0", "auto")
    dur = estimate_optimal_duration(ir) if auto_dur else _safe_int(raw_dur, default=estimate_optimal_duration(ir), lo=1, hi=60)
    pacing = (ir.get("pacing") or "snappy").lower().strip()
    pacing_str = _pacing_clause(pacing)
    cont_str = _continuity_clause(ir)
    has_clock = bool(sanitize_visual_text(ir.get("continuity_lock") or ""))
    auto_locked = False
    raw_beats = ir.get("timeline_beats")
    beats: List[Dict[str, Any]] = [b for b in raw_beats if isinstance(b, dict)] if isinstance(raw_beats, list) else []
    beats_auto_generated = False
    if pacing == "fast" and dur >= 8 and not beats:
        beats = _auto_scaffold_fast_beats(dur, action)
        beats_auto_generated = True
    if not has_clock and re.search(r"\b(whip[- ]?pan|rapid\s+orbit|360[- ]?degree|fast\s+pan)\b", f"{raw_move} {action}", flags=re.IGNORECASE):
        auto_lock_text = "Continuity lock: fixed background architecture, landmarks, and lighting remain unchanged throughout."
        cont_str = f"{cont_str} {auto_lock_text}".strip()
        has_clock = True
        auto_locked = True
    if cont_str:
        pacing_str = f"{cont_str} {pacing_str}"
    dialogue = _escape_dialogue(ir.get("dialogue") or "")
    voice_style = sanitize_visual_text(ir.get("voice_style") or "") or "natural clear voice"
    ambient = sanitize_visual_text(ir.get("ambient_audio", "natural room tone matching the scene"))
    raw_refs = ir.get("reference_assets")
    refs: List[str] = [str(r) for r in raw_refs if r] if isinstance(raw_refs, list) else []
    mode = (ir.get("mode") or ("r2v" if refs else "t2v")).lower().strip()
    music_policy = ir.get("music_policy", "none")
    auto_meta: Dict[str, Any] = {}
    if beats_auto_generated:
        auto_meta["beats_auto_generated"] = True
    if auto_locked:
        auto_meta["continuity_auto_locked"] = True

    # 1. ByteDance Seedance 2.0 (15s) / 2.5 (30s) / 2.6 (保守 30s，小写 @image1/@video1 角色声明 + Lip sync)
    if "seedance" in m:
        if "2.6" in m or "2_6" in m or "latest" in m:
            model_id = "seedance_2.6"
        elif any(tag in m for tag in ("2.0", "2_0", "v2")) and "2.5" not in m and "2_5" not in m:
            model_id = "seedance_2.0"
        else:
            model_id = "seedance_2.5"
        dur_info = _apply_duration_limit(dur, model_id, auto_dur)
        eff_dur = dur_info["duration_sec"]
        img_refs = [r for r in refs if "@image" in r.lower()]
        vid_refs = [r for r in refs if "@video" in r.lower()]
        ref_lines = []
        if model_id == "seedance_2.6":
            if img_refs:
                ref_lines.append("@image1 defines the character's facial structure, hair, and outfit only.")
            if len(img_refs) > 1:
                ref_lines.append("@image2 defines the environment and visual style only.")
            if vid_refs:
                ref_lines.append("@video1 defines the motion path and pacing only; ignore its background.")
            subj_label = "the character referencing @image1" if img_refs else subject
            dial_phrase = f' Says in a {voice_style}: "{dialogue}". Lip sync matches dialogue precisely.' if dialogue else ""
            if beats:
                # 顶部一次锚定场景与主体，避免每拍重复堆叠稀释动作密度
                anchor = f"Scene: {shot_size}, {angle}. {subj_label} inside {env}.\n"
                shot_text = anchor + "\n".join(
                    f"{_safe_int(b.get('start'), 0, 0, eff_dur)}-{_safe_int(b.get('end'), eff_dur, 1, eff_dur)}s: {sanitize_visual_text(b.get('action', action)).rstrip('.')}."
                    for b in beats
                ) + dial_phrase
            else:
                shot_text = f"0-{eff_dur}s: {shot_size}, {angle}, {move}. {subj_label}, {action} inside {env}.{dial_phrase}"
        else:
            if img_refs:
                ref_lines.append(f"Use the character in {img_refs[0]} as Subject 1.")
            if len(img_refs) > 1:
                ref_lines.append(f"Use {img_refs[1]} as environment/style reference.")
            if vid_refs:
                ref_lines.append(f"Follow the camera movement style in {vid_refs[0]}.")
            subj_label = "Subject 1" if img_refs else subject
            dial_phrase = f' Subject says in a {voice_style}: {{"{dialogue}"}}.' if dialogue else ""
            if beats:
                # 顶部一次锚定场景与主体，每拍保留明确起止秒数并保留对白
                anchor = f"Scene: {shot_size}, {angle}, {move}. {subj_label} inside {env}.\n"
                shot_text = anchor + " ".join(
                    f"{_safe_int(b.get('start'), 0, 0, eff_dur)}-{_safe_int(b.get('end'), eff_dur, 1, eff_dur)}s: {sanitize_visual_text(b.get('action', action)).rstrip('.')}."
                    for b in beats
                ) + dial_phrase
            else:
                shot_text = f"Shot 1: {shot_size}, {angle}, {move}. {subj_label}, {action} inside {env}.{dial_phrase}"

        prefix = (" ".join(ref_lines) + "\n") if ref_lines else ""
        style_items = [x for x in (lighting, optics, medium) if x]
        style_line = f"Style: {', '.join(style_items)}.\n" if style_items else ""
        prompt = (
            f"{prefix}{shot_text}\n"
            f"{style_line}"
            f"Pacing: {pacing_str}\n"
            f"Audio: {ambient}. {_music_clause(music_policy, 'seedance')}"
        )
        preflight = check_moderation_risks(
            f"{subject} {action} {env} {lighting} {optics} {medium} {prompt}",
            duration_sec=eff_dur,
            beats=beats,
            pacing=pacing,
            has_continuity_lock=has_clock,
            model_key=model_id,
        )
        return {
            "model": model_id,
            "prompt": _strip_mj_flags(prompt),
            "api_params": {
                "mode": mode,
                "pacing": pacing,
                **dur_info,
                "aspect_ratio": ar,
                "references": refs,
                **auto_meta,
                **({"preflight_warnings": preflight} if preflight else {}),
            },
        }

    # 2. MiniMax H3 (Hailuo 3.0，单次 4–15s) 官方全模态时间线结构
    if "minimax" in m or "hailuo" in m or "h3" in m:
        dur_info = _apply_duration_limit(dur, "minimax_h3", auto_dur)
        eff_dur = dur_info["duration_sec"]
        ref_setup = (
            f"{', '.join(refs)} defines the subject identity and proportions. Preserve appearance throughout.\n"
            if refs else ""
        )
        if beats:
            dial_seg = f" Character speaks naturally: <d>[Auto] {dialogue}</d>." if dialogue else ""
            timeline_str = " ".join(
                f"[{_safe_int(b.get('start'), 0, 0, eff_dur)}–{_safe_int(b.get('end'), eff_dur, 1, eff_dur)}s] {sanitize_visual_text(b.get('action', ''))}."
                for b in beats
            ) + dial_seg
        else:
            mid = max(1, eff_dur // 2)
            # 官方最新规范：MiniMax H3 对白使用 <d>[Language] ...</d> 标签，双引号 "" 仅留给画面内文字
            dial_seg = f" Character speaks naturally: <d>[Auto] {dialogue}</d>." if dialogue else ""
            timeline_str = (
                f"[0–{mid}s] {subject} establishes posture and initiates movement: {action}. "
                f"[{mid}–{eff_dur}s] Action completes with realistic physical weight and natural micro-expression.{dial_seg}"
            )
        music_val = re.sub(r"^non-diegetic music:\s*", "", _music_clause(music_policy, "minimax"), flags=re.IGNORECASE)
        prompt = (
            f"{ref_setup}"
            f"integrated_multimodal_description: {shot_size} in {env}, {lighting}, {medium}. "
            f"Timeline: {timeline_str} Camera: {move}. {pacing_str}\n"
            f"overall_soundscape: {ambient}\n"
            f"non_diegetic_music: {music_val}"
        )
        return {
            "model": "minimax_h3",
            "prompt": _strip_mj_flags(prompt),
            "api_params": {
                "mode": mode,
                "pacing": pacing,
                **dur_info,
                "aspect_ratio": ar,
                "references": refs,
                **auto_meta,
                **_preflight_field(f"{subject} {action} {env} {lighting} {optics} {medium} {prompt}", eff_dur, beats, pacing, has_clock, "minimax_h3"),
            },
        }

    # 3. Kling 3.0 (15s) / Kling 4.5 Preview (3–45s，官方 Sound: / [0-04s] 分段 / 单说话人)
    if "kling" in m:
        is_v45 = any(t in m for t in ("4.5", "4_5", "4.0", "4_0", "latest"))
        kling_id = "kling_4.5" if is_v45 else "kling_3.0"
        dur_info = _apply_duration_limit(dur, kling_id, auto_dur)
        eff_dur = dur_info["duration_sec"]
        speaker = f"@{ir.get('speaker_tag', 'Lead')}"
        dial_phrase = f' {speaker} speaks in a {voice_style}: "{dialogue}"' if dialogue else ""
        head = ", ".join(x for x in (subject, action) if x)
        ctx = ", ".join(x for x in (env, lighting, optics, medium) if x)
        sound_tail = "SFX only, no music." if music_policy in ("none", "ambient_only") else "Include subtle cinematic score."
        if is_v45 and beats:
            # 顶部一次锚定景别与主体，避免每拍重复且防止 subject 丢失
            anchor = f"Scene: {shot_size}, {angle}. {subject}.\n" if subject else f"Scene: {shot_size}, {angle}.\n"
            seg_str = "\n".join(
                f"[{_safe_int(b.get('start'), 0, 0, eff_dur):02d}-{_safe_int(b.get('end'), eff_dur, 1, eff_dur):02d}s] {sanitize_visual_text(b.get('action', action)).rstrip('.')}."
                for b in beats
            )
            prompt = f"{anchor}{seg_str}\n{ctx}. Camera: {move}. {pacing_str}{dial_phrase} Sound: {ambient}. {sound_tail}"
        else:
            prompt = (
                f"[Shot 1 ({eff_dur}s): {shot_size}, {angle}] "
                f"{head}. "
                f"{ctx}. "
                f"Camera movement: {move} (kept independent from complex body physics). {pacing_str}{dial_phrase} "
                f"Sound: {ambient}. {sound_tail}"
            )
        return {
            "model": kling_id,
            "prompt": _strip_mj_flags(prompt),
            "negative_prompt": neg,
            "api_params": {
                "mode": mode,
                "pacing": pacing,
                **dur_info,
                "aspect_ratio": ar,
                **auto_meta,
                **_preflight_field(f"{subject} {action} {env} {lighting} {optics} {medium} {prompt}", eff_dur, beats, pacing, has_clock, kling_id),
            },
        }

    # 4. Google Veo 3.1 (4/6/8s) / Veo 4 (10–30s，官方推荐冒号分隔对白防字幕烧录 + SFX:/Ambient noise:)
    if "veo" in m:
        is_v4 = any(t in m for t in ("4", "latest")) and "3.1" not in m
        veo_id = "veo_4" if is_v4 else "veo_3.1"
        dur_info = _apply_duration_limit(dur, veo_id, auto_dur)
        if mode == "flf2v":
            dial_phrase = f" Ambient noise: {ambient}. Character says: {dialogue}." if dialogue else f" Ambient noise: {ambient}."
            prompt = (
                f"The camera performs {move}, seamlessly transitioning from the starting frame to the ending frame. "
                f"{action} in {env}, {lighting}, {medium}. {pacing_str}{dial_phrase}"
            )
        elif beats:
            lines = []
            for b in beats:
                s = _safe_int(b.get("start"), 0, 0, 600)
                e = _safe_int(b.get("end"), s + 2, s + 1, 600)
                b_act = sanitize_visual_text(b.get("action", action))
                b_sfx = sanitize_visual_text(b.get("sfx", ""))
                sfx_part = f" SFX: {b_sfx}." if b_sfx else ""
                lines.append(f"[{_format_mmss(s)}-{_format_mmss(e)}] {b_act}.{sfx_part}")
            lines.append(f"{pacing_str} Ambient noise: {ambient}. {_music_clause(music_policy, 'veo')}")
            prompt = "\n".join(lines)
        else:
            veo_action = action
            for pat in _VEO_TEMPORAL_WORDS:
                veo_action = re.sub(pat, "while", veo_action, flags=re.IGNORECASE)
            # 官方建议用冒号而非双引号，避免 Veo 把对白当字幕烧录到画面里
            dial_end = "" if dialogue[-1:] in ".!?。！？" else "."
            dial_part = f" {subject} says in a {voice_style}: {dialogue}{dial_end}" if dialogue else ""
            cam_part = ", ".join(x for x in (shot_size, angle, move, optics) if x)
            style_part = ", ".join(x for x in (lighting, medium) if x)
            prompt = (
                f"{cam_part}. {subject}. {veo_action}. "
                f"In {env}. {style_part}. {pacing_str}{dial_part} "
                f"Ambient noise: {ambient}. {_music_clause(music_policy, 'veo')}"
            )
        return {
            "model": veo_id,
            "prompt": _strip_mj_flags(prompt),
            "negative_prompt": neg,
            "api_params": {
                "mode": mode,
                "pacing": pacing,
                **dur_info,
                "aspect_ratio": ar,
                **auto_meta,
                **_preflight_field(f"{subject} {action} {env} {lighting} {optics} {medium} {prompt}", dur_info["duration_sec"], beats, pacing, has_clock, veo_id),
            },
        }

    # 5. Alibaba Wan 2.2 (本地开源静音) / Wan 2.7 (云端原生音画 API：Shot N [0-5s] + 显式 @Image1 + Voice/SFX/Music)
    is_wan27 = "wan" in m and any(t in m for t in ("2.7", "2_7", "2.6", "2_6", "latest"))
    if is_wan27:
        dur_info = _apply_duration_limit(dur, "wan_2.7", auto_dur)
        eff_dur = dur_info["duration_sec"]
        ref_map = f"The subject from {refs[0]} " if refs else f"{subject} "
        if beats:
            body = "\n".join(
                f"Shot {i+1} [{_safe_int(b.get('start'), 0, 0, eff_dur)}-{_safe_int(b.get('end'), eff_dur, 1, eff_dur)}s]: {sanitize_visual_text(b.get('action', action))}."
                for i, b in enumerate(beats)
            )
        else:
            body = f"Shot 1 [0-{eff_dur}s]: {ref_map}{action} in {env}, {lighting}, {medium}. Camera: {move}. {pacing_str}"
        voice_line = f"Voice: {voice_style} says: {dialogue}." if dialogue else "Voice: none."
        prompt = f"{body}\n{voice_line} SFX: {ambient}. Music: {_music_clause(music_policy, 'wan')}"
        return {
            "model": "wan_2.7",
            "prompt": _strip_mj_flags(prompt),
            "negative_prompt": neg,
            "api_params": {
                "mode": mode,
                "pacing": pacing,
                **dur_info,
                "aspect_ratio": ar,
                "resolution": "1080p",
                "references": refs,
                **auto_meta,
                **_preflight_field(f"{subject} {action} {env} {lighting} {optics} {medium} {prompt}", eff_dur, beats, pacing, has_clock, "wan_2.7"),
            },
        }

    # 5. Alibaba Wan 2.2 (开源静音视觉模型) 或未知新模型保鲜提示
    is_known_wan = "wan" in m
    if not is_known_wan:
        # 不静默吞掉未知模型：显式标记需上层 AI 主动联网核验最新官方语法与时长上限
        dur_info = _apply_duration_limit(dur, "wan_2.2", auto_dur)
        prompt_out = _strip_mj_flags(
            f"{shot_size}, {angle}, {move}. {subject}, {action}, {env}. {lighting}, {medium}. {pacing_str}"
        )
        return {
            "model": m or "unknown_model",
            "prompt": prompt_out,
            "negative_prompt": neg,
            "api_params": {
                "mode": mode,
                "pacing": pacing,
                **dur_info,
                "aspect_ratio": ar,
                "freshness_required": True,
                "freshness_warning": f"模型 '{model}' 不在已收录列表中：请 AI 主动联网核验该模型最新官方提示词语法、时长上限与音频支持，切勿硬套旧规则。",
                **_preflight_field(f"{subject} {action} {env} {lighting} {optics} {medium} {prompt_out}", dur_info["duration_sec"], beats, pacing, has_clock, m),
            },
        }

    dur_info = _apply_duration_limit(dur, "wan_2.2", auto_dur)
    lip_cue = " Opens mouth naturally with subtle lip movements as if speaking." if dialogue else ""
    if mode == "i2v":
        core_act = f"{action}." if action else "Subtle natural motion and breathing."
        prompt = f"{core_act}{lip_cue} Camera movement: {move}. {pacing_str}"
    else:
        lead = ", ".join(x for x in (subject, action) if x)
        style_tail = ", ".join(x for x in (lighting, medium) if x)
        prompt = f"{lead}.{lip_cue} {style_tail}. Camera movement: {move}. {pacing_str}"

    safe_res = _wan_safe_resolution(ar)
    safe_frames = _wan_safe_frames(dur_info["duration_sec"])
    return {
        "model": "wan_2.2",
        "prompt": _strip_mj_flags(prompt),
        "negative_prompt": neg,
        "api_params": {
            "mode": mode,
            "pacing": pacing,
            **dur_info,
            "resolution": safe_res,
            "frames": safe_frames,
            "steps": 28,
            "cfg": 3.5,
            "lightx2v_lora_note": "若使用加速 LoRA (4-8步)，CFG 设为 1.0，此时 negative_prompt 不生效",
            "audio_note": "Wan 2.2 本地版为无声视觉模型，若有对白请后期用口型/配音工具合成",
            "recommended_pipeline": "FLUX_to_Wan_I2V",
            **auto_meta,
            **_preflight_field(f"{subject} {action} {env} {lighting} {optics} {medium} {prompt}", dur_info["duration_sec"], beats, pacing, has_clock, "wan_2.2"),
        },
    }


def compile_multi_shot(irs: List[Dict[str, Any]], model: str = "kling") -> Dict[str, Any]:
    """原生多镜头序列编译（支持 Kling 3.0 ≤6镜 / Veo 3.1 时间戳 / Seedance 2.5 Shot N）"""
    import sys
    m = model.lower().strip()
    valid_irs = [x for x in irs if isinstance(x, dict)]
    if len(valid_irs) > 6:
        print(f"⚠️ [compile_multi_shot] 输入共 {len(valid_irs)} 镜，已按官方上限截取前 6 镜。", file=sys.stderr)
    shots = valid_irs[:6]
    if "veo" in m:
        t = 0
        lines = []
        for ir in shots:
            d = _safe_int(ir.get("duration_sec"), 2, 1, 15)
            act = sanitize_visual_text(ir.get("action", ""))
            sz = sanitize_visual_text(ir.get("shot_size", "medium shot"))
            amb = sanitize_visual_text(ir.get("ambient_audio", ""))
            sfx = f" SFX: {amb}." if amb else ""
            lines.append(f"[{_format_mmss(t)}-{_format_mmss(t+d)}] {sz}. {act}.{sfx}")
            t += d
        return {"model": "veo_3.1_multishot", "prompt": "\n".join(lines), "total_duration_sec": t}

    if "seedance" in m:
        lines = []
        for i, ir in enumerate(shots):
            sz = sanitize_visual_text(ir.get("shot_size", "medium shot"))
            act = sanitize_visual_text(ir.get("action", ""))
            dial = _escape_dialogue(ir.get("dialogue") or "")
            dial_str = f' Says: {{"{dial}"}}.' if dial else ""
            lines.append(f"Shot {i+1}: {sz}. {act}.{dial_str}")
        return {"model": "seedance_2.5_multishot", "prompt": "\n".join(lines)}

    # 默认: Kling 3.0 Custom Multi-Shot (最多 6 镜)
    lines = []
    for i, ir in enumerate(shots):
        d = _safe_int(ir.get("duration_sec"), 3, 2, 15)
        sz = sanitize_visual_text(ir.get("shot_size", "medium shot"))
        subj = sanitize_visual_text(ir.get("subject", "character"))
        act = sanitize_visual_text(ir.get("action", ""))
        dial = _escape_dialogue(ir.get("dialogue") or "")
        vstyle = sanitize_visual_text(ir.get("voice_style", "natural voice"))
        dial_str = f' Says in a {vstyle}: "{dial}"' if dial else ""
        lines.append(f"[Shot {i+1} ({d}s): {sz}] {subj}, {act}.{dial_str}")
    return {"model": "kling_3.0_multishot", "prompt": "\n".join(lines), "shot_count": len(shots)}


def compile_script_payload(ir: Dict[str, Any]) -> Dict[str, Any]:
    """分离输出供后期剪辑/混音脚本 (`audio_stem_mixer.py`) 使用的工程元数据"""
    return {
        "shot_id": ir.get("shot_id", "SHOT_01"),
        "duration_sec": ir.get("duration_sec", 5),
        "director_style": ir.get("director_style", ""),
        "dialogue": ir.get("dialogue", ""),
        "voice_style": ir.get("voice_style", ""),
        "music_policy": ir.get("music_policy", "none"),
        "subtitle_fx": ir.get("subtitle_fx", ""),
        "audio_mix_notes": ir.get("audio_mix_notes", "BGM 自动侧链闪避 -10dB，人声响度保持 -14 LUFS"),
    }


def run_adapter_tests() -> bool:
    """运行 2026 官方标准 v2.0 适配器单元测试"""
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
        "duration_sec": 6,
        "dialogue": "Look at the frog!",
        "voice_style": "gentle cheerful child voice",
        "music_policy": "none",
        "ambient_audio": "gentle rain patter on leaves",
        "reference_assets": ["@Image 1"],
        "mode": "r2v",
        "mj_exp": 25,
        "audio_mix_notes": "A3 轨道侧链闪避 -10dB",
    }

    # 1. FLUX: 无 --ar、无 8k/-10dB、官方 CFG 4.0
    flux_res = compile_image_prompt(sample_ir, "flux")
    assert "--ar" not in flux_res["prompt"] and "8k" not in flux_res["prompt"].lower()
    assert "-10db" not in flux_res["prompt"].lower() and flux_res["api_params"]["recommended_cfg"] == 4.0

    # 2. Midjourney V8.2 (默认) 与 V7 兼容: 含 --ar, --no, --exp
    mj_v8 = compile_image_prompt(sample_ir, "midjourney")
    assert "--ar 16:9" in mj_v8["prompt"] and "--exp 25" in mj_v8["prompt"] and "--v 8.2" in mj_v8["prompt"]
    mj_res = compile_image_prompt(sample_ir, "midjourney_v7")
    assert "--v 7" in mj_res["prompt"]

    # 3. Seedance 2.5: 显式 Subject 1, {"..."} 对白, No background music
    sd_res = compile_video_prompt(sample_ir, "seedance")
    assert "Subject 1" in sd_res["prompt"] and '{"Look at the frog!"}' in sd_res["prompt"]
    assert "No background music." in sd_res["prompt"]

    # 4. MiniMax H3: 官方全模态 integrated_multimodal_description / overall_soundscape / non_diegetic_music + <d> 对白
    mm_res = compile_video_prompt(sample_ir, "minimax_h3")
    assert "integrated_multimodal_description:" in mm_res["prompt"] and "<d>[Auto] Look at the frog!</d>" in mm_res["prompt"]
    assert "non_diegetic_music:" in mm_res["prompt"] and "8k" not in mm_res["prompt"].lower()

    # 5. Kling 3.0: [Shot 1 ...], voice_style, 独立 negative_prompt
    kl_res = compile_video_prompt(sample_ir, "kling")
    assert "[Shot 1" in kl_res["prompt"] and "gentle cheerful child voice" in kl_res["prompt"]
    assert "3D CGI render" in kl_res["negative_prompt"]

    # 6. Veo 3.1/4: 无 then, 含 Ambient noise:, 冒号分隔对白（不烧录字幕）
    veo_res = compile_video_prompt(sample_ir, "veo")
    assert " then " not in f" {veo_res['prompt'].lower()} " and "Ambient noise:" in veo_res["prompt"]
    assert 'says in a' in veo_res["prompt"] and '"Look at the frog!"' not in veo_res["prompt"]

    # 7. Wan 2.2: CFG=3.5、16 倍数分辨率、4n+1 帧数、I2V 不重复静态外貌
    wan_i2v = compile_video_prompt({**sample_ir, "mode": "i2v"}, "wan")
    assert wan_i2v["api_params"]["cfg"] == 3.5 and wan_i2v["api_params"]["resolution"] == "1280x704"
    assert (wan_i2v["api_params"]["frames"] - 1) % 4 == 0
    assert "yellow raincoat" not in wan_i2v["prompt"]  # I2V 不重复写静态外观

    # 8. 原生多镜头编排 (Kling 3.0 / Veo 3.1 / Seedance 2.5)
    ms_kl = compile_multi_shot([sample_ir, {**sample_ir, "action": "stepping back"}], "kling")
    assert "[Shot 1" in ms_kl["prompt"] and "[Shot 2" in ms_kl["prompt"]
    ms_veo = compile_multi_shot([sample_ir, {**sample_ir, "action": "stepping back"}], "veo")
    assert "[00:00-00:06]" in ms_veo["prompt"]

    # 9. Seedance beats 去重 + 保留时间段与对白 + 风控/节奏密度/背景一致性预警
    sd_beats = compile_video_prompt({
        **sample_ir,
        "duration_sec": 10,
        "pacing": "fast",
        "camera_movement": "aggressive whip-pan tracking shot",
        "environment": "ancient bridge in storm",
        "lighting": "IMAX storm lighting",
        "timeline_beats": [
            {"start": 0, "end": 5, "action": "lunges forward"},
            {"start": 5, "end": 10, "action": "parries overhead strike"},
        ],
    }, "seedance_2.5")
    assert "0-5s: lunges forward." in sd_beats["prompt"] and "5-10s: parries overhead strike." in sd_beats["prompt"]
    assert sd_beats["prompt"].count("ancient bridge in storm") == 1
    assert '{"Look at the frog!"}' in sd_beats["prompt"]
    assert "no slow motion" in sd_beats["prompt"].lower()
    pw = sd_beats["api_params"].get("preflight_warnings", [])
    assert any("IMAX" in w for w in pw), f"expected IMAX warning, got {pw}"
    assert any("节奏预警" in w for w in pw), f"expected pacing warning, got {pw}"
    # 9b. 一句话快节奏+甩镜未手写 beats / continuity_lock 时，适配器自动补齐拆拍与背景锁定
    auto_fast = compile_video_prompt({
        **sample_ir,
        "duration_sec": 10,
        "pacing": "fast",
        "camera_movement": "aggressive whip-pan tracking shot",
        "timeline_beats": [],
    }, "seedance_2.5")
    assert auto_fast["api_params"].get("beats_auto_generated") is True
    assert auto_fast["api_params"].get("continuity_auto_locked") is True
    assert "0-2s:" in auto_fast["prompt"] and "fixed background architecture" in auto_fast["prompt"]
    assert not any("节奏预警" in w or "一致性预警" in w for w in auto_fast["api_params"].get("preflight_warnings", []))
    # 10. 传入 continuity_lock 后一致性预警应消除，且 seedance_2.6 beats 无双句号并保留对白
    sd26_locked = compile_video_prompt({
        **sample_ir,
        "duration_sec": 6,
        "pacing": "fast",
        "camera_movement": "whip-pan",
        "continuity_lock": "fixed stone colonnade, all pillars stay in constant positions",
        "timeline_beats": [
            {"start": 0, "end": 3, "action": "sprints across bridge."},
            {"start": 3, "end": 6, "action": "blocks strike."},
        ],
    }, "seedance_2.6")
    assert ".." not in sd26_locked["prompt"], f"unexpected double dot in {sd26_locked['prompt']}"
    assert 'Look at the frog!' in sd26_locked["prompt"]
    assert not any("一致性预警" in w for w in sd26_locked["api_params"].get("preflight_warnings", []))

    # 11. 中文风控关键词覆盖测试
    cn_risk = check_moderation_risks("一位手持光剑的战士在雨中血肉横飞地战斗", model_key="seedance_2.5")
    assert any("光剑" in w for w in cn_risk) and any("血肉横飞" in w for w in cn_risk), f"unexpected cn warnings: {cn_risk}"
    assert any("排障提示" in w for w in cn_risk), f"expected seedance tip in {cn_risk}"

    # 12. 三档审核分级测试：strict 预警 IMAX / moderate 不预警 IMAX / none(wan_2.2) 跳过全部云端风控预警
    assert any("IMAX" in w for w in check_moderation_risks("IMAX ancient bridge", model_key="seedance_2.5"))
    assert not any("IMAX" in w for w in check_moderation_risks("IMAX ancient bridge", model_key="kling_4.5"))
    assert not check_moderation_risks("IMAX blood splatter lightsaber", model_key="wan_2.2")
    assert any("一致性预警" in w for w in check_moderation_risks("whip-pan shot", model_key="wan_2.2"))

    print("✅ [prompt_adapters v2.0] 全部 12 项 2026 官方标准单元测试通过！")
    return True


if __name__ == "__main__":
    run_adapter_tests()
