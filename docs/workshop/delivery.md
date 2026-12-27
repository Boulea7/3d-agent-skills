# 从建模文件到可运行资产

以一名背包角色和一排重复路灯为例。角色用来验证骨骼、衣物和动作，路灯用来验证实例、阴影和远景。只交静态道具时，跳过骨骼与动画，仍要测枢轴、背面和最远可见距离。以下是试验方案，未运行样例，文中的轮次和阈值仅供设计测试。

## 先定参照，再导出

在源文件副本里放一根一米标尺，标明前向和落地点。保存正侧背、掠射光和近景截图，记下包围盒尺寸、枢轴、材质槽、动作名称和时长。给可动件写一条能观察的要求，例如灯罩绕铰链转动时，固定端始终贴合灯杆。标尺只进测试版。glTF 采用右手系、Y 朝上、长度单位为米。让导出器负责一次坐标转换，回读后量世界空间尺寸，检查父级缩放和镜像后的绕序。绑定后不要单独重置网格或骨架的变换。[glTF 坐标与单位](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#coordinate-system-and-units)

清理重复面、零面积三角形和意外开口，保留设计需要的单层布片。关掉双面显示检查面朝向。肩肘等弯曲区留足环线，用棋盘格查拉伸，用低级 mip 查 UV 岛串色。可复用的对称纹理允许重叠，独立烘焙的区域要分开。先固定最终三角划分再烘切线空间法线，确保运行时使用相同 UV 和切线基。导出时四边面会拆成三角形，硬边与 UV 接缝可能拆顶点，预算应记导出后的顶点和三角形。[Blender 网格转换](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html#meshes)

把程序纹理和目标端不支持的节点烘到贴图。Blender 中按导出器可识别的 Principled BSDF 接法连线，其他 DCC 也逐项核对导出结果。底色和自发光纹理用 sRGB，法线、粗糙度、金属度按数据读取。合并 ORM 时红通道为遮蔽、绿为粗糙度、蓝为金属度，另查遮蔽贴图引用是否写出。用固定环境光、曝光与色调映射对比，金属发黑时先补可反射的环境。[材质映射](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html#exported-materials)

## 先回读基线，再加压缩

先导出无压缩基线。调试时可另存分离式 glTF，直接检查 JSON 中的节点、资源 URI、材质和必需扩展。发布 GLB 时也要查外部引用，把成品单独复制到空目录测试。以下命令假定已安装 [Khronos Validator](https://github.com/KhronosGroup/glTF-Validator#command-line-tool-usage)、jq 和 Python，当前目录仅含待测公开资产与测试页。

```sh
gltf_validator --stdout actor.glb > actor.report.json
jq '.issues | {numErrors,numWarnings,messages}' actor.report.json
jq -e '.issues.numErrors == 0' actor.report.json && \
  python3 -m http.server 8000 --bind 127.0.0.1
```

保留报告，逐条解释警告。用空白场景重新导入，再从实际应用入口加载，核对标尺、层级、材质和动作。查看网络请求与控制台，确认贴图和解码器都能从部署路径取得。若只有压缩版失败，分别启用几何和纹理压缩定位。Three.js 中先部署同版本 Basis 转码文件，再按下列顺序接入 [KTX2Loader](https://threejs.org/docs/pages/KTX2Loader.html) 和 [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html)。示例假定已导入两个类并创建 WebGL 渲染器。

```js
const ktx = new KTX2Loader().setTranscoderPath('/basis/')
ktx.detectSupport(renderer)
const loader = new GLTFLoader().setKTX2Loader(ktx)
const { scene: actor, animations } = await loader.loadAsync('/actor.glb')
scene.add(actor)
```

在游戏引擎中新建最小关卡，用同一资产分别验证编辑器预览和目标平台构建包。记录导入器对比例、切线重算、纹理压缩、动画采样和材质替换的设置。将门推到全开位置，检查可见网格与碰撞体是否同步，沿门槛走一遍，检查阻挡范围。若重新导入会覆盖人工修复，把修复移到源资产、导入预设或独立场景中，再从干净副本走一遍流程。

对带骨架资产，检查关节索引、逆绑定矩阵、未赋权顶点和权重和。按目标引擎支持的影响数裁剪后重新归一化，再比对肩、肘、髋。将依赖约束或 IK 的结果采样为目标端可播的轨道。逐段播放，比较静止、极限姿态、循环接缝及动作混合，核对根位移是否被游戏逻辑重复施加。背包穿肩时记录时间码和视角，慢放前后数帧，分别检查挂点、权重和衣物间隙。需要实时布料时另测引擎碰撞体和求解器。[蒙皮规范](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#skins) · [动画导出](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html#animations)

## 在目标设备上量成本

想先给几何找一个简化起点，可以用[喇叭口的像素偏差](../../examples/signal/)筛选候选模型，再把保留下来的版本送入下列测试。

固定设备、浏览器或引擎版本、分辨率、像素比、光源及镜头路径。冷缓存跑三次，分别记传输字节、开始请求到加载完成、到首个正确画面的耗时。热身后沿同一路线跑三轮，每轮 30 秒，记录帧间隔中位数、P95、最慢帧位置。60 Hz 一帧约 16.7 ms，帧间隔包含调度影响，不能直接当作 GPU 时间。多遍渲染时设置 `renderer.info.autoReset = false`，每帧开始调用 `renderer.info.reset()`，最后一遍后抄录 `render.calls` 和 `render.triangles`。[渲染器统计](https://threejs.org/docs/pages/WebGLRenderer.html#info)

先跑空场景，再放入单件资产，最后按关卡预计密度铺满。保留最拥挤视角和典型游戏视角，分别比较静止与移动时的开销。若空场景已超预算，先排查基础渲染设置。每次只改一个变量，保留相同机位截图和数据。

- 让镜头来回越过 LOD 切换点，观察轮廓跳变、细杆消失与贴图闪烁。Godot 默认会为导入的 3D 场景生成 [网格 LOD](https://docs.godotengine.org/en/stable/tutorials/3d/mesh_lod.html)，可单独关闭问题网格的生成再比较。
- 将共享几何与材质的路灯改用 [InstancedMesh](https://threejs.org/docs/pages/InstancedMesh.html)，比较调用数。只看街角再测一次，若整条街仍被提交，按街区拆批并更新包围体。
- 依次关闭动态投影、缩小阴影贴图、减少投影物。点光源阴影要覆盖六个方向，优先对照多灯场景，检查脚底接触和远处闪烁。[阴影成本](https://threejs.org/manual/pages/shadows.html)

浏览器中分开记录进程内存、JS 活堆和渲染器资源数量。单张 4096² RGBA8 含完整 mip 链约占 85.3 MiB，按宽 × 高 × 4 × 4/3 估算。KTX2 应按实际转码格式另算。[纹理估算](https://threejs.org/manual/pages/textures.html) · [Chrome 内存诊断](https://developer.chrome.com/docs/devtools/memory-problems)

连续装卸十轮，停止动画、解除引用，最后一个使用者释放几何、材质、纹理、骨架和渲染目标，独占的 ImageBitmap 另调用 `close()`。在相同回收条件下比较各轮低点，若持续上涨，用堆快照查保留路径。内部缓存可长期存在，资源计数也无法给出显存字节数。[资源释放](https://threejs.org/manual/pages/how-to-dispose-of-objects.html)

## 查错矩阵

| 现象 | 最小复现 | 修复后复验 |
|---|---|---|
| 镜像件缺面 | 关闭双面，检查负缩放和绕序 | 从两侧绕行，复查投影 |
| 凹凸反向或有接缝 | 断开法线贴图，核对绿通道方向和切线 | 同一掠射光扫过接缝 |
| 玻璃变实心 | 查透明模式、透射扩展和加载器支持 | 在明暗背景前分别看重叠层 |
| 抬手时整人消失 | 临时关闭视锥剔除作对照 | 更新[蒙皮包围球](https://threejs.org/docs/pages/SkinnedMesh.html#computeBoundingSphere)，恢复剔除再播 |
| 远景仍掉帧 | 分别关闭阴影、实例批次和后处理 | 报告每组帧间隔与调用数变化 |

交付时附资产版本、导出配置、校验报告、对照截图、原始采样和未测设备。每个失败项写清复现入口、时间码和预期结果。
