param()
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$env:BUNDLE_ROOT=(Get-AppxPackage *PrimaryRuntime*|Select-Object -Last 1).InstallLocation+'/dependencies'
$env:PRESENTATION_SKILL=(Get-ChildItem "$HOME/.codex/plugins/cache/openai-primary-runtime/presentations/*/skills/presentations" -Directory|Sort-Object FullName|Select-Object -Last 1).FullName
$env:RUNTIME_NODE_MODULES="$env:BUNDLE_ROOT/node/node_modules"
$env:DECK_NAME='DentalSelfie_Defense_VI_E11_RAG'
$env:STORY_DEFENSE=$env:TRANSFER_DEFENSE=$env:FEATURE_DEFENSE=$env:FLOW_DEFENSE=$env:MOBILE_DEFENSE=$env:TEAM_TALK='1'
$env:DECK_LANG='vi'
$env:PREVIEW='0'
$work="$root/.build"
New-Item -ItemType Directory -Path "$work/final","$root/../../output" -Force|Out-Null
Get-Content "$root/code/build.mjs","$root/code/export.mjs" -Raw |Set-Content "$work/run.mjs" -Encoding utf8NoBOM
& "$env:BUNDLE_ROOT/node/bin/node.exe" "$work/run.mjs"
if($LASTEXITCODE){throw 'Build failed'}
$receipt="$work/$env:DECK_NAME.validation.json"
if((Get-Content $receipt -Raw|ConvertFrom-Json).packageIntegrity.slide_count -ne 88){throw 'Slide count mismatch'}
[IO.File]::Move("$work/final/$env:DECK_NAME.pptx","$root/../../output/$env:DECK_NAME.pptx",$true)
[IO.File]::Move($receipt,"$work/validation.json",$true)
