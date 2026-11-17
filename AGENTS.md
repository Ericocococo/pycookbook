# 项目级工作指南

## 回答风格

- 回答必须使用中文。
- 对总结、Plan、Task 以及长内容的输出，优先进行逻辑整理后使用美观的表格格式；普通内容正常输出。

## 提交说明

- AI 只输出提交说明，不执行 git commit/push
- 审查：暂存区 + 工作区都看（git diff --staged + git diff + git status + git log）
- 不能凭记忆，每次实际跑 git 命令
- 描述所有变更，不能以"不属于本次任务"跳过
- subject 用 conventional commits 前缀（feat/fix/refactor/docs 等），不带 scope 括号
- body 简洁概括，不逐文件列
