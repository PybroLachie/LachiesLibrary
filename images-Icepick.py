import os
import re
import shutil
import sys
from urllib.parse import quote

# Paths (using raw strings to handle Windows backslashes correctly)
posts_dir = r"C:\Users\lachl\Documents\GitHub\LachiesLibrary\content\posts"
attachments_dir = r"F:\Dropbox\02_Personal\Notes\ObsidianVaults\LachiesMasterVault\ZZ_Attachments"
static_images_dir = r"C:\Users\lachl\Documents\GitHub\LachiesLibrary\static\images"

# [[file.ext]] or ![[file.ext|size]], any common image type, any capitalisation
image_link = re.compile(r'(!?)\[\[([^\]|]+\.(?:png|jpe?g|gif|webp))(?:\|[^\]]*)?\]\]', re.IGNORECASE)

problems = []


def convert(match):
    bang, image = match.group(1), match.group(2)
    source = os.path.join(attachments_dir, image)
    try:
        shutil.copy(source, static_images_dir)
    except OSError as error:
        problems.append(f"Could not copy {image}: {error}")
    return f"{bang}[Image Description](/LachiesLibrary/images/{quote(image)})"


for filename in os.listdir(posts_dir):
    if not filename.endswith(".md"):
        continue
    filepath = os.path.join(posts_dir, filename)
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            content = file.read()
        content = image_link.sub(convert, content)
        with open(filepath, "w", encoding="utf-8") as file:
            file.write(content)
    except (OSError, UnicodeError) as error:
        problems.append(f"Could not process {filename}: {error}")

if problems:
    print("\n".join(problems))
    sys.exit(1)

print("Markdown files processed and images copied successfully.")