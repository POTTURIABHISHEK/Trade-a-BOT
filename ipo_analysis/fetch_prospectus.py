"""
fetch_prospectus.py

WHAT IT DOES : Saves one IPO prospectus, from a link the owner gives or from a file the owner already saved.
WHY NEEDED   : The analysis needs the company's own document, kept unchanged with where and when it came from.
CHANGE IT    : when an official website moves, or the owner approves another official source.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT, tested with made-up replies. No real website has been contacted by these tests.

Only HTTPS links on SEBI, NSE and BSE are opened, also after a redirect. It sends no personal details, cookies or
keys. It does not search or collect from websites. If a website refuses, save the file by hand and give the file.
"""
import hashlib
import io
import json
import re
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

ALLOWED_SITES = ("sebi.gov.in", "nseindia.com", "bseindia.com")
LARGEST_BYTES = 80 * 1024 * 1024
WAIT_SECONDS = 90


class ProspectusError(Exception):
    pass


def check_link(link: str) -> str:
    parts = urlsplit(link.strip())
    host = (parts.hostname or "").lower()
    if parts.scheme != "https":
        raise ProspectusError("the link must start with https://")
    if parts.username or parts.password or parts.port not in (None, 443) or "\\" in link:
        raise ProspectusError("this link has an unusual form and is not opened")
    if not any(host == site or host.endswith("." + site) for site in ALLOWED_SITES):
        raise ProspectusError(f"only links on {', '.join(ALLOWED_SITES)} are opened, not '{host}'")
    return link.strip()


class _CheckedRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_link):
        check_link(new_link)
        return super().redirect_request(request, fp, code, message, headers, new_link)


def _open(link: str):
    request = urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0 (private research tool)",
                                                    "Accept": "application/pdf,application/zip,*/*"})
    return urllib.request.build_opener(_CheckedRedirects).open(request, timeout=WAIT_SECONDS)


def _read_limited(stream) -> bytes:
    body = stream.read(LARGEST_BYTES + 1)
    if len(body) > LARGEST_BYTES:
        raise ProspectusError("the file is larger than 80 MB; it was not saved")
    return body


def pdf_from(body: bytes) -> bytes:
    """The PDF itself, or the one PDF inside a zip file. Nothing from a zip is written under its own name."""
    if body[:5] == b"%PDF-":
        return body
    if body[:2] == b"PK":
        try:
            with zipfile.ZipFile(io.BytesIO(body)) as archive:
                inside = [i for i in archive.infolist() if i.filename.lower().endswith(".pdf")]
                if len(inside) != 1:
                    raise ProspectusError(f"the zip holds {len(inside)} PDF files; save the right one by hand")
                with archive.open(inside[0]) as handle:
                    body = _read_limited(handle)
        except (zipfile.BadZipFile, RuntimeError, NotImplementedError):
            raise ProspectusError("the zip file could not be opened") from None
        if body[:5] == b"%PDF-":
            return body
    raise ProspectusError("this is not a PDF (a web page link, or the website refused). Save the file by hand")


def folder_name(company: str) -> str:
    name = re.sub(r"[^a-z0-9]+", "_", company.lower()).strip("_")[:60]
    if not name:
        raise ProspectusError("give the company's name")
    return name


def save(folder: Path, body: bytes, came_from: str, now=None) -> Path:
    """Saves into `folder`; an earlier, different prospectus is never overwritten."""
    target = folder / "prospectus.pdf"
    digest = hashlib.sha256(body).hexdigest()
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() != digest:
        raise ProspectusError(f"a different prospectus is already saved in {folder}; use another name")
    folder.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    (folder / "source.json").write_text(json.dumps(
        {"came_from": came_from, "saved_at": (now or datetime.now().astimezone()).isoformat(timespec="seconds"),
         "sha256": digest, "bytes": len(body)}, indent=2), encoding="utf-8")
    return target


def from_link(folder: Path, link: str, open_link=_open) -> Path:
    link = check_link(link)
    try:
        with open_link(link) as reply:
            body = _read_limited(reply)
    except ProspectusError:
        raise
    except Exception as problem:                                  # network and website errors, said plainly
        raise ProspectusError(f"download failed ({type(problem).__name__}). Save the file by hand") from None
    return save(folder, pdf_from(body), link)


def from_file(folder: Path, path: Path) -> Path:
    if not path.is_file():
        raise ProspectusError(f"no such file: {path}")
    if path.stat().st_size > LARGEST_BYTES:
        raise ProspectusError("the file is larger than 80 MB")
    return save(folder, pdf_from(path.read_bytes()), f"file saved by hand: {path.name}")
