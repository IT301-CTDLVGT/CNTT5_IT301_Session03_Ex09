# Phân tích và thiết kế: tra cứu giao dịch theo mã

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `find_transaction` | `codes: list[str]`, `target: str`, `index: int = 0` | `int`: chỉ số đầu tiên (`>= index`, đánh số từ `0`) có mã khớp sau chuẩn hóa; không có trả về `-1`. | **Bẫy 1 (chữ thường/khoảng trắng):** chuẩn hóa cả `codes[index]` và `target` nên vẫn trả đúng chỉ số.<br>**Bẫy 2 (mã trùng):** dừng ngay ở lần khớp đầu tiên, trả chỉ số nhỏ nhất.<br>**Bẫy 3 (`codes` rỗng):** `index >= len(codes)` trả về `-1`.<br>**Bẫy 4 (`target` trống/chỉ có khoảng trắng):** trả về `-1`.<br>**Bẫy 5 (600 phần tử):** độ sâu tối đa 600 (< 1000), trả đúng `599` không lỗi. |
| `count_matches` | `codes: list[str]`, `target: str`, `index: int = 0` | `int`: tổng số giao dịch từ vị trí `index` trở đi khớp `target` sau chuẩn hóa (`>= 0`). | **Bẫy 1 (chữ thường/khoảng trắng):** chuẩn hóa cả hai nên đếm đủ.<br>**Bẫy 2 (mã trùng):** duyệt hết danh sách, trả đúng số lần xuất hiện (ví dụ `2`).<br>**Bẫy 3 (`codes` rỗng):** trả về `0`.<br>**Bẫy 4 (`target` trống/chỉ có khoảng trắng):** trả về `0`.<br>**Bẫy 5 (600 phần tử):** độ sâu 601 (< 1000), trả đúng số lần khớp không lỗi. |
| `search_message` | `codes: list[str]`, `target: str` | `str`: `"Tìm thấy <MÃ> ở dòng <k>."` (với `k = first_index + 1`) hoặc `"Không tìm thấy giao dịch <MÃ>."`. | **Bẫy 1:** hiển thị `<MÃ>` đã chuẩn hóa in hoa, bỏ khoảng trắng.<br>**Bẫy 2 (trùng `m > 1` lần):** `"Tìm thấy <MÃ> ở dòng <k> (mã xuất hiện <m> lần, cần kiểm tra trùng)."`<br>**Bẫy 3 (`codes` rỗng):** `"Không tìm thấy giao dịch <MÃ>."`<br>**Bẫy 4 (`target` trống):** `"Mã giao dịch trống, vui lòng nhập lại."`<br>**Bẫy 5 (600 phần tử):** trả đúng thông báo dòng 600, không `RecursionError`, không sửa list gốc. |

## 2. Ba câu hỏi kiểm tra

| Câu hỏi | `find_transaction` | `count_matches` |
|---|---|---|
| Cơ sở | 1) `not normalized_target` hoặc `index >= len(codes)`: trả về `-1` (không tìm thấy).<br>2) `normalize(codes[index]) == normalized_target`: trả về `index` (tìm thấy lần đầu). | `not normalized_target` hoặc `index >= len(codes)`: trả về `0` (không còn phần tử nào để đếm). |
| Phần ghép | Khi phần tử tại `index` chưa khớp, kết quả của bài toán từ `index` chính bằng kết quả trả về của bài toán con `find_transaction(codes, normalized_target, index + 1)`. | Tính `current_match` bằng `1` nếu `normalize(codes[index]) == normalized_target`, ngược lại `0`; sau đó cộng với kết quả bài toán con: `current_match + count_matches(codes, normalized_target, index + 1)`. |
| Tiến về cơ sở | Mỗi lần gọi đệ quy tăng `index` lên `1` (`index + 1`), nên `index` tiến dần tới `len(codes)` (chắc chắn dừng vì danh sách hữu hạn). | Mỗi lần gọi đệ quy tăng `index` lên `1` (`index + 1`), nên `index` tiến dần tới `len(codes)` và chắc chắn chạm trường hợp cơ sở `index >= len(codes)`. |

## 3. Cắt list và truyền vị trí

