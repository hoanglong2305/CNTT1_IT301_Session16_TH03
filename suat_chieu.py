"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def _parse_int(text):
    """Chuyển chuỗi số nguyên (đã bỏ khoảng trắng) sang int; lỗi thì trả về None."""
    cleaned = str(text).strip()
    if not cleaned:
        return None
    if cleaned[0] in ("+", "-"):
        digits = cleaned[1:]
    else:
        digits = cleaned
    if not digits or not digits.isascii() or not digits.isdigit():
        return None
    return int(cleaned)


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    err_msg = "Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59"
    if not isinstance(text, str):
        raise ValueError(err_msg)
    cleaned = text.strip()
    if len(cleaned) != 5 or cleaned[2] != ":":
        raise ValueError(err_msg)
    hour_str, minute_str = cleaned[:2], cleaned[3:]
    if not (hour_str.isascii() and hour_str.isdigit() and minute_str.isascii() and minute_str.isdigit()):
        raise ValueError(err_msg)
    hour = int(hour_str)
    minute = int(minute_str)
    if not (8 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(err_msg)
    return cleaned


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    normalized_code = str(code).strip().upper()
    for show in shows:
        if show[0].upper() == normalized_code:
            return show
    raise ValueError(f"Không có suất {normalized_code}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    normalized_code = str(code).strip().upper()
    if not normalized_code or any(show[0].upper() == normalized_code for show in shows):
        raise ValueError(f"Mã suất trống hoặc đã có: {normalized_code}")

    film_name = str(film).strip()
    if not film_name:
        raise ValueError("Tên phim không được để trống")

    valid_time = check_time(time_text)

    seats = _parse_int(seats_text)
    if seats is None or not (0 <= seats <= 200):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    shows.append([normalized_code, film_name, valid_time, seats])
    return normalized_code


def _is_before(show_a, show_b, mode):
    """Trả về True nếu suất show_a đứng trước suất show_b theo tiêu chí mode."""
    if mode == "gio":
        return (show_a[2], show_a[0]) < (show_b[2], show_b[0])
    if mode == "ghe":
        return (-show_a[3], show_a[0]) < (-show_b[3], show_b[0])
    raise ValueError("Chế độ sắp xếp không hợp lệ")


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    if mode not in ("gio", "ghe"):
        raise ValueError("Chế độ sắp xếp không hợp lệ")

    # Sao chép sâu từng dòng để không làm thay đổi danh sách gốc
    copied_shows = [row[:] for row in shows]
    total = len(copied_shows)
    if total == 0:
        return copied_shows, 0

    passes = 0
    for i in range(total):
        swapped = False
        passes += 1
        for j in range(0, total - 1 - i):
            if _is_before(copied_shows[j + 1], copied_shows[j], mode):
                copied_shows[j], copied_shows[j + 1] = copied_shows[j + 1], copied_shows[j]
                swapped = True
        if not swapped:
            break
    return copied_shows, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)
    qty = _parse_int(qty_text)
    if qty is None or not (1 <= qty <= 10):
        raise ValueError("Số vé phải từ 1 đến 10")
    if qty > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")
    show[3] -= qty
    return show[3]
