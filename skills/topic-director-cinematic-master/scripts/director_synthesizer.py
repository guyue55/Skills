#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导演级视听合成器与统一中间层 (Director Synthesizer & UnifiedShotIR v2.0)

架构说明 (Anti-Bloat & SSOT):
1. 11 大系 120 大流派与 213 个别名从 `../assets/archetypes_registry.json` 单一真值源动态加载，
   消除 1200+ 行代码内硬编码大字典。
2. 引入标准统一分镜中间层 `UnifiedShotIR`，严格隔离【视觉画面】、【原生音画对白】与【后期混音工程轨】，
   彻底杜绝 `-10dB`、`8K`、`masterpiece` 等工程参数与劣化词污染 AI 生图/视频提示词。
3. 完整实现 `storyboard`、`action`、`script`、`prompt`、`audit`、`compile`、`list`、`test` 全模式。

用法:
    python3 director_synthesizer.py --mode list
    python3 director_synthesizer.py --mode storyboard --archetype bluey_toddler_pov_play --title "晨间搭积木" --desc "宝宝把蓝色积木叠高"
    python3 director_synthesizer.py --mode prompt --archetype arcane --blend mielgo --desc "雨夜巷口对峙" --json
"""

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

# 静态资产路径 (单一真值源)
_ASSETS_FILE = Path(__file__).resolve().parent.parent / "assets" / "archetypes_registry.json"


def _load_registry() -> Dict[str, Any]:
    """从唯一真值源 JSON 加载全部流派与别名映射"""
    if not _ASSETS_FILE.exists():
        raise FileNotFoundError(f"未找到流派注册表资产文件: {_ASSETS_FILE}")
    with _ASSETS_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


_REGISTRY = _load_registry()
ALL_DIRECTOR_ARCHETYPES: Dict[str, Dict[str, Any]] = _REGISTRY.get("archetypes", {})
ALIAS_MAPPING: Dict[str, str] = _REGISTRY.get("aliases", {})


@dataclass
class UnifiedShotIR:
    """
    统一分镜中间表示 (Unified Shot Intermediate Representation)
    用于衔接导演流派合成器与下游多模型提示词适配器 (Image/Video/Script Adapters)。
    """
    shot_id: str = "SHOT_01"
    shot_size: str = "medium shot"
    camera_angle: str = "eye-level"
    camera_movement: str = "smooth tracking push-in"
    subject: str = ""
    action: str = ""
    environment: str = ""
    lighting: str = ""
    medium: str = "35mm live-action cinema, natural film grain"
    optics: str = "50mm prime lens, natural depth of field"
    aspect_ratio: str = "16:9"
    fps: str = "24fps"
    negative_constraints: str = "CGI plastic skin, deformed hands, floating props, temporal flicker"
    director_style: str = ""
    blend_style: str = ""
    duration_sec: int = 5
    # 原生音画字段 (供 Seedance 2.5 / MiniMax H3 / Veo 3 使用)
    dialogue: str = ""
    ambient_audio: str = ""
    # 多模态参考资产槽位 (如 ["@Image 1", "@Video 1"])
    reference_assets: List[str] = field(default_factory=list)
    # 2026 官方多模态生成模式与音画精细控制字段
    mode: str = "t2v"              # "t2v" | "i2v" | "flf2v" (首尾帧) | "r2v" (多资产参考)
    voice_style: str = ""          # 音色/情绪/口音 (如 "warm gentle voice")
    music_policy: str = "none"     # "none" | "ambient_only" | "cinematic_score"
    timeline_beats: List[Dict[str, Any]] = field(default_factory=list)
    # 后期工程轨 (仅供剧本表与混音脚本使用，绝不进入生图/视频 Prompt)
    subtitle_fx: str = ""
    audio_mix_notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为标准字典"""
        return asdict(self)


