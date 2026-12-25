# 环境与命令

## 准备

用本仓库根目录作为命令行当前目录，所有示例的 `../` 指上一级。原始 ZIP、目标稿和输出目录彼此独立。目录名可以含中文，命令行路径请加引号。角色名用中英文、数字、下划线或短横线，避免与三个参考角色同名。

先从 [下载表](../README.md#至少下载下列一个参考工程) 取一份。只看原模型可以完整解压后双击 `互动预览.html`。检查来源无需安装建模依赖。

```bash
python -B -X utf8 scripts/studio.py inspect --base "../Claude_3D模型.zip"
python -B -X utf8 scripts/studio.py inspect --base "../Claude_3D模型"
```

`--base` 可以是单个原始 ZIP、解压出的目录或包含多个解压目录的父目录。父目录中有多份时加 `--style Claude`、`--style GPT` 或 `--style Gemini`。不要求集齐三份。脚本从 `01_模型` 读取全身 BLEND、GLB，从 `02_贴图/网页材质` 读取遮罩，并使用原始3D模型的 `互动预览.html`。`scripts/sources.json` 仅存这些文件的 SHA-256。它们共同决定拓扑、UV 映射和取景接口。若提示不符，检查是否漏解压、混用了版本或重存过原文件。用原始3D模型初始化后再改输出副本。新增版本需要单独验证提取、眼区与表情映射后再更新指纹。

## 安装构建工具

推荐 64 位 Python 3.11、Node.js 24 与 npm、支持 WebGL 2 的 Chrome 或 Edge。也可以用已安装的 uv 准备 Python 3.11。使用 Blender 的 Python 模块 bpy 4.5.18，无需先安装 Blender 桌面程序。首次安装从 Python 和 npm 包源下载工具，需预留足够磁盘空间。当前实测环境为 Windows。

```bash
python -B -X utf8 scripts/setup.py
python -B -X utf8 scripts/studio.py doctor
```

工具默认安装到用户主目录 `.cache/picture2vrchat3d/v3`。可事先把环境变量 `ART_RUNTIME` 指向仓库外专用的空目录，之后每次运行保持相同设置。不要指向现有的其他 Node.js 项目，安装会运行 `npm ci`。没有浏览器时，用 `python -B -X utf8 scripts/setup.py --chromium` 并将 `ART_CHANNEL` 设为 `chromium`。指定其他浏览器可用 `chrome` 或 `msedge`。仅在 uv 与 npm 已有完整缓存且浏览器可用时尝试 `--offline`。`doctor` 检查运行依赖，不能替代参考3D模型检查。

## 新建角色

```bash
python -B -X utf8 scripts/studio.py init "../澄夏" --base "../Claude_3D模型.zip" --name 澄夏 --ref "../澄夏四视图.png"
```

输出使用空目录。`--ref` 可接多张 PNG、JPEG 或 WebP，第一张建议提供多视图。输出根目录的 `refs` 保存新设计。模型目录是输出目录内直接存放 `native.blend` 的子目录，其中的 `reference` 保存参考角色的实拍。`native.blend` 和 `native.json` 来自这次提供的3D模型。先看 `reference/eyes.jpg`、`front.jpg` 与 `uv.html`，再读 [脸部说明](portrait.md)。

需要比较图上的瞳距与头倾时，可把下例替换为实际的「图片序号，画面左瞳 X、Y，画面右瞳 X、Y」像素值。序号从 1 开始。`align` 生成 `qa/align.png` 供观察，不改原图。

```bash
python -B -X utf8 scripts/studio.py align "../澄夏" "1,270,238,370,235"
```

按 [造型指南](author.md) 补全 `design.json`，在模型目录中编辑曲面脚本、材质、网页和姿态。新3D模型设计尚未完成时，直接构建会提示补充缺项。先按模板中的实际网格命名安排 `surfaceTest.pairs`，草稿后补查新增部件。草稿仅跳过正式验收，不能省略设计与来源检查。

```bash
python -B -X utf8 scripts/studio.py build "../澄夏" --draft
python -B -X utf8 scripts/studio.py build "../澄夏"
```

正式完成后双击 `澄夏 · 全身预览.html`。打开 `qa/portrait-review.html` 对比原版与新模型，逐项查 [实拍与穿模](qa.md)。`澄夏_全身.blend` 和 `澄夏_全身.glb` 位于项目根目录。再次构建会更新导出文件，请保留源脚本和手工改动的独立副本。

## 复建一个参考角色

任选一行，用该包内 `03_设计图` 的原画和相应配方完整重建。每个命令互相独立。`replay` 会执行建模、导出、网页测试、动作抽样及与输入 GLB 的严格脸部比对。

```bash
python -B -X utf8 scripts/studio.py replay "../Claude复建" --base "../Claude_3D模型.zip"
python -B -X utf8 scripts/studio.py replay "../GPT复建" --base "../GPT_3D模型.zip"
python -B -X utf8 scripts/studio.py replay "../Gemini复建" --base "../Gemini_3D模型.zip"
```

若只需把原版的单文件网页复制到新目录，可用 `python -B -X utf8 scripts/studio.py preview "../仅预览" --base "../GPT_3D模型.zip"`。该命令不重建模型。

## 迁移工作副本

```bash
python -B -X utf8 scripts/studio.py freeze "../澄夏" "../澄夏源码"
python -B -X utf8 scripts/studio.py build "../澄夏源码"
```

`freeze` 的目标目录必须尚不存在。它保存可再构建的输入、工作头部、材质与脚本，排除构建日志和中间结果。迁移时提供该工作副本和同一版技能，在新设备重新安装依赖。若额外编写的模块使用了自定义文件，需把文件一并放入模型目录，并用相对路径。**工作副本含参考素材，不能直接提交到本仓库。**
