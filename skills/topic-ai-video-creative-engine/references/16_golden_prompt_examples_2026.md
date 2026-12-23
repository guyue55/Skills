# 2026 黄金样片提示词库 (Golden Few-Shot Prompts · Seedance 2.6 / Kling 4.5 / MiniMax H3)

> **ZPD 照抄指南**：不懂写长英文提示词没关系——直接选一个最像你想拍的样例，**只替换【主体】【场景】【台词】这 3 处**，就能稳稳拍出电影感。本库样例均基于 2026-12 官方指南与社区高分实战经验核验提炼。

---

## 样例 1：高燃科幻动作追逐（`Seedance 2.6` / `Kling 4.5`）
*适用场景：测试肢体动量、火花碎屑、物理碰撞与高速跟拍*

```text
Style: Cinematic sci-fi action film style, 24fps cinema shutter, dramatic overcast contrast.
Subject: A female soldier in matte white armor with a glowing blue visor, fighting a tall four-legged combat robot with orange warning lights on a ruined city highway at dusk.
0-3s: Low wide tracking shot. The soldier sprints toward the robot through drifting smoke, past burning car wrecks. The robot swings a heavy metal arm down.
3-6s: Low tracking action shot. She slides under the robot's arm on her knees — sparks fly aggressively where her armor scrapes the asphalt — and fires a bright blue energy rifle into its chest.
6-8s: Close-up shot. The robot's chest plate cracks open with blue electrical bursts, staggering back one step.
Audio: Heavy boot sprints, sharp crackle of plasma fire, metallic scraping sparks on concrete, deep sub-bass impact hits. No music.
Constraints: Keep armor, visor, and rifle design consistent throughout. No text or captions.
```
*学习点：不要写“史诗级战斗”，要写**“护甲刮擦沥青迸出火花”**这类可渲染的物理反应。*

---

## 样例 2：竖屏短剧 / 情绪对白反转（`Kling 4.5 Preview`）
*适用场景：自然口型同步、微表情、压迫感与多镜对话*

```text
Style: Moody psychological drama, shallow depth of field, natural overhead tungsten light.
Subject: A rugged detective in his late 40s with stubble and a weathered leather jacket, sitting at a scratched wooden interrogation table.
0-4s: Medium static shot. He leans forward, resting his forearms on the table, looking off-camera with a weary expression. Detective speaks in a low, gravelly, exhausted tone: "I told you the file was empty before midnight. Nobody else touched it."
4-8s: Tight close-up tracking shot. His jaw tightens slightly as he waits for a response, blinking naturally, soft rim light across his temple. Detective speaks: "Check the logs again."
Audio: Clean noise-free vocal audio, subtle room tone, muffled rain against frosted glass. SFX only, no background music.
Constraints: Single speaker per shot, accurate lip-sync, stable eye pupils.
```
*学习点：**一个镜头只让一个人开口**，避免多角色串音和口型错位；写明语气（`low, gravelly, exhausted tone`）。*

---

## 样例 3：高级感商业产品微距广告（`Kling 4.5` / `Seedance 2.6`）
*适用场景：玻璃折射、金属拉丝反光、极简高级感*

```text
Style: Luxury cosmetic commercial, pristine studio lighting, razor-sharp macro focus.
Subject: A single rectangular cobalt-glass perfume bottle with beveled edges and a brushed silver cap, standing on polished black obsidian stone against a deep navy backdrop.
0-2s: Locked frontal macro shot. A narrow strip of white light travels smoothly from the left bevel toward the center, turning the dark glass radiant translucent blue along its path.
2-5s: Orbital push-in. The light sweeps across the brushed metal cap, creating a thin crescent reflection around the silver rim.
5-6s: Light exits along the right bevel, holding a clean product silhouette.
Audio: Minimalist ambient tone, one clean glass chime peaking as the light hits the silver cap. No voiceover, no music.
Constraints: Keep bottle shape, beveled glass, and silver cap completely rigid. Zero warping.
```

---

## 样例 4：温馨家庭 / 宝宝清晨多拍（`MiniMax H3` Ref2VA）
*适用场景：多图锁脸、细腻微表情、立体声环境音与准确 `<d>` 对白*

```text
[Reference: @Image1 = baby identity and overalls only]
integrated_multimodal_description: Hand-drawn 2D watercolor animation with soft organic linework. Medium close-up at 60cm toddler eye-level in a warm sunlit living room with oak floorboards and sheer white curtains. Timeline: [0-3s] The toddler referencing @Image1 sits steadily on the rug, eyeing wooden blocks with a natural curious blink. [3-7s] Tiny hands carefully stack the third blue block on top without wobbling. [7-10s] The blocks hold steady; the toddler breaks into a wide smile, claps softly, and speaks: <d>[English] Ta-da!</d> Camera: Locked eye-level frame with gentle crisp push-in. Crisp real-time pacing, no sluggish drag.
overall_soundscape: Soft wooden block clack, gentle toddler giggle, distant morning birds.
non_diegetic_music: N/A
```

---

## 样例 5：多镜叙事公路追车（`Seedance 2.6` / `Kling 4.5`）
*适用场景：一次生成 3 个连贯切镜，保持同一辆车和风格统一*

```text
Style: Action-adventure documentary style, vibrant natural color grade.
Shot 1 (0-4s): Wide aerial drone shot. A vintage turquoise sedan races down a sunlit winding evergreen mountain highway, kicking up light road dust. Audio: Classic engine roar, rushing wind, gravel crunch.
Shot 2 (4-8s): Low-angle reverse tracking shot from a chase vehicle. Moving asphalt texture and pine trees flashing past. Audio: Tire screech drifting around a tight bend, gear shift.
Shot 3 (8-12s): Close-up profile inside the car. The focused driver in aviator sunglasses swiftly counter-steers. Audio: Sharp intake of breath, steering whine.
Constraints: Maintain exact turquoise color and chrome trim of the sedan across all cuts.
```

---

## 附录：MiniMax H3 进阶实战铁律（2026 社区高分经验）

1. **`Ref2VA` vs `FL2VA` 别用混**：
   * 首尾帧过渡 / 简单文生视频 → 用 **`FL2VA`**；
   * 多角色锁脸、锁服装、锁 Logo、参考运镜视频 → 用 **`Ref2VA`**。
2. **画外音防误动嘴唇**：写旁白（VO）时，务必明确写 `off-screen narration` 且声明画面中角色 `remains non-speaking`，防止画面人物跟着念稿。
3. **省钱工作流（Prototype Low, Render High）**：先用 480p/768p（或 Draft Mode）跑顺构图、节奏与镜头衔接，满意后再用原生 2K/4K 重出正式版；ComfyUI 本地跑 Ref2VA 时记得设 `ref_image_size=match` 降低显存与耗时峰值。
4. **锁死运镜防乱漂**：没写运镜约束时模型可能会乱推乱摇，需要静止时请明确写 `locked off on a tripod, no zoom, no pan`。
