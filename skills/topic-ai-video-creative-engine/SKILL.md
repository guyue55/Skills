---
name: "topic-ai-video-creative-engine"
description: "全流程 AI 视频与短剧/漫剧工业级创作中枢，涵盖长篇小说/剧本智能解构、原著真值锁定与严防魔改门禁、90s 节拍重构、角色六维演化坐标系与四层复合资产锁、五维声色 Voice DNA 与声气动一体化呼喝、武学动作发力链四部曲与跨镜头 Motion DNA 继承、电影级动态招式/标题字幕特效、大片真人旁白解说调度系统、绝世武学与视效对冲矩阵、长篇小说解耦拓扑、世界影史 11 大系 120 大导演视听调度、七段式自包含 Prompt 确定性编译、异构模型路由（Kling/Seedance/Wan/Veo）、四轨音频动态闪避与 EBU R128 混音、导演 Agent 8 维全景质检自审"
---

# 🎬 AI 视频全流程工业级创作引擎 (Topic AI Video Creative Engine)

> [!NOTE]
> 本技能是面向 **短剧、漫剧、短视频、电影级短片、概念宣传片以及百万字长篇小说影视化** 的端到端工业级生产中枢。系统打破“抽卡盲盒”、“剧情魔改”与“片段割裂”困境，将影视工业视听语法、人体发力链力学仿真、FACS 微表情、原著真值矩阵、角色六维演化坐标系、五维声色 Voice DNA、声气动一体化呼吸呼喝、动态字幕特效、专业真人旁白调度、武学视效对冲反应矩阵、长篇解耦拓扑、跨集连续性状态机、四轨音频动态闪避与导演 Agent 质检熔铸为一套标准化、高一致性、确定性的 AI 视频工业生产管线。

> [!IMPORTANT]
> **工业创作军规**：
> 0. **原著真值至上 (Canonical Ground Truth First)**：对于完整小说与既有故事，默认 100% 遵循原著，未经显式二创授权，严禁擅自篡改人设性格、胜负因果、战力体系与标志性名场面。
> 1. **单镜自包含**：单镜头提示词必须独立携带全量画质、角色四层复合外貌锁、场景光学与受力信息，绝不依赖上下文记忆。
> 2. **角色六维演化坐标系**：角色视觉一致性必须涵盖生理年龄/骨相、社会阶层、修为气场、心智魔化、不可逆印记与体魄骨量六维演进。
> 3. **发力链力学与单镜单动作**：一个 3~5 秒镜头严禁塞入两个以上复合动作，动作必须严格遵循 `根节蹬地 ➔ 中节转腰 ➔ 梢节贯腕 ➔ 动量回弹` 发力链闭环。
> 4. **声色 DNA 与声气动一体化**：台词/旁白/呼喝必须绑定角色五维声色 DNA，出招发力与吸气蓄势、沉雄呼喝、纳刀吐纳毫秒级对齐。
> 5. **图生视频 (I2V) 铁律**：严禁文生视频纯盲抽，必须以标准三视图定妆图作为首帧驱动。
> 6. **动态字幕与真人旁白三位一体**：招式字幕必须具备三阶段动效力学（入场 ➔ 停留呼吸 ➔ 招式消散），真人旁白与台词执行四轨动态闪避。
> 7. **参数全面脱敏**：严禁使用 `f/2.8` 等工程参数，必须转化为物理画面感知语言。
> 8. **四轨混音合规**：全片音频必须通过侧链闪避与 EBU R128 (-16.0 LUFS) 响度标准化。
> 9. **强制双技能联动（Director → Adapter Mandate）**：任何镜头/成片生成请求，**必须先经由 `topic-director-cinematic-master`（`director_synthesizer.py` 或 `cinematic_prompt_compiler.py`）注入导演流派与视听语言，严禁跳过导演层直接裸调 `prompt_adapters.py`**；**全流程（意图理解、神韵分析、导演选型、节奏与动作设计、空间连贯性、IP 视觉转译、预警修正与成片复盘）一律由 AI 大脑主导分析、思考和完善**，Python 仅做确定性编译、参数校验与客观软预警，禁止把参数工程负担甩给用户。

---

