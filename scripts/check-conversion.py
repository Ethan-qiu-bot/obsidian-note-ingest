"""Verify the documented conversion commands using generated image fixtures."""

from base64 import b64decode, b64encode
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote
import json
import re
import shlex
import subprocess

PNG = b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO9FJ1sAAAAASUVORK5CYII="
)
TITLE = "笔记入库验收"
SKILL = Path(__file__).resolve().parents[1] / "skills/obsidian-note-ingest/SKILL.md"


def pandoc_args(source, input_format):
    blocks = re.findall(r"```sh\n(pandoc [\s\S]*?)\n```", SKILL.read_text(encoding="utf-8"))
    command = next(shlex.split(block.replace("\\\n", " ")) for block in blocks
                   if f"--from={input_format}" in block)
    return [
        arg.replace("$source_file", str(source)).replace("$source_dir", str(source.parent))
        for arg in command
    ]


def nodes(value, kind):
    if isinstance(value, dict):
        if value.get("t") == kind:
            yield value["c"]
        for child in value.values():
            yield from nodes(child, kind)
    elif isinstance(value, list):
        for child in value:
            yield from nodes(child, kind)


def check_conversion(source, input_format, expected_images, output):
    output.mkdir()
    subprocess.run(pandoc_args(source, input_format), cwd=output, check=True)
    ast = json.loads(subprocess.check_output(
        ["pandoc", "--from=markdown", "--to=json", "note.md"], cwd=output,
    ))
    headings = list(nodes(ast, "Header"))
    if len(headings) != 1 or headings[0][2] != [{"t": "Str", "c": TITLE}]:
        raise ValueError(f"{input_format}: converted heading is missing or changed")

    image_links = [node[2][0] for node in nodes(ast, "Image")]
    if len(image_links) != expected_images:
        raise ValueError(f"{input_format}: expected {expected_images} images, found {image_links}")
    for link in image_links:
        target = output / unquote(link)
        if not target.is_file() or target.read_bytes() != PNG:
            raise ValueError(f"{input_format}: invalid image link {link}")
    print(f"{input_format}: heading and {expected_images} local image links verified")


def main():
    with TemporaryDirectory(prefix="obsidian-note-ingest-") as folder:
        work = Path(folder)
        source = work / "原始 导出"
        source.mkdir()
        image = source / "图片 附件" / "图 1.png"
        image.parent.mkdir()
        image.write_bytes(PNG)
        relative_image = quote(image.relative_to(source).as_posix())

        html = source / "课程 笔记.html"
        embedded = b64encode(PNG).decode("ascii")
        html.write_text(
            f'<h1>{TITLE}</h1><figure><img src="{relative_image}" alt="本地图片"></figure>'
            f'<figure><img src="data:image/png;base64,{embedded}" alt="内嵌图片"></figure>',
            encoding="utf-8",
        )
        docx = source / "课程 笔记.docx"
        subprocess.run(
            ["pandoc", "--from=markdown", "--output", str(docx)],
            input=f"# {TITLE}\n\n![内嵌图片]({relative_image})\n",
            text=True, encoding="utf-8", cwd=source, check=True,
        )
        check_conversion(docx, "docx", 1, work / "docx")
        check_conversion(html, "html", 2, work / "html")


if __name__ == "__main__":
    main()
