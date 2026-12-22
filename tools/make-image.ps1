# Makes one image with your own ChatGPT login, through the Codex app. No API key.
# .\tools\make-image.ps1 -Prompt "ice cream truck icon, transparent background" -Out "60 Games\Park It Anyway\Concepts\truck.png"
param(
  [Parameter(Mandatory)][string]$Prompt,
  [Parameter(Mandatory)][string]$Out
)
$ErrorActionPreference = 'Stop'
$app = Get-AppxPackage OpenAI.Codex
$codex = if ($app) { Join-Path $app.InstallLocation 'app\resources\codex.exe' } else { (Get-Command codex -ErrorAction SilentlyContinue).Source }
if (-not $codex -or -not (Test-Path $codex)) { throw 'Codex not found. Install the Codex app and sign in with ChatGPT.' }
$Out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)
if (Test-Path $Out) { throw "Already exists, pick a new name: $Out" }
$work = Join-Path ([IO.Path]::GetTempPath()) ("img-" + [guid]::NewGuid())
New-Item -ItemType Directory $work | Out-Null
$ask = "Use your built-in image generation tool to make exactly one image, save it as out.png in the current folder, and do nothing else. The image: $Prompt"
# The prompt goes in through stdin so quotes in it are safe.
$ask | & $codex exec --skip-git-repo-check -s workspace-write -c 'model_reasoning_effort="low"' -C $work - | Out-Null
$made = Join-Path $work 'out.png'
if (-not (Test-Path $made)) { throw "No image was made. Check that Codex is signed in and has usage left. Work folder: $work" }
New-Item -ItemType Directory -Force (Split-Path $Out) | Out-Null
Move-Item $made $Out
Write-Output $Out
