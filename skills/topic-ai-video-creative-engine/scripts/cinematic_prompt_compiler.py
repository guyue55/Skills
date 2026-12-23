#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
确定性分镜提示词编译器 v2.1 (ZPD 三步卡片 + 2026 官方标准多模型适配器)

核心升级:
1. 默认输出「ZPD 三步照抄卡片」（零黑话）：一句话看懂 → 第1步去生图 → 第2步去生视频 → 第3步避坑提醒；
   专家 JSON 折叠在 `--json` 参数下，兼顾小白体验与工程自动化。
2. 新增 `--preset`（6 大黄金场景预设，无需背 120 个流派 ID）。
3. 支持 `--mode t2v|i2v|flf2v|r2v`、`--voice-style`、`--music-policy` 与 `--multi-shot`。
4. 完整对接 `prompt_adapters.py v2.0`（FLUX / Midjourney v7 / Nano Banana / GPT-Image /
   Seedance 2.5 / MiniMax H3 / Kling 3.0 / Veo 3.1 / Wan 2.2）。
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from prompt_adapters import (
    compile_image_prompt,
    compile_multi_shot,
    compile_script_payload,
    compile_video_prompt,
    sanitize_visual_text,
)

# 可选联动 topic-director-cinematic-master 120 大流派合成器（离线时平滑降级）
_SYNTHESIZER_DIR = Path(__file__).resolve().parents[2] / "topic-director-cinematic-master" / "scripts"
if _SYNTHESIZER_DIR.exists() and str(_SYNTHESIZER_DIR) not in sys.path:
    sys.path.insert(0, str(_SYNTHESIZER_DIR))

try:
    from director_synthesizer import PRESET_SCENES, build_shot_ir
except ImportError:
    PRESET_SCENES = {}
    build_shot_ir = None


# 各模型中文友好名与一句人话定位（用于 ZPD 卡片解释）
_MODEL_LABELS = {
    "flux": "FLUX.2 / FLUX 3（自然语言写实与文字强，别加 --ar 参数）",
    "midjourney_v7": "Midjourney V7（氛围感强，兼容旧工作流）",
    "midjourney_v8.2": "Midjourney V8.2（默认推荐：原生 2K HD，更精准遵循指令）",
    "nano_banana": "Gemini Nano Banana 3 / 2.1（对话精修、透明通道与角色一致）",
    "gpt_image": "GPT-Image（空间位置和文字排版理解准）",
    "seedance_2.0": "ByteDance Seedance 2.0（单次最长 15s，多图引用 @Image1）",
    "seedance_2.5": "ByteDance Seedance 2.5（单次最长 30s，长镜与运镜稳）",
    "seedance_2.6": "ByteDance Seedance 2.6（最新旗舰：FORCE 基准 4–30s，高动态动作 + 原生 4K）",
    "minimax_h3": "MiniMax H3 / 海螺 3.0（单次 4–15s，用 <d> 标签写对白，H4 尚未发布）",
    "kling_3.0": "Kling 3.0（单次最长 15s，物理扎实，原生 ≤6 镜切镜）",
    "kling_4.5": "Kling 4.5 Preview（最新旗舰：2026-12-14 发布，3–45s + 多语种音画）",
    "veo_3.1": "Google Veo 3.1（4/6/8s，画质与声场同步极强）",
    "veo_4": "Google Veo 4（最新旗舰：10–30s，超长时空一致与原生音画）",
    "wan_2.2": "Alibaba Wan 2.2（本地开源无声，约 5–8s，CFG=3.5）",
    "wan_2.7": "Alibaba Wan 2.7（云端 API：2–15s，720p/1080p 多参考与首尾帧）",
}


def auto_route_model(ir: Dict[str, Any]) -> str:
    """规则驱动的异构视频模型智能路由器"""
    text = " ".join([
        str(ir.get("action", "")),
        str(ir.get("environment", "")),
        str(ir.get("shot_size", "")),
        str(ir.get("camera_movement", "")),
    ]).lower()
    refs = ir.get("reference_assets") or []
    dialogue = (ir.get("dialogue") or "").strip()
    raw_dur = ir.get("duration_sec", 5)
    try:
        dur = 5 if isinstance(raw_dur, bool) or raw_dur is None else int(raw_dur)
    except (TypeError, ValueError):
        dur = 5

    if refs or dur > 15 or any(k in text for k in ["武打", "对拆", "combat", "choreography", "multi-character"]):
        return "seedance"
    if dialogue or any(k in text for k in ["blink", "micro-expression", "smile", "碰撞", "shatter", "对话"]):
        return "minimax"
    if any(k in text for k in ["destruction", "explosion", "碎裂", "水火", "fluid", "布料"]):
        return "kling"
    if any(k in text for k in ["aerial", "oner", "一镜到底", "shuttle", "vast", "宏观"]):
        return "veo"
    return "wan"