| Cách | Số phần tử bị sao chép với n giao dịch |
|---|---|
| `codes[1:]` | Ở lần gọi thứ 1 sao chép `n - 1` phần tử, lần 2 sao chép `n - 2`, ..., lần cuối sao chép `0`. Tổng số phần tử bị sao chép (trường hợp xấu nhất): $(n - 1) + (n - 2) + \dots + 1 + 0 = \frac{n(n - 1)}{2} \in O(n^2)$. Với $n = 600$, riêng một lần tra cứu đã sao chép tới $179{,}700$ phần tử. |
| `index` | **0 phần tử.** Chỉ truyền tham chiếu tới cùng một list `codes` và một số nguyên `index`, không tạo list mới và không sửa list gốc. |

## 4. Chạy tay `find_transaction(["A", "B", "C"], "C")`

**Giai đoạn gọi xuống (tiến về cơ sở):**
1. Lời gọi 1: `find_transaction(["A", "B", "C"], "C", index=0)`
   - `index = 0 < 3`; `normalize("A") == "A" != "C"` → gọi `find_transaction(codes, "C", 1)`.
2. Lời gọi 2: `find_transaction(["A", "B", "C"], "C", index=1)`
   - `index = 1 < 3`; `normalize("B") == "B" != "C"` → gọi `find_transaction(codes, "C", 2)`.
3. Lời gọi 3: `find_transaction(["A", "B", "C"], "C", index=2)`
   - `index = 2 < 3`; `normalize("C") == "C"` → chạm trường hợp cơ sở, trả về `2`.

**Giai đoạn quay lên (trả kết quả qua call stack):**
- Lời gọi 3 (`index=2`) trả `2` cho lời gọi 2.
- Lời gọi 2 (`index=1`) nhận `2` và trả `2` cho lời gọi 1.
- Lời gọi 1 (`index=0`) nhận `2` và trả kết quả cuối cùng là `2`.

## 5. Call stack khi tìm ở dòng 600; trường hợp 5.000 giao dịch

**Call stack lúc sâu nhất khi tìm `"MM00599"` (dòng 600, tức `index = 599` trong danh sách 600 phần tử):**

```text
Đỉnh stack (khung đang chạy, chạm cơ sở và trả về 599):
┌──────────────────────────────────────────────────────────┐
│ find_transaction(codes, "MM00599", index=599)  -> 599    │  Khung thứ 600
├──────────────────────────────────────────────────────────┤
│ find_transaction(codes, "MM00599", index=598)  chờ kq    │  Khung thứ 599
├──────────────────────────────────────────────────────────┤
│ ...                                                      │
├──────────────────────────────────────────────────────────┤
│ find_transaction(codes, "MM00599", index=1)    chờ kq    │  Khung thứ 2
├──────────────────────────────────────────────────────────┤
│ find_transaction(codes, "MM00599", index=0)    chờ kq    │  Khung thứ 1 (đáy stack)
└──────────────────────────────────────────────────────────┘
```

- Độ sâu tối đa là **600 khung** (với `count_matches` là **601 khung**), nằm dưới giới hạn đệ quy mặc định của Python (`sys.getrecursionlimit() == 1000`) nên chạy thành công mà không báo lỗi.

**Nếu khách có 5.000 giao dịch:**
- Đệ quy tuyến tính theo từng phần tử cần độ sâu call stack lên tới `5000` (hoặc `5001`) khung, vượt quá giới hạn mặc định `1000` của Python nên chương trình sẽ dừng đột ngột với ngoại lệ `RecursionError: maximum recursion depth exceeded`.

**Đề xuất cách xử lý:**
1. **Chuyển sang vòng lặp (`for` / `enumerate`)** *(khuyên dùng trong thực tế)*: thời gian vẫn $O(n)$, bộ nhớ phụ giảm từ $O(n)$ xuống $O(1)$ và hoàn toàn không bị giới hạn độ sâu call stack dù danh sách có hàng trăm nghìn giao dịch.
2. **Đệ quy chia đôi (chia để trị)** *(nếu bắt buộc dùng đệ quy)*: chia đoạn `[left, right]` thành hai nửa `[left, mid]` và `[mid + 1, right]`. Khi đó chiều sâu call stack chỉ còn $O(\log_2 n)$ (với $n = 5{,}000$ chỉ sâu khoảng $\lceil \log_2 5000 \rceil = 13$ khung), không gây `RecursionError`.
3. *(Lưu ý)* Không nên tùy tiện tăng `sys.setrecursionlimit()` quá cao vì có thể gây tràn ngăn xếp mức hệ điều hành (stack overflow) làm sập tiến trình Python.

