# 媒体、能力探测与降级

## 1. 先列媒体清单，再动手

`brief.md` 必须写清是否存在：视频、音频、GIF/动画、交互/超链接、嵌入字体、需要保持编辑性的 SmartArt/图表。每一项记录：

- 必选还是可选；对应页 / 位置；时长 / 分辨率 / 比例 / 音轨；
- 源文件路径与授权；目标形态：`embedded` / `placeholder` / `poster_only` / `static`；
- 若不能按目标形态交付，替代方案是什么、谁同意（`fallback_approved` + 理由）。

没有媒体需求时明确写“无”，不要留给实现阶段猜。

## 2. 能力探测（先验证，再承诺）

- **native PPTX**：`python-pptx` 的 `shapes.add_movie(movie_file, left, top, width, height, poster_frame_image=..., mime_type=...)` 可写入媒体对象；但“写入成功”不等于“在 PowerPoint 能播放”。必须检查文件存在/可解码、编码（H.264/AAC 最稳）、体积、是否需外链；能在目标 PowerPoint 里试播就试播，不能则如实写“已嵌入、未在目标机试播”。
- **HTML 路径**：现有 `export_pptx.py` 只把截图 + 备注写进 PPTX，**不能嵌入视频/音频/交互**。需要真视频时改用 native 路径，或在 Brief 阶段明确“占位/静态替代”并获同意；不能等导出后才说“视频没了”。
- **LibreOffice 渲染**：能检查排版、媒体对象是否存在，不能验证 PowerPoint 播放与编码兼容。
- **体积与备份**：嵌入视频会显著增大文件；提醒用户并保留源文件；核对送达方式（邮件/IM 可能限大小）。

## 3. 必须显式选择的状态

| 状态 | 含义 | 要求 |
|---|---|---|
| `embedded` | 文件里真的有可播放媒体对象 | 页面上有视频/音频对象；源文件存在；记录是否试播 |
| `placeholder` | 留空框/标注“视频占位”让用户插入 | 不得伪造播放按钮或把海报写成视频；必须 `fallback_approved` + `fallback_reason`，且 `label` 非空、真实出现在指定页文本 |
| `poster_only` | 只放静态封面/关键帧 | 必须 `fallback_approved` + `fallback_reason` + `label`，且 `label` 出现在指定页；页面标“静态封面/未嵌入视频” |
| `static` | 没有媒体需求，纯静态图 | 记录在清单中，不冒充视频；`required=true` 时不得用 `static` 结项，需 embedded 或经批准降级 |

**严禁**：只放海报帧却写“视频”；页面上有播放三角但无媒体对象；说“插入不了”却没有实际尝试或没有探测记录；把 GIF 说成视频。

## 4. 在 `slides.json` 记录

```json
"media_policy": {
  "required": true,
  "fallback_approved": true,
  "fallback_reason": "用户确认先留占位，拿到视频后再替换",
  "items": [
    {"kind": "video", "source": "videos/demo.mp4", "slides": [4],
     "status": "placeholder", "label": "视频占位：demo.mp4", "note": "待用户插入"}
  ]
}
```

- `required` 必须明确 true/false；为 true 时 `items` 不能为空。
- `placeholder` / `poster_only` 都需要 `fallback_approved: true` + 非空 `fallback_reason`（用户同意降级），且 `label` 必须在 `slides` 指定的页面文本中可见；`verify.py` 会检查，不是只检查字段非空。
- `static` 在 `required=true` 时失败。
- HTML 路径声明 `embedded` 视频应直接判失败；改用 native 或改状态并获同意。
- 交付前运行 `scripts/audit_deck.py --project <project>` 查看实际图片/视频对象；`verify.py` 会按 `media_policy` 检查。

## 5. 图片与授权

- 图片必须记录 `assets/manifest.json`：文件、来源、作者、许可；用户提供写“用户提供”。
- 保留宽高比；不把低清图放大到糊；截图要带来源/时间；不在图上叠关键小字。
- 同一组图统一比例/裁切意图；图片说明（caption）写清对象、时间、来源；视频关键帧标明时间戳。
- 用户提供的视频/图片不外传；不擅自上传到外部服务。

## 6. 失败时怎么对用户说

不要只说“做不到”。给出：①已尝试什么（命令/API/结果）；②限制是什么（编码/大小/路径/导出器）；③可选方案（native 嵌入并试播 / 占位 / 静态帧并明确标注 / 换工具）；④推荐哪个、代价是什么。用户选择后再继续，并把决定写回 `media_policy`。
