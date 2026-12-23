# state/ — 产线状态文件

- **topic_history.jsonl** — 选题去重台账（append-only，每行一条 JSON）。
  选题前读它、跳过已出现的 `topic_key` / `main_url`；选完追加 `status: drafted`，
  入箱并回读后追加 `draft-created-and-verified` / `draft-updated-and-verified`；实际发布确认后记 `published`，放弃后记 `skipped`。
  字段：`date / topic_key / topic / main_url / source_site / status / slug`。

  示例行：
  ```json
  {"date":"2026-06-19","topic_key":"alphafold3-rna-binding","topic":"AlphaFold3 预测 RNA 结合位点","main_url":"https://www.nature.com/articles/xxx","source_site":"nature.com","status":"drafted","slug":"alphafold3-rna-binding"}
  ```

- **review_log.md** — 审核、修订、草稿保存与回读审计日志。

- **candidates/** — 每日编辑判断记录（已 git 忽略）：
  - `<date>.input.json`：候选事实、双评分与证据；
  - `<date>.ranked.json` / `<date>.md`：程序排序和事实闸门结果；
  - `<date>.titles.input.json`：多公式标题、证据绑定与正文承诺；
  - `<date>.titles.checked.json`：标题 QA 结果。

  输入格式见 `examples/`，评分口径见 `references/ai4s_editorial_rubric.md`，执行器为
  `scripts/ai4s_topic_editor.py`。这些记录用于回测 taste，不进入公开仓库。

- **editorial_feedback.jsonl** — append-only 编辑反馈与结果台账。记录 `selected / rejected /
  title_edited / published / outcome`、编辑理由、标题修改和 24h/72h 表现。用
  `scripts/ai4s_topic_editor.py feedback` 追加，不手动重写历史。

> 这些状态文件是产线的「记忆」。定时任务每天读 topic_history 避免重复选题，并保留 candidates 供回测编辑判断。