## 🗺️ 一、十阶工业化全生命周期管线

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        十阶 AI 视频工业生产流水线 (Pipeline)                           │
├────┬─────────────────────────────┬────────────────────────────────────────────────────┤
│ S0 │ 概念定位与动效性格 Tokens   │ 画幅 (9:16/16:9)、动效性格 (商务/仙侠/短剧)、受众定位│
├────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ S1 │ 文本解构与原著真值矩阵锁定  │ 提取设定集，建立不可篡改人设底线、因果树与金句矩阵 │
├────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ S2 │ 90秒高留存短剧剧情节拍重构  │ 网文 3000 字 ➔ 90s 五拍剧本 (生死钩/蓄压/反转/悬崖) │
├────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ S3 │ 六维演化资产定妆与声纹绑定  │ 角色三视图 + 四层复合描述锁 + 六维状态机 + Voice ID│
├────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ S4 │ 跨集连续性状态机与场景记忆  │ 追踪角色生理年龄/战损/服装/魔化/道具持有/场景破坏  │
├────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ S5 │ 导演流派注入与空间几何调度  │ 11大系120流派、双流派 Blend、杜琪峰三角站位、180°轴线│
├────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ S6 │ 确定性分镜提示词编译        │ 七段式自包含公式 + 动态字幕特效 + 旁白对位 + 脱敏  │
├────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ S7 │ 异构模型路由与生片执行      │ Kling 4.5·3.0 / Seedance 2.6·2.5 / MiniMax H3 / Veo 4·3.1 / Wan 2.7·2.2│
├────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ S8 │ 声画对齐、动态闪避四轨混音  │ TTS/旁白气口对齐 + 侧链闪避 (-10dB) + EBU R128     │
├────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ S9 │ 导演 Agent 8 维全景质检终验 │ 空间/运镜/力学/FACS/字幕/六维一致/原著真值/声画 终审│
└────┴─────────────────────────────┴────────────────────────────────────────────────────┘
```

---

## 🎯 二、触发条件与交互模式 (When to Use)

### 2.1 核心执行铁律：AI 主导创意 × 代码确定性编译 (Neuro-Symbolic Contract)

> [!IMPORTANT]
> 使用本技能时，必须严格区分 **AI 大脑** 与 **Python 编译器** 的边界：
> 1. **创意、审美、路由判断、中译英必须由 AI 完成**：AI 负责理解用户故事、按 ZPD（最近发展区）给新手 2~3 个大白话选项、动态拆解任意镜数、选定最匹配的导演流派与生成模式（`t2v` / `i2v` / `flf2v` / `r2v`）、撰写地道英文视觉与微表情/对白描述，并组装为 `UnifiedShotIR` JSON。
> 2. **Python 脚本负责零失误校验与方言编译**：`cinematic_prompt_compiler.py` 会先执行 `validate_ir()` 确定性校验（发现缺失字段、劣化废词或模式冲突时返回结构化错误，由 AI 修正后重试）；校验通过后调用 `prompt_adapters.py` 编译为 2026-12 官方标准语法（FLUX.2/3 / Midjourney V8.2 / Nano Banana 3 / GPT-Image / Seedance 2.0·2.5·2.6 / MiniMax H3 / Kling 3.0·4.5 / Veo 3.1·4 / Wan 2.2·2.7）并默认输出 **ZPD 三步照抄卡片**。
> 3. **避免僵硬关键词路由**：`--model auto` 仅作为兜底默认值；复杂场景应由 AI 结合剧情与参考图资产主动指定 `--model`。
> 4. **动态联网保鲜门禁 (Freshness Policy)**：当用户提到 **“最新模型”**、**不在已收录列表中的模型/版本号**（如未来新发布的 `Seedance 3.x` / `Kling 4.x` / `MiniMax H4` / `Veo 4`），或涉及可能变化的**时长上限、API 参数、参考图数量、官方语法**时，**严禁凭记忆猜或硬套旧版规则**——AI 必须**主动联网检索官方资料并二次核验来源**，查完先按最新规范交付，并在合适时提醒用户更新至 `prompt_adapters.py`（若适配器返回 `freshness_required: true`，视为强制联网信号）。
> 5. **AI 大脑 4 步前置思考链路（Analyze → Lock → Compile → Critique）**：严禁跳过分析直接套模板，也严禁在 Python 里堆砌硬编码剧情 `if/else`——
>    - **Analyze（意图与神韵分析）**：先把用户大白话拆清 ① 角色身形/材质/核心战斗或表演方式（例如灵动无翅人形 vs 远程脉冲火力，而非乱加硬翅膀/石像感）、② 体量比例与变形过程（如由常人急速膨胀及比例参照物）、③ 节奏密度需求、④ **输出端视觉指纹风险**（不只看字面敏感词，还要判断配色+轮廓+场景组合是否撞车受保护 IP）。
>    - **Lock（创意锁定）**：由 AI 现场原创专属 `timeline_beats`（快节奏动作每 1.5–2s 一拍）、具体左右固定地标 `continuity_lock`（防甩镜丢背景），按负向通道差异定制防翻车约束（Kling/Veo/Wan/MJ 写 3–5 项场景化动态 `negative_constraints`；Seedance/MiniMax H3 无独立负向框，须用 **Positive Inversion 正向轮廓反转** 避免粉红大象效应，仅在末尾保留极简技术 `Constraints:`），并在 `strict` 模型上做高保真原创视觉转译。
>    - **Compile（确定性编译）**：组装 `UnifiedShotIR` 经 `cinematic_prompt_compiler.py --ir-json` 编译；若返回 `preflight_warnings`，由 AI 思考重写 IR，**禁止甩锅给用户手填技术参数**。
>    - **Critique（复盘验收）**：成片/抽帧后对照 Analyze 阶段的“神韵清单”逐项核验。

当用户提出以下任一诉求时，本技能立即激活：
*   **长篇小说/网文改编**：“把这篇小说改成 80 集短剧/漫剧”、“小说转剧本并严格遵循原著生成分镜”。
*   **角色多维演化与年龄一致性**：“处理角色从少年到中年的外貌演变”、“角色黑化与修为暴涨后的视觉异象”。
*   **动态招式字幕与真人旁白**：“为武学大招添加影视剧逐渐显现消散的招式字幕”、“添加专业纪录片真人旁白解说”。
*   **绝世武学与视效对决**：“生成正宗武学对决提示词”、“设计两种不同属性功法的对冲湮灭物理特效”。
*   **导演级视频创作**：“用徐克/杜琪峰/王家卫/诺兰/死侍/快银/荒野机器人/深海风格生成一段打斗/文戏/特写视频”。
*   **资产一致性锁定**：“设计主角三视图并锁定 50 字提示词”、“为短剧建立跨集角色状态机”。
*   **影视音频与混音**：“配置四轨音频与动态闪避”、“消除视频原生音轨杂音并做 EBU R128 归一化”。
*   **质检与防魔改自审**：“对当前分镜提示词进行导演级 8 维度质检并对账原著真值”。

---

## 🛠️ 三、八大专项创作工坊 (The Eight Workshops)

### 1. 小说解构与原著真值 90s 节拍工坊 (Novel & Canonical Workshop)
*   **核心功能**：提取小说实体，生成《原著真值矩阵》(Canonical Truth Matrix)，锁定人设动机与伏笔道具链；在严守原著的前提下重构为 90s 五拍剧本。
*   **90s 五拍标准**：
    *   `00:00 - 00:03 【生死钩 (Hook)】`：危机前置，开场引爆核心视觉奇观。
    *   `00:03 - 00:25 【冲突蓄压 (Tension)】`：反派施压、身份信息差拉满、主角隐忍。
    *   `00:25 - 00:65 【爽点反转 (Payoff)】`：底牌掀开、大招破局、神级特效释放。
    *   `00:65 - 00:80 【情绪余韵 (Rest)】`：保留 ≥1.0s 呼吸留白与周围人震撼反应。
    *   `00:80 - 00:90 【悬崖断点 (Cliffhanger)】`：突发未知危机，诱导下一集。

### 2. 六维演化资产定妆与状态机工坊 (Evolution & State Machine Workshop)
*   **六维演化坐标系**：生理年龄/骨相 (`biological_age_tier`)、社会阶层 (`class_stage`)、修为气场 (`power_manifestation`)、心智魔化 (`corruption_level`)、不可逆印记 (`permanent_scars`) 与体魄骨量。
*   **四层复合角色锁**：`[基础标识] + [生理年龄/骨相特征] + [社会身份/服饰] + [修为气场/不可逆印记]`。
*   **状态机继承**：跨集记录 `battle_damage`（战损痕迹）、`equipped_props`（道具归属）与 `scene_damage`（场景破坏持久化）。

### 3. 动态招式与标题字幕特效工坊 (Cinematic Typography & Subtitle FX Workshop)
*   **三阶段时序力学**：
    1.  `0.6s - 0.9s 【入场汇聚】`：粒子凝聚/剑气刻字/雷弧击穿；
    2.  `1.2s - 1.5s 【停留呼吸】`：核心光流脉冲/边缘微光呼吸/高温热浪扭曲；
    3.  `0.5s - 0.7s 【招式消散】`：随大招冲击波向四周溃散为微粒/气化升腾。
*   **7 大字体着色流派**：古风剑气金石行草、赛博故障霓虹像素、暗黑魔道血墨狂草等。

### 4. 专业纪录片/大片真人旁白调度工坊 (Voiceover & Narration Direction Workshop)
*   **8 大声线档案库**：苍凉史诗探寻者、冷峻全知调查官、沙哑硬汉老兵、威严帝国主祭等。
*   **台词气口标注法**：`[微停 0.3s]`、`[重读]`、`[气声低语]`、`[下潜 -10dB]`。
*   **四轨混音与动态闪避**：A1 主对白 (-12 LUFS) + A2 真人旁白 (-14 LUFS) 触发侧链下压 A3 配乐 (-10dB)；A4 音效毫秒对位。

### 5. 绝世武学与视效对冲反应工坊 (Martial Arts & VFX Clash Workshop)
*   **8 大属性物理反应律**：
    *   `微波振动 vs 烈阳极炽` ➔ 空间超高频扭曲 + 光线折射透镜效应；
    *   `极寒冰煞 vs 焚天烈焰` ➔ 瞬间剧烈气化 + 超音速蒸汽爆炸冲击波；
    *   `雷霆电浆 vs 混沌黑洞` ➔ 等离子电弧向中心螺旋坍缩 + 光线吞噬暗环。
*   **巅峰对决四拍模板**：`气场蓄势 ➔ 极速试探 ➔ 大招对冲 ➔ 胜负定格`。

### 6. 百万字小说影视化全资产解耦工坊 (Large-Scale Novel Adaptation Workshop)
*   **五大解耦库拓扑**：`canon_truths/`（原著真值库）、`characters/`（六维角色库）、`martial_arts/`（武学规格库）、`scenes/`（空间光学库）、`episodes/`（逐集分镜库）。
*   **跨文件规范引用**：单向自顶向下引用，全面环境脱敏，杜绝绝对路径硬编码。

### 7. 120 大导演流派与 Blend 融合工坊 (Director & Blocking Workshop)
*   **影史 11 大系 120 种流派**：张彻阳刚、刘家良洪拳、徐克新武侠、杜琪峰几何三角、王家卫抽帧、诺兰非线性、库布里克单点透视、黑泽明风暴气象、钢铁侠机甲 HUD、复联协同连招、奇异博士曼陀罗分形、Spider-Verse 抽帧美漫、快银微秒时间静止、死侍打破第四面墙、布鲁伊幼童平视日常、米尔戈爱死机风格化写实、双城之战 2.5D 手绘厚涂、荒野机器人莫奈印象派自然、山田尚子京阿尼极浅景深微动作、深海 3D 粒子水墨等。
*   **Blend 融合算法**：主控流派 70%（决定空间光影）+ 辅助流派 30%（决定动作剪辑）。
*   **空间法则**：严守 180 度轴线，场景绑定单一固定地标。

### 8. 导演 Agent 8 维度质检工坊 (Director Quality Gate Workshop)
*   **8 维体检**：空间可读性 (10%) + 运镜舒适度 (10%) + 动作力学 (15%) + FACS 微表情 (15%) + 节奏留白 (10%) + 视觉一致性 (15%) + **原著忠实度与防魔改 (15%)** + 声画合规 (10%)。
*   **加权门禁**：总分 ≥85 分准予出片；自动拦截人设漂移、擅自魔改、抽象情绪词、单镜多动作与工程参数。

---

## 🧰 四、配套自动化脚本工具箱 (Scripts Reference)

本技能内置 5 套经过物理验证的 Python CLI 工具（含 `UnifiedShotIR` 统一中间层与多模型适配器）：

```bash
# 1. 长篇小说/文本智能解构器 (含原著真值矩阵提取)
python3 skills/topic-ai-video-creative-engine/scripts/novel_screenplay_decompiler.py \
    --input novel_chapter.txt --output-dir ./output --episode-id EP_001 --canonical-strict

