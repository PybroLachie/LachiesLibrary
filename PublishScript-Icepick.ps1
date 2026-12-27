$vault = "F:\Dropbox\02_Personal\Blog\00_LachiesLibraryObsidianVault"
$repo  = "C:\Users\lachl\Documents\GitHub\LachiesLibrary"
cd $repo

# Find posts in 01_Posts and all of its subfolders
$posts = @(Get-ChildItem "$vault\01_Posts" -Recurse -File -Filter *.md)
if ($posts.Count -eq 0) { Write-Host "No posts found in $vault\01_Posts"; exit 1 }

# Folders are flattened, so two posts can't share a file name
$duplicates = $posts | Group-Object Name | Where-Object Count -gt 1
if ($duplicates) {
    Write-Host "Rename these, they exist in more than one folder:"
    $duplicates.Group.FullName
    exit 1
}

robocopy "$vault\00_ContentFolder" "$repo\content"

# Replace the old copies with a flat copy of every post
Remove-Item "$repo\content\posts" -Recurse -Force -ErrorAction SilentlyContinue
New-Item "$repo\content\posts" -ItemType Directory -Force | Out-Null
$posts | Copy-Item -Destination "$repo\content\posts"

python3 images-Icepick.py
if ($LASTEXITCODE -ne 0) { Write-Host "Image step failed, not building."; exit 1 }

Remove-Item public -Recurse -Force -ErrorAction SilentlyContinue
hugo.exe
if ($LASTEXITCODE -ne 0) { Write-Host "Hugo build failed, docs not updated."; exit 1 }

robocopy "$repo\public" "$repo\docs" /mir
