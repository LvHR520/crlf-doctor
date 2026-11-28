# AGENTS.md

给编码助手读的项目说明书。人读的版本在 [README.md](README.md)。

## 这个项目是什么

一个零依赖的 Python CLI：扫描 Windows 脚本（`.vbs/.ps1/.psm1/.bat/.cmd/.reg/.inf`），
找出纯 LF 或混合换行的文件，能就地改成 CRLF。

单包 `src/crlf_doctor/`，无框架、无构建步骤。判定逻辑在 `cli.py` 的 `analyze()` 里，
只有一条规则：**Windows 脚本的换行必须是 CRLF**。

## 怎么跑起来

```powershell
pip install -e .
crlf-doctor check .
crlf-doctor fix .
```

不装也能跑：`$env:PYTHONPATH='src'; python -m crlf_doctor check .`

## 验证改动的命令

改完必须跑这三条，全部通过才算没弄坏：

```powershell
python -m unittest discover -s tests -v      # 12 项单元测试
python -m crlf_doctor --version              # 入口能起来
python -m crlf_doctor check .                # 对自身仓库跑一遍，应该是 0
```

第三条很重要：**本仓库自己的 `.ps1` 必须一直是 CRLF**，否则等于自证失败。

## 不要动的地方

| 位置 | 原因 |
|---|---|
| `analyze()` 里 `lf - crlf` 的算法 | 用 `count(b"\n")` 减 `count(b"\r\n")` 才能识别混合换行；改成按行读会把 CRLF 悄悄吃掉 |
| `to_crlf()` 的两次 replace 顺序 | 必须先把 `\r\n` 收敛成 `\n` 再展开，否则会把 CRLF 变成 `\r\r\n` |
| `SKIP_DIRS` 里的 `.git` | 扫进 `.git` 会把索引文件当脚本改，直接毁仓库 |
| 退出码语义 | `0/1/2` 已经被 CI 依赖，改了会让闸门失效 |

## 已知限制

- 只处理换行，不处理 BOM、编码、权限位。
- 含 `\x00` 的文件按二进制跳过（不做内容探测）。
- 大文件一次性读进内存；单文件超过几百 MB 会很慢（脚本文件不会有这个体量）。
- macOS / Linux 上能跑，但只有检查 Windows 产物时才有意义。

## 提交前

- 不要提交 `__pycache__/`、`*.egg-info/`、`build/`、`dist/`
- 改行为要更新 `CHANGELOG.md`
- 发版：打 `v*` tag，CI 自动构建并发布到 Release
- 推送前跑 `pwsh ..\_factory\gate.ps1 -RepoPath .`