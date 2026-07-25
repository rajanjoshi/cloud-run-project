"""GCS tools for BRD Generator agent."""

import io
import logging
import os
import re
from datetime import datetime, timezone

from docx import Document
from docx.shared import Pt
from google.cloud import storage

logger = logging.getLogger(__name__)


def getenv_env(name: str, default: str | None = None) -> str | None:
    return (
        os.environ.get(name)
        or os.environ.get(name.upper())
        or os.environ.get(name.lower())
        or default
    )


def _resolve_bucket_name() -> str:
    bucket_name = getenv_env("BRD_BUCKET") or getenv_env("GOOGLE_CLOUD_STORAGE_BUCKET")
    if not bucket_name:
        raise ValueError(
            "Missing bucket configuration. Set BRD_BUCKET or GOOGLE_CLOUD_STORAGE_BUCKET."
        )
    return bucket_name


def _resolve_project_id() -> str:
    project_id = getenv_env("GOOGLE_CLOUD_PROJECT") or getenv_env("PROJECT_ID")
    if not project_id:
        raise ValueError("Missing project configuration. Set GOOGLE_CLOUD_PROJECT or PROJECT_ID.")
    return project_id


def _normalize_docx_file_name(file_name: str | None, timestamp: str) -> str:
    if not file_name:
        return f"brd_{timestamp}.docx"

    clean_name = file_name.strip()
    if clean_name.lower().endswith(".md"):
        return f"{clean_name[:-3]}.docx"
    if clean_name.lower().endswith(".docx"):
        return clean_name
    return f"{clean_name}.docx"


def _build_docx_bytes_from_text(brd_content: str) -> bytes:
    doc = Document()

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(11)

    inline_token_pattern = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")
    ordered_list_pattern = re.compile(r"^\d+\.\s+")
    table_separator_pattern = re.compile(r"^\s*\|?(\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$")

    def add_formatted_runs(paragraph, text: str) -> None:
        cursor = 0
        for match in inline_token_pattern.finditer(text):
            if match.start() > cursor:
                paragraph.add_run(text[cursor:match.start()])

            token = match.group(0)
            if token.startswith("**") and token.endswith("**"):
                run = paragraph.add_run(token[2:-2])
                run.bold = True
            elif token.startswith("*") and token.endswith("*"):
                run = paragraph.add_run(token[1:-1])
                run.italic = True
            elif token.startswith("`") and token.endswith("`"):
                run = paragraph.add_run(token[1:-1])
                run.font.name = "Consolas"

            cursor = match.end()

        if cursor < len(text):
            paragraph.add_run(text[cursor:])

    lines = brd_content.splitlines()
    index = 0
    while index < len(lines):
        raw_line = lines[index]
        line = raw_line.strip()

        if not line:
            index += 1
            continue

        if "|" in line and line.startswith("|") and index + 1 < len(lines):
            separator = lines[index + 1].strip()
            if table_separator_pattern.match(separator):
                header_cells = [cell.strip() for cell in line.strip("|").split("|")]
                table_rows = []
                row_index = index + 2
                while row_index < len(lines):
                    row_line = lines[row_index].strip()
                    if not row_line or not row_line.startswith("|"):
                        break
                    table_rows.append([cell.strip() for cell in row_line.strip("|").split("|")])
                    row_index += 1

                table = doc.add_table(rows=1, cols=len(header_cells))
                table.style = "Table Grid"
                for col, header in enumerate(header_cells):
                    add_formatted_runs(table.rows[0].cells[col].paragraphs[0], header)

                for row_data in table_rows:
                    row_cells = table.add_row().cells
                    for col in range(len(header_cells)):
                        value = row_data[col] if col < len(row_data) else ""
                        add_formatted_runs(row_cells[col].paragraphs[0], value)

                index = row_index
                continue

        if line.startswith("### "):
            paragraph = doc.add_heading(level=3)
            add_formatted_runs(paragraph, line[4:])
        elif line.startswith("## "):
            paragraph = doc.add_heading(level=2)
            add_formatted_runs(paragraph, line[3:])
        elif line.startswith("# "):
            paragraph = doc.add_heading(level=1)
            add_formatted_runs(paragraph, line[2:])
        elif line.startswith("- ") or line.startswith("* "):
            paragraph = doc.add_paragraph(style="List Bullet")
            add_formatted_runs(paragraph, line[2:].strip())
        elif ordered_list_pattern.match(line):
            text = ordered_list_pattern.sub("", line, count=1).strip()
            paragraph = doc.add_paragraph(style="List Number")
            add_formatted_runs(paragraph, text)
        else:
            paragraph = doc.add_paragraph()
            add_formatted_runs(paragraph, line)

        index += 1

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def upload_brd_to_gcs(brd_markdown: str, file_name: str | None = None) -> dict:
    """
    Convert BRD content to DOCX and upload it to GCS in the brd/ folder.

    Args:
        brd_markdown: BRD content generated by the agent.
        file_name: Optional file name (without path). Defaults to a timestamped name.

    Returns:
        Dict with upload metadata.
    """
    if not brd_markdown or not brd_markdown.strip():
        raise ValueError("BRD markdown is empty. Provide generated BRD content.")

    bucket_name = _resolve_bucket_name()
    project_id = _resolve_project_id()
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    safe_file_name = _normalize_docx_file_name(file_name, timestamp)
    blob_path = f"brd/{safe_file_name}"
    docx_bytes = _build_docx_bytes_from_text(brd_markdown)

    logger.info("Uploading BRD to gs://%s/%s", bucket_name, blob_path)
    client = storage.Client(project=project_id)
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_path)
    blob.upload_from_string(
        docx_bytes,
        content_type=(
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ),
    )

    return {
        "status": "SUCCESS",
        "bucket": bucket_name,
        "path": blob_path,
        "gcs_uri": f"gs://{bucket_name}/{blob_path}",
        "console_url": f"https://storage.cloud.google.com/{bucket_name}/{blob_path}?authuser=2",
        "link": f"https://storage.cloud.google.com/{bucket_name}/{blob_path}?authuser=2",
    }