# 2. 确定性分镜提示词编译器 v2.1 (默认输出 ZPD 三步照抄卡片；加 --json 展开专家视图；支持 --preset / --multi-shot)
python3 skills/topic-ai-video-creative-engine/scripts/cinematic_prompt_compiler.py \
    --preset baby_daily --subject "a 1-year-old chubby baby" \
    --action "giggling while stacking blue blocks" --scene "warm sunlit nursery" \
    --dialogue "Papa!" --voice-style "sweet toddler giggle"

# 3. 多模型方言适配器独立自测 (对齐 2026-12 官方标准：FLUX/MJ V8.2/NanoBanana + Seedance 2.6/MiniMax H3/Kling 4.5/Veo 4/Wan 2.7)
python3 skills/topic-ai-video-creative-engine/scripts/prompt_adapters.py

# 4. 四轨音频混音与动态闪避配置器
python3 skills/topic-ai-video-creative-engine/scripts/audio_stem_mixer.py \
    --video video.mp4 --dialogue a1.wav --bgm a3.wav --sfx a4.wav --output master.mp4 --lufs -16.0

# 5. 导演 Agent 8 维度全景质检探针 (含防魔改真值对账)
python3 skills/topic-ai-video-creative-engine/scripts/director_audit_gate.py \
    --prompt "待质检的提示词文本"
