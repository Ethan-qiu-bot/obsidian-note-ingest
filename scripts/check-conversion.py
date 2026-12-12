"""Verify the single-file converter using generated image fixtures."""

from base64 import b64decode, b64encode
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote
import re
import sys
import subprocess

PNG = b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO9FJ1sAAAAASUVORK5CYII="
)
TITLE = "笔记入库验收"
SKILL = Path(__file__).resolve().parents[1] / "skills/obsidian-note-ingest/SKILL.md"


def check_conversion(source, input_format, expected_images, output):
    output.mkdir()
    note = output / "笔记.md"
    converter = SKILL.parent / "scripts/convert.py"
    subprocess.run([sys.executable, str(converter), str(source), str(note)], check=True)
    if list(output.iterdir()) != [note]:
        raise ValueError("Unexpected sidecar file")
    text = note.read_text(encoding="utf-8")
    if TITLE not in text:
        raise ValueError("Missing heading")
    images = re.findall(r'src="data:image/png;base64,([^"]+)"', text)
    if len(images) != expected_images or any(b64decode(data, validate=True) != PNG for data in images):
        raise ValueError(f"{input_format}: embedded images differ from the source")
    print(f"{input_format}: standalone Markdown verified")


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
