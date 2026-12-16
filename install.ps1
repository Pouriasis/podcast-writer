# Manual installer for podcast-writer (Windows PowerShell 5.1+ and PowerShell 7).
#
# Use this when you cannot or do not want to use the Claude Code plugin system
# (/plugin install), or to install the skills for Codex and other agent tools.
#
#   .\install.ps1                     install for Claude Code into ~\.claude
#   .\install.ps1 --target codex      install for Codex into ~\.agents
#   .\install.ps1 --dir <path>        install into <path>\skills and <path>\agents
#   .\install.ps1 --dry-run           show what would happen, change nothing
#   .\install.ps1 --uninstall         remove what this script installs
#
# If scripts are blocked, run:
#   powershell -ExecutionPolicy Bypass -File .\install.ps1 [options]
#
# The script only copies files. It never edits settings files and never deletes
# anything, except with --uninstall, and then only the podcast-* skill folders,
# the plugin's own agent files and the podcast-writer-hooks folder.
# Options also work with one dash (-Target codex, -DryRun, -Uninstall).

$ErrorActionPreference = 'Stop'

function Show-Usage {
    @'
Usage: install.ps1 [--target claude|codex] [--dir <path>] [--dry-run] [--uninstall] [--force]

  --target claude   (default) skills -> ~\.claude\skills, agents -> ~\.claude\agents
  --target codex    skills -> ~\.agents\skills, agents -> ~\.agents\agents
  --dir <path>      use <path> as the base folder instead (skills\ and agents\ inside it)
  --dry-run         print every action without changing anything
  --uninstall       remove the podcast-* skills, this plugin's agents and hooks folder
  --force           overwrite an agent file with the same name that is not ours
  -h, --help        show this help
'@ | Write-Host
}

$Target = 'claude'
$Base = ''
$DryRun = $false
$Uninstall = $false
$Force = $false

$i = 0
while ($i -lt $args.Count) {
    $a = [string]$args[$i]
    switch -Regex ($a) {
        '^--?target$' {
            if ($i + 1 -ge $args.Count) { Write-Host 'error: --target needs a value (claude or codex)'; exit 2 }
            $Target = [string]$args[$i + 1]; $i += 2; continue
        }
        '^--target=' { $Target = $a.Substring(9); $i += 1; continue }
        '^--?dir$' {
            if ($i + 1 -ge $args.Count) { Write-Host 'error: --dir needs a path'; exit 2 }
            $Base = [string]$args[$i + 1]; $i += 2; continue
        }
        '^--dir=' { $Base = $a.Substring(6); $i += 1; continue }
        '^(--dry-run|-dryrun)$' { $DryRun = $true; $i += 1; continue }
        '^--?uninstall$' { $Uninstall = $true; $i += 1; continue }
        '^--?force$' { $Force = $true; $i += 1; continue }
        '^(-h|--help|-help|/\?)$' { Show-Usage; exit 0 }
        default { Write-Host "error: unknown option: $a"; Show-Usage; exit 2 }
    }
}

