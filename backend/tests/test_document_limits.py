"""Resource boundaries for roster and contact previews."""
import asyncio
import io
import zipfile
from concurrent.futures import ThreadPoolExecutor
from threading import Event

import openpyxl
import pymupdf
import pytest

from app.services import document_worker, file_import
from tests.test_api import auth, register


def workbook(column):
    book = openpyxl.Workbook()
    book.active.append(["Name", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    book.active.append(["Jane Doe", "09.00-17.00"])
    book.active.cell(row=3, column=column, value="Notes")
    data = io.BytesIO()
    book.save(data)
    return data.getvalue()


def test_wide_sheets_are_refused_and_normal_workbooks_still_import(client):
    headers = auth(register(client))

    def upload(column):
        return client.post("/api/imports", headers=headers, data={"week_start": "2026-03-02"},
                           files={"file": ("roster.xlsx", workbook(column))})

    assert upload(8).status_code == 201
    assert upload(1025).status_code == 400


def test_missing_dimensions_cannot_hide_a_wide_row():
    import re
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(workbook(300))) as src, zipfile.ZipFile(output, "w") as dst:
        for name in src.namelist():
            contents = src.read(name)
            if name == "xl/worksheets/sheet1.xml":
                contents = re.sub(b"<dimension [^>]+/>", b"", contents)
            dst.writestr(name, contents)
    with pytest.raises(file_import.UnsupportedFile, match="columns"):
        file_import._read_spreadsheet(output.getvalue(), 2026)


@pytest.mark.parametrize("count,side", [(1, 2000), (8, 1500)])
def test_pdf_area_is_checked_before_rendering(monkeypatch, count, side):
    with pymupdf.open() as pdf:
        for _ in range(count):
            pdf.new_page(width=side, height=side)
        data = pdf.tobytes()
    monkeypatch.setattr(pymupdf.Page, "get_pixmap", lambda *a, **k: pytest.fail("rendered"))
    with pytest.raises(file_import.UnsupportedFile):
        file_import._pdf_to_images(data)


def test_normal_pdf_can_be_rendered_in_the_worker():
    with pymupdf.open() as pdf:
        pdf.new_page()
        pages = asyncio.run(document_worker.parse_document("pdf", pdf.tobytes(), "one.pdf"))
    assert len(pages) == 1
    assert pages[0].startswith(b"\x89PNG")


def test_worker_timeout_is_a_clean_import_refusal(monkeypatch):
    monkeypatch.setattr(document_worker, "MAX_SECONDS", 0)
    with pytest.raises(file_import.UnsupportedFile, match="too long"):
        asyncio.run(document_worker.parse_document("csv", b"Name,Mon", "one.csv", 2026))


def test_contact_sheets_share_the_roster_limits(client):
    headers = auth(register(client))
    result = client.post("/api/employees/contacts/preview", headers=headers,
                         files={"file": ("staff.xlsm", workbook(1025))})
    assert result.status_code == 400
    assert "dimensions" in result.json()["detail"]


def test_a_busy_parser_does_not_block_another_shop(client, monkeypatch):
    first = auth(register(client))
    second = auth(register(client, "other@example.com"))
    entered, release = Event(), Event()

    def wait_for_other_shop(*args):
        entered.set()
        assert release.wait(5)
        raise file_import.UnsupportedFile("File rejected")

    monkeypatch.setattr(document_worker, "_run", wait_for_other_shop)
    with ThreadPoolExecutor() as pool:
        upload = pool.submit(client.post, "/api/imports", headers=first,
                             files={"file": ("roster.xlsx", b"data")})
        try:
            assert entered.wait(5)
            assert client.get("/api/health").status_code == 200
            assert client.get("/api/employees", headers=second).status_code == 200
        finally:
            release.set()
        assert upload.result().status_code == 400
