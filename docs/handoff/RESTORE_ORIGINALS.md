# Restore the original DentalSelfie archives

Run the commands from the root of [oral-disease](https://github.com/Cheesenoice/oral-disease) in PowerShell 7 on Windows. The [archive ledger](originals.json) contains file sizes and SHA-256 values for all 17 originals. The [training input guide](DATASETS.md) links the prepared Kaggle datasets and preprocessing notebooks.

## Seven files available directly from publishers

Allow 9 GiB for downloads and additional space for extraction. Select only the files you need. The paths below are relative to `data/raw/`.

| Original file | Publisher | Download |
|---|---|---|
| `gum/Dataset.rar` | [Mendeley v1](https://data.mendeley.com/datasets/3253gj88rr/1) | [File](https://data.mendeley.com/public-files/datasets/3253gj88rr/files/5349ba50-099f-4521-8e09-7e0ceb8a6b5e/file_downloaded) |
| `caries/Dataset.zip` | [Zenodo D1](https://zenodo.org/records/14827784) | [File](https://zenodo.org/api/records/14827784/files/Dataset.zip/content) |
| `gingivitis_mio/SANO.zip` | [Zenodo MIO](https://zenodo.org/records/22047269) | [File](https://zenodo.org/api/records/22047269/files/SANO.zip/content) |
| `gingivitis_mio/GINGIVITIS.zip` | [Zenodo MIO](https://zenodo.org/records/22047269) | [File](https://zenodo.org/api/records/22047269/files/GINGIVITIS.zip/content) |
| `alignment_omni/OMNI_COCO.zip` | [OMNI](https://github.com/RoundFaceJ/OMNI) | [File](https://drive.usercontent.google.com/download?id=1eSyipRJTDlAbRs0yb44l5vQjVYibRXy1&export=download&confirm=t) |
| `calculus_pknu_2023/calculus.zip` | [PKNU](https://github.com/PKNU-PR-ML-Lab/calculus) | [File](https://raw.githubusercontent.com/PKNU-PR-ML-Lab/calculus/main/dental%20calculus.zip) |
| `calculus_pknu_2023/normal.zip` | [PKNU](https://github.com/PKNU-PR-ML-Lab/calculus) | [File](https://raw.githubusercontent.com/PKNU-PR-ML-Lab/calculus/main/normal.zip) |

Choose **Dataset.zip** for D1. The similarly named Benchmarking Dataset.zip has different contents. Save the OMNI download as OMNI_COCO.zip and PKNU dental calculus.zip as calculus.zip. For D2 use the 6,552,111,937-byte RAR itself. If a direct URL changes, use the publisher page and verify the downloaded file before extraction.

```powershell
$ErrorActionPreference = 'Stop'
$ledger = Get-Content -Raw docs/handoff/originals.json | ConvertFrom-Json -AsHashtable
$downloads = [ordered]@{
    'gum/Dataset.rar' = 'https://data.mendeley.com/public-files/datasets/3253gj88rr/files/5349ba50-099f-4521-8e09-7e0ceb8a6b5e/file_downloaded'
    'caries/Dataset.zip' = 'https://zenodo.org/api/records/14827784/files/Dataset.zip/content'
    'gingivitis_mio/SANO.zip' = 'https://zenodo.org/api/records/22047269/files/SANO.zip/content'
    'gingivitis_mio/GINGIVITIS.zip' = 'https://zenodo.org/api/records/22047269/files/GINGIVITIS.zip/content'
    'alignment_omni/OMNI_COCO.zip' = 'https://drive.usercontent.google.com/download?id=1eSyipRJTDlAbRs0yb44l5vQjVYibRXy1&export=download&confirm=t'
    'calculus_pknu_2023/calculus.zip' = 'https://raw.githubusercontent.com/PKNU-PR-ML-Lab/calculus/main/dental%20calculus.zip'
    'calculus_pknu_2023/normal.zip' = 'https://raw.githubusercontent.com/PKNU-PR-ML-Lab/calculus/main/normal.zip'
}
# To restore just D1, change the next line to $selection = @('caries/Dataset.zip')
$selection = $downloads.Keys
foreach ($name in $selection) {
    $file = "data/raw/$name"
    $expected = $ledger[$file]
    if (!$expected) { throw "Missing archive entry for $file" }
    $candidate = $file
    if (!(Test-Path -LiteralPath $file)) {
        New-Item -ItemType Directory -Force -Path (Split-Path $file) | Out-Null
        $candidate = "$file.part"
        curl.exe --fail --location --retry 3 --output $candidate $downloads[$name]
        if ($LASTEXITCODE -ne 0) { throw "Download failed for $file" }
    }
    if ((Get-Item -LiteralPath $candidate).Length -ne $expected.bytes -or
        (Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash -ne $expected.sha256) {
        throw "Unexpected archive for $file. Check the publisher version or sign-in page."
    }
    if ($candidate -ne $file) { Move-Item -LiteralPath $candidate -Destination $file }
    Write-Host "Verified $file"
}
```

If using the standalone Desktop copy, put originals.json beside the guide and replace `docs/handoff/originals.json` with `./originals.json`. The script verifies existing files and only promotes a new download after both checks pass. The .part file is overwritten on retry.

## Nine Roboflow exports to preserve

Keep the original ZIPs until a replacement is verified. Sign in to Roboflow Universe, open the exact version, choose Download Dataset, select the indicated format and download the ZIP. Save it under the listed path. Exported ZIP metadata, labelling or split membership may change. Compare member hashes and split manifests if the archive checksum differs.

| Path under data/raw | Format | Version |
|---|---|---|
| `alignment/Dental.v1-dataset-version-2.yolov8.zip` | YOLOv8 | [Source](https://universe.roboflow.com/okasha/dental-ktzqf/dataset/1) |
| `alignment_external/crowded_teeth_fipdz_v1/original.zip` | YOLOv8 | [Source](https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1) |
| `alignment_external/dental_app_v8/original.zip` | YOLOv8 | [Source](https://universe.roboflow.com/dental-app/dental-app/dataset/8) |
| `alignment_external/dentalmate_v3/original.zip` | YOLOv8 | [Source](https://universe.roboflow.com/dentalmate6v/dentalmate-dataset/dataset/3) |
| `alignment_external/ghqwdo_glvhdvh_v2/original.zip` | YOLOv8 | [Source](https://universe.roboflow.com/ai-widetech-kpxhm/ghqwdo-glvhdvh/dataset/2) |
| `alignment_external/gigikita_discloration_v1/original.zip` | YOLOv8 | [Source](https://universe.roboflow.com/gigikita/discloration-and-6-cases-yaubs/dataset/1) |
| `alignment_external/teeth_gap_v1/original.zip` | YOLOv8 | [Source](https://universe.roboflow.com/random-dznie/teeth_gap/dataset/1) |
| `alignment_roboflow/OCCLSAL_ORTHO_AI_v3.coco.zip` | COCO JSON | [Source](https://universe.roboflow.com/mgr-cde-ai/occlsal-ortho-ai/dataset/3) |
| `oralhygienedetection2_v1/original.zip` | YOLOv8 | [Source](https://universe.roboflow.com/oralhygienedetection/oralhygienedetection2-pqbvd/dataset/1) |

## Remaining original and replay

The 17th source is [Singh868 v1](https://www.kaggle.com/datasets/singh868/multi-class-oral-disease-detection-dataset/versions/1). Download the complete v1 archive to `data/raw/calculus_singh868/multi-class-oral-disease-detection-dataset.zip`. The previous cleanup verified its members. Kaggle may regenerate the ZIP container.

For D1 and D2 extract into their respective source folders with a ZIP/RAR-capable extractor, preserving internal paths. Follow [notebooks 01 and 02](DATASETS.md#if-the-prepared-inputs-disappear) for the split checks. For replay without raw archives use [Kaggle datasets](PUBLIC_DATASETS.md) and [selected notebooks and weights](MODELS.md). Prepared training inputs alone cannot reconstruct every held-out example.
