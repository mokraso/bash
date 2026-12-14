#!/usr/bin/env python3
"""Convert an .xlsx file into a Markdown file.

Usage:
    # table mode (default): every sheet (or one sheet) as a Markdown table
    python3 xlsx_to_md.py <file.xlsx> [--sheet NAME] [--output-dir output]

    # flatten mode: chosen columns of one sheet as headings + code blocks
    python3 xlsx_to_md.py <file.xlsx> --mode flatten --sheet NAME \\
        --columns A B F [--lang sql] [--header-row 1] [--output-dir output]

table output:
    # <file name>
    ## <sheet name>
    | ... |

flatten output:
    # <sheet name>
    ## <value of the first column>
    ### <header of each other column>
    ```
    cell value
    ```

Any parameter left out is asked for interactively (press Enter for the default).

Output is written to <output-dir>/xlsx2md_<timestamp>.md
"""

import argparse
import datetime
import os
import re
import sys

try:
    from openpyxl import load_workbook
    from openpyxl.utils import column_index_from_string, get_column_letter
except ImportError:
    sys.exit(
        "Missing dependency 'openpyxl'. Install it first, e.g.:\n"
        "    pip install openpyxl\n"
        "(use a virtualenv, pipx, or --break-system-packages if your "
        "system Python is externally managed)"
    )


def get_sheet(workbook, sheet_name):
    if sheet_name not in workbook.sheetnames:
        sys.exit(
            f"Sheet not found: {sheet_name}\n"
            f"Available sheets: {', '.join(workbook.sheetnames)}"
        )
    return workbook[sheet_name]


# ---------------------------------------------------------------- table mode

def cell_to_str(value):
    if value is None:
        return ""
    text = str(value)
    # Escape characters that would break the Markdown table syntax.
    text = text.replace("\\", "\\\\").replace("|", "\\|")
    text = text.replace("\r\n", "<br>").replace("\n", "<br>").replace("\r", "<br>")
    return text.strip()


def sheet_to_markdown(sheet):
    rows = list(sheet.iter_rows(values_only=True))
    # Drop fully empty trailing rows/columns noise.
    rows = [row for row in rows if any(v is not None for v in row)]

    if not rows:
        return "_Sheet is empty._\n"

    header = [cell_to_str(v) for v in rows[0]]
    data_rows = rows[1:]

    lines = []
    lines.append("| " + " | ".join(header) + " |")
    lines.append("| " + " | ".join(["---"] * len(header)) + " |")
    for row in data_rows:
        cells = [cell_to_str(v) for v in row]
        # Pad/truncate to header width so the table stays well-formed.
        if len(cells) < len(header):
            cells += [""] * (len(header) - len(cells))
        elif len(cells) > len(header):
            cells = cells[: len(header)]
        lines.append("| " + " | ".join(cells) + " |")

    return "\n".join(lines) + "\n"


def build_table(workbook, xlsx_path, sheet_name=None):
    if sheet_name:
        get_sheet(workbook, sheet_name)
        names = [sheet_name]
    else:
        names = workbook.sheetnames

    parts = [f"# {os.path.basename(xlsx_path)}\n"]
    for name in names:
        parts.append(f"## {name}\n")
        parts.append(sheet_to_markdown(workbook[name]))
        parts.append("")
    return "\n".join(parts)


# -------------------------------------------------------------- flatten mode

def clean_text(value):
    """Cell value as raw text (no table escaping), with normalized newlines."""
    if value is None:
        return ""
    text = str(value).replace("_x000D_", "")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text.strip("\n").rstrip()


def one_line(text):
    return " ".join(text.split())


def merged_anchors(sheet):
    """Map every cell inside a merged range to the range's top-left cell."""
    anchors = {}
    for rng in sheet.merged_cells.ranges:
        for row in range(rng.min_row, rng.max_row + 1):
            for col in range(rng.min_col, rng.max_col + 1):
                anchors[(row, col)] = (rng.min_row, rng.min_col)
    return anchors