# ZPD 第一层（小白默认入口）：6 大高频黄金场景预设，避免新手直接面对 120 个流派 ID
PRESET_SCENES: Dict[str, Dict[str, Any]] = {
    "baby_daily": {
        "label": "温馨家庭 / 宝宝日常",
        "archetype": "joe_brumm_bluey_family",
        "blend": "naoko_yamada_kyoto_bokeh_intimacy",
        "recommended_video": "minimax_h3",
        "recommended_image": "nano_banana",
        "why": "60cm 幼童平视 + 柔和奶油光影，MiniMax H3 擅长微表情与自然动作，声音细腻治愈。",
    },
    "vertical_drama": {
        "label": "抖音/红果 9:16 爆款短剧",
        "archetype": "micro_drama_hook_reversal",
        "blend": None,
        "recommended_video": "kling",
        "recommended_image": "flux",
        "why": "原生竖屏构图与强情绪反转，Kling 3.0 支持最多 6 镜原生对话切镜。",
    },
    "modern_anime": {
        "label": "当代前沿治愈 / 2.5D 动画",
        "archetype": "chris_sanders_wild_robot_impressionism",
        "blend": "naoko_yamada_kyoto_bokeh_intimacy",
        "recommended_video": "seedance",
        "recommended_image": "midjourney",
        "why": "印象派厚涂质感 + 极浅景深微动作，Midjourney v7 定风格图后交 Seedance 保持画风稳定。",
    },
    "cyber_action": {
        "label": "赛博朋克 / 2.5D 高燃大片",
        "archetype": "fortiche_arcane_painterly_2_5d",
        "blend": "alberto_mielgo_stylized_realism",
        "recommended_video": "seedance",
        "recommended_image": "flux",
        "why": "双城之战厚涂光影 + 手持临场感，Seedance 2.5 适合多资产引用与复杂运镜。",
    },
    "wuxia_martial": {
        "label": "热血武侠 / 江湖对决",
        "archetype": "tsui_hark_fantasy",
        "blend": "johnnie_to_noir",
        "recommended_video": "kling",
        "recommended_image": "midjourney",
        "why": "凌厉凌空身法 + 银河几何站位，Kling 3.0 物理布料与肢体碰撞表现扎实。",
    },
    "product_ad": {
        "label": "产品商业广告 / 质感展示",
        "archetype": "villeneuve_monumental_minimalism",
        "blend": None,
        "recommended_video": "minimax_h3",
        "recommended_image": "flux",
        "why": "克制高级光影与宏大比例感，MiniMax H3 时间线适合产品材质、水珠与慢推镜头。",
    },
}


def list_presets() -> str:
    """输出面向新手的 6 大黄金场景预设（ZPD L1 渐进披露入口）"""
    lines = ["# 🌟 6 大高频黄金场景预设（新手推荐直接选，无需背 120 个流派）\n"]
    for key, p in PRESET_SCENES.items():
        lines.append(
            f"- **`{key}` · {p['label']}**\n"
            f"  - 推荐生图：`{p['recommended_image']}` → 推荐视频：`{p['recommended_video']}`\n"
            f"  - 为什么这么选：{p['why']}"
        )
    lines.append("\n> 进阶用户可使用 `--mode list` 展开全部 11 大系 120 流派。")
    return "\n".join(lines)


# 中性通用电影兜底配置（防止流派未命中时张冠李戴成特定血浆武侠风）
_GENERIC_FALLBACK: Dict[str, Any] = {
    "category": "通用电影视听",
    "name": "通用电影写实风 (Generic Cinematic)",
    "dna": "自然电影叙事，清晰主体构图与流畅视觉连贯性",
    "camera_style": "smooth cinematic tracking shot",
    "lighting": "natural balanced cinematic lighting",
    "action_focus": "natural physical motion with authentic weight and timing",
    "medium": "35mm live-action cinema, natural film grain",
    "optics": "50mm prime lens, natural depth of field",
    "aspect_ratio": "16:9",
    "fps": "24fps",
    "negative_constraints": "CGI plastic skin, deformed hands, floating props, temporal flicker",
}


