"""Convert DOCX and HTML exports to one Markdown file with embedded images."""

import argparse
import base64
import html
import json
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit


def images(node):
    if isinstance(node, dict):
        if node.get("t") == "Image":
            yield node
        else:
            yield from images(node.get("c"))
    elif isinstance(node, list):
        for child in node:
            yield from images(child)


def image_uri(source, root):
    parsed = urlsplit(source)
    if parsed.scheme == "data":
        header, payload = source.split(",", 1)
        if not header.lower().endswith(";base64"):
            raise ValueError("Expected a Base64 image")
        data = base64.b64decode("".join(payload.split()), validate=True)
    else:
        if parsed.scheme or parsed.netloc:
            raise ValueError("External image requires a local copy")
        image = (root / unquote(parsed.path)).resolve()
        if root.resolve() not in image.parents:
            raise ValueError("Image lies outside the source directory")
        data = image.read_bytes()
    for signature, mime in [(b"\xff\xd8\xff", "jpeg"), (b"\x89PNG\r\n\x1a\n", "png"),
                            (b"GIF87a", "gif"), (b"GIF89a", "gif")]:
        if data.startswith(signature):
            break
    else:
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            mime = "webp"
        else:
            raise ValueError("Unsupported image format")
    return f"data:image/{mime};base64," + base64.b64encode(data).decode("ascii")


def convert(source):
    source = source.resolve()
    reader = {".docx": "docx", ".html": "html", ".htm": "html"}[source.suffix.lower()]
    with tempfile.TemporaryDirectory() as folder:
        args = ["pandoc", str(source), "--from", reader, "--to", "json", "--fail-if-warnings"]
        root = source.parent
        if reader == "docx":
            root = Path(folder)
            args.append("--extract-media=assets")
        document = json.loads(subprocess.check_output(args, cwd=folder))
        count = 0
        for image in images(document["blocks"]):
            _, caption, (url, title) = image["c"]
            uri = image_uri(url, root)
            alt = "".join(word.get("c", "") if word["t"] == "Str" else " " for word in caption)
            count += 1
            label = html.escape(alt.strip() or title or f"图 {count}", quote=True)
            tag = f'<img alt="{label}" src="{uri}">'
            image.update(t="RawInline", c=["markdown", tag])
        body = subprocess.check_output(
            ["pandoc", "--from=json", "--to=markdown-raw_html", "--wrap=none"],
            input=json.dumps(document).encode(), cwd=folder,
        )
        if body.count(b'src="data:image/') != count:
            raise ValueError("Image count changed during Markdown conversion")
        return body, count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".md":
        parser.error("Output must be a new .md file")
    result, count = convert(args.source)
    with args.output.open("xb") as output:
        output.write(result)
    print(f"{count} embedded images, {len(result)} bytes")