```

---

## 🚫 五、红线禁忌与反模式 (Guardrails & Anti-Patterns)

| 严禁的低级反模式 | 工业级强制标准解决方案 |
| :--- | :--- |
| **0. 肆意魔改原著人设与剧情**（如杀伐果断改圣母、乱加三角恋） | 强制锁定《原著真值矩阵》，默认 100% 忠实原著，未经显式二创授权严禁篡改。 |
| **1. 角色幼态化或年龄漂移**（成熟军官生成为二次元少年） | 强制使用【六维演化坐标系】与【四层复合资产锁】，固化生理年龄段与骨相衰老特征。 |
| **2. 抽象情绪词充数**（如“他很愤怒”） | 强制转化为 FACS 生理微动（咬肌硬块状凸起、下唇咬出白痕、眼瞳骤缩）。 |
| **3. 单镜塞入多个动作**（如“拔剑然后冲刺再跳起”） | 严格遵守“单镜单动作”，按秒拆分为 2~3 个独立镜头。 |
| **4. 禁用工程参数**（如 `f/2.8`、`震屏 10%`） | 强制转化为物理感知语言（极浅景深圆形光斑、机位短促下顿 0.1s）。 |
| **5. 文生视频纯盲抽**（T2V 抽卡） | 严格执行 I2V 路线，开拍前完成三视图定妆与首帧图驱动。 |
| **6. 音乐压制对白与旁白**（声音乱炖） | 强制建立 A1/A2-A3 侧链动态闪避，BGM 自动下压 -10dB，全片 EBU R128 归一化。 |
| **7. 跨集穿帮与场景自愈**（被砸烂的桌子下一集完好） | 强制使用实体状态机记录场景破坏历史，逐镜头继承破损状态。 |

---

## 💎 六、全流程综合实战案例 (End-to-End Master Demonstration)

### 场景：东方玄幻短剧《万古剑尊》EP_001 终极大招反转镜头 (S04)

```
【第 1 段 · 画质基准与视觉风格】
large-format 70mm, 35mm film stock, organic film grain, realistic skin texture, 【美学融合: 70% 徐克新派武侠风格，高速凌厉切镜，飘逸威亚反重力飞旋，三层复合剑气光效 × 30% 杜琪峰银河暗黑风格，严格几何三角站位对峙，深焦大景深】。

