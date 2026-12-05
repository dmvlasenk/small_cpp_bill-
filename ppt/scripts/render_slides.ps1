# Render every slide of ppt/projects/<Deck>/<Deck>.pptx to ppt/projects/<Deck>/preview/NN.png (1600 x 900).
# Works while the deck is open in PowerPoint: a temporary copy is rendered.
# Usage: powershell -ExecutionPolicy Bypass -File ppt/scripts/render_slides.ps1 -Deck modularization
# Requires Microsoft PowerPoint.

param(
    [Parameter(Mandatory = $true)]
    [string]$Deck      # folder name under ppt/projects/, e.g. modularization
)

$folder = Join-Path (Split-Path $PSScriptRoot) "projects\$Deck"
$deckFile = Join-Path $folder "$Deck.pptx"
if (-not (Test-Path $deckFile)) { throw "Deck not found: $deckFile" }
$out = Join-Path $folder "preview"
# Unique name: several decks can be rendered at the same time.
$copy = Join-Path ([System.IO.Path]::GetTempPath()) "$Deck-render-$([guid]::NewGuid()).pptx"

Copy-Item $deckFile $copy -Force
New-Item -ItemType Directory -Force $out | Out-Null
Get-ChildItem $out -Filter *.png | Remove-Item -Force   # no stale slides after deletions

$app = New-Object -ComObject PowerPoint.Application
$p = $app.Presentations.Open($copy, $true, $false, $false)   # read-only, no window
try {
    foreach ($slide in $p.Slides) {
        $name = "{0:D2}.png" -f $slide.SlideIndex
        $slide.Export((Join-Path $out $name), "PNG", 1600, 900)
    }
    "Rendered $($p.Slides.Count) slides to $out"
} finally {
    $p.Close()
    Remove-Item $copy -Force
}
