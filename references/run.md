# 运行与验收

使用 Windows x64 和 CPython 3.13。首次从技能根目录执行 `python -B scripts/create_library.py --out ../MyLabParts`。切换到刚创建的 MyLabParts 目录，再运行下列命令。已有专属库时直接进入该目录。解压时保留子目录及文件原始字节，特别是 Python 模板的换行符。打开零件目录 HTML 即可浏览和下载。下面两条命令不需要安装第三方库。

```powershell
python -B sciy.py find 法兰
python -B sciy.py export P03 --mode both --view iso --out work/flange
```

新建虚拟环境后再安装依赖。NumPy 和 cadquery-ocp-novtk 用于建模、装配与消隐投影，PyMuPDF 用于额外的 PNG 预览。包中没有附带这些软件及字体。安装和分发遵循各依赖的许可。可使用能提供匹配版本的可信 Python 软件源。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe -B verify.py
.\.venv\Scripts\python.exe -B sciy.py export P03 --mode both --view iso --png --out work/png
.\.venv\Scripts\python.exe -B sciy.py variant P01 h=160
.\.venv\Scripts\python.exe -B assemble.py --input examples/observation/assembly.json --mode both --out work/assembly
```

初始库完整验证应得到 80 个规格和 240 张 SVG，检查记录保存在 audit/tests.json。P01 的 160 mm 变型应命中已有规格。使用新的尺寸时会追加规格，目录数量随之变化。导出装配示例应得到 25 个实例、6 种定义、30 项接触检查和 300 对零件的筛查记录，外包尺寸 216 × 90 × 90 mm。检查输出目录中的 assembly.step、三个 SVG、assembly.json 和 checks.json。

## 自定义装配

复制示例清单，按上游在前的顺序编辑。首件用 id、code、axis、xyz 固定基准。axis 取 +X、-X、+Y、-Y、+Z、-Z，roll 用角度表示绕局部 Z 轴旋转。后续实例的 mate 写作 ["上游实例.端口", "本件端口"]。offset 是全局坐标中的偏移量。close 可追加闭环核验。端口、尺寸和来源见对应 part.json。再用 --input 指向新清单，--out 指向新的结果目录。

默认 face 校验端面、法向、通径和双方都有定义的孔阵列。hole-seat 校验孔列位置，shaft 核对轴线与套孔，surface 只核对已给的面基准。所有实体对先做包围盒筛查，必要时做布尔求交。示例中拉杆和止套省略紧固螺纹。P17 至 P78 是示意外形，不能直接按真实设备接口配装。

## 文件与适用范围

零件由 parts.py、mechanical.py、lab.py 参数模板构造，登记的默认值为绘图与布局示意。修改模板或素材将触发摘要不匹配，应建立新版本并重新验证。库内仅含 ZY科研项目自建示意件和示例。库外资料单独确认复用范围。可用模式 2d、3d、both。装配选择 2d 时仍需 CAD 内核计算临时实体，只保留投影和核验记录。单件读取已有文件不需要 CAD 内核。