【第 2 段 · 角色资产四层复合外貌锁】
【主体】林风 (CHAR_001), 20岁东方青年剑客微骨感冷峻面容, 身着玄黑缎面紧袖劲装配暗金护腕, 周身环绕0.5米微波等离子透明光晕, 右眉尾浅白伤疤，右手握持断裂的混沌断剑。

【第 3 段 · 场景空间与光学环境】
【环境】昆仑宗白玉正殿，正午强顶光穿透破损殿顶形成倾斜光柱，烟尘弥漫；地标：立于中央青铜巨鼎左侧 3 米处，地面保留 5 米深剑气斩痕。

【第 4 段 · 摄影机焦段与空间运镜】
【镜头与运镜】35mm 电影广角定焦镜头，机位自低角度贴地急速前推随后微仰锁定主体。

【第 5 段 · 核心动作与物理力学】
【动作力学】主角右手持断剑自右下向左上凌空挥出；断剑剑尖瞬间暴涨出 20 米长半月形等离子苍蓝剑刃，剑心炽白高亮；剑气轰然斩断前方两根粗大盘龙白玉石柱，巨大石块向四周崩碎飞溅，激起一米高环形气浪；主角衣摆与发丝受惯性剧烈向前飘扬后自然落定。

【第 6 段 · FACS 表演、动态字幕与声画对位】
【微表情、字幕与声画】FACS微动: 眉头紧锁聚拢，下颌两侧咬肌硬块状收紧，眼眸深邃如渊不眨，眼神先向下瞥见碎石随后抬眸锁定前方；字幕特效: 画面右侧浮现动态烫金行草字幕 '落羽神恋曲 · 破晓' (0.8s剑气刻字聚光入场 ➔ 1.5s炽白光流呼吸 ➔ 0.6s随气刃冲击波散为光粒)；音频对位: 真人沉稳旁白 [微停 0.3s] “那一剑，斩断了昆仑千年的虚妄”，配乐 A3 轨道自动触发侧链闪避下潜 -10dB。

