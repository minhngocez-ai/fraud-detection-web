param(
    [Parameter(Mandatory=$true)]
    [string]$RepoUrl,

    [string]$Message = "Update project"
)

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Error "Git is not installed or not available in PATH. Install Git from https://git-scm.com/download/win."
    exit 1
}

Set-Location -Path $PSScriptRoot

if (-not (Test-Path -Path .git)) {
    git init
}

git add .

git commit -m $Message

git branch -M main
try {
    git remote remove origin -ErrorAction Stop
} catch {
    # ignore if remote doesn't exist
}

git remote add origin $RepoUrl

git push -u origin main
