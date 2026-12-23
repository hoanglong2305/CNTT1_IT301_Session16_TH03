# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Input | Output hợp lệ | Output trong các bẫy |
|---|---|---|---|
| **1. Xem suất chiếu** | Menu phụ 1 hoặc 2 | In từng suất Mã \| Giờ \| Phim \| <k> ghế trống (0 ghế -> Hết vé) và (xếp xong sau <k> lượt) | - Menu phụ sai -> Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.<br>- **Bẫy 1 (Cùng khóa):** S1, S5 cùng 42 ghế -> S1 trước.<br>- **Bẫy 2 (Dừng sớm):** Đã xếp -> 1 lượt; lệch 1 cặp -> 2 lượt; rỗng -> 0 lượt.<br>- **Bẫy 5:** Không đổi lịch gốc. |
| **2. Thêm suất chiếu** | code, film, time_text, seats_text | Đã thêm suất <MÃ> | - Mã trống/trùng -> Lỗi: Mã suất trống hoặc đã có: <MÃ><br>- Phim trống -> Lỗi: Tên phim không được để trống<br>- **Bẫy 3 (Giờ sai):** Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59<br>- Ghế sai (<0, >200, chữ) -> Lỗi: Số ghế phải là số nguyên từ 0 đến 200 |
| **3. Đặt vé** | code, qty_text | Đặt vé thành công. Còn <k> ghế | - **Bẫy 4:**<br>  + Không có mã -> Lỗi: Không có suất <MÃ><br>  + Vé ngoài 1..10 -> Lỗi: Số vé phải từ 1 đến 10<br>  + Quá số ghế -> Lỗi: Suất <MÃ> chỉ còn <k> ghế (không đổi ghế) |
| **4. Thoát / Sai menu** | 1..4 | 4 -> Tạm biệt! | Khác 1..4 -> Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4. |

## 2. Luồng chương trình (cả menu phụ)

1. Khởi tạo shows = make_shows().
2. Lặp: in menu chính, nhập choice.
   - "1": in menu phụ, nhập sub (1 -> "gio", 2 -> "ghe", khác -> báo lỗi rồi quay lại menu chính). Gọi sort_shows(shows, mode) và in kết quả + số lượt.
   - "2": nhập 4 trường, gọi add_show(...), in Đã thêm suất <MÃ> (hoặc Lỗi: ...).
   - "3": nhập mã và số vé, gọi book(...), in Đặt vé thành công. Còn <k> ghế (hoặc Lỗi: ...).
   - "4": in Tạm biệt! và thoát vòng lặp.
   - Khác: in Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4..

## 3. Hàm so sánh cho hai cách xếp

Mỗi suất là [mã, phim, giờ, ghế]. Hàm _is_before(a, b, mode) trả về True khi a đứng trước b:
- mode == "gio": (a[2], a[0]) < (b[2], b[0]) (giờ tăng dần, cùng giờ theo mã).
- mode == "ghe": (-a[3], a[0]) < (-b[3], b[0]) (ghế giảm dần, cùng ghế theo mã).

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật
1. Tạo bản sao copied = [r[:] for r in shows]. Nếu rỗng trả về ([], 0).
2. Lặp i = 0 .. n-1: đặt swapped = False, passes += 1.
3. Lặp j = 0 .. n-2-i: nếu _is_before(copied[j+1], copied[j], mode) thì đổi chỗ và đặt swapped = True.
4. Hết lượt i, nếu not swapped thì break. Trả về (copied, passes).

### Lưu đồ

```mermaid
flowchart TD
    A(["Bắt đầu"]) --> B["copied = bản sao shows, n = len(copied)"]
    B --> C{"n == 0?"}
    C -- Có --> Z1(["Trả về ([], 0)"])
    C -- Không --> D["passes = 0, i = 0"]
    D --> E{"i < n?"}
    E -- Không --> Z2(["Trả về (copied, passes)"])
    E -- Có --> F["swapped = False, passes += 1, j = 0"]
    F --> G{"j < n - 1 - i?"}
    G -- Có --> H{"copied[j+1] trước copied[j]?"}
    H -- Có --> I["Đổi chỗ, swapped = True"]
    H -- Không --> J["j += 1"]
    I --> J --> G
    G -- Không --> K{"swapped == False?"}
    K -- Có --> Z2
    K -- Không --> L["i += 1"] --> E
```

### Chạy tay xếp theo giờ (5 suất mẫu)

Ban đầu: [S1(19:30), S2(09:15), S3(14:00), S4(10:45), S5(21:50)]

- **Lượt 1:** [S2(09:15), S3(14:00), S4(10:45), S1(19:30), S5(21:50)] — swapped = True
- **Lượt 2:** [S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)] — swapped = True
- **Lượt 3:** [S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)] — swapped = False -> **dừng** (3 lượt).

**Vì sao lượt 3 không đổi chỗ vẫn phải chạy?** Vì cuối lượt 2 vẫn có phép đổi chỗ (swapped = True) nên thuật toán chưa biết mảng đã xếp xong; cần lượt 3 quét lại để xác nhận swapped = False mới dừng.
