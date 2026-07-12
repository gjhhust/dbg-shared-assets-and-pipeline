# 飞书 Linear 式协作链路测试交付

本文件是“卡牌游戏项目测试中枢”的 GitHub 交付物，仅用于验证双人团队的协作链路，不代表正式游戏设计或实现进度。

## 对应关系

| 协作概念 | 飞书 / GitHub 实体 |
| --- | --- |
| Team | 飞书项目群与测试中枢目录 |
| Project | 飞书任务清单“测试 Project｜完成最小战斗原型” |
| Document | 飞书文档“测试 Project｜完成最小战斗原型” |
| Issue | 飞书任务“[流程测试] 提交一份可验收交付说明” |
| Deliverable | 本文件及对应 GitHub Pull Request |

## 单一口径

- 飞书文档保存设计、规则和已经形成的结论。
- 飞书任务保存负责人、执行状态、评论和验收记录。
- GitHub 保存代码、正式美术资源、工具脚本和可审查交付。
- 群聊用于讨论，不直接视为已经批准的设计。

## Issue 生命周期

1. 创建 Issue 时写明唯一负责人、交付物和验收标准。
2. Issue 从“待开始”进入“进行中”。
3. 执行者或 Agent 在 GitHub 创建分支并提交 Pull Request。
4. Pull Request 链接回填到飞书 Issue 评论。
5. Issue 进入“待验收”，由另一位成员检查交付。
6. 验收通过后使用飞书任务原生完成状态关闭 Issue。

## 测试入口

- Project 文档：https://my.feishu.cn/docx/DE67dHKTGogyKNxMB4EcYWblnzd
- Project 任务清单：https://applink.feishu.cn/client/todo/task_list?guid=3b9b7520-a1b3-429f-8b60-db7008036ee6
- 流程测试 Issue：https://applink.feishu.cn/client/todo/detail?guid=dda0e95b-54c8-49e9-8629-0fa43a2911d4

## 验收标准

- 上述飞书链接可以访问。
- GitHub PR 只包含本测试交付文件。
- 飞书 Issue 评论中存在 GitHub PR 链接。
- 飞书 Issue 留有从执行到验收的状态历史。
