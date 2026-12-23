# 本地实做案例的图片溯源

用户要求介绍其真实制作案例时，照片和成片可以是本地素材；不得为通过网页图片合同而虚构公开原图地址。

- `local_sources` 保存绝对源文件路径和SHA-256，校验时重新核对文件。
- 原始实拍图片使用 `source_original` / `local-copy-original`，发布副本必须与源文件字节一致。
- 从实际视频提取的单帧使用 `source_video_frame` / `video-frame-extract`，记录 `frame_seconds` 和源视频SHA-256。
- 拼图、接缝比较或短动图使用 `biospark_explainer` / `biospark-render`，列出实际输入、时间点和 `basis_source_urls`。不得标成原始实拍照片。
- `source_page_url` 与 `origin_url` 可使用已由 `local_sources` 验证的 `file:` 地址；有真实公开来源时继续使用HTTP链接。
- 授权、署名和完整来源仍只保存在sources.json；可见图注仅保留一句内容说明。

这只扩展真实素材的溯源方式，正文、封面和微信回读合同保持不变。
