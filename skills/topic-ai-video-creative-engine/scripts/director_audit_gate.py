#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导演 Agent 8 维度全景质检探针 v2.0 (中英双语 + 真值矩阵对账 + JSON 支持)

升级要点:
1. 全面支持【中文 + 英文】双语提示词质检，避免对 `prompt_adapters.py` 英文产出误判扣分。
2. 真正接入 `--truth` 原著真值矩阵参与 `canonical_fidelity` 评分（校验 forbidden_distortions 与必保金句）。
3. 补全禁用工程参数（f/1.2 ~ f/22、震屏、快门、ISO、FOV）与劣化废词（8k、masterpiece 等）检测。
4. `--file` / `--truth` 不存在时显式报错退出；支持解析 JSON / IR 列表 / 纯文本。
5. 收紧 `pacing_and_rest` 未命中时评分（由虚高 85 调整为 70），如实反映缺口。
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


class DirectorAuditGate:
    """导演 Agent 8 维度全景质检探针（中英双语 + 防魔改真值对账）"""

    ABSTRACT_EMOTIONS = [
        "很愤怒", "非常悲伤", "极度恐惧", "很开心", "得意洋洋", "咬牙切齿",
        "充满仇恨", "震惊", "吓傻了", "感觉很爽", "痛苦万分",
        "very angry", "very sad", "extremely scared",
    ]

    DEFAULT_DISTORTIONS = [
        (r"下跪求饶|痛哭流涕求放过", "主角人设发生软弱漂移，违背原著真值！"),
        (r"突然爱上了|暗生情愫|深情对视并拥抱", "检测到疑似未经授权的感情戏魔改！"),
        (r"凭空获得神力|系统突然送大招", "检测到未经铺垫的战力机械降神违规！"),
    ]

    FORBIDDEN_PARAMS = [
        r"\bf/(?:1\.2|1\.4|1\.8|2\.0|2\.8|4|5\.6|8|11|16|22)\b",
        r"震屏\s*\d+%", r"快门\s*1/\d+", r"\bISO\s*\d+\b",
        r"\bFOV\s*\d+\b", r"速度\s*\d+m/s",
    ]
    BUZZWORDS = [
        r"\b8k\b", r"\b4k master\b", r"\bmasterpiece\b",
        r"\bhyper-?detailed\b", r"\bunreal engine 5\b",
    ]

    def __init__(self, canonical_truth: Optional[Dict[str, Any]] = None):
        self.canonical_truth = canonical_truth or {}
        self.weights = {
            "spatial_readability": 0.10,
            "camera_comfort": 0.10,
            "kinetic_impact": 0.15,
            "facs_performance": 0.15,
            "pacing_and_rest": 0.10,
            "visual_consistency": 0.15,
            "canonical_fidelity": 0.15,
            "technical_compliance": 0.10,
        }

    def audit_single_prompt(self, prompt: str) -> Dict[str, Any]:
        """对单段提示词执行 8 维度中英双语体检"""
        low = prompt.lower()
        scores: Dict[str, int] = {}
        issues: List[str] = []
        suggestions: List[str] = []

        # 1. 空间可读性 (中英双语)
        spatial_kw = [
            "大殿", "石柱", "地面", "台阶", "悬崖", "祭坛", "墙壁", "门前", "中央", "地标", "房间", "窗", "巷",
            "room", "street", "alley", "desk", "table", "window", "floor", "cliff", "hall", "nursery", "forest", "in ", "set in",
        ]
        if any(kw in low for kw in spatial_kw):
            scores["spatial_readability"] = 95
        else:
            scores["spatial_readability"] = 65
            issues.append("缺失明确的空间参照物或场景环境，易导致背景漂浮。")
            suggestions.append("补充具体场景与前景/背景参照物（如 oak floorboards, wooden desk, 石柱前）。")

        # 2. 运镜舒适度 (中英双语)
        cam_kw = [
            "camera", "机位", "镜头", "推", "拉", "摇", "跟拍", "固定",
            "push-in", "push in", "pull-out", "dolly", "tracking", "pan", "tilt", "close-up", "wide shot", "medium shot",
        ]
        if any(kw in low for kw in cam_kw):
            scores["camera_comfort"] = 92
        else:
            scores["camera_comfort"] = 68
            issues.append("未明确指定景别或摄影机运动轨迹。")
            suggestions.append("补充景别与运镜（如 medium close-up, slow push-in）。")

        # 3. 动作力学 (中英双语)
        kinetic_kw = [
            "发力", "肌肉", "形变", "飞溅", "崩碎", "震颤", "后撤", "惯性", "斩断", "倒退", "挥出", "迈步", "伸手", "拍手",
            "walk", "run", "jump", "stack", "crawl", "reach", "turn", "push", "slap", "swing", "weight", "inertia", "splash", "crashing", "streaming",
        ]
        k_count = sum(1 for kw in kinetic_kw if kw in low)
        if k_count >= 2:
            scores["kinetic_impact"] = 95
        elif k_count == 1:
            scores["kinetic_impact"] = 80
            suggestions.append("可再补充次级动态或受力细节（如衣摆滞后、脚下压痕、木块轻晃）。")
        else:
            scores["kinetic_impact"] = 55
            issues.append("动作描述缺乏具体物理动词或力学反馈。")

        multi_actions = re.findall(r"(?:然后|接着|随后|之后|紧接着|\bthen\b|\bafter that\b)", low)
        if len(multi_actions) >= 2:
            scores["kinetic_impact"] = max(30, scores["kinetic_impact"] - 20)
            issues.append("单镜内包含过多串联动作词（违背单镜单动作原则），建议拆镜。")

        # 4. FACS 微表情与眼神生命 (中英双语)
        found_abs = [w for w in self.ABSTRACT_EMOTIONS if w in low]
        facs_kw = [
            "咬肌", "眼眸", "瞳孔", "下唇", "喉结", "呼吸", "冷汗", "指节", "视线", "眉头", "眨眼", "微笑", "笑",
            "blink", "gaze", "eye", "smile", "giggle", "breath", "jaw", "brow", "expression", "lip",
        ]
        if found_abs:
            scores["facs_performance"] = 50
            issues.append(f"发现抽象情绪词: {', '.join(found_abs)}。")
            suggestions.append("改写为具体面部/眼神动作（如 subtle blink, jaw clenches, wide toothy smile）。")
        elif any(kw in low for kw in facs_kw):
            scores["facs_performance"] = 95
        else:
            scores["facs_performance"] = 72
            suggestions.append("加入眨眼、视线或呼吸等微小生命感描写，防止假人僵硬感。")

        # 5. 节奏留白与呼吸感 (收紧未命中时默认分)
        pacing_kw = [
            "呼吸", "停顿", "飘落", "凝视", "留白", "缓缓",
            "pause", "settl", "gentle", "slowly", "softly", "linger", "breath", "timeline", "shot 1", "[0",
        ]
        if any(kw in low for kw in pacing_kw):
            scores["pacing_and_rest"] = 95
        else:
            scores["pacing_and_rest"] = 70
            suggestions.append("建议增加节奏控制词或留白停顿（如 pause, slowly, [0–3s] 时间线）。")

        # 6. 视觉一致性与参考锁 (中英双语)
        age_kw = ["岁", "少年", "青年", "中年", "老者", "宝宝", "幼童", "month-old", "year-old", "young", "elder", "toddler", "adult"]
        anchor_kw = ["【主体】", "主角", "身着", "@image", "@lead", "@", "subject 1", "subject:", "wearing", "in "]
        has_age = any(kw in low for kw in age_kw)
        has_anchor = any(kw in low for kw in anchor_kw)
        if has_anchor and has_age:
            scores["visual_consistency"] = 98
        elif has_anchor:
            scores["visual_consistency"] = 85
            suggestions.append("可补充角色年龄/骨相特征（如 14-month-old toddler / 25-year-old）防止年龄漂移。")
        else:
            scores["visual_consistency"] = 70
            issues.append("缺少角色主体锁或 @Image 参考锚点。")

        # 7. 原著忠实度与防魔改对账（真正使用 self.canonical_truth）
        fidelity_issues: List[str] = []
        for pattern, msg in self.DISTORTION_PATTERNS_LIST():
            if re.search(pattern, prompt):
                fidelity_issues.append(msg)
        for bad_str in self.canonical_truth.get("forbidden_distortions", []):
            if isinstance(bad_str, str) and bad_str.strip() and bad_str in prompt:
                fidelity_issues.append(f"触碰原著真值禁区: '{bad_str}'")

        # 检查是否保留了至少一条原著关键金句（仅当传入 truth 且存在 iconic_quotes_found）
        missing_quote_warn = False
        quotes = self.canonical_truth.get("iconic_quotes_found", [])
        if quotes and isinstance(quotes, list):
            quote_texts = [q.get("exact_quote", "") for q in quotes if isinstance(q, dict) and q.get("exact_quote")]
            if quote_texts and not any(qt in prompt for qt in quote_texts):
                missing_quote_warn = True
                suggestions.append("当前分镜未包含原著真值矩阵中的必保台词，若本镜有对白请核对是否忠实原文。")

        if fidelity_issues:
            scores["canonical_fidelity"] = 40
            for fi in fidelity_issues:
                issues.append(f"🚨 防魔改警报: {fi}")
        elif missing_quote_warn:
            scores["canonical_fidelity"] = 82
        else:
            scores["canonical_fidelity"] = 98

        # 8. 声画与技术合规（禁用工程参数 + 劣化废词）
        bad_hits = []
        for p in self.FORBIDDEN_PARAMS + self.BUZZWORDS:
            bad_hits.extend(re.findall(p, prompt, re.IGNORECASE))
        if bad_hits:
            scores["technical_compliance"] = 55
            issues.append(f"发现未脱敏工程参数或劣化废词: {', '.join(bad_hits)}。")
            suggestions.append("请先通过 prompt_adapters.py 自动清洗废词并转换光学参数。")
        else:
            scores["technical_compliance"] = 95

        total = sum(scores[k] * self.weights[k] for k in scores)
        status = "✅ 准予出片 (PASS)" if total >= 85 else ("⚠️ 需局部修镜 (WARN)" if total >= 70 else "❌ 驳回重构 (FAIL)")
        return {
            "total_score": round(total, 1),
            "status": status,
            "dimension_scores": scores,
            "issues": issues,
            "suggestions": suggestions,
        }

    def DISTORTION_PATTERNS_LIST(self):
        return self.DEFAULT_DISTORTIONS

    def generate_markdown_report(self, audit_result: Dict[str, Any]) -> str:
        """生成 Markdown 格式诊断报告"""
        res = audit_result
        s = res["dimension_scores"]
        rows = [
            ("1. 空间可读性 (地标与环境)", "10%", s["spatial_readability"]),
            ("2. 运镜舒适度 (景别与运动)", "10%", s["camera_comfort"]),
            ("3. 动作力学直觉 (受力与形变)", "15%", s["kinetic_impact"]),
            ("4. FACS 微表情 (微肌肉与眼神)", "15%", s["facs_performance"]),
            ("5. 节奏留白与呼吸感", "10%", s["pacing_and_rest"]),
            ("6. 视觉一致性 (角色与年龄锁)", "15%", s["visual_consistency"]),
            ("7. 原著忠实度 (防魔改对账)", "15%", s["canonical_fidelity"]),
            ("8. 声画与技术合规 (去废词/脱敏)", "10%", s["technical_compliance"]),
        ]
        table = "\n".join(f"| {name} | {w} | {val} | {'✅' if val >= 85 else '⚠️'} |" for name, w, val in rows)
        md = (
            f"# 🎬 导演 Agent 8 维度全景质检报告 v2.0\n\n"
            f"**综合评定**: `{res['status']}`  \n"
            f"**最终加权得分**: `{res['total_score']} / 100`\n\n"
            f"### 📊 维度得分明细\n"
            f"| 审计维度 | 权重 | 得分 | 状态 |\n| :--- | :--- | :--- | :--- |\n{table}\n"
        )
        if res["issues"]:
            md += "\n### 🚨 拦截的问题\n" + "".join(f"- ❌ {i}\n" for i in res["issues"])
        if res["suggestions"]:
            md += "\n### 💡 优化建议\n" + "".join(f"- 💡 {i}\n" for i in res["suggestions"])
        return md


