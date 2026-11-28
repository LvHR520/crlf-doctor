# 演示物料

`demo.gif` 由真实运行输出渲染而成，不是手绘：

```powershell
python ..\_factory\term2gif.py --out docs\demo.gif --title "crlf-doctor check -> fix -> check" `
  --display "examples\demo.ps1" -- powershell -NoProfile -File examples\demo.ps1
```

`examples/demo.ps1` 会在临时目录造三个示例脚本（两个坏、一个好），依次跑 `check → fix → check`。
输出全部真实，改完代码后重跑上面这条命令即可更新演示。

要求：900 px 宽、12 fps、控制在 3 MB 以内。