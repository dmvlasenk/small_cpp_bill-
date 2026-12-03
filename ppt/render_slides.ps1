# Render every slide of ppt/lecture.pptx to ppt/preview/NN.png (1600 x 900).
# Works while the deck is open in PowerPoint: a temporary copy is rendered.
# Usage: powershell -ExecutionPolicy Bypass -File ppt/render_slides.ps1
# Requires Microsoft PowerPoint.

$deck = Join-Path $PSScriptRoot "lecture.pptx"
$out = Join-Path $PSScriptRoot "preview"
$copy = Join-Path ([System.IO.Path]::GetTempPath()) "lecture-render.pptx"

Copy-Item $deck $copy -Force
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
