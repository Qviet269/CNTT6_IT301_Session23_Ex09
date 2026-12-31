# Phân tích và thiết kế: bảng test cho hàm lọc hàng sắp hết

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `groups_of` | `case`: `((stock, threshold), expected)` với `stock: list[tuple[str, int]]`, `threshold: int`, `expected: list[str]` | `list[str]` gồm tên các nhóm biên mà `case` thuộc về, theo thứ tự của `GROUPS`. | Bẫy 1: có thể trả nhiều nhóm cùng lúc (VD: `["có trùng", "đã xếp hoặc đảo ngược", "không tồn tại"]`) hoặc trả `[]` nếu không thuộc nhóm nào. |
| `missing_groups` | `cases`: `list` các dòng test | `list[str]` các nhóm chưa xuất hiện trong `cases`, theo thứ tự của `GROUPS`. | `cases = []`: trả về đủ cả `GROUPS`. |
| `first_kill` | `cases`: `list` các dòng test; `func`: hàm `(stock, threshold) -> list[str]` | `int` (chỉ số từ 1) của dòng đầu tiên làm `func` trả khác `expected`, hoặc `None` nếu đạt cả. | Bẫy 2: `func` ném ngoại lệ (như `ValueError`) -> coi như bắt được lỗi, trả về chỉ số dòng đó (không làm dừng công cụ). Bẫy 3: truyền `list(stock)` (bản sao) để `func` không sửa hỏng `cases`. `cases = []`: trả `None`. |
| `table_report` | `cases`: `list`; `reference`: hàm chuẩn; `buggy`: `list` các hàm lỗi | `list[str]` gồm: dòng tóm tắt `reference`, dòng `nhóm còn thiếu: ...`, và mỗi hàm lỗi một dòng `bản lỗi k: bị bắt ở dòng i` hoặc `LỌT`. | Bẫy 4: nếu `first_kill(cases, reference)` khác `None` (có dòng `k` sai), dòng đầu ghi `<n> dòng, bản đúng: sai ở dòng <k>`. |

## 2. Bốn bản lỗi

| Bản lỗi | Dòng lệnh sai | Nhóm biên | Dữ liệu nhỏ nhất làm lộ lỗi | Kết quả sai / kết quả đúng |
|---|---|---|---|---|
| 1 | `if quantity <= threshold` | Giá trị biên (bằng ngưỡng) | `stock = [("A", 5)], threshold = 5` | `["A"]` / `[]` |
| 2 | `return [code for code, quantity in stock if quantity < threshold]` (thiếu `sorted`) | Chưa xếp (đảo ngược/lộn xộn) | `stock = [("B", 1), ("A", 1)], threshold = 5` | `["B", "A"]` / `["A", "B"]` |
| 3 | `if min(quantity for code, quantity in stock) >= threshold:` | `rỗng` | `stock = [], threshold = 5` | Ném `ValueError` / `[]` |
| 4 | `if 0 < quantity < threshold` | `một phần tử` / hết hàng (`quantity = 0`) | `stock = [("A", 0)], threshold = 5` | `[]` / `["A"]` |

## 3. Thiết kế bảng CASES

| Dòng | stock, threshold | Kết quả mong đợi (tính tay) | Nhóm biên | Bắt bản lỗi |
|---|---|---|---|---|
| 1 | `([], 5)` | `[]` | `rỗng` | Bản lỗi 3 (`ValueError`) |
| 2 | `([("SP01", 9)], 5)` | `[]` | `một phần tử`, `không tồn tại` | — |
| 3 | `([("SP01", 5)], 5)` | `[]` | `một phần tử`, `không tồn tại` | Bản lỗi 1 (`["SP01"]` thay vì `[]`) |
| 4 | `([("SP03", 0), ("SP01", 0), ("SP02", 8)], 5)` | `["SP01", "SP03"]` | `có trùng` | Bản lỗi 2 (`["SP03", "SP01"]`), Bản lỗi 4 (`[]`) |
| 5 | `([("SP01", 6), ("SP02", 7)], 5)` | `[]` | `đã xếp hoặc đảo ngược`, `không tồn tại` | — |

## 4. Giải thuật `first_kill` và lưu đồ

- **B1**: Duyệt từng dòng `case` trong `cases` với chỉ số `index` bắt đầu từ `1`.
- **B2**: Tách `((stock, threshold), expected) = case`.
- **B3**: Trong khối `try`, gọi `actual = func(list(stock), threshold)` (truyền bản sao nông của `stock` để chống Bẫy 3).
- **B4**: Trong khối `except Exception`, trả về `index` (bắt được lỗi do ngoại lệ - Bẫy 2).
- **B5**: So sánh `if actual != expected:`, trả về `index`.
- **B6**: Nếu duyệt hết vòng lặp mà không có dòng nào sai hoặc báo lỗi, trả về `None`.

```text
[Bắt đầu]
   |
   v
[index = 1 .. len(cases)] --(Hết)--> [Trả về None]
   |
   v
[try: actual = func(list(stock), threshold)]
   |---(Ngoại lệ)---> [Trả về index]
   v
[actual != expected ?] --(Có)--> [Trả về index]
   |
 (Không)
   |
   +--> (Quay lại dòng tiếp theo)   