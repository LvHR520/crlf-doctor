# 更新日志

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [0.1.0] - 2026-11-28

### 新增

- `crlf-doctor check <路径>`：扫描 Windows 脚本，报出纯 LF 与混合换行的文件，并说明各自的具体后果。
- `crlf-doctor fix <路径>`：就地改成 CRLF，幂等，可重复执行。
- `--ext` 自定义扩展名，默认覆盖 `.vbs/.vbe/.ps1/.psm1/.bat/.cmd/.reg/.inf`。
- `--quiet` 只输出有问题的文件。
- 退出码语义：`0` 干净 / `1` 有坏脚本 / `2` 用法错误，可直接作为 CI 闸门。
- 12 项单元测试，Windows 与 Linux 双平台跑。
- `examples/demo.ps1`：可复现的演示脚本，README 的 GIF 由它生成。

### 说明

- 含 `\x00` 的文件按二进制跳过。
- 只改换行，不改内容；防复发仍要靠 `.gitattributes` 的 `eol=crlf`。