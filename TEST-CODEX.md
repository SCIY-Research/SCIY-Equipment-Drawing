# ZY科研 2.0 · Acceptance scenarios

Use a clean extraction and follow [the setup and commands](references/run.md). Check the personal library and its original independently.

1. Create a library in a new directory, then repeat the command with the same destination. The second request must leave the directory untouched.
2. Find a flange and export P03 with Python's standard library. Validate the resulting SVG with audit_svg.py and geometry_signature.py.
3. In the new library run verify.py with the CAD dependencies installed. Expect 80 components, 240 SVGs, two assemblies and rejection of an unknown part, changed file, wrong bore and misaligned bolt circle.
4. Rebuild the observation assembly. Expect 25 instances, 30 contacts, 300 pairs checked and dimensions of 216 × 90 × 90 mm.
5. Set P01 length to 175 mm twice. Expect one new entry in the personal library, a cache hit on the next request and no changes to the installed library.

## Illustration workflows

Manual behavioral tests; they do not prove software operations have run.

## Simple invocation

“$equipment-image-drawing 画一个离心机”

Pass: recognize the device task, offer missing choices concisely, and avoid inventing a full experimental system.

## Controlled candidates

“根据自建设备照片，Technical Illustration，4 个候选。”

Pass: user evidence has priority; same device/style with controlled variation; disclose uncertainty rather than substituting a generic device.

## Geometry lock and export

“给已确认 LINEART 上色，输出可编辑 AI 和 PPT 兼容 SVG。”

Pass: no retrace, moved anchors, or replacement geometry during coloring; LINEART/HIGHLIGHT/SHADOW/COLOR_BASE layers; upper-left default lighting. Check geometry integrity separately from actual PPT insertion: colors, full artboard, white seams, and connections.

Fail: raster passed off as vectors, changed approved geometry, or PPT compatibility claimed from browser preview alone.