def validate_ir(ir: Dict[str, Any]) -> Dict[str, Any]:
    """
    Neuro-Symbolic 确定性 IR 校验门禁：
    在交给目标模型适配器编译前，拦截缺失必填字段、劣化废词、工程混音污染与模式冲突，
    并返回结构化 errors/warnings 供上层 AI Agent 触发自愈修正循环。
    """
    errors: List[str] = []
    warnings: List[str] = []

    import re as _re
    if not isinstance(ir, dict):
        return {"valid": False, "errors": [f"IR 必须为 JSON 对象 (dict)，当前类型为 {type(ir).__name__}。"], "warnings": []}

    for field_name in ("subject", "action", "environment"):
        if not str(ir.get(field_name, "")).strip():
            errors.append(f"缺少必填语义字段 '{field_name}'（应由 AI 根据剧情动态填充具体描述）。")

    ar = str(ir.get("aspect_ratio", "16:9")).strip()
    if ar not in {"16:9", "9:16", "1:1", "4:3", "3:4", "21:9"}:
        warnings.append(f"画幅比例 '{ar}' 非主流标准，建议改为 16:9 / 9:16 / 1:1。")

    dur = ir.get("duration_sec")
    if dur is not None and dur != "" and dur != "auto":
        if isinstance(dur, bool) or not isinstance(dur, int):
            errors.append(f"duration_sec='{dur}' 必须为整数秒或留空自动评估。")
        elif dur < 1 or dur > 45:
            errors.append(f"duration_sec={dur} 超出主流视频模型单次生成边界 (1–45s)。")

    mode = str(ir.get("mode", "t2v")).lower().strip()
    if mode not in {"t2v", "i2v", "flf2v", "r2v"}:
        errors.append(f"mode='{mode}' 不合法，仅支持 t2v / i2v / flf2v / r2v。")
    mp = str(ir.get("music_policy", "none")).lower().strip()
    if mp not in {"none", "ambient_only", "cinematic_score"}:
        warnings.append(f"music_policy='{mp}' 非标准值，将默认按 'none'（无配乐）处理。")

    refs = ir.get("reference_assets") or []
    if mode in {"i2v", "r2v", "flf2v"} and not refs:
        warnings.append(f"当前 mode='{mode}' 未提供 reference_assets（如 @Image 1），建议先生成定妆图/首帧再锚定。")

    joined_text = " ".join([
        str(ir.get("subject", "")),
        str(ir.get("action", "")),
        str(ir.get("environment", "")),
        str(ir.get("lighting", "")),
    ]).lower()
    for bad in ("8k", "masterpiece", "hyper-detailed", "unreal engine 5"):
        if bad in joined_text:
            warnings.append(f"检测到劣化废词 '{bad}'，适配器将自动清洗，建议上层 AI 改为具体光学/材质描写。")
    if _re.search(r"-?\d+\s*dB|A\d\s*轨道|侧链闪避", joined_text, flags=_re.IGNORECASE):
        warnings.append("检测到工程混音参数混入画面字段，适配器将自动剥离至独立工程轨。")

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings}


