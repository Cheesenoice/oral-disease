$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$tools = Join-Path $root '.venv/work/android-tools'
$bundledJdk = Join-Path $tools 'jdk'
$bundledSdk = Join-Path $tools 'sdk'
$bundledGradle = Join-Path $tools 'gradle/gradle-8.9/bin/gradle.bat'
if (!$env:JAVA_HOME -and (Test-Path -LiteralPath $bundledJdk)) {
    $env:JAVA_HOME = (Get-ChildItem -LiteralPath $bundledJdk -Directory | Select-Object -First 1).FullName
}
if (!$env:ANDROID_HOME -and !$env:ANDROID_SDK_ROOT -and (Test-Path -LiteralPath $bundledSdk)) {
    $env:ANDROID_HOME = $bundledSdk
}
$gradle = $bundledGradle
if (!(Test-Path -LiteralPath $gradle)) {
    $gradle = (Get-Command gradle.bat -ErrorAction SilentlyContinue).Source
    if (!$gradle) { throw 'Install Gradle 8.9 and add its bin directory to PATH. See android-app/README.md.' }
} elseif (!$env:GRADLE_USER_HOME) {
    $env:GRADLE_USER_HOME = Join-Path $tools 'gradle-cache'
}
if (!(Test-Path -LiteralPath (Join-Path $root 'web-demo/node_modules/vite/bin/vite.js'))) {
    throw 'Install the shared UI dependencies first: npm ci --prefix web-demo'
}
foreach ($label in 'caries', 'calculus', 'gingiva', 'crowding', 'spacing') {
    if (!(Test-Path -LiteralPath (Join-Path $PSScriptRoot "app/src/main/assets/$label.onnx"))) {
        throw "Missing packaged ONNX asset: $label.onnx. Restore it from the repository."
    }
}
& $gradle -p $PSScriptRoot assembleDebug --console=plain
exit $LASTEXITCODE
