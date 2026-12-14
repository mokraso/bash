
# generate-count-sql.py

Script sinh SQL `COUNT(*)` cho **ClickHouse table** hoặc **Delta table trên S3**.

## Cách dùng

```bash
python generate-count-sql.py <input1> <input2> ...
```

* Không có `/` → ClickHouse table
* Có `/` → S3 path
* Có thể nhập cả hai loại cùng lúc.

### Ví dụ

```bash
python generate-count-sql.py \
  mart__internal__vhm_self_bi.vhm_sap__house_area \
  mart__internal__vhm_self_bi.vhm_sap__house_price \
  mart/vhm/house_area
```

## Output

SQL được in ra terminal và lưu vào:

```text
/tmp/generate_sql_<timestamp>.sql
```

Không cần cài thêm package, yêu cầu Python 3.9+.

# xlsx_to_md

Chuyển file `.xlsx` sang Markdown, có 2 chế độ: `table` và `flatten`.

## Cài đặt

```bash
pip install openpyxl
```

## Nhập tham số khi chạy

Tham số nào chưa truyền vào, script sẽ hỏi. Câu hỏi nào có giá trị mặc định sẽ ghi rõ `(mặc định: ...)`, nhấn Enter để dùng.

```bash
python3 xlsx_to_md.py
```

## Chế độ table (mặc định)

Mỗi sheet thành một bảng Markdown, dòng đầu tiên có dữ liệu là tiêu đề bảng.

```bash
python3 xlsx_to_md.py data.xlsx                    # tất cả sheet
python3 xlsx_to_md.py data.xlsx --sheet "Sheet1"   # một sheet
```

Xuống dòng trong ô được đổi thành `<br>`. Với ô gộp, giá trị chỉ nằm ở ô đầu tiên, các ô còn lại để trống.

## Chế độ flatten

Xuất các cột được chọn của một sheet thành heading và code block, phù hợp khi ô chứa nội dung dài (ví dụ câu SQL).

```bash
python3 xlsx_to_md.py data.xlsx --mode flatten --sheet "Sheet1" --columns A B F --lang sql
```

Kết quả:

````markdown
# Sheet1

## <giá trị cột A>

### <tiêu đề cột B>

```sql
<dữ liệu ô cột B>
```

### <tiêu đề cột F>

```sql
<dữ liệu ô cột F>
```
````

- Cột đầu tiên trong `--columns` là heading 2, các cột sau là heading 3.
- Ô trống được bỏ qua.
- Dòng có cột đầu tiên trống hoặc gộp ô được tính vào mục phía trên.

## Tham số

| Tham số | Chế độ | Ý nghĩa | Mặc định |
| --- | --- | --- | --- |
| `--mode` | cả hai | `table` hoặc `flatten` | `table` |
| `--sheet` | cả hai | Tên sheet, bắt buộc với `flatten` | tất cả sheet |
| `--columns` | flatten | Từ 2 cột trở lên, bắt buộc | |
| `--lang` | flatten | Ngôn ngữ của code block | để trống |
| `--header-row` | flatten | Số dòng chứa tiêu đề cột | `1` |
| `--output-dir` | cả hai | Thư mục lưu file kết quả | `output` |

File kết quả có tên `xlsx2md_<timestamp>.md`. Với ô chứa công thức, script lấy kết quả đã lưu trong file.
