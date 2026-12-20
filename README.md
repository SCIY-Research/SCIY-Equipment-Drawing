# ZY科研 · 科研设备绘制 2.0

**用照片或文字说明需求，从零件库选件，按尺寸调整，再输出二维图或三维装配。** 把实验室常用规格存进自己的库，下一次画同类装置时可以直接复用。

[下载 v2.0.0 安装包](https://github.com/SCIY-Research/SCIY-Equipment-Drawing/releases/download/v2.0.0/equipment-image-drawing-v2.0.0.zip) · [运行与验收](references/run.md) · [版本变化](CHANGELOG.md)

<p align="center"><img src="scripts/examples/observation/iso.svg" width="520" alt="双法兰观察管段的轴测投影"></p>

上图来自随包的[双法兰观察管段](scripts/examples/observation/assembly.json)。它用 6 种零件组成 25 个实例，可以查看[正视图](scripts/examples/observation/front.svg)、[俯视图](scripts/examples/observation/top.svg)或下载 [STEP 装配](scripts/examples/observation/assembly.step)。

## 从哪里开始

1. 解压发行包。把含有 `SKILL.md` 的 `equipment-image-drawing` 整个目录放入宿主支持的技能目录。升级前备份旧版本及自建零件，避免将两个版本安装到同一位置。
2. 在支持 Skill 的对话中调用 `$equipment-image-drawing`。v1.1 用户沿用原调用名。若已经安装早期的 `sciy-equipment-drawing-2-0` 读者包，建议只启用一份。
3. 仅浏览时，解压后直接用浏览器打开 `scripts/零件目录.html`。查找现有规格或导出已有 SVG、STEP 只用 Python 标准库。新建规格、三维装配及 PNG 输出的依赖见[运行指南](references/run.md)。

## 试试这样说

> $equipment-image-drawing 参考这张实验台照片，保持导轨和夹具的位置，先给我精细线稿、科研分色和金属渲染三种风格选样。

> $equipment-image-drawing 为我的实验室建立独立零件库。把 P01 观察管长度改成 175 mm，保留原规格，导出轴测 SVG 和 STEP。

> $equipment-image-drawing 根据随包观察管装配清单重建装配，检查干涉，导出三幅投影和 STEP。

## 你能得到什么

| 功能 | 交付内容 |
| --- | --- |
| 照片与文字参考 | 识别关键结构、比较画风，确认线稿后分层上色 |
| 设备与机械零件库 | 14 类，78 款基础零件加 2 个加长规格，80 个单件 STEP、240 张 SVG |
| 专属零件库 | 独立复制零件与模板，新增参数变型，自动复用相同规格 |
| 装配与检查 | 按清单定位、接触检查、干涉筛查、STEP 回读与投影 |
| 二维编辑 | 保留 v1.1 的几何锁定、SVG 审查、Illustrator 和演示文稿出图指南 |

## 建立自己的零件库

在包含 `SKILL.md` 的目录中运行下面的命令。把目标换成实验室项目中新目录的路径，已有目录不会被覆盖。

```powershell
python -B scripts/create_library.py --out ../MyLabParts
Set-Location ../MyLabParts
python -B sciy.py find 法兰
python -B sciy.py export P03 --mode both --view iso --out work/flange
```

安装[建模依赖](references/run.md)后，在独立库中运行 `python -B sciy.py variant P01 h=175`。首次生成新规格，再次运行会复用相同编号。新设备类型需要另编模板或单独建模。升级后保留专属库，勿将新版直接覆盖到自己的资料上。

## 使用范围

默认尺寸用于示意和布局。真实装配需要图纸、实测数据和接口确认。单张照片无法确定全部尺寸或公差。照片风格候选依赖宿主图像能力，Illustrator 和 PowerPoint 的操作需要相应软件。STEP 是交换格式，已使用 Open CASCADE 回读，未对 SolidWorks 原生特征树或实机导入作验证。

发行包包含自建示意件、两套观察管示例和工具。宣传片的两台整机、论文照片、视频制作工程、图像模型和第三方运行库均未随包提供。

## English

ZY科研 Equipment Drawing 2.0 keeps the `$equipment-image-drawing` invocation. It includes a local catalog, SVG and STEP exports, parameterized variants, assembly checks and an [illustration workflow](references/illustration.md). Extract the release archive and install the complete skill folder. Use the commands above to create an independent parts library. Model dimensions are illustrative. See the [acceptance tests](TEST-CODEX.md) for verification scope.
