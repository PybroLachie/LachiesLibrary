import io
import os
import re
import shutil
import sys
from urllib.parse import quote

from PIL import Image, ImageOps

# Paths (using raw strings to handle Windows backslashes correctly)
posts_dir = r"C:\Users\lachl\Documents\GitHub\LachiesLibrary\content\posts"
attachments_dir = r"F:\Dropbox\02_Personal\Blog\00_LachiesLibraryObsidianVault\ZZ_Attachments"
static_images_dir = r"C:\Users\lachl\Documents\GitHub\LachiesLibrary\static\images"

# Compression settings
QUALITY = 85       # 0-100, higher looks better but makes bigger files
MAX_SIZE = 2560    # longest side in pixels; bigger images are scaled down

# [[file.ext]] or ![[file.ext|options]]; add |raw to leave an image untouched
image_link = re.compile(r'(!?)\[\[([^\]|]+\.(?:png|jpe?g|gif|webp))(\|[^\]]*)?\]\]', re.IGNORECASE)
# Obsidian writes [!gallery|2x2] so its preview can read the size; Hugo needs [!gallery] 2x2
gallery_size = re.compile(r'^(>\s*\[!gallery)\|([^\]\n]*)\]', re.IGNORECASE | re.MULTILINE)

problems = []
replaced = set()   # originals that now have a WebP version


def publish(image, raw):
    """Puts the image into static/images and returns the file name to link to."""
    source = os.path.join(attachments_dir, image)
    # GIFs stay as they are (animation), and so do existing WebP files
    if not raw and image.lower().endswith((".png", ".jpg", ".jpeg")):
        name = image + ".webp"  # keeps a.png and a.jpg from clashing
        target = os.path.join(static_images_dir, name)
        # Skip images already compressed, unless the original has changed since
        if os.path.exists(target) and os.path.getmtime(target) >= os.path.getmtime(source):
            replaced.add(image)
            return name
        with Image.open(source) as original:
            picture = ImageOps.exif_transpose(original)
            if picture.mode not in ("RGB", "RGBA"):
                picture = picture.convert("RGBA")
            picture.thumbnail((MAX_SIZE, MAX_SIZE))
            buffer = io.BytesIO()
            picture.save(buffer, "WEBP", quality=QUALITY, method=4)
        # Only use the WebP if it is actually smaller
        if buffer.tell() < os.path.getsize(source):
            # Write to a temporary file first, so an interrupted run leaves no half image
            with open(target + ".tmp", "wb") as file:
                file.write(buffer.getvalue())
            os.replace(target + ".tmp", target)
            replaced.add(image)
            return name
    shutil.copy(source, static_images_dir)
    return image


def convert(match):
    bang, image, options = match.group(1), match.group(2), match.group(3) or ""
    raw = "raw" in [part.strip().lower() for part in options.split("|")]
    try:
        name = publish(image, raw)
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        problems.append(f"Could not prepare {image}: {error}")
        name = image
    return f"{bang}[Image Description](/LachiesLibrary/images/{quote(name)})"


os.makedirs(static_images_dir, exist_ok=True)
for filename in os.listdir(posts_dir):
    if not filename.endswith(".md"):
        continue
    filepath = os.path.join(posts_dir, filename)
    print(f"Processing {filename} ...", flush=True)
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            content = file.read()
        content = image_link.sub(convert, content)
        content = gallery_size.sub(r'\1] \2', content)
        with open(filepath, "w", encoding="utf-8") as file:
            file.write(content)
    except (OSError, UnicodeError) as error:
        problems.append(f"Could not process {filename}: {error}")

if problems:
    print("\n".join(problems))
    sys.exit(1)

# Remove old uncompressed copies, unless a page still links to one
pages = ""
for folder, _, names in os.walk(os.path.dirname(posts_dir)):
    for name in names:
        if name.endswith(".md"):
            with open(os.path.join(folder, name), "r", encoding="utf-8") as file:
                pages += file.read()
for image in replaced:
    old = os.path.join(static_images_dir, image)
    links = (f"/images/{quote(image)})", f"/images/{image.replace(' ', '%20')})")
    if os.path.exists(old) and not any(link in pages for link in links):
        os.remove(old)

print(f"Markdown files processed, {len(replaced)} images compressed.")