def _extract_prompt_text_from_file(path: Path) -> str:
    """支持纯文本或 JSON（如编译器输出的 prompt 字段/IR 列表）"""
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        data = json.loads(raw)
        if isinstance(data, dict):
            if "video_prompt" in data and isinstance(data["video_prompt"], dict):
                return str(data["video_prompt"].get("prompt", ""))
            return " ".join(str(data.get(k, "")) for k in ("subject", "action", "environment", "lighting", "dialogue"))
        if isinstance(data, list):
            parts = []
            for item in data:
                if isinstance(item, dict):
                    parts.append(" ".join(str(item.get(k, "")) for k in ("subject", "action", "environment", "dialogue")))
            return "\n".join(parts)
    return raw


def main():
    parser = argparse.ArgumentParser(description="导演 Agent 8 维度全景质检探针 v2.0")
    parser.add_argument("--prompt", "-p", help="待质检的单镜头提示词文本")
    parser.add_argument("--file", "-f", help="待质检的分镜或 JSON 文件路径")
    parser.add_argument("--truth", "-t", help="原著真值矩阵 JSON 文件路径")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON 报告")
    args = parser.parse_args()

    canonical_data: Optional[Dict[str, Any]] = None
    if args.truth:
        t_path = Path(args.truth)
        if not t_path.exists():
            print(f"❌ 错误: 未找到真值矩阵文件 '{args.truth}'", file=sys.stderr)
            sys.exit(1)
        canonical_data = json.loads(t_path.read_text(encoding="utf-8"))

    probe = DirectorAuditGate(canonical_truth=canonical_data)

    if args.prompt:
        target_prompt = args.prompt
    elif args.file:
        f_path = Path(args.file)
        if not f_path.exists():
            print(f"❌ 错误: 未找到输入文件 '{args.file}'", file=sys.stderr)
            sys.exit(1)
        target_prompt = _extract_prompt_text_from_file(f_path)
    else:
        target_prompt = (
            "Scene: medium close-up in warm sunlit living room with wooden toys, soft golden window light.\n"
            "Timeline: [0–3s] @Image 1 a 14-month-old chubby toddler toddling slowly, blinking naturally and smiling.\n"
            "Camera: gentle slow push-in."
        )
        print("ℹ️ 使用内置英文示范样本执行质检...\n", file=sys.stderr)

    result = probe.audit_single_prompt(target_prompt)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(probe.generate_markdown_report(result))


if __name__ == "__main__":
    main()
