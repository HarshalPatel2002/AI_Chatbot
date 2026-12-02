import base64
import html
import io
import mimetypes
import re

from ui.config.constants import ROUTE_TOKENS, STAGES

def format_size(num_bytes):
    if num_bytes < 1024 * 1024:
        return f"{max(num_bytes / 1024, 0.1):.1f} KB"
    return f"{num_bytes / (1024 * 1024):.1f} MB"

def file_ext(name):
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""

def to_data_uri(data, mime):
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"

def decode_data_uri(src):
    if not isinstance(src, str):
        return None, None
    match = re.match(r"data:([\w/+.\-]+);base64,(.+)", src, re.DOTALL)
    if not match:
        return None, None
    try:
        return base64.b64decode(re.sub(r"\s+", "", match.group(2))), match.group(1)
    except Exception:
        return None, None

def extract_pdf(data):
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted and int(reader.decrypt("")) == 0:
        raise ValueError("the PDF is password-protected")
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(f"--- Page {number} ---\n{text}")
    return "\n\n".join(pages)

def extract_docx(data):
    from docx import Document

    document = Document(io.BytesIO(data))
    return "\n".join(p.text.strip() for p in document.paragraphs if p.text.strip())

def extract_text(ext, data):
    if ext == "pdf":
        return extract_pdf(data)
    if ext == "docx":
        return extract_docx(data)
    return data.decode("utf-8-sig", errors="replace")

def parse_submission(value):
    if isinstance(value, str):
        return value.strip(), []
    text = getattr(value, "text", None)
    files = getattr(value, "files", None)
    if isinstance(value, dict):
        text = value.get("text") if text is None else text
        files = value.get("files") if files is None else files
    return (text or "").strip(), list(files or [])

def clean_title(text):
    title = re.sub(r"[*_`$\[\]#>]", "", text.replace("\n", " ")).strip()
    return (title[:22] + "...") if len(title) > 22 else (title or "New Chat")

def normalize_generated_file(obj):
    if not isinstance(obj, dict):
        return None
    name = obj.get("name") or obj.get("file_name") or "generated-file"
    raw = obj.get("data") or obj.get("bytes")
    if raw is None:
        return None
    if isinstance(raw, (bytes, bytearray)):
        data = bytes(raw)
    elif isinstance(raw, str):
        decoded, _ = decode_data_uri(raw)
        data = decoded if decoded is not None else raw.encode("utf-8")
    else:
        return None
    mime = obj.get("mime") or mimetypes.guess_type(name)[0] or "application/octet-stream"
    return {"name": name, "mime": mime, "bytes": data}

def extract_generated_files(message):
    raw = message.additional_kwargs.get("generated_file") or message.additional_kwargs.get("generated_files")
    if raw is None:
        return []
    items = raw if isinstance(raw, (list, tuple)) else [raw]
    return [f for item in items if (f := normalize_generated_file(item))]

def is_router_token(text):
    return isinstance(text, str) and text.strip().lower() in ROUTE_TOKENS

def content_to_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(p if isinstance(p, str) else p.get("text", "") for p in content if isinstance(p, (str, dict)))
    return ""

def extract_image_src(message):
    data_uri = message.additional_kwargs.get("data_uri")
    if data_uri:
        return data_uri
    content = message.content
    if isinstance(content, str) and content.startswith("![Generated Image]"):
        match = re.match(r"!\[[^\]]*\]\(([^)\s]+)\)", content)
        if match:
            return match.group(1)
    return None

def stage_html(key):
    css_class, label = STAGES[key]
    return f'<div class="stage-pill {css_class}"><span class="stage-dot"></span><span>{html.escape(label)}</span></div>'
