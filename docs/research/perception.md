# 从“像照片”到“看得出材质”，两篇实验能解释多少？

[视频 00:41–01:04](https://www.bilibili.com/video/BV1HSSszSEeg/?t=41) 的五项结果大致对得上原文。[02:43–02:57](https://www.bilibili.com/video/BV1HSSszSEeg/?t=163) 的“只有”说得太满。前一篇问一张图像不像照片，后一篇问换了光还能否认出同样的表面反射特性。两组实验都没让人判断作品是否由 AI 生成，也没测“高级感”或“电影感”。

## 2001 年，为什么真照片也会被判成 CG？

[Paul Rademacher、Jed Lengyel、Edward Cutrell、Turner Whitted，北卡大学教堂山分校与微软研究院，2001 年 6 月](https://www.microsoft.com/en-us/research/publication/measuring-the-perception-of-visual-realism-in-images/)。Whitted 是第四作者。非图形专业受试者随机逐张看简单物体的静帧，二选一判断真或假。研究者统计每个条件下被判为真的回答比例，用重复测量逻辑回归检验变化。[原文 PDF 第 4–5 页，§3](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/01/EGRW2001-Rademacher-final_version.pdf#page=4)

| 实际操纵的变量 | 结果和限制 |
|---|---|
| 18 人，每人看 30 组白色木块照片，每组分别用均匀喷漆和能看见刷痕的粗毛刷涂漆 | [第 7–8 页，§5](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/01/EGRW2001-Rademacher-final_version.pdf#page=7) 的照片全是真的。喷漆组被判真比例 39%，刷漆组 71%，相差 32 个百分点，p = .0003。作者未确定是哪种表面特征起作用。不能把差异归给着色器的 roughness 一个参数，更没测污渍、磨损或老化。 |
| 18 人，12 种布局各拍 5 档半影，平均半影角约 0.39° 至 10.3° | [第 6 页，图 2–3](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/01/EGRW2001-Rademacher-final_version.pdf#page=6) 最硬一档被判真比例最低，总体 p = .0379。与最硬档比较，到第 4 档约 5.21° 才显著。最软两档差异未达显著。不能据此指定全场景通用光源角度或模糊半径。 |
| 10 人，每人看 40 张图，物体数 2、4、8、30，全方块或一半换成球和蛋形 | [第 8 页，§6.1](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/01/EGRW2001-Rademacher-final_version.pdf#page=8) 和[第 10 页，图 5](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/01/EGRW2001-Rademacher-final_version.pdf#page=10) 按实际个数回归 p = .1193，按档位回归 p = .0597，形状种类 p = .4454。视频图卡上的“形状种类”准确。不能扩大为面数、倒角、轮廓或几何复杂度无关。 |
| 7 人，6 种布局 × 2 种影子 × 1、2、4 盏灯，按辐射量叠加照片并补偿曝光 | [第 9–10 页，§6.2–6.3](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/01/EGRW2001-Rademacher-final_version.pdf#page=9) 灯数 p = .4546。没有检出多加同类灯的稳定收益，不能说明灯位、光源面积、光比或反射环境无关。 |

关键限定是**前五项都用照片或照片合成**。另找 7 人用 3D Studio Max 渲染图复试，仅复试了阴影与纹理，方向一致，分别为 p = .0265 和 p < .0001。纹理取自木块正交照片。其余三项没有 CG 复试。小样本未检出显著差异，不足以证明效果为零。[第 11–12 页，§7，图 9–10](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/01/EGRW2001-Rademacher-final_version.pdf#page=11) 原 PDF 部分图号重复，引用时宜同时标页码。

## 2003 年，单盏灯也能让人看清粗糙度吗？

[MIT 的 Fleming、Dror、Adelson，Journal of Vision 3，347–368](https://cs.stanford.edu/people/rondror/papers/fleming_jov_03.pdf#page=1)。视频中的[绿球是第 349 页图 2](https://cs.stanford.edu/people/rondror/papers/fleming_jov_03.pdf#page=3)，用一个点光和两个实拍环境展示同一材质。要判断结论强弱，值得翻到图 15。

- **怎么测**　4 人中一位为作者，两位有经验，一位新手。观察者调节另一颗球的镜面反射率和粗糙度，让两颗受光不同的球看起来材质相同。Ward 模型的漫反射固定。测试球有 8 种实拍环境、5 种人工照明，每种 110 个反射参数组合。匹配球固定在 Galileo 环境。[第 352–356 页，图 6–11](https://cs.stanford.edu/people/rondror/papers/fleming_jov_03.pdf#page=6)
- **结果**　实拍环境下总体匹配较准确，但不同环境仍有系统偏差。合并后镜面反射率与粗糙度的均方根误差分别为各自测试量程的 28% 和 16%。这是误差占量程的比例，不能转成识别正确率。[第 357–359 页，图 13–15](https://cs.stanford.edu/people/rondror/papers/fleming_jov_03.pdf#page=11)
- **反例**　只用一个矩形面光源，粗糙度匹配就能接近实拍环境的表现。这个例外限于粗糙度。白噪声和粉红噪声照明下匹配很差。由此可以优先试有亮区、有边界的反射环境，不能推断一定要用实拍 HDRI、一定要更暗或一定要反射出可辨认的房间。[第 359 页图 15](https://cs.stanford.edu/people/rondror/papers/fleming_jov_03.pdf#page=13) 及[第 365–366 页图 20 与讨论](https://cs.stanford.edu/people/rondror/papers/fleming_jov_03.pdf#page=19)
- **后续的限制**　Olkkonen 与 Brainard（2011）让 4 人比较两物中哪个更有光泽或更亮，其中 3 人还完成第二组光场比较。把 Grove 换成 Kitchen 时，光泽判断变化取决于物体是 Blob 还是 Pepper，个别观察者对两种形状的判断变化方向相反。明度判断没有出现同样的交互。球上调好的光泽要在目标造型上复核。[原文第 1020–1022 页，图 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3485792/)

## 给 3D Agent 的操作建议

以下是从结果推导出的检查顺序，尚未经上述实验直接验证。

1. **先定位问题。** 轮廓、尺度、接触关系有误就先修几何或摆位。若轮廓已对，写实物体仍像玩具，再做材质与光照对照。对干净新品、硬日照和风格化作品，保留有参考依据的光滑表面或硬影。
2. **拆成可以复查的改动。** 固定镜头、曝光、色调映射、几何与输出尺寸。先只换表面细节，按实物工艺放置有尺度、有方向的刷纹等。另从原版出发只改光源面积，保持主体亮度可比。再试矩形亮区或与场景相符的环境反射。分别保留原图和对照图，最后组合有效改动。
3. **在成品镜头验收。** 让目标物和旁边另一种形状都进入测试。在主视角和一个斜角检查能否区分预设材质、阴影是否解释接触位置、暗部是否仍有需要读出的结构。把“像不像参考照片”“能否看出指定材质”“是否符合艺术方向”分开记。视频中[删除两盏补光的演示](https://www.bilibili.com/video/BV1HSSszSEeg/?t=197)可作为一次对照，不能据此永久禁用补光。