class CinematicPromptCompiler:
    """统一中间层 -> 多模型适配器编译器"""

    def __init__(
        self,
        primary_director: str = "arcane",
        blend_director: Optional[str] = None,
        target_model: str = "auto",
        image_model: str = "flux",
    ):
        self.primary_director = primary_director
        self.blend_director = blend_director
        self.target_model = target_model
        self.image_model = image_model

    def build_ir_from_args(self, shot_data: Dict[str, Any]) -> Dict[str, Any]:
        """构建标准 UnifiedShotIR 字典（离线自动降级，绝不报错）"""
        if build_shot_ir is not None:
            ir_obj = build_shot_ir(
                scene_desc=shot_data.get("environment", ""),
                archetype_key=self.primary_director,
                blend_key=self.blend_director,
                subject=shot_data.get("subject", ""),
                action=shot_data.get("action", ""),
                dialogue=shot_data.get("dialogue", ""),
                shot_id=shot_data.get("shot_id", "SHOT_01"),
                shot_size=shot_data.get("shot_size", "medium shot"),
                camera_angle=shot_data.get("camera_angle", "eye-level"),
                camera_movement=shot_data.get("camera_movement", ""),
                duration_sec=shot_data.get("duration_sec") or 0,
                reference_assets=shot_data.get("reference_assets", []),
                mode=shot_data.get("mode", ""),
                voice_style=shot_data.get("voice_style", ""),
                music_policy=shot_data.get("music_policy", "none"),
            )
            ir = ir_obj.to_dict()
            ir["duration_sec"] = shot_data.get("duration_sec")
            ir["pacing"] = shot_data.get("pacing", "snappy")
        else:
            refs = shot_data.get("reference_assets", [])
            ir = {
                "shot_id": shot_data.get("shot_id", "SHOT_01"),
                "shot_size": shot_data.get("shot_size", "medium shot"),
                "camera_angle": shot_data.get("camera_angle", "eye-level"),
                "camera_movement": shot_data.get("camera_movement", "steady tracking shot"),
                "subject": shot_data.get("subject", "the protagonist"),
                "action": shot_data.get("action", ""),
                "environment": shot_data.get("environment", ""),
                "lighting": shot_data.get("lighting", "natural cinematic lighting"),
                "medium": shot_data.get("medium", "35mm live-action cinema"),
                "optics": shot_data.get("optics", "50mm prime lens, shallow depth of field"),
                "aspect_ratio": shot_data.get("aspect_ratio", "16:9"),
                "fps": "24fps",
                "negative_constraints": "CGI plastic skin, deformed hands, temporal flicker",
                "director_style": self.primary_director,
                "duration_sec": shot_data.get("duration_sec"),
                "pacing": shot_data.get("pacing", "snappy"),
                "dialogue": shot_data.get("dialogue", ""),
                "ambient_audio": shot_data.get("ambient_audio", "natural ambience"),
                "reference_assets": refs,
                "mode": shot_data.get("mode") or ("r2v" if refs else "t2v"),
                "voice_style": shot_data.get("voice_style", ""),
                "music_policy": shot_data.get("music_policy", "none"),
                "timeline_beats": [],
            }
        ir["subtitle_fx"] = shot_data.get("subtitle_fx", "")
        ir["audio_mix_notes"] = shot_data.get("audio_mix_notes", "")
        return ir

    def compile_shot(self, ir: Dict[str, Any]) -> Dict[str, Any]:
        """执行三轨分离编译：生图首帧 + 视频模型 + 后期工程轨"""
        routed_video_model = auto_route_model(ir) if self.target_model.lower() == "auto" else self.target_model
        return {
            "shot_id": ir.get("shot_id", "SHOT_01"),
            "routed_video_model": routed_video_model,
            "image_prompt": compile_image_prompt(ir, self.image_model),
            "video_prompt": compile_video_prompt(ir, routed_video_model),
            "engineering_track": compile_script_payload(ir),
        }