【第 7 段 · 负向约束】
【约束】24fps smooth, no CGI plastic skin, no deformed hands, no floating props, no temporal flicker, no oversaturated cartoon colors.
```

---

## 📚 七、渐进式披露参考索引 (References Index)

详细技术文档与规范可按需深入查阅本技能子目录：
*   📖 **工业 SOP 体系**：[`references/01_industrial_pipeline_sop.md`](references/01_industrial_pipeline_sop.md)
*   📖 **提示词语法与焦段词典**：[`references/02_cinematic_prompt_grammar.md`](references/02_cinematic_prompt_grammar.md)
*   📖 **120 大导演流派与调度**：[`references/03_director_archetypes_and_blocking.md`](references/03_director_archetypes_and_blocking.md)
*   📖 **小白到进阶零黑话避坑手册 (ZPD)**：[`references/15_zpd_creator_quickstart_and_pitfalls.md`](references/15_zpd_creator_quickstart_and_pitfalls.md)
*   📖 **2026 黄金样片提示词库 (Golden Few-Shot)**：[`references/16_golden_prompt_examples_2026.md`](references/16_golden_prompt_examples_2026.md)
*   📖 **跨镜连贯性、物理因果律与冷门实战技巧**：[`references/17_continuity_causality_and_pro_tricks.md`](references/17_continuity_causality_and_pro_tricks.md)
*   📖 **主动调研与活技能自适应扩展协议 (deep-research + guyue + ZPD)**：[`references/18_adaptive_research_and_extension_protocol.md`](references/18_adaptive_research_and_extension_protocol.md)
*   📖 **动作力学与三层特效**：[`references/04_action_kinetics_and_vfx.md`](references/04_action_kinetics_and_vfx.md)
*   📖 **FACS 微表情与眼神轨迹**：[`references/05_facs_acting_and_micro_expressions.md`](references/05_facs_acting_and_micro_expressions.md)
*   📖 **音频混音与 Voice ID 矩阵**：[`references/06_audio_mixing_and_voice_matrix.md`](references/06_audio_mixing_and_voice_matrix.md)
*   📖 **模型路由与去塑料感法则**：[`references/07_model_routing_and_anti_stiffness.md`](references/07_model_routing_and_anti_stiffness.md)
*   📖 **跨集连续性状态机规范**：[`references/08_continuity_state_machine_schema.md`](references/08_continuity_state_machine_schema.md)
*   📖 **原著真值与严防魔改手册**：[`references/09_canonical_fidelity_and_anti_distortion.md`](references/09_canonical_fidelity_and_anti_distortion.md)
*   📖 **动态招式与标题字幕特效设计规范**：[`references/10_cinematic_subtitle_and_typography_fx.md`](references/10_cinematic_subtitle_and_typography_fx.md)
*   📖 **纪录片/大片真人旁白与声乐导演标准**：[`references/11_voiceover_and_narration_audio_direction.md`](references/11_voiceover_and_narration_audio_direction.md)
*   📖 **绝世武学与视效对决对冲矩阵**：[`references/12_martial_arts_and_vfx_clash_matrix.md`](references/12_martial_arts_and_vfx_clash_matrix.md)
*   📖 **长篇小说影视化全资产解耦拓扑与引用规范**：[`references/13_large_scale_novel_adaptation_topology.md`](references/13_large_scale_novel_adaptation_topology.md)
*   📖 **角色六维演化坐标系规范**：[`references/14_character_multi_dimensional_evolution.md`](references/14_character_multi_dimensional_evolution.md)
*   📦 **标准化资产模板集**：[`assets/templates/`](assets/templates/)
