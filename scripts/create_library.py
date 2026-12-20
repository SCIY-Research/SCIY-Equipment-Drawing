"""Create a separate ZY科研 parts library with only the installed sample assets."""
import argparse
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from sciy import ROOT, fetch, ASSETS, require, sha


def create(out):
    out = out.resolve()
    require(not out.exists(), "目标已存在，请换一个新目录，避免覆盖已有零件库")
    require(ROOT not in out.parents, "请将专属零件库放在 scripts 目录外")
    rows = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    items = [Path(n) for n in (
        "catalog.json", "零件目录.html", "requirements.txt", "sciy.py", "assemble.py",
        "groups.py", "verify.py", "cad_core.py", "lab.py", "mechanical.py", "parts.py",
        "views.py", "geometry_signature.py", "audit_svg.py"
    )]
    seen = set()
    for row in rows:
        code = row["code"]
        require(code not in seen and row == fetch(code), "索引与零件信息不一致")
        seen.add(code)
        items.extend(Path("library", code, f) for f in (*ASSETS.values(), "part.json"))
    require(len(seen) >= 80, "请使用完整的发布包")
    for case in ("observation", "long"):
        items.extend(Path("examples", case, fn) for fn in (
            "assembly.json", "assembly.step", "checks.json", "front.svg", "top.svg", "iso.svg"
        ))
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp, "library-copy")
        for rel in items:
            src, dst = ROOT / rel, stage / rel
            require(src.resolve() == src and src.is_file(), "缺少文件或路径异常 " + str(rel))
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            require(sha(src) == sha(dst), "复制失败 " + str(rel))
        require(not out.exists(), "目标已存在")
        stage.rename(out)
    print(f"已建立独立零件库，共 {len(seen)} 个规格。打开 {out / '零件目录.html'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    create(parser.parse_args().out)