## 6. Độ phức tạp

Giả sử $n = \text{len}(codes)$ và độ dài mỗi mã giao dịch là hằng số nhỏ ($O(1)$):

| Hàm | Thời gian | Bộ nhớ phụ (gồm call stack) |
|---|---|---|
| `find_transaction` | $O(n)$ (xấu nhất duyệt hết $n$ phần tử) | $O(n)$ (tối đa $n + 1$ khung trên call stack) |
| `count_matches` | $O(n)$ (luôn duyệt hết từ `index` tới cuối list) | $O(n)$ ($n - \text{index} + 1 \le n + 1$ khung trên call stack) |
| `search_message` | $O(n)$ | $O(n)$ (hai hàm đệ quy chạy tuần tự nên độ sâu stack cực đại tại một thời điểm là $O(n)$) |

**Tổng số lời gọi đệ quy trong `search_message`:**
- Nếu `target` trống sau chuẩn hóa: **0 lời gọi**.
- Nếu không tìm thấy mã: `find_transaction` chạy `index = 0..n` tốn **$n + 1$ lời gọi**, sau đó trả về ngay không gọi `count_matches`.
- Nếu tìm thấy lần đầu ở vị trí `first_index` ($k$, với $0 \le k \le n - 1$):
  - `find_transaction(codes, normalized_target)` gọi từ `0` đến `k`: **$k + 1$ lời gọi**.
  - `count_matches(codes, normalized_target, first_index)` gọi từ `k` đến `n`: **$(n - k) + 1$ lời gọi**.
  - Tổng cộng: **$(k + 1) + (n - k + 1) = n + 2$ lời gọi** (nếu gọi `count_matches` từ `0` thay vì từ `first_index` thì tổng là $(k + 1) + (n + 1) = n + k + 2$, xấu nhất $2n + 1$ lời gọi — cả hai cách đều là $O(n)$).

## 7. Bộ dữ liệu thử

Đặt `CODES = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]` và `LONG_CODES = [f"MM{k:05d}" for k in range(600)]`:

| STT | Bẫy phủ | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Bình thường + thừa khoảng trắng trong list | `search_message(CODES, "MM2403")` | `"Tìm thấy MM2403 ở dòng 3."` | `"Tìm thấy MM2403 ở dòng 3."` |
| 2 | Bẫy 1 — chữ thường, thừa khoảng trắng ở `target` | `search_message(CODES, "mm2405 ")` | `"Tìm thấy MM2405 ở dòng 5."` | `"Tìm thấy MM2405 ở dòng 5."` |
| 3 | Bẫy 2 — mã bị trùng | `search_message(CODES, "MM2402")` | `"Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng)."` | `"Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng)."` |
| 4 | Không tồn tại | `search_message(CODES, "MM9999")` | `"Không tìm thấy giao dịch MM9999."` | `"Không tìm thấy giao dịch MM9999."` |
| 5 | Bẫy 3 — danh sách rỗng | `search_message([], "MM2401")` | `"Không tìm thấy giao dịch MM2401."` (`find_transaction` → `-1`, `count_matches` → `0`) | `"Không tìm thấy giao dịch MM2401."` (`find_transaction` → `-1`, `count_matches` → `0`) |
| 6 | Bẫy 4 — mã cần tìm trống | `search_message(CODES, "   ")` | `"Mã giao dịch trống, vui lòng nhập lại."` | `"Mã giao dịch trống, vui lòng nhập lại."` |
| 7 | Bẫy 5 — danh sách dài 600 giao dịch, mã ở dòng cuối | `search_message(LONG_CODES, "MM00599")` | `"Tìm thấy MM00599 ở dòng 600."` (`find_transaction` → `599`) | `"Tìm thấy MM00599 ở dòng 600."` (`find_transaction` → `599`) |
