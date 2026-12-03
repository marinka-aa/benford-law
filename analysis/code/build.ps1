param(
    [switch]$KeepScratch
)

$ErrorActionPreference = "Stop"

$analysisRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$paperRoot = (Resolve-Path (Join-Path $analysisRoot "..\paper")).Path
$scratchRoot = Join-Path ([System.IO.Path]::GetTempPath()) "benford_law_build"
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

# The manuscript reads its figure data from ../analysis/results/worldbank_split_2026,
# so the build has to run from a directory whose parent holds the analysis project.
$scratchPaper = Join-Path $scratchRoot "paper"
New-Item -ItemType Directory -Path $scratchPaper -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $paperRoot "benford_law.tex") -Destination $scratchPaper
Copy-Item -LiteralPath (Join-Path $paperRoot "references.bib") -Destination $scratchPaper
Copy-Item -LiteralPath (Join-Path $paperRoot "sections") -Destination $scratchPaper -Recurse
Copy-Item -LiteralPath (Join-Path $paperRoot "figures") -Destination $scratchPaper -Recurse
$scratchAnalysis = Join-Path $scratchRoot "analysis"
New-Item -ItemType Directory -Path $scratchAnalysis -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $analysisRoot "results") -Destination $scratchAnalysis -Recurse

Push-Location $scratchPaper
try {
    & pdflatex -interaction=nonstopmode -halt-on-error "-output-directory=$scratchBuild" benford_law.tex
    if ($LASTEXITCODE -ne 0) { throw "The first pdflatex pass failed." }
    & bibtex (Join-Path $scratchBuild "benford_law")
    if ($LASTEXITCODE -ne 0) { throw "BibTeX failed." }
    & pdflatex -interaction=nonstopmode -halt-on-error "-output-directory=$scratchBuild" benford_law.tex
    if ($LASTEXITCODE -ne 0) { throw "The second pdflatex pass failed." }
    & pdflatex -interaction=nonstopmode -halt-on-error "-output-directory=$scratchBuild" benford_law.tex
    if ($LASTEXITCODE -ne 0) { throw "The final pdflatex pass failed." }
} finally {
    Pop-Location
}

$finalPdf = Join-Path $paperRoot "pdf\benford_law.pdf"
Copy-Item -LiteralPath (Join-Path $scratchBuild "benford_law.pdf") -Destination $finalPdf -Force
Write-Output "Built $finalPdf"
if ($KeepScratch) {
    Write-Output "Scratch build retained at $scratchRoot"
} else {
    Remove-Item -LiteralPath $scratchRoot -Recurse -Force
}
