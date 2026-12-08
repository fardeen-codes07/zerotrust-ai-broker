Add-Type -AssemblyName System.Drawing
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$layout = Get-Content (Join-Path $root 'evidence/tests/pdf_layout.json') -Raw | ConvertFrom-Json
$outDir = Join-Path $root 'evidence/tests/pdf_previews'
New-Item -ItemType Directory -Force $outDir | Out-Null
$pageWidth = 1190
$pageHeight = 1684
$overflow = [System.Collections.Generic.List[string]]::new()
foreach ($property in $layout.PSObject.Properties) {
    $name = [IO.Path]::GetFileNameWithoutExtension($property.Name)
    $pageNumber = 0
    foreach ($page in $property.Value) {
        $pageNumber++
        $bitmap = [System.Drawing.Bitmap]::new($pageWidth, $pageHeight)
        $bitmap.SetResolution(144, 144)
        $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
        $graphics.Clear([System.Drawing.Color]::White)
        $graphics.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
        foreach ($line in $page) {
            $font = [System.Drawing.Font]::new('Arial', [single]($line.size * 2), [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
            $brush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(25, 35, 50))
            $x = [single]($line.x * 2)
            $y = [single](($pageHeight / 2 - $line.y - $line.size) * 2)
            $measured = $graphics.MeasureString([string]$line.text, $font, 2000)
            if (($x + $measured.Width) -gt $pageWidth -or $y -lt 0 -or ($y + $measured.Height) -gt $pageHeight) {
                $overflow.Add("$($property.Name) page $($pageNumber): $($line.text)")
            }
            $graphics.DrawString([string]$line.text, $font, $brush, $x, $y)
            $brush.Dispose()
            $font.Dispose()
        }
        $path = Join-Path $outDir ("{0}_page_{1:D2}.png" -f $name, $pageNumber)
        $bitmap.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
        $graphics.Dispose()
        $bitmap.Dispose()
    }
}
if ($overflow.Count) {
    $overflow | Set-Content (Join-Path $root 'evidence/tests/pdf_overflow.txt') -Encoding utf8
    throw "PDF layout overflow detected in $($overflow.Count) lines; see evidence/tests/pdf_overflow.txt"
}
'Source-layout previews generated; GDI text-width bounds: PASS; this does not render the PDF files.' | Set-Content (Join-Path $root 'evidence/tests/pdf_preview_validation.txt') -Encoding utf8
Write-Output "Preview files: $((Get-ChildItem $outDir -File).Count); text bounds: PASS"