def read_groups(sheet, cols, header_row):
    """Group rows into entries.

    A new entry starts when the first column has a new value. Rows below it
    where the first column is empty (or merged) belong to the same entry.
    """
    anchors = merged_anchors(sheet)
    groups = []
    current_key = None

    for row in range(header_row + 1, sheet.max_row + 1):
        key = anchors.get((row, cols[0]), (row, cols[0]))
        title = clean_text(sheet.cell(*key).value)

        if title and key != current_key:
            current_key = key
            groups.append({"title": title, "cells": [{} for _ in cols[1:]]})

        if not groups:
            continue

        for i, col in enumerate(cols[1:]):
            pos = anchors.get((row, col), (row, col))
            text = clean_text(sheet.cell(*pos).value)
            if text:
                # Keyed by position so a merged cell is only added once.
                groups[-1]["cells"][i][pos] = text

    return groups


def code_block(text, lang):
    """Fence the text, even if it already contains ``` itself."""
    longest = max((len(m) for m in re.findall(r"`{3,}", text)), default=2)
    fence = "`" * (longest + 1)
    return f"{fence}{lang}\n{text}\n{fence}"


def build_flatten(workbook, sheet_name, columns, lang="", header_row=1):
    sheet = get_sheet(workbook, sheet_name)
    cols = [column_index_from_string(c.upper()) for c in columns]

    headers = [
        one_line(clean_text(sheet.cell(header_row, col).value))
        or f"Column {letter.upper()}"
        for col, letter in zip(cols[1:], columns[1:])
    ]

    parts = [f"# {one_line(sheet_name)}"]
    for group in read_groups(sheet, cols, header_row):
        parts.append(f"## {one_line(group['title'])}")
        for header, cells in zip(headers, group["cells"]):
            if not cells:  # skip empty values
                continue
            parts.append(f"### {header}")
            parts.append(code_block("\n".join(cells.values()), lang))
    return "\n\n".join(parts) + "\n"


# ------------------------------------------------------- interactive prompts

def ask(question, default=None, parse=None, default_label=None):
    """Ask until the answer is valid. An empty answer returns the default.

    parse(text) returns the final value, or raises ValueError with a message.
    """
    hint = "" if default is None else f" (mặc định: {default_label or default})"
    while True:
        try:
            answer = input(f"{question}{hint}: ").strip()
        except EOFError:  # no keyboard input available (cron, CI, ...)
            if default is None:
                sys.exit(f"\nMissing value: {question}")
            answer = ""
        except KeyboardInterrupt:
            sys.exit("\nCancelled.")

        if not answer:
            if default is None:
                print("  Bắt buộc phải nhập.")
                continue
            answer = str(default)
        try:
            return parse(answer) if parse else answer
        except ValueError as exc:
            print(f"  {exc}")


def parse_path(text):
    # Drag and drop into a terminal often adds quotes around the path.
    path = os.path.expanduser(text.strip().strip("'\""))
    if not os.path.isfile(path):
        raise ValueError(f"Không tìm thấy file: {path}")
    return path


def parse_mode(text):
    modes = {"1": "table", "2": "flatten", "table": "table", "flatten": "flatten"}
    if text.lower() not in modes:
        raise ValueError("Nhập 1 (table) hoặc 2 (flatten).")
    return modes[text.lower()]


def parse_header_row(text):
    if not text.isdigit() or int(text) < 1:
        raise ValueError("Nhập số nguyên từ 1 trở lên.")
    return int(text)


def check_columns(letters):
    if len(letters) < 2:
        raise ValueError("Cần ít nhất 2 cột.")
    for letter in letters:
        column_index_from_string(letter.upper())  # ValueError if invalid
    return letters


def parse_columns(text):
    return check_columns([c for c in re.split(r"[\s,;]+", text) if c])


