$vault = "F:\Dropbox\02_Personal\Blog\00_LachiesLibraryObsidianVault"
$repo  = "C:\Users\lachl\Documents\GitHub\LachiesLibrary"
cd $repo

# Stop if the vault looks wrong, because /mir would otherwise delete posts
if (-not (Test-Path "$vault\01_Posts\*.md")) { Write-Host "No posts found in $vault\01_Posts"; exit 1 }

robocopy "$vault\00_ContentFolder" "$repo\content"
robocopy "$vault\01_Posts" "$repo\content\posts" /mir

python3 images-Icepick.py
if ($LASTEXITCODE -ne 0) { Write-Host "Image step failed, not building."; exit 1 }

Remove-Item public -Recurse -Force -ErrorAction SilentlyContinue
hugo.exe
if ($LASTEXITCODE -ne 0) { Write-Host "Hugo build failed, docs not updated."; exit 1 }

robocopy "$repo\public" "$repo\docs" /mir
