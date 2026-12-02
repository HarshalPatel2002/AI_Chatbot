import mimetypes
from ui.config.constants import DOC_EXTS, IMAGE_EXTS, MAX_CHARS_PER_FILE, MAX_TOTAL_DOC_CHARS
from ui.utils.helpers import file_ext, extract_text, to_data_uri

def process_uploads(files):
    attachments, doc_blocks, image_uris, warnings = [], [], [], []
    budget = MAX_TOTAL_DOC_CHARS

    for upload in files:
        name = upload.name
        ext = file_ext(name)
        data = upload.getvalue()
        size = len(data)

        if ext in IMAGE_EXTS:
            mime = upload.type if (upload.type or "").startswith("image/") else None
            mime = mime or mimetypes.guess_type(name)[0] or f"image/{'jpeg' if ext == 'jpg' else ext}"
            uri = to_data_uri(data, mime)
            image_uris.append(uri)
            attachments.append(
                {"name": name, "ext": ext, "size": size, "kind": "image", "mime": mime, "bytes": data, "data_uri": uri}
            )
            continue

        if ext in DOC_EXTS:
            try:
                text = extract_text(ext, data).strip()
                if not text:
                    text = "(No extractable text was found in this file.)"
                    warnings.append(f"No readable text found in {name}.")
            except Exception as exc:
                text = f"(Text could not be extracted from this file: {exc})"
                warnings.append(f"Couldn't read {name}: {exc}")

            limit = min(MAX_CHARS_PER_FILE, max(budget, 0))
            if len(text) > limit:
                text = text[:limit].rstrip() + "\n...[truncated]"
                warnings.append(f"{name} was truncated to fit the context limit.")
            budget -= len(text)

            doc_blocks.append(f"[Attached File: {name}]\n{text}")
            attachments.append({"name": name, "ext": ext, "size": size, "kind": "doc", "mime": upload.type or ""})
            continue

        warnings.append(f"Skipped unsupported file: {name}")

    return attachments, doc_blocks, image_uris, warnings

def build_message_parts(prompt_text, doc_blocks, image_uris, attachments):
    full_text = prompt_text
    if doc_blocks:
        full_text += "\n\n" + "\n\n".join(doc_blocks)

    kwargs = {"attachments": [{"name": a["name"], "type": a["ext"], "size": a["size"]} for a in attachments]}
    if image_uris:
        kwargs["image_data_uris"] = image_uris
    return full_text, kwargs
