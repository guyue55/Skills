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