def resolve_archetype(key: str) -> Dict[str, Any]:
    """解析流派标识（支持规范 ID、别名映射、分词评分模糊匹配与中性安全兜底）"""
    if not key:
        return dict(_GENERIC_FALLBACK)
    norm_key = key.lower().strip()
    if not norm_key:
        return dict(_GENERIC_FALLBACK)
    if norm_key in ALL_DIRECTOR_ARCHETYPES:
        return ALL_DIRECTOR_ARCHETYPES[norm_key]
    if norm_key in ALIAS_MAPPING:
        target_id = ALIAS_MAPPING[norm_key]
        if target_id in ALL_DIRECTOR_ARCHETYPES:
            return ALL_DIRECTOR_ARCHETYPES[target_id]

    # 1. 子串直匹配（英文 >=4 字符防 'art'/'red' 误命中；中文 >=2 字允许匹配 '宫崎骏'/'徐克'/'诺兰' 等）
    min_sub_len = 2 if re.search(r"[\u4e00-\u9fff]", norm_key) else 4
    if len(norm_key) >= min_sub_len:
        for k, v in ALL_DIRECTOR_ARCHETYPES.items():
            if norm_key in k or k in norm_key or norm_key in v["name"].lower():
                return v

    # 2. 分词 Overlap 匹配 (如 spiderman_fpv_swing -> spiderman_fpv_swinging)
    tokens = [t for t in norm_key.replace("-", "_").split("_") if len(t) >= 4]
    if tokens:
        best_k, best_score = None, 0
        for k, v in ALL_DIRECTOR_ARCHETYPES.items():
            haystack = f"{k} {v['name'].lower()}"
            score = sum(1 for t in tokens if t in haystack)
            if score > best_score:
                best_k, best_score = k, score
        if best_k and best_score >= 1:
            return ALL_DIRECTOR_ARCHETYPES[best_k]

    print(f"⚠️ [Warning] 未找到流派 '{key}'，已安全回退至中性通用电影兜底，避免风格污染。", file=sys.stderr)
    return dict(_GENERIC_FALLBACK)


