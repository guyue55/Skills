#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
确定性分镜提示词编译器 v2.0 (Cinematic Prompt Compiler)

架构升级:
1. 统一消费 `UnifiedShotIR`（支持直接联动 `director_synthesizer.py` 生成 11 大系 120 流派 IR，
   或通过 `--ir-json` 读取外部 JSON 分镜/解构文件，消除强耦合）。
2. 内置规则驱动的异构模型路由器 (`auto_route_model`)：按镜头特征自动路由至
   Seedance 2.5 / MiniMax H3 / Kling 3.0 / Veo 3.1 / Wan 2.2。
3. 调用 `prompt_adapters.py` 输出三轨分离的干净结果：
   - 生图首帧提示词 (Flux / Midjourney v7 / Nano Banana / GPT-Image)
   - 视频提示词 (Seedance 2.5 / MiniMax H3 / Kling 3.0 / Veo 3.1 / Wan 2.2)
   - 后期字幕与混音工程轨 (`ScriptAdapter`，绝不污染模型视觉提示词)

用法:
    python3 cinematic_prompt_compiler.py --director arcane --blend mielgo --subject "a young inventor" --action "adjusting brass goggles" --scene "rainy neon alley" --model auto --image-model flux
    python3 cinematic_prompt_compiler.py --ir-json shots.json --model minimax_h3
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from prompt_adapters import (
    compile_image_prompt,
    compile_script_payload,
    compile_video_prompt,
    sanitize_visual_text,
)

# 可选联动 topic-director-cinematic-master 120 大流派合成器（无强依赖，缺失时平滑降级）
_SYNTHESIZER_DIR = Path(__file__).resolve().parents[2] / "topic-director-cinematic-master" / "scripts"
if _SYNTHESIZER_DIR.exists() and str(_SYNTHESIZER_DIR) not in sys.path:
    sys.path.insert(0, str(_SYNTHESIZER_DIR))

try:
    from director_synthesizer import build_shot_ir
except ImportError:
    build_shot_ir = None


def auto_route_model(ir: Dict[str, Any]) -> str:
    """
    规则驱动的异构视频模型智能路由器 (将 07_model_routing_and_anti_stiffness.md 规则代码化)
    """
    text = " ".join([
        str(ir.get("action", "")),
        str(ir.get("environment", "")),
        str(ir.get("shot_size", "")),
        str(ir.get("camera_movement", "")),
    ]).lower()
    refs = ir.get("reference_assets", [])
    dialogue = (ir.get("dialogue") or "").strip()
    dur = int(ir.get("duration_sec", 5))

    if refs or dur > 10 or any(k in text for k in ["武打", "对拆", "combat", "choreography", "multi-character"]):
        return "seedance"
    if dialogue or any(k in text for k in ["blink", "micro-expression", "smile", "碰撞", "shatter", "对话"]):
        return "minimax"
    if any(k in text for k in ["destruction", "explosion", "碎裂", "水火", "fluid", "布料"]):
        return "kling"
    if any(k in text for k in ["aerial", "oner", "一镜到底", "shuttle", "vast", "宏观"]):
        return "veo"
    return "wan"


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
        """构建标准 UnifiedShotIR 字典（优先调用 120 流派合成器，离线降级为通用 IR）"""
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
                duration_sec=int(shot_data.get("duration_sec", 5)),
                reference_assets=shot_data.get("reference_assets", []),
            )
            ir = ir_obj.to_dict()
        else:
            ir = {
                "shot_id": shot_data.get("shot_id", "SHOT_01"),
                "shot_size": shot_data.get("shot_size", "medium shot"),
                "camera_angle": shot_data.get("camera_angle", "eye-level"),
                "camera_movement": shot_data.get("camera_movement", "smooth tracking push-in"),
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
                "duration_sec": int(shot_data.get("duration_sec", 5)),
                "dialogue": shot_data.get("dialogue", ""),
                "ambient_audio": shot_data.get("ambient_audio", "natural ambience"),
                "reference_assets": shot_data.get("reference_assets", []),
            }

        # 保留用户自定义工程轨信息，但绝不混入视觉 Prompt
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


def main():
    parser = argparse.ArgumentParser(description="确定性分镜提示词编译器 v2.0 (UnifiedShotIR -> 多模型适配器)")
    parser.add_argument("--ir-json", help="直接读取 UnifiedShotIR JSON 文件路径（支持单对象或列表）")
    parser.add_argument("--director", "-d", default="arcane", help="主导导演流派 (支持 11 大系 120 流派 ID 或别名)")
    parser.add_argument("--blend", "-b", default=None, help="辅助融合导演流派")
    parser.add_argument("--model", "-m", default="auto", help="视频目标模型 (auto / seedance / minimax / kling / veo / wan)")
    parser.add_argument("--image-model", "-i", default="flux", help="首帧生图目标模型 (flux / midjourney / nano_banana / gpt_image)")
    parser.add_argument("--subject", default="a curious toddler in soft knitwear", help="核心主体描述")
    parser.add_argument("--action", "-s", default="stacking wooden blocks carefully with a gentle blink", help="单一核心动作描述")
    parser.add_argument("--scene", default="warm sunlit living room with wooden toys on a soft rug", help="场景环境描述")
    parser.add_argument("--dialogue", default="", help="原生对白台词")
    parser.add_argument("--ref", action="append", default=[], help="多模态参考资产标记 (如 @Image 1)")
    parser.add_argument("--json", action="store_true", help="以结构化 JSON 输出编译结果")

    args = parser.parse_args()
    compiler = CinematicPromptCompiler(
        primary_director=args.director,
        blend_director=args.blend,
        target_model=args.model,
        image_model=args.image_model,
    )

    if args.ir_json:
        with open(args.ir_json, "r", encoding="utf-8") as f:
            raw = json.load(f)
        ir_list: List[Dict[str, Any]] = raw if isinstance(raw, list) else [raw]
    else:
        ir_list = [
            compiler.build_ir_from_args({
                "subject": sanitize_visual_text(args.subject),
                "action": sanitize_visual_text(args.action),
                "environment": sanitize_visual_text(args.scene),
                "dialogue": args.dialogue,
                "reference_assets": args.ref,
            })
        ]

    results = [compiler.compile_shot(ir) for ir in ir_list]

    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0], ensure_ascii=False, indent=2))
    else:
        for res in results:
            print(f"\n🎬 [{res['shot_id']}] 自动路由视频模型: {res['routed_video_model']}")
            print("=" * 60)
            print(f"🖼️  [生图首帧 Prompt ({res['image_prompt']['model']})]:\n{res['image_prompt']['prompt']}")
            if res["image_prompt"].get("negative_prompt"):
                print(f"🚫 [生图负向词]: {res['image_prompt']['negative_prompt']}")
            print("-" * 60)
            print(f"🎥 [视频生成 Prompt ({res['video_prompt']['model']})]:\n{res['video_prompt']['prompt']}")
            if res["video_prompt"].get("negative_prompt"):
                print(f"🚫 [视频负向词]: {res['video_prompt']['negative_prompt']}")
            print("-" * 60)
            print(f"🎚️  [后期工程轨 (不进入模型 Prompt)]: {json.dumps(res['engineering_track'], ensure_ascii=False)}")
            print("=" * 60)


if __name__ == "__main__":
    main()
