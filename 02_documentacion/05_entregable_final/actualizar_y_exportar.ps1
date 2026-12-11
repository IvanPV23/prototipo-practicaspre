# Actualiza con Microsoft Word las leyendas (SEQ) y los índices del informe final, lo guarda y exporta el PDF.
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File 02_documentacion/05_entregable_final/actualizar_y_exportar.ps1
# Nota: Fields.Update() sobre todo el documento deja a Word bloqueado; por eso se actualizan solo los SEQ y los índices.
$ErrorActionPreference = 'Stop'
$docx = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'Informe_Final_Proyecto_SJM.docx'
function Log($m) { "$(Get-Date -f HH:mm:ss) $m" }
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$word.Options.UpdateLinksAtOpen = $false
try {
    Log 'abriendo'
    $doc = $word.Documents.Open($docx, $false, $false, $false)
    Log ("abierto; campos=" + $doc.Fields.Count + " toc=" + $doc.TablesOfContents.Count + " tof=" + $doc.TablesOfFigures.Count)
    $i = 0
    foreach ($f in $doc.Fields) { $i++; if ($f.Type -eq 12) { [void]$f.Update() } }
    Log "SEQ actualizados ($i campos recorridos)"
    foreach ($t in $doc.TablesOfContents) { $t.Update(); Log 'toc ok' }
    foreach ($t in $doc.TablesOfFigures) { $t.Update(); Log 'tof ok' }
    $doc.Repaginate(); Log 'repaginado'
    foreach ($t in $doc.TablesOfContents) { $t.UpdatePageNumbers() }
    foreach ($t in $doc.TablesOfFigures) { $t.UpdatePageNumbers() }
    Log 'paginas de indices ok'
    $doc.Save(); Log 'guardado'
    $doc.ExportAsFixedFormat(($docx -replace '\.docx$', '.pdf'), 17); Log 'pdf ok'
    Log ("paginas=" + $doc.ComputeStatistics(2))
    $doc.Close($false)
} catch { Log ("ERROR " + $_) } finally { $word.Quit(); Log 'FIN' }
