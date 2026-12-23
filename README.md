# crlf-doctor

**English:** `crlf-doctor` finds and fixes LF line endings that silently break Windows `.vbs` / `.ps1` / `.bat` scripts — one command, zero dependencies, CI-ready.

> 双击没反应、脚本一跑就报错，可能只是换行符被改成了 LF。

![演示：检查出两个坏脚本，修好，再检查通过](docs/demo.gif)

## 快速事实

| 项 | 内容 |
|---|---|
| 是什么 | 找出并修好 `.vbs` / `.ps1` / `.bat` 里会让 Windows 脚本失效的换行符 |
| 解决什么 | 编辑器里看着正常，双击才报「未结束的字符串常量」 |
| 要不要联网 | 不用，纯本地，零依赖 |
| 要不要装 Python | 要用命令行就要；也可以只在 CI 里用 |
| 许可证 | MIT |

## 快速开始

```powershell
pip install git+https://github.com/LvHR520/crlf-doctor
crlf-doctor check .
crlf-doctor fix .
```

退出码：`0` 干净，`1` 有坏脚本，`2` 用法错误——可以直接拿来做 CI 闸门。

## 为什么会在意这个

Windows 脚本的解析器对 LF 容错极差，而且是**静默的**：

| 扩展名 | 纯 LF 时的后果 |
|---|---|
| `.vbs` | 续行符 `_` 失效，报「未结束的字符串常量」，双击无反应 |
| `.ps1` | 部分宿主误解析，`#requires` 和 here-string 容易出问题 |
| `.bat` / `.cmd` | 标签和括号块被拆断，`goto` 跳到错误位置 |
| `.reg` / `.inf` | 导入失败或部分生效 |

最坑的一点：这些文件在 VS Code、GitHub、浏览器里**看起来完全正常**。问题只在双击那一刻出现。

我自己就发过一个这样的版本（[voice-f9 v0.2.0](https://github.com/LvHR520/voice-f9/releases)），用户下载后发现双击打不开。

## 怎么进来的

通常是这三种情况之一：

1. 编辑器把换行改成了 LF（跨平台协作最常见）
2. `git` 缺少 `.gitattributes` 的 `eol=crlf` 规则，检出来就是 LF
3. 用 Python / Node 脚本生成 `.ps1` 时写了 `\n`

第二种最隐蔽：文件在仓库里是 LF，但你本地看着是 CRLF，一提交一克隆就换了。

## 它不做什么

- **不改 `.gitattributes`**。它只处理磁盘上的文件；防止问题复发要靠 `.gitattributes`，两者互补：

  ```
  *.ps1 text eol=crlf
  *.vbs text eol=crlf
  *.bat text eol=crlf
  ```

- **不改文件内容**，只改换行。不判断脚本本身对不对。
- **不处理 UTF-16 / BOM 编码问题**。目前只认字节级的换行差异。
- **不碰二进制**。含 `\x00` 的文件直接跳过。

## 在 CI 里用

```yaml
- name: 检查 Windows 脚本换行
  run: |
    pip install git+https://github.com/LvHR520/crlf-doctor
    crlf-doctor check .
```

## 常见问题

**Q：既有 `.gitattributes` 又有这个工具，重复吗？**

不重复。`.gitattributes` 管「进出仓库时怎么转换」，这个工具管「现在磁盘上到底对不对」。
前者防未来，后者查现状——发布包是从工作副本打的，那一刻只有它能告诉你包里的文件是坏的。

**Q：支持 macOS / Linux 吗？**

能跑，但没意义——那些平台不需要 CRLF。它主要在 Windows 上、以及 Linux CI 里检查即将打包的 Windows 产物。

## 许可证

[MIT](LICENSE)