$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$tools = Join-Path $root '.venv/work/android-tools'
$env:JAVA_HOME = (Get-ChildItem (Join-Path $tools 'jdk') -Directory | Select-Object -First 1).FullName
$env:ANDROID_HOME = Join-Path $tools 'sdk'
$env:GRADLE_USER_HOME = Join-Path $tools 'gradle-cache'
$asset = Join-Path $PSScriptRoot 'app/src/main/assets/caries.onnx'
if (!(Test-Path -LiteralPath $asset)) { throw 'Run export_caries.py before building the APK.' }
& (Join-Path $tools 'gradle/gradle-8.9/bin/gradle.bat') -p $PSScriptRoot assembleDebug --console=plain
exit $LASTEXITCODE
