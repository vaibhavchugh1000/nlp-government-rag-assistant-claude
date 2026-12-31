# Opens the .docx in Word, updates the contents and page numbers, saves, exports a PDF. Usage: pdf.ps1 <full path .docx> <full path .pdf>
param($docx,$pdf)
$w=New-Object -ComObject Word.Application; $w.Visible=$false; $w.DisplayAlerts=0
try{ $d=$w.Documents.Open($docx); foreach($t in $d.TablesOfContents){$t.Update()}; $d.Fields.Update()|Out-Null; $d.Save(); $d.ExportAsFixedFormat($pdf,17); "pages: "+$d.ComputeStatistics(2); $d.Close($false)} finally{$w.Quit()}
