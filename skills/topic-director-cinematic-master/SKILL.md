---
name: "topic-director-cinematic-master"
description: "影视视听与导演级全流程创作大师工坊。深度融合世界影史 11 大系 120 大经典导演流派（邵氏动作/张彻/刘家良/楚原、徐克新武侠、杜琪峰银河站位、王家卫抽帧情绪、周星驰反差喜剧、诺兰非线性、希区柯克悬念、昆汀对峙、今敏匹配剪辑、黑泽明气象调度、雷德利斯科特赛博神光、维伦纽瓦巨物沉思、大友克洋废墟核爆、钢铁侠机甲HUD、复联协同连招、银河护卫队太空摇滚、奇异博士曼陀罗分形、蜘蛛侠FPV摆荡、平行宇宙抽帧美漫、扎导超音速神话、黑豹非洲未来主义、新蝙蝠侠哥特侦探、蚁人微观量子、死侍打破第四面墙、暮狼废土公路、快银时间冻结、尚气东方武术十戒、毒液生物共生体、布鲁伊幼童平视游戏、高畑勋山田君水彩留白、樱桃小丸子昭和复古吐槽、蜡笔小新反套路市井、龙猫波妞自然神话、小猪佩奇极简绘本、小羊肖恩阿德曼粘土定格、海洋之歌凯尔特水彩、大坏狐狸法式钢笔插画、麦兜草根温情、夏日友晴天地中海阳光水彩、罗小黑非人哉极简治愈、米尔戈爱死机风格化写实、双城之战2.5D厚涂、荒野机器人莫奈印象派、青春变形记Q弹萌态3D、头脑特工队情绪发光粒子、山田尚子京阿尼极浅景深微动作、新海诚HDR超动态光影、蓦然回首手绘原画生命力、深海粒子水墨3D、追光东方神话朋克、克劳斯2D体积光、阿甘妙世界多媒体混合、90秒爆款短剧流、国漫3D御剑空战、虚幻引擎超写实CG等），支持单流派与双流派跨界融合（Blend Mode），提供剧本故事架构、视听分镜设计、硬派武术与动作拆解、场景空间调度、人物微表情微动作及工业级AI生图/视频Prompt编译全流程能力。"
---

# 🎬 影视视听与导演级全流程创作大师工坊 (`topic-director-cinematic-master`)

> [!NOTE]
> **全局导演认知降维系统 (Directorial Meta-Cognitive Engine)**：本技能将世界电影史上最具统治力的 11 大系 120 位世界级大师视听语言、分镜语法、动作力学与场面调度体系，转化为可执行的工程级创作工具。支持**单流派精准调用**与**双流派跨界融合 (Blend Mode)**，专门解决在短剧、漫剧、动画短片、网文小说、影视剧本、镜头分镜、打斗动作设计、场景调度与演员微表情中遇到的各类创作瓶颈，输出一针见血的导演级修改建议与工业级 AI 提示词（Prompt）。

> [!IMPORTANT]
> **与下游视频引擎的联动契约（Director → Adapter）**：本技能负责“导演大脑层”（选流派、定景别/机位/运镜与 `UnifiedShotIR`）。需要输出可直投 `Seedance` / `Kling` / `MiniMax` / `Veo` / `Wan` / `FLUX` 的最终提示词时，**必须衔接 `topic-ai-video-creative-engine` 的 `cinematic_prompt_compiler.py` 完成模型方言编译与分级风控软预警**；**整个创作与优化流程都由 AI 大脑主导分析、思考和完善**（含 `Analyze → Lock → Compile → Critique`），Python 只做确定性编译与软预警，绝不让用户手动填写技术字段。

---

## 🧭 1. 触发条件与使用时机 (When to Use)

当用户在以下创作场景中需要导演级的专业指导、分镜设计、动作拆解或提示词编译时激活本技能：