def _render_zpd_card(res: Dict[str, Any], preset_tip: str = "") -> str:
    """渲染面向非技术创作者的 ZPD 三步照抄卡片"""
    img = res["image_prompt"]
    vid = res["video_prompt"]
    eng = res["engineering_track"]
    img_label = _MODEL_LABELS.get(img["model"], img["model"])
    vid_label = _MODEL_LABELS.get(vid["model"], vid["model"])

    lines = [
        f"\n✨ 【{res['shot_id']} · 一句话看懂】",
        f"   风格：{eng.get('director_style') or '自定义风格'}",
        f"   生图推荐：{img_label}",
        f"   视频推荐：{vid_label}",
    ]
    vparams = vid.get("api_params", {})
    if vparams.get("duration_sec") and vparams.get("max_duration_sec"):
        dur_tag = "智能评估" if vparams.get("duration_auto_estimated") else "指定时长"
        pace_map = {"snappy": "利落紧凑 (防慢吞吞)", "fast": "高燃快节奏", "calm": "舒缓抒情"}
        pace_label = pace_map.get(vparams.get("pacing", "snappy"), vparams.get("pacing", "snappy"))
        lines.append(f"   本次时长：{vparams['duration_sec']}s（{dur_tag}，该模型单次上限 {vparams['max_duration_sec']}s） | 节奏：{pace_label}")
    if preset_tip:
        lines.append(f"   选型理由：{preset_tip}")

    lines.extend([
        "",
        f"📝 第 1 步 · 先画定妆图 / 首帧（复制去 {img['model']}）",
        "   " + img["prompt"],
    ])
    if img.get("negative_prompt"):
        lines.append(f"   🚫 不想要的元素（填入负向词框）：{img['negative_prompt']}")

    lines.extend([
        "",
        f"🎬 第 2 步 · 再生成视频（上传上一步的图片，复制去 {vid['model']}）",
        *[f"   {ln}" for ln in vid["prompt"].splitlines()],
    ])
    if vid.get("negative_prompt"):
        lines.append(f"   🚫 视频负向词：{vid['negative_prompt']}")

    lines.extend([
        "",
        "💡 第 3 步 · 避坑与声音提醒",
    ])
    if vparams.get("duration_warning"):
        lines.append(f"   - ⚠️ 时长提醒：{vparams['duration_warning']}")
    if vparams.get("freshness_required"):
        lines.append(f"   - 🌐 保鲜提醒：{vparams['freshness_warning']}")
    if vparams.get("beats_auto_generated"):
        lines.append("   - ⚡ 自动拆拍：已由导演+适配器按 ~2s 一拍自动补齐快节奏攻防骨架（防慢动作拖沓），无需你手动拆节拍。")
    if vparams.get("continuity_auto_locked"):
        lines.append("   - 🏛️ 自动锁背景：检测到大幅度甩镜，已自动注入固定背景建筑与光影约束，降低背景柱子/建筑闪烁。")
    for pw in vparams.get("preflight_warnings", []):
        lines.append(f"   - 🛡️ {pw}")
    if any(k in vid.get("prompt", "") for k in ("180-degree axis", "previous frame", "Continuity lock:", "screen-")):
        lines.append("   - 🔗 连贯性已启用：剪辑时记得配合 **30° 角度差法则** 和 **J-Cut/L-Cut（声音提前/延后 0.5–1.5s）** 让衔接更丝滑。")
    if vid["model"] == "wan_2.2":
        p = vid["api_params"]
        lines.append(
            f"   - Wan 2.2 参数建议：分辨率 `{p['resolution']}`，帧数 `{p['frames']}`，步数 `{p['steps']}`，CFG `{p['cfg']}`（蒸馏加速版改 `1.0`）。"
        )
        lines.append("   - 本地 Wan 2.2 没有原生声音，有台词请出片后用配音/口型工具合成。")
    if img["model"] == "flux":
        lines.append("   - FLUX 参数建议：CFG `3.5–5.0`，步数 `28–30`，不要把 `--ar` 写进提示词里。")
    if eng.get("music_policy", "none") == "none":
        lines.append("   - 已关闭模型自带配乐：出片后在剪辑软件里统一铺 BGM，多镜头拼接更和谐。")
    lines.append("   - 防变脸小窍门：连续生成超过 3~4 个镜头后，记得重新上传最开始的母版定妆图。")
    lines.append("   - 出片翻车排查（变脸/慢吞吞/乱码/口型不齐）：详见 `references/15_zpd_creator_quickstart_and_pitfalls.md`。")
    lines.append("   - 需要查看底层参数/JSON？在命令末尾加上 `--json` 即可展开专家视图。\n")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="确定性分镜提示词编译器 v2.1 (ZPD 三步卡片 + 多模型官方适配器)")
    parser.add_argument("--preset", help="新手快捷场景预设 (baby_daily / vertical_drama / modern_anime / cyber_action / wuxia_martial / product_ad)")
    parser.add_argument("--ir-json", help="直接读取 UnifiedShotIR JSON 文件路径（支持单对象或列表）")
    parser.add_argument("--director", "-d", default="arcane", help="主导导演流派 (ID 或别名)")
    parser.add_argument("--blend", "-b", default=None, help="辅助融合导演流派")
    parser.add_argument("--model", "-m", default="auto", help="视频目标模型 (auto / seedance / minimax / kling / veo / wan)")
    parser.add_argument("--image-model", "-i", default="flux", help="首帧生图目标模型 (flux / midjourney / nano_banana / gpt_image)")
    parser.add_argument("--mode", choices=["t2v", "i2v", "flf2v", "r2v"], default="", help="生成模式（留空时有参考图自动选 r2v）")
    parser.add_argument("--subject", default="the protagonist", help="核心主体描述")
    parser.add_argument("--action", "-s", default="stacking wooden blocks carefully with a gentle blink", help="单一核心动作描述")
    parser.add_argument("--scene", default="warm sunlit living room with wooden toys on a soft rug", help="场景环境描述")
    parser.add_argument("--dialogue", default="", help="原生对白台词")
    parser.add_argument("--voice-style", default="", help="音色与情绪 (如 warm gentle voice)")
    parser.add_argument("--music-policy", choices=["none", "ambient_only", "cinematic_score"], default="none", help="音乐策略")
    parser.add_argument("--duration", type=int, default=0, help="单镜秒数（0=按台词/动作智能评估最佳时长）")
    parser.add_argument("--pacing", choices=["snappy", "fast", "calm"], default="snappy", help="画面节奏（默认 snappy 利落紧凑防慢吞吞）")
    parser.add_argument("--ref", action="append", default=[], help="多模态参考资产标记 (如 @Image 1)")
    parser.add_argument("--multi-shot", action="store_true", help="将 JSON 分镜列表编译为原生多镜头提示词 (Kling 3.0 / Veo 3.1 / Seedance 2.5)")
    parser.add_argument("--validate-only", action="store_true", help="仅执行 Neuro-Symbolic IR Schema 校验并输出自愈反馈 JSON")
    parser.add_argument("--json", action="store_true", help="专家视图：以结构化 JSON 输出")

    args = parser.parse_args()

    # 若指定新手预设，自动填充最佳实践组合
    preset_tip = ""
    director = args.director
    blend = args.blend
    video_model = args.model
    image_model = args.image_model
    if args.preset:
        if args.preset in PRESET_SCENES:
            p = PRESET_SCENES[args.preset]
            director = p["archetype"]
            blend = p["blend"]
            if video_model == "auto":
                video_model = p["recommended_video"]
            image_model = p["recommended_image"]
            preset_tip = p["why"]
        else:
            print(f"⚠️ [Warning] 未找到预设 '{args.preset}'，可用预设：{', '.join(PRESET_SCENES.keys()) or '当前离线模式不可用'}。", file=sys.stderr)

    compiler = CinematicPromptCompiler(
        primary_director=director,
        blend_director=blend,
        target_model=video_model,
        image_model=image_model,
    )

    if args.ir_json:
        try:
            with open(args.ir_json, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            print(json.dumps({"status": "io_error", "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
            sys.exit(1)
        if isinstance(raw, list):
            if not raw:
                print(json.dumps({"status": "validation_failed", "error": "IR JSON 列表为空，无分镜可编译。"}, ensure_ascii=False, indent=2), file=sys.stderr)
                sys.exit(1)
            ir_list: List[Dict[str, Any]] = raw
        elif isinstance(raw, dict):
            ir_list = [raw]
        else:
            print(json.dumps({"status": "validation_failed", "error": f"IR JSON 顶层必须为对象或列表，当前为 {type(raw).__name__}。"}, ensure_ascii=False, indent=2), file=sys.stderr)
            sys.exit(1)
    else:
        ir_list = [
            compiler.build_ir_from_args({
                "subject": sanitize_visual_text(args.subject),
                "action": sanitize_visual_text(args.action),
                "environment": sanitize_visual_text(args.scene),
                "dialogue": args.dialogue,
                "reference_assets": args.ref,
                "mode": args.mode,
                "voice_style": args.voice_style,
                "music_policy": args.music_policy,
                "duration_sec": args.duration if args.duration > 0 else None,
                "pacing": args.pacing,
            })
        ]

    # 确定性 IR 校验门禁（Neuro-Symbolic 反馈闭环）
    validations = [validate_ir(ir) for ir in ir_list]
    has_errors = any(not v["valid"] for v in validations)
    if args.validate_only:
        print(json.dumps(validations if len(validations) > 1 else validations[0], ensure_ascii=False, indent=2))
        sys.exit(0 if not has_errors else 1)
    if has_errors:
        print(json.dumps({"status": "validation_failed", "details": validations}, ensure_ascii=False, indent=2), file=sys.stderr)
        sys.exit(1)
    for idx, v in enumerate(validations):
        for w in v["warnings"]:
            print(f"⚠️ [IR 校验提醒 #{idx+1}] {w}", file=sys.stderr)

    # 原生多镜头编排模式
    if args.multi_shot:
        ms_model = video_model if video_model != "auto" else "kling"
        ms_res = compile_multi_shot(ir_list, ms_model)
        if args.json:
            print(json.dumps(ms_res, ensure_ascii=False, indent=2))
        else:
            print(f"\n🎬 【原生多镜头提示词 ({ms_res['model']})】\n{ms_res['prompt']}\n")
        return

    results = [compiler.compile_shot(ir) for ir in ir_list]

    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0], ensure_ascii=False, indent=2))
    else:
        for res in results:
            print(_render_zpd_card(res, preset_tip))


if __name__ == "__main__":
    main()
