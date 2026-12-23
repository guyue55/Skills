# 跨镜连贯性、物理因果律与电影级冷门实战技巧 (Continuity & Causality Handbook)

> **为什么单镜惊艳、剪一起却像“拼凑 Demo”？** 因为 AI 是在逐帧猜概率，并不会自动记住上一镜的世界。本手册用大白话沉淀 **5 大连贯性与因果律铁律 + 4 个业内很少外传的冷门技巧**。

---

## 一、 空间连贯性：别让两个人物在切镜后“瞬移换边”

### 1. 180 度轴线法则（绝不越轴）
*   **翻车现场**：上一镜 A 在左边、B 在右边，切个特写突然 A 跑到右边去了。
*   **写法铁律**：在连续对话镜头里，**把站位和轴线写死**：
    *   `[Character A] is seated strictly on the left side of the frame, [Character B] strictly on the right.`
    *   `Camera stays on the same side of the imaginary line between them. Maintain consistent screen direction.`

### 2. 视线匹配（Eyeline Match）
*   **翻车现场**：两个人明明在吵架，眼神却都直直盯着空气或镜头。
*   **写法铁律**：写明**视线偏转方向**，正反打成对写：
    *   镜头 A（左边的人说话）：`Gaze fixed 10 degrees off-camera toward screen-right, looking directly at B.`
    *   镜头 B（右边的人听）：`Over-the-shoulder shot, positioned on the right, looking steadily screen-left.`

---

## 二、 物理因果律（Causality）：杜绝“飘浮感”和“未碰先飞”

*   **核心原理**：不要只写结果，要把 **`起因 → 接触 → 受力后果 → 余波`** 写全。
*   **对比示例**：
    *   ❌ 差写法：*“A cup falls.”*（AI 常常让杯子飘着或落地不碎）
    *   ✅ 好写法：*“A ceramic cup slips from fingers, accelerates downward by gravity, impacts the oak floor, and shatters into distinct shards with liquid splashing outward.”*
*   **防假人暴走**：情绪文戏明确限制动作幅度——`Locked-off camera. Restrained, subtle facial reactions. Controlled breathing. No exaggerated head swaying.`

---

## 三、 跨镜衔接 3 大绝招（把散镜头粘成电影）

### 1. 尾帧接力（Last-Frame Chaining）
*   **操作**：导出镜头 A 的**最后一帧** → 上传为镜头 B 的 **首帧（I2V）** → 在镜头 B 开头写：`Continuing from the previous frame, the camera pushes forward past the character's shoulder as they step out into the rain.`
*   **效果**：彻底消灭人物瞬移、背景突变、衣服换色。

### 2. 动接动（Match on Action）
*   **原理**：人眼在画面运动速度最快的那一刻，会忽略剪辑接缝。
*   **操作**：
    *   镜头 A（中景）：`character abruptly turns head left, 35mm.`
    *   镜头 B（特写）：`matching lighting, character's head finishes turning left to face camera, 85mm.`
    *   剪辑时把两段重叠 5–10 帧，在**转头最快、带运动模糊的那一帧**硬切！

### 3. 全片统一色温与光影母版（Master Look Frame）
*   **翻车现场**：每批生成的黑位、白平衡都差一点，拼起来像 3 个剧组拍的。
*   **解法**：
    1. 提示词里固定复用同一句光影标签（如 `consistent soft overcast light, 5600K color temperature, muted teal-amber grade`）；
    2. 剪辑调色时**不要逐镜乱套 LUT**，先把全部片段打成复合片段，在**整条时间线层级**统一黑位（Lift）和高光（Gain），再叠一层细微 35mm 胶片颗粒把画质“粘”成一体。

---

## 四、 业内很少说的 4 个冷门高阶技巧 (Hidden Tricks)

1. **多参考图「光源方向必须一致」**：
   * 传 `@Image1`（人物）和 `@Image2`（背景）时，**绝对不要让人物是强烈左侧光、背景却是正面平光**——AI 会在人物边缘拼出脏乎乎的假光晕！
2. **用“音频先行”反向逼迫画面精准对齐（Joint Diffusion）**：
   * 在原生音画模型（Seedance 2.6 / Kling 4.5 / MiniMax H3 / Veo 4）里，把动作声效紧贴画面动作写（如 `loud metallic screeching syncing with the brake spark`），模型会用声音波形峰值反过来对齐画面接触帧！
