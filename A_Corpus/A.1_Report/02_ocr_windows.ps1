# OCR di Windows (Windows.Media.Ocr, incluso nel sistema: niente da installare) su una o più immagini.
# Scrive in JSON, per ogni immagine, le righe riconosciute con la loro posizione in pixel.
# La lancia ocr_pagine.py, che poi rimette le righe nell'ordine di lettura: a mano non serve.
#
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File ocr_windows.ps1 <uscita.json> <immagine> [...]
param([Parameter(Mandatory)][string]$Uscita, [Parameter(Mandatory, ValueFromRemainingArguments)][string[]]$Immagini)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime]

$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq "AsTask" -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } |
    Select-Object -First 1
function Attendi($operazione, [type]$tipo) {
    $t = $asTask.MakeGenericMethod($tipo).Invoke($null, @($operazione))
    $null = $t.Wait(-1)
    $t.Result
}

# Inglese se il pacchetto è installato; altrimenti la lingua del profilo (qui l'italiano, che sull'alfabeto latino regge).
$inglese = [Windows.Globalization.Language]::new("en-US")
$motore = if ([Windows.Media.Ocr.OcrEngine]::IsLanguageSupported($inglese)) { [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($inglese) }
          else { [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages() }

$risultati = foreach ($percorso in $Immagini) {
    $file = Attendi ([Windows.Storage.StorageFile]::GetFileFromPathAsync((Resolve-Path $percorso).Path)) ([Windows.Storage.StorageFile])
    $flusso = Attendi ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $decoder = Attendi ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($flusso)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bitmap = Attendi ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $esito = Attendi ($motore.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
    $righe = foreach ($riga in $esito.Lines) {
        $r = $riga.Words | ForEach-Object { $_.BoundingRect }
        [ordered]@{
            testo = $riga.Text
            x0 = ($r | Measure-Object X -Minimum).Minimum
            y0 = ($r | Measure-Object Y -Minimum).Minimum
            x1 = ($r | ForEach-Object { $_.X + $_.Width } | Measure-Object -Maximum).Maximum
            y1 = ($r | ForEach-Object { $_.Y + $_.Height } | Measure-Object -Maximum).Maximum
        }
    }
    $flusso.Dispose()
    [ordered]@{ immagine = (Split-Path $percorso -Leaf); larghezza = $bitmap.PixelWidth; altezza = $bitmap.PixelHeight
                lingua = $motore.RecognizerLanguage.LanguageTag; righe = @($righe) }
}
[IO.File]::WriteAllText($Uscita, (ConvertTo-Json @($risultati) -Depth 5 -Compress), [Text.UTF8Encoding]::new($false))
