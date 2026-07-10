# 专用抠图模型测试 v0.3

## 回答

此前只测试了色键脚本，没有使用专用抠图模型。本页补测 `rembg 2.0.61` 的 `BiRefNet-general` ONNX 模型，并与同一输入的色键流程对照。

## 为什么选择 BiRefNet

- 测试对象是高分辨率粗笔触人物与机械结构，需要主体级前景分割，而不只是按颜色删背景。
- `rembg` 直接支持 `birefnet-general`。
- BiRefNet 官方项目采用 MIT 许可。没有采用需要额外商业授权的 BRIA RMBG 权重。

## 测试对象

- A 第一轮武道家物理主体色键图。
- C 第一轮机械师物理主体色键图。

每个对象保留四项对照：

1. 原始高饱和色键输入。
2. 自动取色、软蒙版与邻近色回填脚本。
3. BiRefNet 蒙版后追加传统 alpha matting。
4. BiRefNet 原始主体蒙版。

## 当前观察

- BiRefNet 能识别完整人物、浮空椅和两个召唤机械，不依赖指定背景色值。
- `BiRefNet + alpha matting` 会把人物周围的彩色污染扩成半透明雾边，不适合本组素材。
- BiRefNet 原始蒙版比传统色键更能避免完整绿色描边，但输入图已经把色键混入边缘 RGB，模型不能恢复不存在的原始颜色。
- 因此专用抠图模型优于单纯色键，但仍不能把当前三栏图直接升级为正式立绘。最好让正式人物在中性底上单独生成，再用 BiRefNet/ComfyUI 蒙版和少量人工修边。

## 运行边界

- 临时 Python 环境和约 `973 MB` ONNX 权重只放在 `/tmp`，不提交仓库。
- 仓库只保留输入、输出、全分辨率对照图和结论。
- 推理强制使用 `CPUExecutionProvider`；macOS 默认 CoreML provider 在当前沙盒中无法创建编译工作目录。

模型来源：

- https://github.com/ZhengPeng7/BiRefNet
- https://github.com/danielgatis/rembg