def _merge_archetypes(primary: Dict[str, Any], blend: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    执行双流派跨界融合 (70% 主导流派 × 30% 辅助流派)
    仲裁原则：媒介质感 (medium) 与画幅比例以主导流派为准，避免 2D 与 3D 材质冲突。
    """
    if not blend:
        return dict(primary)

    merged = dict(primary)
    merged["name"] = f"{primary['name']} × {blend['name']} (70/30 融合)"
    merged["category"] = f"{primary['category']} & {blend['category']}"
    merged["camera_style"] = f"{primary['camera_style']}；辅以 {blend['camera_style']}"
    merged["lighting"] = f"{primary['lighting']}, subtly infused with {blend['lighting']}"
    merged["action_focus"] = f"{primary['action_focus']}, accented by {blend['action_focus']}"

    # 合并去重负向约束
    neg_set = []
    for item in (primary.get("negative_constraints", "") + ", " + blend.get("negative_constraints", "")).split(","):
        clean = item.strip()
        if clean and clean not in neg_set:
            neg_set.append(clean)
    merged["negative_constraints"] = ", ".join(neg_set)
    return merged


def list_all_archetypes() -> str:
    """列出全部已收录的流派清单"""
    categories: Dict[str, List[str]] = {}
    for k, v in ALL_DIRECTOR_ARCHETYPES.items():
        cat = v["category"]
        categories.setdefault(cat, []).append(f"  • `{k}`: **{v['name']}** — {v['dna']}")

    output = [f"# 🎬 导演级全流程创作大师 · {len(ALL_DIRECTOR_ARCHETYPES)}大流派全量矩阵清单\n"]
    for cat_name, items in categories.items():
        output.append(f"### 📂 {cat_name} ({len(items)} 个流派)")
        output.extend(items)
        output.append("")
    return "\n".join(output)


def build_shot_ir(
    scene_desc: str,
    archetype_key: str,
    blend_key: Optional[str] = None,
    subject: str = "",
    action: str = "",
    dialogue: str = "",
    shot_id: str = "SHOT_01",
    shot_size: str = "medium shot",
    camera_angle: str = "eye-level",
    camera_movement: str = "",
    duration_sec: int = 5,
    reference_assets: Optional[List[str]] = None,
    mode: str = "",
    voice_style: str = "",
    music_policy: str = "none",
    timeline_beats: Optional[List[Dict[str, Any]]] = None,
) -> UnifiedShotIR:
    """根据流派特征与场景参数构建标准 UnifiedShotIR 对象"""
    primary = resolve_archetype(archetype_key)
    blend = resolve_archetype(blend_key) if blend_key else None
    merged = _merge_archetypes(primary, blend)
    refs = reference_assets or []
    # 若未显式指定模式，存在参考图时自动升级为 r2v（多资产参考模式）
    effective_mode = mode.lower().strip() if mode else ("r2v" if refs else "t2v")

    effective_subject = subject.strip() if subject.strip() else f"Core character within: {scene_desc}"
    effective_action = action.strip() if action.strip() else merged["action_focus"]
    effective_move = camera_movement.strip() if camera_movement.strip() else merged["camera_style"]

    return UnifiedShotIR(
        shot_id=shot_id,
        shot_size=shot_size,
        camera_angle=camera_angle,
        camera_movement=effective_move,
        subject=effective_subject,
        action=effective_action,
        environment=scene_desc,
        lighting=merged["lighting"],
        medium=merged["medium"],
        optics=merged["optics"],
        aspect_ratio=merged["aspect_ratio"],
        fps=merged["fps"],
        negative_constraints=merged["negative_constraints"],
        director_style=primary["name"],
        blend_style=blend["name"] if blend else "",
        duration_sec=duration_sec,
        dialogue=dialogue,
        ambient_audio="natural environmental ambience matching the scene",
        reference_assets=refs,
        mode=effective_mode,
        voice_style=voice_style,
        music_policy=music_policy,
        timeline_beats=timeline_beats or [],
    )


def _format_clean_prompt(ir: UnifiedShotIR) -> str:
    """
    生成去劣化词（不含 8k/masterpiece/hyper-detailed/工程dB）的洁净基础提示词。
    完整的多模型方言编译请由 `topic-ai-video-creative-engine/scripts/prompt_adapters.py` 处理。
    """
    parts = [
        f"{ir.shot_size}, {ir.camera_angle}, {ir.camera_movement}",
        ir.subject,
        ir.action,
        ir.environment,
        f"{ir.lighting}, {ir.optics}, {ir.medium}",
    ]
    clean_parts = [p.strip() for p in parts if p and p.strip()]
    return ". ".join(clean_parts) + "."


def generate_storyboard_irs(
    title: str,
    archetype_key: str,
    scene_desc: str,
    blend_key: Optional[str] = None,
    subject: str = "",
) -> List[UnifiedShotIR]:
    """生成五镜起承转合的 UnifiedShotIR 序列（全镜保留流派媒介、主体与光影一致性）"""
    primary = resolve_archetype(archetype_key)
    blend = resolve_archetype(blend_key) if blend_key else None
    merged = _merge_archetypes(primary, blend)
    subj = subject.strip() if subject.strip() else "the protagonist"

    shot_specs = [
        ("SHOT_01", "wide establishing shot", "high-angle overview", "slow crane down establishing spatial geometry",
         f"{subj} positioned in the environment", "entering the space with deliberate posture", 5),
        ("SHOT_02", "extreme close-up", "eye-level", "subtle slow push-in",
         f"{subj}, focused facial micro-expression", "natural blink, subtle eye movement and breathing", 4),
        ("SHOT_03", "medium shot", "dynamic low-angle", f"kinetic tracking aligned with {merged['camera_style']}",
         subj, merged["action_focus"], 5),
        ("SHOT_04", "close-up", "slightly off-center framing", "gentle handheld follow or brief slow-motion accent",
         f"{subj}, peak emotional or physical reaction", f"secondary motion inertia and weight transfer ({merged['action_focus']})", 4),
        ("SHOT_05", "wide deep-focus shot", "eye-level deep staging", "locked-off static frame holding atmosphere",
         f"{subj} in midground with foreground occlusion", "settling breath as environmental elements linger", 5),
    ]

    irs: List[UnifiedShotIR] = []
    for sid, size, angle, move, s_subj, s_act, dur in shot_specs:
        irs.append(
            UnifiedShotIR(
                shot_id=sid,
                shot_size=size,
                camera_angle=angle,
                camera_movement=move,
                subject=s_subj,
                action=s_act,
                environment=scene_desc,
                lighting=merged["lighting"],
                medium=merged["medium"],
                optics=merged["optics"],
                aspect_ratio=merged["aspect_ratio"],
                fps=merged["fps"],
                negative_constraints=merged["negative_constraints"],
                director_style=primary["name"],
                blend_style=blend["name"] if blend else "",
                duration_sec=dur,
                ambient_audio="synchronized environmental ambience and subtle foley",
            )
        )
    return irs


def generate_storyboard(title: str, archetype_key: str, scene_desc: str, blend_key: Optional[str] = None, subject: str = "") -> str:
    """生成工业级分镜设计表（支持双流派融合，全镜无劣化词）"""
    primary = resolve_archetype(archetype_key)
    blend = resolve_archetype(blend_key) if blend_key else None
    merged = _merge_archetypes(primary, blend)
    irs = generate_storyboard_irs(title, archetype_key, scene_desc, blend_key, subject)

    output = [
        f"# 🎬 工业级标准分镜设计表: 《{title}》\n",
        f"**大系分类**：`{merged['category']}`",
        f"**主控导演流派**：`{merged['name']}`",
        f"**美学 DNA**：{primary['dna']}",
        f"**媒介与光学规格**：`{merged['medium']}` | `{merged['optics']}` | `{merged['aspect_ratio']}` | `{merged['fps']}`",
        f"**负向防退化约束**：`{merged['negative_constraints']}`",
        f"**场景核心描述**：{scene_desc}\n",
        "---\n",
        "## 📋 核心分镜明细表 (5-Shot Continuity Breakdown)\n",
        "| 镜号 | 景别 & 机位 | 运镜动线 | 画面核心视觉 (主体/动作/环境/光影) | 原生声音设计 | 洁净基础 Prompt (无劣化词) |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for ir in irs:
        visual = f"{ir.subject}；动作：{ir.action}；环境：{ir.environment}；光影：{ir.lighting}"
        audio = ir.ambient_audio + (f"；台词：\"{ir.dialogue}\"" if ir.dialogue else "")
        prompt_str = _format_clean_prompt(ir)
        output.append(
            f"| **{ir.shot_id}** | {ir.shot_size} · {ir.camera_angle} | {ir.camera_movement} | {visual} | {audio} | `{prompt_str}` |"
        )
    return "\n".join(output)


def generate_action_breakdown(title: str, archetype_key: str, character_pair: str) -> str:
    """按流派大系动态生成动作与表演拍点拆解（消除武侠套话污染治愈/科幻/日常流派）"""
    arch = resolve_archetype(archetype_key)
    cat_text = (arch["category"] + " " + arch["name"]).lower()

    if any(k in cat_text for k in ["儿童", "治愈", "日常", "家庭", "幼童", "布鲁伊", "山田"]):
        beats = [
            ("1. 注意力萌发与微表情起势", "角色视线被眼前事物吸引，眼帘轻眨，指尖或脚尖先于身体做出试探性微动（60cm 平视亲切感）。"),
            ("2. 重心偏移与小步靠近", "身体前倾试探，保持柔和的次级动态（发丝/衣角轻晃），无任何夸张机械僵硬感。"),
            ("3. 接触交互与触觉反馈", "手掌/道具产生轻柔的接触微形变，伴随清脆柔和的环境音效与温暖自然光斑。"),
            ("4. 情绪共鸣与微反应", "嘴角微扬或双颊鼓起，呼吸节奏平缓温暖，眼神传递出真实童真与陪伴感。"),
            ("5. 余韵定格与生活流收尾", "镜头维持呼吸感留白，背景风声或轻柔单音缓缓收束。"),
        ]
    elif any(k in cat_text for k in ["科幻", "机甲", "漫威", "超英", "奇观", "赛博", "2.5d"]):
        beats = [
            ("1. 能量蓄势与空间锚定", f"依托 `{arch['lighting']}` 构建视觉压迫感，角色或机甲完成重心下沉与装备/能量节点激活。"),
            ("2. 推进加速与动量牵引", f"结合 `{arch['camera_style']}` 执行高速位移跟拍，周边空气折射、衣摆或粒子轨迹受惯性拉长。"),
            ("3. 核心碰撞与环境交互", f"精确执行 `{arch['action_focus']}`，产生刚体碎裂、冲击波形变或能量粒子四散的物理反馈。"),
            ("4. 惯性缓冲与微表情锁定", "主角落地滑行卸载动量，通过头盔HUD或面部高光特写捕捉呼吸急促与瞳孔聚焦。"),
            ("5. 景深穿透定格", "烟尘/粒子在逆光中缓慢沉降，保留宏观空间尺度感。"),
        ]
    else:
        beats = [
            ("1. 起势与空间站位", f"依据 `{arch['name']}` 确立对峙几何，下盘沉稳重心后移，视线死锁对手中线。"),
            ("2. 破距突进与节奏变速", f"结合 `{arch['camera_style']}` 抢占身位，步法抓地带动尘土，形成刚柔相济的速度差。"),
            ("3. 攻防拆解与力道传导", f"核心动作 `{arch['action_focus']}` 连贯拆解，兵器/肢体碰撞伴随清脆实拍音效与肌肉绷紧。"),
            ("4. 破防受击与物理形变", "重击落点触发衣襟翻飞、材质破坏与重心失衡后仰，杜绝无重力飘浮。"),
            ("5. 收势调息与余波留白", "胜者稳住呼吸收势，尘埃与光线在景深空间中缓慢流淌定格。"),
        ]

    output = [
        f"# 🎬 动作与表演力学拍点拆解: 《{title}》\n",
        f"**主导演流派**：`{arch['name']}` | **媒介**：`{arch['medium']}` | **涉及角色**：`{character_pair}`\n",
        "## ⚡ 五阶物理与表演演进链\n",
    ]
    for step_title, step_desc in beats:
        output.append(f"### {step_title}\n- {step_desc}\n")
    return "\n".join(output)


def generate_shooting_script(title: str, archetype_key: str, scene_desc: str, blend_key: Optional[str] = None, subject: str = "") -> str:
    """生成完整导演拍摄脚本（含机位、台词与独立后期工程轨，彻底隔离于 AI Prompt）"""
    irs = generate_storyboard_irs(title, archetype_key, scene_desc, blend_key, subject)
    arch = resolve_archetype(archetype_key)
    lines = [
        f"# 📜 导演拍摄脚本 (Shooting Script): 《{title}》\n",
        f"- **流派基调**：{arch['name']} ({arch['medium']})",
        f"- **画幅与帧率**：{irs[0].aspect_ratio} @ {irs[0].fps}",
        f"- **场景总述**：{scene_desc}\n",
        "---",
    ]
    for ir in irs:
        lines.append(f"### [{ir.shot_id}] {ir.shot_size.upper()} ({ir.duration_sec}s) | {ir.camera_angle}")
        lines.append(f"- **摄影机调度**：{ir.camera_movement}（光学规格：{ir.optics}）")
        lines.append(f"- **视觉与动作**：{ir.subject} — {ir.action}")
        lines.append(f"- **原生音画轨**：{ir.ambient_audio}" + (f" | 对白：`\"{ir.dialogue}\"`" if ir.dialogue else ""))
        lines.append(f"- **后期工程参考**：混音建议保留环境底噪动态，字幕与特效叠层不得遮挡主体眼神光。\n")
    return "\n".join(lines)


def audit_text_quality(text: str) -> Dict[str, Any]:
    """静态审计剧本文本中的空洞文学描述与劣质 AI 废词"""
    import re as _re
    banned_literary_phrases = [
        "打得难解难分", "十分紧张", "不可开交", "痛得大叫", "非常厉害",
        "恐怖如斯", "天地变色", "绝世高手", "气势如虹", "大惊失色",
    ]
    banned_buzzwords = [
        r"\b8k\b", r"\bmasterpiece\b", r"\bhyper-?detailed\b",
        r"\bunreal engine 5\b", r"\bphotorealistic\b",
    ]
    issues = []
    lower_text = text.lower()
    if not lower_text.strip():
        return {"score": 0, "rating": "C级 (空文本)", "issues": ["输入文本为空，无法审计。"], "is_valid": False}
    for phrase in banned_literary_phrases:
        if phrase in text:
            issues.append(f"发现空泛文学修饰词 '{phrase}'，缺乏具体物理动作、机位或微表情支撑。")
    for pat in banned_buzzwords:
        # 跳过如 "not 8k" / "no masterpiece" 的否定语境
        for m in _re.finditer(pat, lower_text):
            prefix = lower_text[max(0, m.start() - 6):m.start()]
            if _re.search(r"\b(no|not)\s+$", prefix):
                continue
            issues.append(f"发现现代模型劣化废词 '{m.group(0)}'，易引发塑料感或过拟合伪影，请替换为具体光学/材质描述。")
            break

    cinematic_keywords = [
        "特写", "全景", "中景", "推镜头", "仰拍", "俯拍", "慢动作", "光影", "景深",
        "瞳孔", "咬肌", "肌肉", "音效", "配乐", "机位", "长镜头", "水彩", "绘本",
        "粒子", "油画", "2.5d", "hdr", "shot", "lens", "lighting", "push", "bokeh",
    ]
    if not any(kw in lower_text for kw in cinematic_keywords):
        issues.append("文本缺乏摄影机调度（景别、机位、运镜）或物理视觉细节。")

    has_cinematic = any(kw in lower_text for kw in cinematic_keywords)
    score = max(0, 100 - len(issues) * 25 - (10 if not has_cinematic else 0))
    rating = "S级 (工业级导演视听)" if score >= 90 else ("A级 (良好标准)" if score >= 70 else "C级 (需重构为导演视角)")
    return {"score": score, "rating": rating, "issues": issues, "is_valid": score >= 70 and has_cinematic}


def compile_director_system_prompt(role_name: str, archetype_key: str, blend_key: Optional[str] = None) -> str:
    """编译输出标准 XML 导演级 System Prompt"""
    primary = resolve_archetype(archetype_key)
    blend = resolve_archetype(blend_key) if blend_key else None

    blend_info = (
        f"\n  <blend_secondary_influence>\n"
        f"    <director>{blend['name']}</director>\n"
        f"    <dna>{blend['dna']}</dna>\n"
        f"    <camera_fusion>{blend['camera_style']}</camera_fusion>\n"
        f"  </blend_secondary_influence>"
        if blend else ""
    )

    return f"""<system_prompt version="4.0">
  <role>{role_name}</role>
  <master_director_archetype>
    <primary_director>{primary['name']}</primary_director>
    <category>{primary['category']}</category>
    <medium>{primary['medium']}</medium>
    <optics>{primary['optics']} | {primary['aspect_ratio']} | {primary['fps']}</optics>
    <visual_dna>{primary['dna']}</visual_dna>
    <camera_and_lighting>{primary['camera_style']} | {primary['lighting']}</camera_and_lighting>
    <action_mechanics>{primary['action_focus']}</action_mechanics>
    <negative_constraints>{primary['negative_constraints']}</negative_constraints>
  </master_director_archetype>{blend_info}
  <operational_guidelines>
    <rule id="1">拒绝“打得难解难分”等空泛形容，也禁止使用 8k、masterpiece 等劣化废词，必须给出具体景别、光学焦段、运镜轨迹与物理拍点。</rule>
    <rule id="2">画面描述与后期混音/字幕工程参数严格隔离，绝不将 dB、轨道号写入视觉提示词。</rule>
    <rule id="3">若需输出给具体生图/视频模型，请先生成 UnifiedShotIR JSON 再交由多模型 Adapter 编译方言。</rule>
  </operational_guidelines>
</system_prompt>"""


def run_self_tests() -> bool:
    """内置单元自测套件 (120大流派全量自测 + UnifiedShotIR 验证)"""
    print("  🧪 [Self-Test] 1/6 验证全部 120 个导演流派资产加载与结构化字段完整性...")
    assert len(ALL_DIRECTOR_ARCHETYPES) == 120, f"Expected 120 archetypes, got {len(ALL_DIRECTOR_ARCHETYPES)}"
    required_keys = {"category", "name", "dna", "camera_style", "lighting", "action_focus", "medium", "optics", "aspect_ratio", "fps", "negative_constraints"}
    cats = set()
    for k, v in ALL_DIRECTOR_ARCHETYPES.items():
        assert required_keys.issubset(v.keys()), f"Missing structured fields in {k}"
        cats.add(v["category"])
    assert len(cats) == 11, f"Expected 11 categories, got {len(cats)}"

    print("  🧪 [Self-Test] 2/6 遍历测试全 120 个流派分镜表与 UnifiedShotIR 生成（确保无 8k/masterpiece 污染）...")
    for k in ALL_DIRECTOR_ARCHETYPES:
        sb = generate_storyboard("测试场景", k, "雨夜街道漫步", subject="小女孩")
        assert "SHOT_01" in sb and "SHOT_05" in sb
        assert "8k," not in sb.lower() and "masterpiece" not in sb.lower(), f"Buzzword leak in {k}"

    print("  🧪 [Self-Test] 3/6 测试双流派跨界融合与媒介仲裁 (2D流派主导不被3D污染)...")
    ir_blend = build_shot_ir("清晨森林", "naoko_yamada_kyoto_bokeh_intimacy", blend_key="arcane", subject="少女")
    assert "hand-drawn" in ir_blend.medium or "2D" in ir_blend.medium or "cel" in ir_blend.medium

    print("  🧪 [Self-Test] 4/6 测试分类动作拆解（幼童治愈不出现残剑插青砖）...")
    act_kids = generate_action_breakdown("搭积木", "joe_brumm_bluey_family", "宝宝与爸爸")
    assert "残剑" not in act_kids and "60cm" in act_kids

    print("  🧪 [Self-Test] 5/6 测试 XML 编译与拍摄脚本输出...")
    xml_p = compile_director_system_prompt("现代动画导演", "arcane", "mielgo")
    assert '<system_prompt version="4.0">' in xml_p and "<medium>" in xml_p
    script_out = generate_shooting_script("雨夜巷战", "shaw_chang_cheh", "青石板长巷")
    assert "拍摄脚本" in script_out and "[SHOT_01]" in script_out

    print("  🧪 [Self-Test] 6/6 测试静态审计拦截空泛词与劣化废词...")
    bad_audit = audit_text_quality("两人打得难解难分，8k masterpiece")
    assert not bad_audit["is_valid"] and len(bad_audit["issues"]) >= 2
    good_audit = audit_text_quality("85mm lens close-up, subtle eye blink, soft morning bokeh")
    assert good_audit["is_valid"]

    print("  ✅ [Self-Test] 内置所有 6 项单元自测试全部 100% 通过 (120大流派 11大系 + UnifiedShotIR 全部正常)！")
    return True


def main():
    parser = argparse.ArgumentParser(description="导演级视听合成器 v2.1 (UnifiedShotIR + ZPD Presets)")
    parser.add_argument("--mode", choices=["storyboard", "action", "script", "prompt", "audit", "compile", "list", "presets", "test"], default="presets")
    parser.add_argument("--archetype", default="shaw_chang_cheh", help="主导演流派 (ID 或别名)")
    parser.add_argument("--blend", default=None, help="辅导演流派 (双流派融合)")
    parser.add_argument("--title", default="未命名场次", help="场次/剧本标题")
    parser.add_argument("--desc", default="主角在自然光影环境中做出细腻反应", help="场景或动作描述")
    parser.add_argument("--subject", default="", help="核心主体描述")
    parser.add_argument("--action", default="", help="单一核心动作描述")
    parser.add_argument("--dialogue", default="", help="角色原生对白")
    parser.add_argument("--chars", default="角色A vs 角色B", help="动作涉及角色")
    parser.add_argument("--role", default="全能影视总导演", help="系统提示词角色名")
    parser.add_argument("--text", default="", help="待审计文本")
    parser.add_argument("--json", action="store_true", help="输出标准 UnifiedShotIR JSON")

    args = parser.parse_args()

    if args.mode == "list":
        print(list_all_archetypes())
    elif args.mode == "presets":
        print(list_presets())
    elif args.mode == "test":
        run_self_tests()
    elif args.mode == "storyboard":
        if args.json:
            irs = generate_storyboard_irs(args.title, args.archetype, args.desc, args.blend, args.subject)
            print(json.dumps([ir.to_dict() for ir in irs], ensure_ascii=False, indent=2))
        else:
            print(generate_storyboard(args.title, args.archetype, args.desc, args.blend, args.subject))
    elif args.mode == "action":
        print(generate_action_breakdown(args.title, args.archetype, args.chars))
    elif args.mode == "script":
        print(generate_shooting_script(args.title, args.archetype, args.desc, args.blend, args.subject))
    elif args.mode == "prompt":
        ir = build_shot_ir(
            scene_desc=args.desc,
            archetype_key=args.archetype,
            blend_key=args.blend,
            subject=args.subject,
            action=args.action,
            dialogue=args.dialogue,
        )
        if args.json:
            print(json.dumps(ir.to_dict(), ensure_ascii=False, indent=2))
        else:
            print(f"[正向提示词]\n{_format_clean_prompt(ir)}\n\n[负向防退化约束]\n{ir.negative_constraints}")
    elif args.mode == "audit":
        print(json.dumps(audit_text_quality(args.text), ensure_ascii=False, indent=2))
    elif args.mode == "compile":
        print(compile_director_system_prompt(args.role, args.archetype, args.blend))


if __name__ == "__main__":
    main()
