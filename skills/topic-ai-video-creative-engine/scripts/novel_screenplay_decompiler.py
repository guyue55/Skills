#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
长篇小说/文本智能解构器 v2.0 (Novel to Screenplay Decompiler)

升级要点:
1. 彻底移除“昆仑宗 / 混沌断剑”硬编码模板，改为基于真实输入文本动态抽取人物、对白、场景与五拍分镜。
2. 同步导出 `*_shots_ir.json`（标准 UnifiedShotIR 列表），可直接喂给
   `cinematic_prompt_compiler.py --ir-json` 打通全链路。
3. 状态机补齐 `08_continuity_state_machine_schema.md` 规定的六维字段，不再给所有角色乱发断剑。
4. `--input` 指向不存在文件时显式报错退出；提供 `--allow-creative-override` 真实开关严格模式。

用法:
    python3 scripts/novel_screenplay_decompiler.py --input chapter.txt --output-dir ./output --episode-id EP_001
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List


class NovelScreenplayDecompiler:
    """小说到短剧剧本、状态机、原著真值与 UnifiedShotIR 解构引擎"""

    def __init__(self, novel_text: str, episode_id: str = "EP_001", canonical_strict: bool = True):
        self.raw_text = novel_text.strip()
        self.episode_id = episode_id
        self.canonical_strict = canonical_strict
        self.paragraphs: List[str] = [p.strip() for p in self.raw_text.splitlines() if p.strip()]
        self.entities: Dict[str, Any] = {"characters": [], "scenes": [], "props": []}
        self.dialogues: List[str] = []

    def extract_entities(self) -> Dict[str, Any]:
        """从文本中真实抽取人物、对白与基础场景线索"""
        dialogue_pattern = r'([“"「])([^”"」]+)([”"」])'
        for p in self.paragraphs:
            for m in re.findall(dialogue_pattern, p):
                text = m[1].strip()
                if text:
                    self.dialogues.append(text)

        stop_words = {"突然", "随后", "只见", "刹那", "若是", "不知", "众人", "此刻", "此时", "话音"}
        char_candidates: List[str] = []
        for p in self.paragraphs:
            names = re.findall(r'([\u4e00-\u9fa5A-Za-z]{2,4})(?:冷笑|怒喝|拔剑|说道|沉声|低语|微笑|抬头|开口|握紧)', p)
            for name in names:
                if name not in stop_words and name not in char_candidates:
                    char_candidates.append(name)

        if not char_candidates:
            char_candidates = ["Protagonist"]

        character_list = []
        for idx, name in enumerate(char_candidates):
            character_list.append({
                "character_id": f"CHAR_{idx+1:02d}",
                "name": name,
                "role": "主要角色" if idx == 0 else "核心交互角色",
                "voice_id": f"Voice_{idx+1:02d}",
            })

        scene_hint = self.paragraphs[0][:60] if self.paragraphs else "unspecified scene"
        self.entities = {
            "characters": character_list,
            "scenes": [{"scene_id": f"{self.episode_id}_SCENE_01", "summary": scene_hint}],
            "total_paragraphs": len(self.paragraphs),
            "extracted_dialogues_count": len(self.dialogues),
        }
        return self.entities

    def generate_canonical_truth_matrix(self) -> Dict[str, Any]:
        """生成原著真值矩阵（仅记录真实抽取的对白，不伪造未出现金句）"""
        iconic_quotes = [
            {"exact_quote": d, "preservation_level": "MUST_KEEP_VERBATIM"}
            for d in self.dialogues[:5]
        ]
        return {
            "adaptation_mode": "STRICT_CANONICAL" if self.canonical_strict else "CREATIVE_OVERRIDE",
            "unalterable_core_facts": [
                "核心人设动机、道德底线与人物关系不可未经授权篡改",
                "核心冲突因果链与结局走向严格忠实原文",
            ],
            "forbidden_distortions": [
                "下跪求饶",
                "突然爱上了",
                "凭空获得神力",
            ],
            "iconic_quotes_found": iconic_quotes,
        }

    def decompose_into_90s_beats(self) -> Dict[str, Any]:
        """按输入段落动态切分为 90s 五拍结构（不强行套用无关仙侠示例）"""
        beat_meta = [
            ("生死钩 (Hook)", "00:00 - 00:03", "开场前置核心冲突或高辨识度画面", "close-up", 3),
            ("冲突蓄压 (Tension)", "00:03 - 00:25", "交代空间站位、施压与信息差", "wide shot", 6),
            ("爽点反转 (Payoff)", "00:25 - 00:65", "情绪或动作爆发，局势反转", "medium shot", 6),
            ("情绪余韵 (Rest)", "00:65 - 00:80", "保留呼吸留白与角色反应", "close-up", 5),
            ("悬崖断点 (Cliffhanger)", "00:80 - 00:90", "留出悬念或未知变化引向下一集", "wide shot", 5),
        ]

        paras = self.paragraphs or ["待由 AI 补充具体场景画面"]
        n = len(paras)
        breakdown = []
        shots_ir: List[Dict[str, Any]] = []
        lead_name = self.entities["characters"][0]["name"] if self.entities["characters"] else "Protagonist"
        scene_env = self.entities["scenes"][0]["summary"] if self.entities["scenes"] else "unspecified environment"

        for idx, (b_name, trange, goal, shot_size, dur) in enumerate(beat_meta):
            p_start = min(n - 1, (idx * n) // 5)
            p_end = max(p_start + 1, min(n, ((idx + 1) * n) // 5))
            snippet = " ".join(paras[p_start:p_end])[:180]
            dial = self.dialogues[idx] if idx < len(self.dialogues) else ""
            shot_id = f"{self.episode_id}_S{idx+1:02d}"

            breakdown.append({
                "beat_index": idx + 1,
                "beat_name": b_name,
                "time_range": trange,
                "dramatic_goal": goal,
                "source_excerpt": snippet,
                "shots": [{
                    "shot_id": shot_id,
                    "shot_type": shot_size,
                    "action": snippet,
                    "dialogue": dial,
                    "duration_sec": dur,
                }],
            })

            shots_ir.append({
                "shot_id": shot_id,
                "shot_size": shot_size,
                "camera_angle": "eye-level",
                "camera_movement": "subtle push-in" if "close" in shot_size else "steady tracking shot",
                "subject": lead_name,
                "action": snippet,
                "environment": scene_env,
                "lighting": "natural cinematic lighting matching the scene mood",
                "medium": "35mm live-action cinema, natural film grain",
                "optics": "50mm prime lens, natural depth of field",
                "aspect_ratio": "9:16",
                "duration_sec": dur,
                "mode": "t2v",
                "dialogue": dial,
                "music_policy": "none",
                "ambient_audio": "natural environmental ambience matching the scene",
            })

        return {
            "episode_id": self.episode_id,
            "target_duration_sec": 90,
            "canonical_fidelity": "STRICT_CANONICAL" if self.canonical_strict else "CREATIVE_OVERRIDE",
            "note": "本表为结构化初拆骨架；正式成片建议由 AI 大脑根据剧情精写英文视觉/微表情后，再交由 cinematic_prompt_compiler.py --ir-json 编译。",
            "beat_breakdown": breakdown,
            "shots_ir": shots_ir,
        }

    def generate_initial_state_machine(self) -> Dict[str, Any]:
        """生成对齐 08_continuity_state_machine_schema.md 的初始状态机（不强塞虚构武器）"""
        char_states = {}
        for char in self.entities.get("characters", []):
            char_states[char["character_id"]] = {
                "name": char["name"],
                "role": char["role"],
                "biological_age_tier": "待由 AI 按原著阶段锁定",
                "class_evolution_stage": "initial",
                "power_manifestation_tier": "baseline",
                "corruption_level": 0,
                "costume_version": "default_v1",
                "permanent_scars": [],
                "equipped_props": [],
            }
        return {
            "project_id": "Drama_Production_Master",
            "current_episode": self.episode_id,
            "character_states": char_states,
            "scene_states": {s["scene_id"]: {"summary": s["summary"], "damage_history": []} for s in self.entities.get("scenes", [])},
            "prop_registry": {},
        }


def main():
    parser = argparse.ArgumentParser(description="长篇小说/文本智能解构器 v2.0 (Novel to Screenplay Decompiler)")
    parser.add_argument("--input", "-i", help="输入小说文本文件路径（不传则使用内置样本；传入不存在路径直接报错）")
    parser.add_argument("--output-dir", "-o", default="output", help="输出目录路径")
    parser.add_argument("--episode-id", "-e", default="EP_001", help="目标剧集 ID")
    parser.add_argument("--allow-creative-override", action="store_true", help="显式关闭严格原著锁定模式")

    args = parser.parse_args()
    canonical_strict = not args.allow_creative_override

    if args.input:
        in_path = Path(args.input)
        if not in_path.exists():
            print(f"❌ 错误: 未找到输入文件 '{args.input}'", file=sys.stderr)
            sys.exit(1)
        raw_text = in_path.read_text(encoding="utf-8")
        print(f"📖 读取输入文件: {args.input} ({len(raw_text)} 字)")
    else:
        raw_text = (
            "雨夜的茶餐厅里，旧吊扇缓慢转动。陈默坐在靠窗的卡座里，手指轻轻叩击着瓷杯边缘。\n"
            "“你确定要把这份名单交出去？”阿辉低声问道，眼神瞥向门口晃动的人影。\n"
            "陈默没有立刻回答，只是抬头直视阿辉的眼睛，将牛皮纸袋缓缓推过桌面。\n"
            "“有些账，今天必须算清楚。”\n"
            "门铃清脆响起，两个撑着黑伞的陌生男人推门而入，雨水顺着伞尖滴落在地面上。"
        )
        print("ℹ️ 未指定 --input，使用内置现代悬疑样本演示解构...")

    decompiler = NovelScreenplayDecompiler(raw_text, episode_id=args.episode_id, canonical_strict=canonical_strict)
    entities = decompiler.extract_entities()
    canonical_truth = decompiler.generate_canonical_truth_matrix()
    beats = decompiler.decompose_into_90s_beats()
    shots_ir = beats.pop("shots_ir")
    beats["canonical_truth_matrix"] = canonical_truth
    state_machine = decompiler.generate_initial_state_machine()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    beats_file = out_dir / f"{args.episode_id}_beats_breakdown.json"
    beats_file.write_text(json.dumps(beats, ensure_ascii=False, indent=2), encoding="utf-8")
    state_file = out_dir / f"{args.episode_id}_state_machine.json"
    state_file.write_text(json.dumps(state_machine, ensure_ascii=False, indent=2), encoding="utf-8")
    ir_file = out_dir / f"{args.episode_id}_shots_ir.json"
    ir_file.write_text(json.dumps(shots_ir, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"✅ 解构完成 (严格原著模式: {canonical_strict})！")
    print(f"  📊 抽取人物: {len(entities.get('characters', []))} 个 | 对白: {entities.get('extracted_dialogues_count', 0)} 条")
    print(f"  🎬 90s 节拍表: {beats_file}")
    print(f"  🔒 状态机: {state_file}")
    print(f"  🧩 UnifiedShotIR 骨架 (可直接喂给 cinematic_prompt_compiler.py --ir-json): {ir_file}")


if __name__ == "__main__":
    main()
