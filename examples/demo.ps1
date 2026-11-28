<#
  examples\demo.ps1 —— 造三个示例脚本，然后  check -> fix -> check。
  README 里的 demo.gif 就是跑这个脚本生成的，输出全部真实。

  用法：
    powershell -ExecutionPolicy Bypass -File examples\demo.ps1
    powershell -ExecutionPolicy Bypass -File examples\demo.ps1 -Python C:\Python312\python.exe
#>
param(
    [string]$Python = ""
)

$ErrorActionPreference = 'Stop'

if (-not $Python) {
    $found = Get-Command python -ErrorAction SilentlyContinue
    if ($found) { $Python = $found.Source } else { $Python = 'python' }
}

$root = Split-Path -Parent $PSScriptRoot
if (-not $env:PYTHONPATH) { $env:PYTHONPATH = Join-Path $root 'src' }

$demo = Join-Path $env:TEMP 'crlf-doctor-demo'
if (Test-Path $demo) { Remove-Item $demo -Recurse -Force }
New-Item -ItemType Directory -Path $demo | Out-Null

$utf8 = New-Object System.Text.UTF8Encoding($false)

# 两个坏文件：纯 LF。编辑器和浏览器都看不出来，双击才报错。
[System.IO.File]::WriteAllText(
    (Join-Path $demo 'start-voice.vbs'),
    "Set sh = CreateObject(`"WScript.Shell`")`nsh.Run `"voice-f9.exe`", 0, False`n",
    $utf8)

[System.IO.File]::WriteAllText(
    (Join-Path $demo 'install.ps1'),
    "Write-Host 'installing...'`nCopy-Item .\config.json `$env:APPDATA`n",
    $utf8)

# 一个本来就对的
[System.IO.File]::WriteAllText(
    (Join-Path $demo 'build.bat'),
    "@echo off`r`necho build ok`r`n",
    $utf8)

Push-Location $demo
try {
    Write-Host ''
    & $Python -m crlf_doctor check .
    Write-Host ''
    & $Python -m crlf_doctor fix .
    Write-Host ''
    & $Python -m crlf_doctor check .
}
finally {
    Pop-Location
    Remove-Item $demo -Recurse -Force -ErrorAction SilentlyContinue
}