1. **短剧与漫剧全流程创作**：
   - 需要设计“黄金 3 秒开局生死钩”、“90 秒高留存剧情节拍器”或爆点反转。
   - 需要将小说章节或剧本大纲转化为工业级分镜表（含景别、机位角度、运镜动线、声音设计）。
2. **硬核动作与武术打斗设计**：
   - 厌倦了“两人打得难解难分”等空洞套路，需要**邵氏南派洪拳硬桥硬马、张彻盘肠血战、徐克威亚奇观、甄子丹实战 MMA、印尼班卡西拉肉搏、漫威英雄战术协同、快银时间静止、成家班近身拆招或泰拳极限破坏**的精确拍点。
3. **儿童家庭日常、治愈温馨与绘本动画创作**：
   - 需要拍摄/绘制围绕小宝宝或家庭温馨日常、亲子互动、治愈搞笑的生活剧或动画片，需要**布鲁伊 60cm 幼童平视机位、山田君水彩写意留白、小丸子昭和冷面吐槽、蜡笔小新市井童真、龙猫踩水坑步态、小羊肖恩默片粘土肢体、海洋之歌凯尔特水彩**等专业视听语言。
4. **当代前沿动画与非真实感渲染 (NPR) 视觉革命**：
   - 需要探索 2020 年代全球最顶尖的动画视听语言：**爱死机米尔戈风格化写实、双城之战 2.5D 手绘哑光覆膜、荒野机器人莫奈印象派油画厚涂、青春变形记 Q 弹 3D 表情包、头脑特工队情绪发光微粒、山田尚子京阿尼极浅景深 F1.4 微动作、新海诚 HDR 晨昏超动态、蓦然回首原画铅笔生命力、深海粒子水墨 3D、追光神话朋克太极水墨、克劳斯 2D 体积光、阿甘妙世界多媒体混合**。
5. **空间构图与场面调度 (Mise-en-Scène)**：
   - 需要设计类似杜琪峰《枪火》的**几何三角形站位、深焦多层景深、框中框遮挡与多方对峙动线**。
6. **演员演技与微表情微动作打磨**：
   - 需要 FACS 级面部微肌肉变动（咬肌绷紧、瞳孔骤缩、喉结滑动）与台词潜台词设计。
7. **跨流派风格融合 (Directorial Style Blending)**：
   - 探索“荒野机器人 + 山田尚子焦外微动作”、“双城之战 + 米尔戈写实手持”、“深海粒子水墨 + 新海诚超高动态 HDR”、“青春变形记 + 阿甘妙世界多媒体”等跨界视听创新。
8. **工业级 AI 绘图/视频生成提示词编译**：
   - 需要为 Midjourney / Stable Diffusion / 可灵 (Kling) / Sora / 即梦 (Jimeng) / Runway 编译高精度的镜头级 Prompt。

---

## 🧠 2. 核心认知操作系统：总导演思维第一性原则 (Directorial First Principles)

```
                              【1. 视觉化事件 (Show, Don't Tell)】
                                拒绝抽象形容词 ➔ 物理视听发生
                                              ▲
                                              │
    【4. 声音与声画对位 (Audio Space)】 ◄─────┼─────► 【2. 空间几何调度 (Spatial Blocking)】
      环境音/音效/潜台词/配乐反差               │         景深层级/三角形站位/视线死角
                                              ▼
                              【3. 动作力学闭环 (Kinetic Impact)】
                                发力起势 ➔ 招式截击 ➔ 受力爆裂
```

