# Video Prompt Extractor · 阶段 A

从参考视频提取可复用的五域剪辑规格，输出含自然语言和 Design Tokens 的完整 `prompt.md`。网页用于检索、阅读、编辑、验稿和交接规格。

[打开独立工作台](https://wakazhangjiahuang.github.io/video-prompt-extractor/workbench/) · [架构与门禁](https://wakazhangjiahuang.github.io/video-prompt-extractor/workbench/?view=architecture) · [Skill 与交接](https://wakazhangjiahuang.github.io/video-prompt-extractor/workbench/?view=handoff)

## 两个源档案

| 稳定 ID | 线上档案 | 标准源文件 |
| --- | --- | --- |
| `ai_packaging_demo_42s` | [42 秒 AI 科技口播包装](https://wakazhangjiahuang.github.io/video-prompt-extractor/workbench/?template=ai_packaging_demo_42s) | [prompt.md](templates/ai_packaging_demo_42s/prompt.md) |
| `capsule_list_frosted` | [磨砂玻璃胶囊列表](https://wakazhangjiahuang.github.io/video-prompt-extractor/workbench/?template=capsule_list_frosted) | [prompt.md](templates/capsule_list_frosted/prompt.md) |

项目对应的[架构原件 PDF](assets/videotopromptmdarchitecturev3a4.pdf)、[架构导读](docs/architecture.md)和[五域协议](core/5_domain_protocol.md)均可单独阅读。两份标准 MD 来自仓库附件，本轮未提供对应的原片、关键帧拼图或原始取证 JSON。

## 编辑和交接

进入档案可下载原始文件。按需要编辑或导入 Markdown，运行 Gate 2 后下载当前草稿与验稿 JSON。使用当前 `prompt.md` 连同新稿与制作素材交给下游 Skill，完成后可将修订版导回编辑区。GitHub Pages 的草稿位于当前浏览器会话。

Gate 2 校验显式时间戳、五域标志、层级标志、实测与近似说明和抠像降级标记。Gate 1 的补帧覆盖及 Gate 3 的冷启动重组要结合素材核对。当前取证脚本可生成测量 JSON 和等距拼图，切点附近补帧覆盖另行验收。

## Skill 与 ChatGPT 插件

运行 `python3 scripts/build_dist.py` 生成可独立使用的 Skill 目录与 ChatGPT 私有插件包。Codex 使用 `$video-prompt-extractor`，ChatGPT 用 `@视频提示词提取`，两端共用[启动 Prompt](docs/launch-prompt.md)和五域规范。ChatGPT 私有插件可处理可读取的素材与 Markdown。可运行 Python 和 FFmpeg 的环境可直接执行媒体取证。

## 维护与校验

- [档案配置](workbench.config.json)维护 ID、体裁标签和来源对应。更新已有规格时沿用 `templates/<id>/prompt.md`。
- [网页索引](workbench/registry.json)由原文件、来源和 Gate 2 结果构建。提交前运行 `python3 scripts/build_workbench.py`，再用 `python3 scripts/build_workbench.py --check` 核对。
- [部署工作流](.github/workflows/deploy-pages.yml)在 `main` 更新后校验索引并发布。原 `/docs/` 入口通向同一个工作台。
- [Skill 入口](skills/video-prompt-extractor/SKILL.md)与[本地验稿脚本](scripts/audit_prompt_md.py)位于同一仓库。

```bash
bash workbench/start_workbench.sh
python3 scripts/audit_prompt_md.py templates/ai_packaging_demo_42s/prompt.md
python3 scripts/extract_telemetry.py reference.mp4 --out telemetry_out
python3 scripts/build_dist.py
```

本地工作台地址为 `http://127.0.0.1:8788/workbench/`。分发脚本在 `dist/` 生成 Codex Skill 目录、ChatGPT 插件 ZIP、Gemini／WorkBuddy Skill ZIP、Custom GPT 配置资料与本机 MCP 配置。本地 MCP 使用 `mcp_server/prompt_kb_mcp.py` 的 stdio 服务。
