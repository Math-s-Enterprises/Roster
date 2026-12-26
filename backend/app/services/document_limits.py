"""Shared limits for staff contacts and roster uploads."""
import io
import zipfile
from contextlib import closing

MAX_SHEETS = 104
MAX_ROWS = 10000
MAX_COLUMNS = 256
MAX_CELLS = 500000
MAX_TEXT = 4 * 1024 * 1024
MAX_EXPANDED_BYTES = 64 * 1024 * 1024


class UnsupportedFile(ValueError):
    """The document cannot be read safely."""


class RowBudget:
    def __init__(self, rows=MAX_ROWS):
        self.rows = rows
        self.cells = MAX_CELLS
        self.text = MAX_TEXT

    def collect(self, source):
        rows = []
        for row in source:
            self.rows -= 1
            self.cells -= len(row)
            if self.rows < 0 or self.cells < 0 or len(row) > MAX_COLUMNS:
                raise UnsupportedFile("Too many rows, columns or cells. Split the spreadsheet.")
            for value in row:
                if isinstance(value, str):
                    self.text -= len(value)
                    if len(value) > 8192 or self.text < 0:
                        raise UnsupportedFile("Too much spreadsheet text. Split the file.")
            rows.append(list(row))
        return rows


def workbook_sheets(data, max_rows=MAX_ROWS):
    import openpyxl

    # Shared strings and styles are loaded even in read-only mode.
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        if len(entries) > 2048 or sum(e.file_size for e in entries) > MAX_EXPANDED_BYTES:
            raise UnsupportedFile("The expanded workbook is too large. Split the file.")

    budget = RowBudget(max_rows)
    with closing(openpyxl.load_workbook(io.BytesIO(data), data_only=True,
                                        read_only=True, keep_links=False)) as book:
        if len(book.sheetnames) > MAX_SHEETS:
            raise UnsupportedFile(f"Upload at most {MAX_SHEETS} sheets at once.")
        for sheet in book.worksheets:
            height, width = sheet.max_row or 0, sheet.max_column or 0
            if height > budget.rows or width > MAX_COLUMNS or height * width > budget.cells:
                raise UnsupportedFile("Spreadsheet dimensions exceed the import limits. "
                                      "Remove unused rows and columns or split the file.")
            # A missing or understated dimension must not hide cells from the
            # budget. Stream real rows, including gaps, after the cheap check.
            sheet.reset_dimensions()
            yield sheet.title, budget.collect(sheet.iter_rows(values_only=True))
