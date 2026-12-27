# 信号站 · Signal station

![桥从线稿过渡到着色，一名穿黄雨衣的人走向红色值班室](banner.webp)

先让人认出目的地。桥拱框出海面，黄色雨衣给出尺度，红房子和窗光回答“去哪里”。

![沿湿木桥走向门口、手常握的栏杆和檐下回望的路径](walk.webp)

再换到行人视角。选一处远处能认出的形、一处手能碰到的材料、一处转身才看见的变化。用它们写[建模要求](../docs/workshop/quality.md)。

两幅图用 OpenAI ImageGen 生成，分镜以横幅为参考，均转为 WebP。它们表达设计意图。桥的弧度、入口与背面还要在同一份模型里定下来。[Blender 实验](../examples/signal/)只搭建屋顶、喇叭与值班室局部。

Both paintings are AI-generated concept art. The Blender study models the signal horn and part of the station. The bridge and the walk are concept references.

<details>
<summary>横幅的原始提示词 · Banner prompt</summary>

Create a finished panoramic illustrated masthead for an open-source 3D art field guide. Very wide 3.6:1 horizontal format, full bleed, no frame. Text must read exactly “3D Agent Skills” once, no other words, digits, tiny labels, annotations, logos or watermark. A beautiful bold ivory neo-grotesk title with tight expert kerning, two flush-left lines “3D Agent” over “Skills”, at the left 6%, occupying about the left third. Large and legible at thumbnail size. Keep clear space around type on a deep ink-petrol shadow.

A single continuous hand-painted coastal world fills the image. This is a crafted animation background, with tactile gouache, dry brush edge control, deliberate large graphic shadow masses, and finely inked architecture, like a mid-century illustrated adventure book printed with great care. Dominating the right is a memorable vermilion sea-rescue signal cabin with a glowing wraparound window, a tall slanted aerial and a single great off-white circular horn, anchored on dark geometric basalt, reached by one slender ochre footbridge with a believable railing over a sea arch. The eye is just above the causeway. Two joined edges of the bridge near the center transition from delicate ivory construction lines and perspective blocking into richly finished timber and painted metal. Let this transformation feel like a draftsperson's unfinished pencil drawing continuing into paint, with sparse faint perspective lines in the shadow, never a wireframe overlay on everything. A tiny figure in a yellow coat midway along the span gives scale. Through the negative space beneath the bridge see broken turquoise sea, a little foam, and lighter receding blue-grey cliffs in mist. A shaft of peach sun after a storm grazes just the weather side of the cabin and warms a sliver of path. Dark cool foreground, luminous overcast sky. Restrained saturation with one vermilion focal point, strong hierarchy and asymmetric balance. Keep text, person, bridge and entire cabin away from the edges inside the middle horizontal band so a very wide banner crop is possible. No split panels, gradients behind type, glowing outlines, fantasy mushrooms, floating objects, robots, UI, charts, emojis or generic tech imagery.

</details>

<details>
<summary>分镜的原始提示词 · Three-view prompt (uses the banner as reference)</summary>

Create a NEW wordless visual study for the 3D artist's field guide illustrated in the reference. Retain the setting, colors, period and tactile animation-background medium, WITHOUT any typography. A single very wide 3:1 landscape illustration containing exactly THREE square panels of equal width aligned horizontally, edge-to-edge with only two fine warm paper divider lines. Three separate paintings, careful physical continuity. Every panel is filled right to its edges. Absolutely no text, numbers, diagrams, arrows, borders around the outside, title, UI or labels. No split view inside a panel.

Panel 1, left: at human eye level on the narrow bridge in the first image, a short distance behind the tiny yellow raincoat keeper with a small dark backpack. Two graceful simple railings in correct perspective lead toward the SAME wind-beaten vermilion maritime signal cabin with its glowing wrap-around lookout, little slanted mast, and ONE old ivory public-address horn on the roof. Wet wooden planks direct the eye to a dark open door with a shaft of butter-yellow light falling onto the deck. Gusty blue-grey morning after the rain, afternoon sun gleaming off just one edge, huge waves far below.

Panel 2, center: a beautiful extreme CLOSE UP still-life painting that fills the square, looking down the warm ivory upper handrail of the same bridge, lacquer on its crown polished through by hands, a dark steel bracket and bolted junction on the third. Fine droplets hanging under the tube catch small cool points of light. A narrow orange cabin highlight runs along the polished top. The breaking turquoise waves and dark rock far below are simplified into soft painterly shapes beyond the railing. No hand. Clear hierarchy, this frame is about TOUCH.

Panel 3, right: turn around from under the far eave at the cabin looking BACK along the same bridge toward the massive dark cliffs and distant blue headlands. A strip of worn red door jamb at right edge; cool sea spray between cliffs, a glimmer of reflected sky on the wet path gradually stops at the dry planks of the sheltered threshold in the foreground. No cabin as destination here. No people in the second and third panel.

Like a set of original environments for an exquisitely painted adventure feature film. Restrained graphic masses of ultramarine shadows. Evidence of a clear place, materials, motion and weather. Tactile gouache, dry-brush texture and inked joinery, nuanced lighting, silhouettes still clear at small size; cohesive color key in all three views.

</details>