3. **短段生成 + 延长（Short Bursts & Extend）**：
   * 如果不需要超长一镜到底，**4–5s 短爆发 + 尾帧接力**往往比硬写一段 30s 提示词稳得多、废片率低得多。
4. **反推爆款视觉参数（JSON Reverse-Engineering）**：
   * 看到特别好看的电影截图，让多模态 AI 反推它的 `Lighting / Camera Rig / Lens / Motion Physics / Texture`，再喂给本技能的 `UnifiedShotIR`，比自己绞尽脑汁想形容词准 10 倍。

---

## 五、 本手册已在代码中可执行落地的字段（传了就自动生效！）

在 `UnifiedShotIR` JSON 里填入以下**可选字段**，[`prompt_adapters.py`](../scripts/prompt_adapters.py) 会自动把它们编译进 Seedance 2.6 / Kling 4.5 / MiniMax H3 / Veo 4 / Wan 的提示词：

| 字段 | 示例值 | 自动编译效果 |
| :--- | :--- | :--- |
| `chain_from_prev` | `true` | 自动注入 `Continuing seamlessly from the previous frame.`（尾帧接力） |
| `screen_position` | `"left"` / `"right"` | 锁死左右站位与 **180° 轴线** |
| `eyeline` | `"right"` / `"left"` / `"camera"` | 精确锁死 **视线匹配** 方向（10° off-camera） |
| `continuity_lock` | `"5600K overcast, identical navy coat"` | 固定全片色温、光线与服装持久性 |

---

## 六、 补齐 3 个剪辑与防崩冷知识（2026 实战）

1. **30° 景别/角度差法则**：同一个人连切两镜时，机位角度至少变 **30°**（或景别大跨度切换，如全景→特写），否则像“抽搐卡顿”。
2. **J-Cut / L-Cut 声音桥接**：把下一镜的声音提前 **0.5–1.5s** 铺在上一镜末尾（J-Cut），或上一镜余音延后到下一镜开头（L-Cut），能瞬间抹掉 AI 片段之间的“拼凑感”。
3. **4 大高频画面翻车秒修**：
   * **手部崩坏**：简化手部动作（平放/戴手套），优先用 FLUX/MJ 画完好手再做 I2V。
   * **镜面/反射穿帮**：避免“照镜子交互动作”，改用模糊虚焦反光或错开角度。
   * **背景人群融化**：明确 `shallow depth of field, background crowd heavily blurred into soft bokeh`。
   * **画面文字乱码**：商用标题/Logo/字幕**一律在剪辑软件后贴**，不要指望视频模型逐帧拼对。

---

## 七、 特殊高难场景按需速查（不常驻 SKILL.md，遇到再读）

> 以下 5 条为抽象提炼的工程机制（经查重确认前文未覆盖），遇到对应高难场景时按需取用：

1. **人数闭合（多人混战防多刷敌人）**：
   * 群战必须写死“**全场固定 N 名敌人**”，清完某几人后显式写“**剩余 M 人**”，禁止前后出现“全部击倒后又冒出残敌”的矛盾描述，否则模型会凭空多刷路人敌人。
2. **两段式真图契约（防瞎猜首帧）**：
   * 图生视频（I2V）管线严格分为「**出定妆/首帧图 → 核验真实成图 → 再定视频动态**」。尚未拿到真实成图时，预写的动态运镜必须标记为“待成图校正”，严禁假装已按图分析。
3. **白模空间锁（复杂 3D 运镜/多角色站位防穿模）**：
   * 当纯文字 `continuity_lock` 仍压不住背景建筑闪烁或多角色穿模时，改走三步法：**3×3 白模九宫格 / 简易 Blender 白模骨架视频 → 作为运镜与走位参考（R2V）→ 再渲染最终画质**（先锁空间结构，再渲材质光影）。
4. **导演名 / 片厂名脱敏（防关联误杀与版权拦截）**：
   * 最终可执行 Prompt 中**不要直接写导演名、片厂名或真实经典电影年代标签**（如 `邵氏`、`1970年代`），一律编译为可观察的物理参数（焦距、景深、光向、色温、剪辑节奏、动作发力方式）。
5. **审片证据链与结论枚举（替代“感觉有点假”）**：
   * `Critique` 阶段必须把问题落在具体秒数/帧证据上，并归类为可执行结论枚举：`ready`（可交付）/ `post_fix`（后期剪辑调色可修）/ `regenerate_segment`（仅重跑单段）/ `reject`（重写 IR）/ `insufficient_evidence`（需补抽帧/试听）。
