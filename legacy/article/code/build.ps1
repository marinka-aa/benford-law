param(
    [switch]$KeepScratch
)

$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot ".." )).Path
$scratchRoot = Join-Path ([System.IO.Path]::GetTempPath()) "benford_article_build"
$scratchBuild = Join-Path $scratchRoot "build"

if (-not (Get-Command pdflatex -ErrorAction SilentlyContinue)) {
    $miktexBin = Join-Path $env:LOCALAPPDATA "Programs\MiKTeX\miktex\bin\x64"
    if (Test-Path -LiteralPath (Join-Path $miktexBin "pdflatex.exe")) {
        $env:Path = "$miktexBin;$env:Path"
    } else {
        throw "pdflatex was not found. Install MiKTeX or add it to PATH."
    }
}

if (Test-Path -LiteralPath $scratchRoot) {
    Remove-Item -LiteralPath $scratchRoot -Recurse -Force
}
New-Item -ItemType Directory -Path $scratchBuild -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $scratchRoot "results") -Force | Out-Null

Copy-Item -LiteralPath (Join-Path $projectRoot "main.tex") -Destination $scratchRoot
Copy-Item -LiteralPath (Join-Path $projectRoot "references.bib") -Destination $scratchRoot
Copy-Item -LiteralPath (Join-Path $projectRoot "results\first_digit_comparison.png") -Destination (Join-Path $scratchRoot "results")

Push-Location $scratchRoot
try {
    & pdflatex -interaction=nonstopmode -halt-on-error "-output-directory=$scratchBuild" main.tex
    if ($LASTEXITCODE -ne 0) { throw "The first pdflatex pass failed." }
    & bibtex (Join-Path $scratchBuild "main")
    if ($LASTEXITCODE -ne 0) { throw "BibTeX failed." }
    & pdflatex -interaction=nonstopmode -halt-on-error "-output-directory=$scratchBuild" main.tex
    if ($LASTEXITCODE -ne 0) { throw "The second pdflatex pass failed." }
    & pdflatex -interaction=nonstopmode -halt-on-error "-output-directory=$scratchBuild" main.tex
    if ($LASTEXITCODE -ne 0) { throw "The final pdflatex pass failed." }
} finally {
    Pop-Location
}

$finalPdf = Join-Path $projectRoot "manuscript\benford_article.pdf"
Copy-Item -LiteralPath (Join-Path $scratchBuild "main.pdf") -Destination $finalPdf -Force
Write-Output "Built $finalPdf"
if ($KeepScratch) {
    Write-Output "Scratch build retained at $scratchRoot"
} else {
    Remove-Item -LiteralPath $scratchRoot -Recurse -Force
}
