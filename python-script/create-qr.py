#!/usr/bin/env python3

from pathlib import Path
from urllib.parse import urlparse
import re
import qrcode


SVG_SIZE = 186
VIEWBOX_SIZE = 232
QUIET_ZONE = 4  # Khoảng trắng quanh QR, tính theo module


def normalize_content(text: str) -> str:
    """Tự thêm https:// nếu nội dung trông giống URL nhưng thiếu scheme."""
    text = text.strip()

    if not text:
        raise ValueError("Nội dung không được để trống.")

    # Có scheme hợp lệ thì giữ nguyên.
    parsed = urlparse(text)
    if parsed.scheme and parsed.netloc:
        return text

    # Nhận diện domain, localhost hoặc địa chỉ IP có thể kèm path/query.
    looks_like_url = (
        text.startswith("www.")
        or re.match(r"^[\w-]+(\.[\w-]+)+([/:?#].*)?$", text)
        or re.match(r"^localhost([/:?#].*)?$", text)
        or re.match(r"^\d{1,3}(\.\d{1,3}){3}([/:?#].*)?$", text)
    )

    if looks_like_url:
        return f"https://{text}"

    return text


def make_svg(content: str) -> str:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=1,
        border=0,
    )
    qr.add_data(content)
    qr.make(fit=True)

    matrix = qr.get_matrix()
    module_count = len(matrix)

    # Chừa vùng trắng 4 module ở mỗi cạnh.
    usable_size = VIEWBOX_SIZE - 2 * QUIET_ZONE
    module_size = usable_size / module_count

    rects = []

    for row, line in enumerate(matrix):
        for col, is_dark in enumerate(line):
            if not is_dark:
                continue

            x = QUIET_ZONE + col * module_size
            y = QUIET_ZONE + row * module_size

            rects.append(
                f'<rect x="{x:.4f}" y="{y:.4f}" '
                f'width="{module_size + 0.01:.4f}" '
                f'height="{module_size + 0.01:.4f}"/>'
            )

    qr_rects = "\n    ".join(rects)

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{SVG_SIZE}px"
     height="{SVG_SIZE}px"
     viewBox="0 0 {VIEWBOX_SIZE} {VIEWBOX_SIZE}"
     style="display:block;position:fixed;left:0;bottom:0">
  <g fill="#000000">
    {qr_rects}
  </g>
</svg>
'''


def print_clickable_path(path: Path) -> None:
    """In hyperlink OSC 8; terminal không hỗ trợ sẽ vẫn thấy đường dẫn."""
    absolute_path = path.resolve()
    file_url = absolute_path.as_uri()

    # OSC 8 hyperlink
    print(f"\nĐã tạo: \033]8;;{file_url}\033\\{absolute_path}\033]8;;\033\\")


def main() -> None:
    try:
        content = input("Nhập URL hoặc nội dung cần tạo QR: ").strip()
        content = normalize_content(content)

        output_dir = Path("/tmp/svg")
        output_dir.mkdir(parents=True, exist_ok=True)

        output_path = output_dir / "qr_code.svg"
        svg = make_svg(content)
        output_path.write_text(svg, encoding="utf-8")

        print_clickable_path(output_path)

    except KeyboardInterrupt:
        print("\nĐã hủy.")
    except Exception as exc:
        print(f"\nLỗi: {exc}")


if __name__ == "__main__":
    main()