1. **视觉化第一性原则 (Show, Don't Tell)**：
   - 绝对禁止使用平铺直叙的情绪形容词（如“他非常愤怒”、“气氛十分紧张”）。
   - 强制转化为**机位（Low Angle）、光影（Rembrandt）、面部微表情（咬肌跳动）、肌肉发力与环境交互**的物理事件。
2. **信息差与节奏控制 (Information Gap & Pacing)**：
   - 熟练操纵“全知视角 vs 角色盲区”，通过“钩子（Hook）➔ 蓄压（Tension Reservoir）➔ 爆发/反转（Payoff）”实现极致留存。
3. **动态空间几何调度 (Spatial Geometry)**：
   - 将人物权力关系具象化为**物理站位（三角形/对角线）、景深遮挡与视线交锋**。

### 2.1 AI 主导 × 代码确定性编译分工铁律 (Neuro-Symbolic Contract)

> [!IMPORTANT]
> 本技能严格遵循业界 **Reasoning (AI) → JSON IR (校验) → Deterministic Adapter (编译)** 三层分工，**严禁把固定脚本模板当作创意成品**：
> 1. **AI 大脑 100% 主导创意层**：理解用户一句话意图、按维果茨基 ZPD 渐进引导、从 120 流派中按审美选配与混搭、动态构思**任意镜数与节奏**的剧本分镜、撰写地道电影英文（外貌/微表情/光学/动作/声音），并产出标准 `UnifiedShotIR` JSON。
> 2. **Python 脚本只做确定性工具层**：`director_synthesizer.py --mode storyboard` 仅作教学/兜底参考，**禁止 AI 偷懒直接把固定 5 镜模板当最终交付物**；脚本的核心职责是加载 120 流派资产、提供 6 大新手预设 (`--mode presets`)、静态审计废词。
> 3. **多模型方言编译交给下游编译器**：将 AI 构思好的 `UnifiedShotIR` JSON 传给 `topic-ai-video-creative-engine/scripts/cinematic_prompt_compiler.py --ir-json`，由代码零失误完成校验、去污染、参数计算与 ZPD 三步照抄卡片渲染。
> 4. **动态联网保鲜门禁 (Freshness Policy)**：当用户提到新导演/新流派、**“最新模型”**、或**未收录的「模型 × 场景」空白组合**时，AI 必须按 [`18_adaptive_research_and_extension_protocol.md`](../topic-ai-video-creative-engine/references/18_adaptive_research_and_extension_protocol.md) **主动联网并发查证、标注事实状态（已确认/推断/冲突/未知）、当次动态交付，不强行魔改底层代码**。

---

## 🏛️ 3. 十一大系 120 大导演流派矩阵 (11 Categories & 120 Archetypes)

详见知识库分类文档 [`references/archetypes/`](references/archetypes/)：

| 大系分类 | 数量 | 收录流派与导演代表 | 核心视听美学与招式力学 |
| :--- | :--- | :--- | :--- |
| **01 华语武侠动作枪战** | 15 | 张彻 (`shaw_chang_cheh`)、刘家良 (`shaw_lau_kar_leung`)、楚原 (`shaw_chor_yuen`)、胡金铨 (`king_hu_zen_wuxia`)、徐克 (`tsui_hark_fantasy`)、袁和平 (`yuen_woo_ping_action`)、吴宇森 (`john_woo_gun_fu`)、杜琪峰 (`johnnie_to_noir`)、甄子丹 (`donnie_yen_mma`)、陈木胜 (`benny_chan_explosive`)、洪金宝/成龙 (`sammo_jackie_action_comedy`)、程小东 (`ching_siu_tung_wire_wuxia`)、陈可辛 (`peter_chan_epic_realism`)、加雷斯·埃文斯 (`gareth_evans_silat_brutal`)、托尼·贾 (`tony_jaa_muay_thai`) | 硬桥硬马洪拳拆招、白衣染血盘肠大战、干冰圆月奇情、漫画感威亚奇观、双枪白鸽慢动作、几何站位黑色宿命、现代 MMA 缠斗、灵动道具杂耍、飞天长绸、写实战壕泥泞、印尼班卡西拉走廊死斗、泰拳零威亚骨折破坏。 |
| **02 华语作者东方意境** | 10 | 王家卫 (`wong_kar_wai_mood`)、周星驰 (`stephen_chow_comedy`)、姜文 (`jiang_wen_hormone`)、张艺谋 (`zhang_yimou_color_grandeur`)、李安 (`ang_lee_restraint`)、贾樟柯 (`jia_zhangke_realism`)、侯孝贤 (`hou_hsiao_hsien_long_take`)、杨德昌 (`edward_yang_urban_dissection`)、奉俊昊 (`bong_joon_ho_spatial_class`)、罗宏镇 (`na_hong_jin_desperate_noir`) | 慢门抽帧步印拖影、无厘头反差与市井悲喜剧、雄性荷尔蒙狂飙、单一纯色极致方阵、东方隐忍餐桌调度、工业废墟纪实、榻榻米自然遮挡、都市玻璃幕墙反光、垂直空间阶级隐喻、绝望泥潭雨夜狂奔追逐。 |
| **03 好莱坞工业大片** | 15 | 克里斯托弗·诺兰 (`christopher_nolan_structure`)、史蒂文·斯皮尔伯格 (`steven_spielberg_adventure`)、詹姆斯·卡梅隆 (`james_cameron_industrial_titan`)、乔治·米勒 (`george_miller_wasteland`)、韦斯·安德森 (`wes_anderson_symmetry`)、扎克·施奈德 (`zack_snyder_dark_myth`)、查德·斯塔赫斯基 (`john_wick_gun_fu`)、迈克尔·贝 (`michael_bay_kinetic`)、彼得·杰克逊 (`peter_jackson_epic_fantasy`)、雷德利·斯科特 (`ridley_scott_epic_light`)、丹尼斯·维伦纽瓦 (`villeneuve_monumental_minimalism`)、沃卓斯基姐妹 (`wachowskis_matrix_cyber`)、吉尔莫·德尔·托罗 (`del_toro_gothic_fairy`)、保罗·范霍文 (`verhoeven_cyber_satire`)、约翰·卡朋特 (`carpenter_synth_horror`) | IMAX 钳形时空跨时空剪辑、标志性推镜头面孔、重工业机械与深海荧光、十字居中纯动量废土追逐、严格轴对称马卡龙色板、油画慢动作神性雕塑、战术 Gun-Fu 长镜头格斗、赛博神光斜射、巨物极简神性沉思、矩阵子弹时间、哥特机甲怪兽、反讽肉体破坏、未知拟态冰雪惊悚。 |
| **04 悬疑惊悚黑色犯罪** | 12 | 阿尔弗雷德·希区柯克 (`alfred_hitchcock_suspense`)、大卫·芬奇 (`david_fincher_perfection`)、斯坦利·库布里克 (`stanley_kubrick_gaze`)、昆汀·塔伦蒂诺 (`quentin_tarantino_dialogue`)、盖·里奇 (`guy_ritchie_speed_cut`)、科恩兄弟 (`coen_brothers_absurdist`)、大卫·林奇 (`david_lynch_surreal`)、朴赞郁 (`park_chan_wook_baroque`)、马丁·斯科塞斯 (`scorsese_furious_energy`)、保罗·托马斯·安德森 (`pta_steadicam_epic`)、达伦·阿伦诺夫斯基 (`aronofsky_hip_hop_montage`)、埃德加·赖特 (`edgar_wright_rhythm_cut`) | 桌下炸弹信息差与眩晕变焦、冷峻黄绿机械运镜与心理手术刀、单点透视与冷酷凝视、章回体废话对白与墨西哥对峙、极速跳剪预演脑内打斗、虚无荒诞雪原鲜血、红色帷幔潜意识梦境、巴洛克走廊铁锤复仇、定格旁白黑帮狂躁、油井火海斯坦尼康、微距嘻哈三联跳切、音画合一动作卡点。 |
| **05 日本电影与动画** | 12 | 黑泽明 (`akira_kurosawa_weather`)、小津安二郎 (`yasujiro_ozu_tatami`)、今敏 (`satoshi_kon_match_cut`)、宫崎骏 (`hayao_miyazaki_ghibli`)、押井守 (`mamoru_oshii_cyber_philosophy`)、新海诚 (`makoto_shinkai_light_particles`)、庵野秀明 (`hideaki_anno_eva_psychology`)、北野武 (`takeshi_kitano_violence_blues`)、大友克洋 (`otomo_akira_cyberpunk`)、汤浅政明 (`yuasa_fluid_expressionism`)、细田守 (`hosoda_cyber_warmth`)、高畑勋 (`takahata_ink_sketch`) | 风雨暴雪自然气象力场与居合拔刀斩、一米高榻榻米平视低机位、跨时空匹配剪辑、水彩自然水滴与滑翔机飞行、赛博朋克深冷绿与义体解剖、逢魔时刻黄昏蓝粉渐变天空、全屏文字闪现与机甲暴走、北野蓝忧郁与突发面瘫枪击、新东京高密废墟核爆、野兽派鱼眼流体形变、纯白虚拟网络时空奔跑、狂乱毛笔草稿物哀。 |
| **06 欧洲艺术哲学长镜头** | 6 | 安德烈·塔可夫斯基 (`andrei_tarkovsky_time`)、费德里科·费里尼 (`federico_fellini_carnival`)、佩德罗·阿莫多瓦 (`pedro_almodovar_passion`)、迈克尔·哈内克 (`michael_haneke_cold_gaze`)、阿方索·卡隆 (`cuaron_immersive_long_take`)、泰伦斯·马力克 (`malick_golden_hour_whisper`) | 极慢流动长镜头水草沉思与四大元素、马戏团小丑游行梦境狂欢、高饱和阿莫多瓦红与浓烈女性情感、冰冷死寂长镜头与道德审问、360度三维穿梭连续长镜头、逢魔时刻逆光麦浪轻声低语。 |
| **07 竖屏短剧网生特化** | 5 | 90秒竖屏黄金三秒逆袭流 (`micro_drama_hook_reversal`)、动态漫破框流 (`dynamic_comic_frame_break`)、互动中式民俗微恐流 (`found_footage_chinese_horror`)、模拟信号规则怪谈流 (`analog_horror_mandela_effect`)、剧本杀密室回溯流 (`time_loop_deduction_noir`) | 9:16 竖屏居中黄金焦点与 0-3s 羞辱生死钩、分格边界震动破框与拟声大字爆裂、执法记录仪手机夜视窥视、CRT电视雪花与伪人怪笑、多线投票指认与时钟逆转光影。 |
| **08 数字国漫次世代先锋** | 5 | 国漫 3D 玄幻御剑空战流 (`donghua_3d_xianxia_aerial`)、虚幻引擎超写实 CG 流 (`unreal_engine_hyper_cg`)、第一人称极限跑酷视点流 (`hardcore_fpv_parkour`)、赛博故障艺术流 (`cyber_glitch_datamosh`)、微缩微距模型定格流 (`claymation_dark_stop_motion`) | 3D 动捕空中 FPV 缠斗与万剑大阵、Lumen/Nanite 亿级毛孔与物理粒子、纯主观头部跑酷与高空滑索、数据撕裂 RGB 色散通道重组、手工黏土指纹与 12fps 独特停顿感。 |
| **09 超级英雄与美漫视效** | 16 | 乔恩·费儒·钢铁侠机甲 (`jon_favreau_iron_man`)、罗素兄弟·战术协同 (`russo_brothers_synergy`)、詹姆斯·古恩·太空摇滚 (`james_gunn_cosmic_rock`)、奇异博士·曼陀罗分形 (`doctor_strange_kaleidoscope`)、塔伊加·维迪提·重金属神话 (`taika_waititi_mythic_neon`)、蜘蛛侠真人·天际线FPV (`spiderman_fpv_swinging`)、Spider-Verse·跨次元抽帧美漫 (`spider_verse_comic_multiverse`)、扎导·超音速音爆神话 (`zack_snyder_superman_epic`)、黑豹·非洲未来主义 (`ryan_coogler_afrofuturism`)、新蝙蝠侠·雨夜哥特侦探 (`matt_reeves_gothic_detective`)、佩顿·里德·微观量子 (`peyton_reed_ant_man`)、死侍·打破第四面墙 (`deadpool_meta_fourth_wall`)、詹姆斯·曼高德·暮狼废土 (`logan_gritty_western_noir`)、布莱恩·辛格·快银时间静止 (`quicksilver_time_freeze`)、尚气·东方武术十戒 (`shangchi_mystic_rings`)、毒液·共生体生物流体 (`venom_symbiote_fluidity`) | 机械装甲微米咬合与头盔 HUD、CQC 军警格斗与 360°英雄合体技、70s磁带摇滚走廊长镜头、万花筒镜像折叠与符文法阵、1000fps油画慢动作与高饱和雷电、高空反重力极速摆荡、12/24fps抽帧对冲与半色调网点破框、超音速音爆云与十字神性、振金战衣动能紫光脉冲、单支红色信号弹破黑夜走廊、微距探针深入量子微缩分形世界、直视镜头打破第四面墙吐槽、暮狼新西部血肉爪刃撕裂、1/1000s微秒级水滴子弹悬浮极速漫步、成家班逼仄空间拆招与十戒灵能轨道、黑色高光黏液流体形变触手暴风。 |
| **10 儿童家庭日常与治愈动画** | 12 | 乔·布鲁姆·布鲁伊 (`joe_brumm_bluey_family`)、高畑勋·山田君 (`isao_takahata_yamadas_slice_of_life`)、芝山努·樱桃小丸子 (`tsutomu_shibayama_maruko_nostalgia`)、本乡满·蜡笔小新 (`mitsuru_hongo_shinchan_family`)、宫崎骏·龙猫童真 (`hayao_miyazaki_totoro_childhood`)、阿斯特利·小猪佩奇 (`peppa_pig_minimalist_storybook`)、尼克·帕克·阿德曼 (`nick_park_aardman_claymation`)、汤姆·摩尔·海洋之歌 (`tomm_moore_celtic_folklore`)、本杰明·雷内·大坏狐狸 (`benjamin_renner_french_watercolor`)、麦家碧·麦兜故事 (`mcdull_hongkong_warmth`)、恩里克·夏日友晴天 (`enrico_casarosa_luca_seaside`)、木头·罗小黑非人哉 (`mtjj_wood_healing_creatures`) | 60cm 幼童平视机位与亲子角色扮演、留白 60% 粗草稿与家庭俳句日记、昭和水彩背景与冷面全知旁白吐槽、歪曲广角透视与市井烟火日常、水粉自然光与蹒跚学步重力反馈、纯侧面 2D 几何绘本与跳泥坑水花、指纹肌理手工粘土定格与默片肢体、凯尔特黄金螺旋水彩发光、灵动钢笔淡彩与反差萌跨物种母爱、蜡笔实景拼贴与大智若愚童真哲理、3D 拟手绘水彩夏日阳光与少年纯真、极简二值化线条与慢生活萌物神态。 |
| **11 当代前沿动画与非真实感渲染** | 12 | 米尔戈·爱死机风格写实 (`alberto_mielgo_stylized_realism`)、福蒂奇·双城之战 (`fortiche_arcane_painterly_2_5d`)、桑德斯·荒野机器人 (`chris_sanders_wild_robot_impressionism`)、石之予·青春变形记 (`domee_shi_turning_red_fluffy_3d`)、道格特·头脑特工队 (`pete_docter_inside_out_luminescent`)、山田尚子·京阿尼微动作 (`naoko_yamada_kyoto_bokeh_intimacy`)、新海诚·超高动态光影 (`makoto_shinkai_hdr_hyper_light`)、押山清高·蓦然回首 (`kiyotaka_oshiyama_look_back_raw_lines`)、田晓鹏·深海粒子水墨 (`tian_xiaopeng_deep_sea_particle_ink`)、赵霁·追光神话朋克 (`zhao_ji_light_chaser_myth_punk`)、巴勃罗斯·克劳斯体积光 (`sergio_pablos_klaus_volumetric_2d`)、博克莱·阿甘妙世界 (`ben_bocquelet_gumball_multimedia_hybrid`) | 油画厚涂贴图与纪实手摇颠簸、2.5D 手绘哑光覆膜 3D 骨骼与电影大画幅虚焦、莫奈印象派油画笔触与森林漫射神光、超写实毛发与 Q 弹挤压拉伸、情绪灵魂具象化发光微粒、85mm F1.4 极浅景深与肢体微动作、超高动态 HDR 晨昏天光与彗星粒子、纯手绘原画铅笔生命力与狂奔透视、数十亿 3D 水墨粒子与潜意识深海幻境、东方神话朋克与太极图水墨降维、2D 手绘体积光与法线光影追踪、多媒体媒介跨维度碰撞与荒诞爆笑日常。 |

---

## 🛠️ 4. 全流程六大创作赋能工坊体系 (6 Core Creation Workshops)

### 4.1 剧本与故事架构工坊 (Narrative & Plot Workshop)
- **黄金 3 秒生死钩 (The Hook)**：短剧开篇 3 秒必须直面核心危机（枪口顶头、退婚打脸、抄斩圣旨）。
- **90 秒节拍器 (90-Second Beat Machine)**：
  - `0-5s` 悬念生死钩 ➔ `5-30s` 极致打压蓄水池 ➔ `30-60s` 信息差引爆第一重反转 ➔ `60-80s` 统治力爽点释放 ➔ `80-90s` 悬崖断点留钩。
- 参考模版：[`assets/templates/micro_drama_script_beat_template.md`](assets/templates/micro_drama_script_beat_template.md)。

### 4.2 分镜与镜头视听设计工坊 (Cinematography & Storyboarding)
- **六栏工业分镜标准**：【镜号】+【景别机位 (EWS/WS/MS/MCU/CU/ECU)】+【运镜动线 (Dolly/Pan/Tracking/Whip Pan)】+【画面核心视觉 (动作/构图/景深光影)】+【声音设计 (台词/音效/配乐)】+【AI 生成提示词】。
- 参考指南与模版：[`references/cinematography-storyboard-guide.md`](references/cinematography-storyboard-guide.md) 与 [`assets/templates/storyboard_shot_sheet_template.md`](assets/templates/storyboard_shot_sheet_template.md)。

### 4.3 动作与武术招式拆解工坊 (Action & Martial Arts Choreography)
- **邵氏硬桥硬马六步拍点法**：
  1. `起势对峙` (沉马立桥，蓄势待发)
  2. `首击发力` (蹬地转腰，中门直冲)
  3. `格挡截桥` (上架沉桥，寸劲截断)
  4. `近身缠绕` (圈手缠腕，贴身顶肘)
  5. `爆裂重创` (受力凹陷，击飞砸碎木桌)
  6. `势能收束` (吐气定格，回气立势)
- 参考手册与模版：[`references/action-choreography-handbook.md`](references/action-choreography-handbook.md) 与 [`assets/templates/action_beat_breakdown_template.md`](assets/templates/action_beat_breakdown_template.md)。

### 4.4 场景空间与场面调度工坊 (Spatial Mise-en-Scène & Blocking)
- **几何三角站位**：三人博弈形成不等边三角形，顶角掌握裁判权，底角形成视线盲区。
- **多层景深阶梯 (Deep Staging)**：
  - 前景（虚化遮挡：滴血剑尖/残破酒杯） ➔ 中景（核心人物激烈交锋） ➔ 后景（暗门开启/火海蔓延）。
- 参考指南：[`references/spatial-mise-en-scene-guide.md`](references/spatial-mise-en-scene-guide.md)。

### 4.5 演员微表情与表演指导工坊 (Acting & Micro-Expressions)
- **FACS 级解剖生理反馈**：
  - 拒绝“他显得非常惊讶” ➔ 必须写为：“提上唇肌紧缩，瞳孔瞬间收缩至针尖大小，下颌咬肌剧烈痉挛，冷汗自太阳穴滑落”。
- 参考指南：[`references/acting-micro-expressions-guide.md`](references/acting-micro-expressions-guide.md)。

### 4.6 跨流派双导演融合工坊 (Directorial Style Blending Mode)
- 支持任意两个流派视听 DNA 深度交融（如张彻阳刚血战 × 扎克·施奈德暗黑神性慢动作，或荒野机器人 × 京阿尼微动作，或布鲁伊 × 卡通沙龙水彩治愈）。

---

## 💻 5. CLI 工具链与自动化调用 (CLI Tooling)

技能内置工业级生成引擎 [`scripts/director_synthesizer.py`](scripts/director_synthesizer.py)：

```bash
# 1. 查看 11 大系 120 个流派清单
python3 skills/topic-director-cinematic-master/scripts/director_synthesizer.py --mode list

# 2. 生成六栏工业级分镜表 (单流派)
python3 skills/topic-director-cinematic-master/scripts/director_synthesizer.py --mode storyboard --archetype chris_sanders_wild_robot_impressionism --title "森林漫步" --desc "机甲大个子小心翼翼护送初生小雁穿越秋日丛林"

# 3. 跨界双流派融合分镜生成 (荒野机器人 × 山田尚子京阿尼散景微动作)
python3 skills/topic-director-cinematic-master/scripts/director_synthesizer.py --mode storyboard --archetype chris_sanders_wild_robot_impressionism --blend naoko_yamada_kyoto_bokeh_intimacy --title "晨光中的第一步" --desc "小雁在晨光露珠中怯生生地挪动脚蹼并贴在机械手指上"

# 4. 生成动作力学拍点拆解（参数名为 --chars）
python3 skills/topic-director-cinematic-master/scripts/director_synthesizer.py --mode action --archetype shaw_lau_kar_leung --title "客栈夺命棍" --chars "少林武僧 vs 蒙面刺客"

# 5. 编译输出标准 XML 导演级 Agent Prompt
python3 skills/topic-director-cinematic-master/scripts/director_synthesizer.py --mode compile --archetype tian_xiaopeng_deep_sea_particle_ink --blend makoto_shinkai_hdr_hyper_light --role "光影粒子水墨总导演"

# 6. 静态体检文本质量（参数名为 --text，揪出文学化虚假描述与劣化废词）
python3 skills/topic-director-cinematic-master/scripts/director_synthesizer.py --mode audit --text "主角和反派打得难解难分，场面十分紧张！"
```

---

## 🛑 6. 红线与禁忌 (Guardrails & Anti-Patterns)

1. **绝对禁止文学化抽象修饰**：
   - 严禁出现“两人打得不可开交”、“气氛极其诡异”、“发出震天怒吼”等无视听实体的空泛套话。
2. **严禁无视物理受力与机位**：
   - 所有动作必须明确发力起点（足底/腰跨/手腕）、受力载体（骨骼/板凳/砖石）与摄影机捕捉角度（仰拍/甩镜头）。
3. **分镜必须具备可执行声画对位**：
   - 每一个分镜必须同时给出明确的【画面视觉】与【声音设计（音效+配乐+台词）】。
4. **AI 提示词必须符合渲染引擎标准**：
   - 提示词必须包含明确的镜头景别、光影基调、色彩空间与画质渲染器参数。