def ask_sheet(workbook, required):
    names = workbook.sheetnames
    print("\nCác sheet trong file:")
    for number, name in enumerate(names, 1):
        print(f"  {number}. {name}")

    def parse(text):
        if text in names:
            return text
        if text.isdigit() and 1 <= int(text) <= len(names):
            return names[int(text) - 1]
        raise ValueError("Không có sheet này, nhập lại số hoặc tên sheet.")

    if required:
        return ask("Chọn sheet (số hoặc tên)", parse=parse)
    return ask("Chọn sheet (số hoặc tên)", default="", default_label="tất cả",
               parse=lambda text: parse(text) if text else "")


def ask_columns(sheet, header_row):
    print(f"\nCác cột (tiêu đề ở dòng {header_row}):")
    for col in range(1, sheet.max_column + 1):
        header = one_line(clean_text(sheet.cell(header_row, col).value))
        print(f"  {get_column_letter(col)}: {header[:60]}")
    return ask("Nhập từ 2 cột, cột đầu là heading 2 (vd: A B F)",
               parse=parse_columns)


# ----------------------------------------------------------------------- CLI

def write_output(content, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(output_dir, f"xlsx2md_{timestamp}.md")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Convert xlsx sheets to a Markdown file.")
    parser.add_argument("xlsx_path", nargs="?", help="Path to the .xlsx file")
    parser.add_argument("--mode", choices=["table", "flatten"],
                        help="Output style (default: table)")
    parser.add_argument("--sheet",
                        help="Sheet name (required for flatten; table mode: all sheets if empty)")
    parser.add_argument("--columns", nargs="*",
                        help="flatten: 2+ column letters, e.g. A B F (first one is heading 2)")
    parser.add_argument("--lang", help="flatten: code block language, e.g. sql")
    parser.add_argument("--header-row", type=int,
                        help="flatten: row number of the column headers (default: 1)")
    parser.add_argument("--output-dir",
                        help="Directory to write the Markdown file into (default: ./output)")
    args = parser.parse_args()

    # Values given on the command line are checked first, then we ask for the rest.
    if args.xlsx_path and not os.path.isfile(args.xlsx_path):
        sys.exit(f"File not found: {args.xlsx_path}")
    if args.header_row is not None and args.header_row < 1:
        parser.error("--header-row must be 1 or greater")

    xlsx_path = args.xlsx_path or ask("Đường dẫn file Excel (.xlsx)", parse=parse_path)
    try:
        workbook = load_workbook(xlsx_path, data_only=True)
    except Exception as exc:
        sys.exit(f"Cannot open {xlsx_path}: {exc}")

    mode = args.mode or ask("Chế độ: 1 = table, 2 = flatten", default="table",
                            parse=parse_mode)
    if args.columns is not None and mode != "flatten":
        parser.error("--columns only works with --mode flatten")

    sheet_name = args.sheet
    if sheet_name:
        get_sheet(workbook, sheet_name)
    elif sheet_name is None or mode == "flatten":
        sheet_name = ask_sheet(workbook, required=mode == "flatten")

    if mode == "flatten":
        header_row = args.header_row or ask(
            "Tiêu đề cột nằm ở dòng số mấy", default=1, parse=parse_header_row)

        columns = args.columns
        if columns:
            try:
                columns = check_columns(columns)
            except ValueError as exc:
                print(f"  --columns: {exc}")
                columns = None
        columns = columns or ask_columns(workbook[sheet_name], header_row)

        lang = args.lang
        if lang is None:
            lang = ask("Ngôn ngữ code block (vd: sql)", default="",
                       default_label="để trống")

    output_dir = args.output_dir or ask("Thư mục lưu kết quả", default="output")

    if mode == "flatten":
        content = build_flatten(workbook, sheet_name, columns, lang, header_row)
    else:
        content = build_table(workbook, xlsx_path, sheet_name)

    print(f"Wrote: {write_output(content, output_dir)}")


if __name__ == "__main__":
    main()
