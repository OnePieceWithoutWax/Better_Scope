#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Start a new workflow task in 1-start/ from task.template.md.

.DESCRIPTION
    Copies task.template.md (beside this script) to
    1-start/<yyMMdd-HHmmss>-<slug>.md. The timestamp is UTC, so this script
    and cloud sessions share one clock; it keeps names unique and is how
    tasks refer to each other. The slug is the readable part.

    With no title the slug is "untitled" - rename the file once the idea
    has a name, keeping the timestamp. With a title, the slug is built from
    it and the template's empty H1 is filled in.

    The folder a task sits in is its state. See CLAUDE.md beside this script.

.PARAMETER Title
    Optional task title. Multiple words are joined, so quotes are optional.

.EXAMPLE
    .\new-task.ps1
    Creates 1-start\261030-173612-untitled.md

.EXAMPLE
    .\new-task.ps1 Circular dependency detection
    Creates 1-start\261030-173612-circular-dependency-detection.md
#>
[CmdletBinding()]
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Title
)

$ErrorActionPreference = "Stop"

$template = Join-Path $PSScriptRoot "task.template.md"
$inbox    = Join-Path $PSScriptRoot "1-start"

foreach ($required in @($template, $inbox)) {
    if (-not (Test-Path -LiteralPath $required)) {
        Write-Error "Not found: $required"
        exit 2
    }
}

$readable = ($Title -join ' ').Trim()
$slug = "untitled"
if ($readable) {
    $slug = $readable.ToLower() -replace '[^a-z0-9]+', '-' -replace '^-|-$', ''
    if (-not $slug) {
        Write-Error "Title resolved to an empty slug: '$readable'"
        exit 2
    }
}

$stamp  = (Get-Date).ToUniversalTime().ToString('yyMMdd-HHmmss', [Globalization.CultureInfo]::InvariantCulture)
$target = Join-Path $inbox "$stamp-$slug.md"

if (Test-Path -LiteralPath $target) {
    Write-Error "$target already exists - wait a second and run again."
    exit 1
}

$text = [System.IO.File]::ReadAllText($template)
if ($readable) {
    # Fill the template's empty first-line H1. '$' is doubled so a title
    # containing one is not read as a regex group reference.
    $heading = "# " + $readable.Replace('$', '$$')
    $text = $text -replace '^#[ \t]*(\r?\n)', ($heading + '$1')
}

[System.IO.File]::WriteAllText($target, $text, (New-Object System.Text.UTF8Encoding $false))
Write-Output "created $target"
