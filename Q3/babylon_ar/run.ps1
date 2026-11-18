param([ValidateSet('install','dev','dev:lan','dev:https','build','preview','test','test:unit','validate:glb')][string]$Task='dev')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$nodeCandidates=@()
if ($env:NODE_EXE) { $nodeCandidates += $env:NODE_EXE }
$systemNode=Get-Command node.exe -ErrorAction SilentlyContinue
if ($systemNode) { $nodeCandidates += $systemNode.Source }
$nodeCandidates += Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe'
$selectedNode=$null
foreach ($candidate in $nodeCandidates) {
  if (Test-Path -LiteralPath $candidate) {
    $versionText=& $candidate --version
    $version=[version]$versionText.TrimStart('v')
    if ($version -ge [version]'22.12.0') { $selectedNode=$candidate; break }
  }
}
if (!$selectedNode) { throw 'Node.js 22.12+ is required. Install a current Node LTS or set NODE_EXE to an existing compatible node.exe.' }
$env:PATH=(Split-Path -Parent $selectedNode)+';'+$env:PATH
$npmCommand=Get-Command npm.cmd -ErrorAction Stop
$npmCli=Join-Path (Split-Path -Parent $npmCommand.Source) 'node_modules\npm\bin\npm-cli.js'
if (!(Test-Path -LiteralPath $npmCli)) { throw "npm CLI not found beside $($npmCommand.Source). Install npm with your Node distribution." }
Write-Host "Using $selectedNode ($(& $selectedNode --version))"
if ($Task -eq 'install') { & $selectedNode $npmCli ci --cache .npm-cache }
else { & $selectedNode $npmCli run $Task }
exit $LASTEXITCODE