$Target = $Target.ToLowerInvariant()
$HomeDir = [Environment]::GetFolderPath('UserProfile')
switch ($Target) {
    'claude' { $DefaultBase = Join-Path $HomeDir '.claude' }
    'codex'  { $DefaultBase = Join-Path $HomeDir '.agents' }
    default  { Write-Host 'error: --target must be claude or codex'; exit 2 }
}
if (-not $Base) { $Base = $DefaultBase }
$Base = [System.IO.Path]::GetFullPath($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Base)).TrimEnd('\', '/')

$Src = $PSScriptRoot
$SkillsDir = Join-Path $Base 'skills'
$AgentsDir = Join-Path $Base 'agents'
$HooksDir = Join-Path $Base 'podcast-writer-hooks'

if (-not (Test-Path (Join-Path $Src 'skills')) -or -not (Test-Path (Join-Path $Src 'agents'))) {
    Write-Host 'error: run this script from a copy of the podcast-writer repository (skills\ and agents\ not found next to it)'
    exit 2
}

function Invoke-Step([string]$Description, [scriptblock]$Action) {
    if ($DryRun) { Write-Host "  [dry-run] $Description" } else { & $Action }
}

# An agent file is "ours" if its frontmatter description mentions podcast.
function Test-OurAgent([string]$Path) {
    $head = Get-Content -LiteralPath $Path -TotalCount 6 -Encoding UTF8 -ErrorAction SilentlyContinue
    foreach ($line in $head) { if ($line -match '^description:.*podcast') { return $true } }
    return $false
}

# The bare "podcast" folder (the /podcast menu) is a common name, so it is only
# overwritten or removed when its SKILL.md says it belongs to podcast-writer.
function Test-OurSkill([string]$Path) {
    if ((Split-Path -Leaf $Path) -ne 'podcast') { return $true }
    if (-not (Test-Path -LiteralPath $Path)) { return $true }
    $head = Get-Content -LiteralPath (Join-Path $Path 'SKILL.md') -TotalCount 6 -Encoding UTF8 -ErrorAction SilentlyContinue
    foreach ($line in $head) { if ($line -match '^description:.*podcast-writer') { return $true } }
    return $false
}

$SkillNames = @(Get-ChildItem -LiteralPath (Join-Path $Src 'skills') -Directory |
    Where-Object { $_.Name -eq 'podcast' -or $_.Name -like 'podcast-*' } |
    Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') } | ForEach-Object { $_.Name })
$AgentFiles = @(Get-ChildItem -LiteralPath (Join-Path $Src 'agents') -File -Filter '*.md' | ForEach-Object { $_.Name })

if ($DryRun) { Write-Host 'Dry run: nothing will be changed.' }
Write-Host "Source:  $Src"
Write-Host "Target:  $Target"
Write-Host "Base:    $Base"
Write-Host ''

# ---------------------------------------------------------------- uninstall
if ($Uninstall) {
    Write-Host "Removing podcast-writer from $Base"
    $removed = 0
    foreach ($name in $SkillNames) {
        $dest = Join-Path $SkillsDir $name
        if (Test-Path -LiteralPath $dest) {
            if (-not (Test-OurSkill $dest)) {
                Write-Host "  keep skill    $dest (not a podcast-writer skill)"
                continue
            }
            Write-Host "  remove skill  $dest"
            Invoke-Step "Remove-Item -Recurse $dest" { Remove-Item -LiteralPath $dest -Recurse -Force }
            $removed++
        }
    }
    foreach ($file in $AgentFiles) {
        $dest = Join-Path $AgentsDir $file
        if (Test-Path -LiteralPath $dest) {
            if (Test-OurAgent $dest) {
                Write-Host "  remove agent  $dest"
                Invoke-Step "Remove-Item $dest" { Remove-Item -LiteralPath $dest -Force }
                $removed++
            } else {
                Write-Host "  keep agent    $dest (not a podcast-writer agent)"
            }
        }
    }
    if (Test-Path -LiteralPath $HooksDir) {
        Write-Host "  remove hooks  $HooksDir"
        Invoke-Step "Remove-Item -Recurse $HooksDir" { Remove-Item -LiteralPath $HooksDir -Recurse -Force }
        $removed++
    }
    Write-Host ''
    if ($DryRun) { Write-Host "Would remove $removed item(s)." } else { Write-Host "Removed $removed item(s)." }
    if ($Target -eq 'claude') {
        Write-Host 'If you added the podcast-writer hooks to ~\.claude\settings.json, remove those entries by hand.'
    }
    exit 0
}

# ------------------------------------------------------------------ install
Write-Host "Installing skills into $SkillsDir"
Invoke-Step "New-Item -ItemType Directory $SkillsDir" { New-Item -ItemType Directory -Force -Path $SkillsDir | Out-Null }
foreach ($name in $SkillNames) {
    $from = Join-Path (Join-Path $Src 'skills') $name
    $to = Join-Path $SkillsDir $name
    if (-not $Force -and -not (Test-OurSkill $to)) {
        Write-Host "  SKIP skill    $name (a different skill with this name already exists; use --force to overwrite)"
        continue
    }
    Write-Host "  copy skill    $name"
    Invoke-Step "Copy-Item -Recurse $from\* $to" {
        New-Item -ItemType Directory -Force -Path $to | Out-Null
        Copy-Item -Path (Join-Path $from '*') -Destination $to -Recurse -Force
        Get-ChildItem -LiteralPath $to -Recurse -Directory -Filter '__pycache__' |
            Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "Installing agents into $AgentsDir"
Invoke-Step "New-Item -ItemType Directory $AgentsDir" { New-Item -ItemType Directory -Force -Path $AgentsDir | Out-Null }
$skipped = 0
foreach ($file in $AgentFiles) {
    $from = Join-Path (Join-Path $Src 'agents') $file
    $dest = Join-Path $AgentsDir $file
    if ((Test-Path -LiteralPath $dest) -and -not (Test-OurAgent $dest) -and -not $Force) {
        Write-Host "  SKIP agent    $file (a different agent with this name already exists; use --force to overwrite)"
        $skipped++
        continue
    }
    Write-Host "  copy agent    $file"
    Invoke-Step "Copy-Item $from $dest" { Copy-Item -LiteralPath $from -Destination $dest -Force }
}

$SrcHooks = Join-Path $Src 'hooks'
if ($Target -eq 'claude' -and (Test-Path -LiteralPath $SrcHooks)) {
    Write-Host "Installing hook scripts into $HooksDir"
    Invoke-Step "Copy-Item -Recurse $SrcHooks\* $HooksDir" {
        New-Item -ItemType Directory -Force -Path $HooksDir | Out-Null
        Copy-Item -Path (Join-Path $SrcHooks '*') -Destination $HooksDir -Recurse -Force
    }
}

Write-Host ''
Write-Host "Installed $($SkillNames.Count) skill(s)."
if ($skipped -gt 0) {
    Write-Host "Skipped $skipped agent(s) because of a name clash. Rename your own agent or rerun with --force."
}

# ------------------------------------------------------------ next steps
Write-Host ''
Write-Host 'Commands'
Write-Host '  A manual install is not namespaced. Call the skills without the plugin prefix:'
Write-Host '    /podcast-writer, /podcast-review, /podcast-script, /podcast-release, ...'
Write-Host '  (With the plugin system they are /podcast-writer:podcast-review and so on.)'

if ($Target -eq 'claude') {
    Write-Host ''
    Write-Host 'Hooks (optional, not applied)'
    $hooksJson = Join-Path $SrcHooks 'hooks.json'
    if (Test-Path -LiteralPath $hooksJson) {
        $hooksFwd = $HooksDir -replace '\\', '/'
        $baseFwd = $Base -replace '\\', '/'
        $text = [System.IO.File]::ReadAllText($hooksJson)
        $text = $text.Replace('${CLAUDE_PLUGIN_ROOT}/hooks', $hooksFwd).Replace('${CLAUDE_PLUGIN_ROOT}', $baseFwd)
        Write-Host '  A manual install cannot register hooks for you. To enable the onboarding gate and the'
        Write-Host '  Persian/character-limit lint, merge this "hooks" block into ~\.claude\settings.json by hand:'
        Write-Host ''
        foreach ($line in ($text -split "`r?`n")) { Write-Host "    $line" }
    } else {
        Write-Host '  This copy has no hooks\hooks.json, so there is nothing to add.'
    }
    Write-Host ''
    Write-Host 'Restart Claude Code (or start a new session) so it loads the new skills and agents.'
} else {
    $agentsMd = Join-Path $Src 'AGENTS.md'
    Write-Host ''
    Write-Host 'Codex and other agent tools'
    Write-Host '  1. Restart Codex and run /skills to check that the podcast-* skills are listed.'
    Write-Host '  2. Add the instructions in AGENTS.md so the tool knows how to run the pipeline without'
    Write-Host '     subagents. Either copy it into your project root, or append it to ~\.codex\AGENTS.md:'
    Write-Host "       Copy-Item `"$agentsMd`" .\AGENTS.md"
    Write-Host "       Get-Content `"$agentsMd`" | Add-Content -Encoding utf8 `"$HomeDir\.codex\AGENTS.md`""
    Write-Host '  Hooks and subagents are Claude Code features; they are not used here.'
}

$py = $null
foreach ($cmd in @('py', 'python3', 'python')) {
    $found = Get-Command $cmd -ErrorAction SilentlyContinue
    if ($found -and $found.Source -notmatch 'WindowsApps') { $py = $cmd; break }
}
Write-Host ''
if ($py) {
    Write-Host "Python found ($py): helper scripts (counts, Persian checks, Word/PDF export) will work."
} else {
    Write-Host 'Python 3 not found (the Microsoft Store shortcut does not count). Everything still works,'
    Write-Host 'but counts are estimated and Word/PDF export is off. Install Python from python.org.'
}
exit 0
