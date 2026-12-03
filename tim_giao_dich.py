"""Tra cứu giao dịch theo mã cho tổng đài chăm sóc khách hàng ví MoMo."""


def normalize(code):
    """Có sẵn. Chuẩn hóa mã giao dịch: bỏ khoảng trắng hai đầu, đổi sang chữ in hoa."""
    return code.strip().upper()


def find_transaction(codes, target, index=0):
    """Vị trí (bắt đầu từ 0) của giao dịch đầu tiên, tính từ vị trí index, có mã bằng target sau khi chuẩn hóa; không có thì -1."""
    normalized_target = normalize(target)
    # Trường hợp cơ sở: mã cần tìm trống hoặc đã đi hết danh sách
    if not normalized_target or index >= len(codes):
        return -1
    # Trường hợp cơ sở: giao dịch tại vị trí hiện tại khớp mã cần tìm
    if normalize(codes[index]) == normalized_target:
        return index
    # Phần ghép: tiếp tục tìm từ vị trí kế tiếp và trả về kết quả tìm được
    return find_transaction(codes, normalized_target, index + 1)


def count_matches(codes, target, index=0):
    """Số giao dịch, tính từ vị trí index, có mã bằng target sau khi chuẩn hóa."""
    normalized_target = normalize(target)
    # Trường hợp cơ sở: mã cần tìm trống hoặc đã đi hết danh sách
    if not normalized_target or index >= len(codes):
        return 0
    # Phần ghép: lấy 1 nếu vị trí hiện tại khớp (0 nếu không) cộng kết quả từ vị trí kế tiếp
    current_match = 1 if normalize(codes[index]) == normalized_target else 0
    return current_match + count_matches(codes, normalized_target, index + 1)


def search_message(codes, target):
    """Thông báo cho nhân viên tổng đài."""
    normalized_target = normalize(target)
    if not normalized_target:
        return "Mã giao dịch trống, vui lòng nhập lại."

    first_index = find_transaction(codes, normalized_target)
    if first_index == -1:
        return f"Không tìm thấy giao dịch {normalized_target}."

    total_matches = count_matches(codes, normalized_target, first_index)
    line_number = first_index + 1
    if total_matches > 1:
        return (
            f"Tìm thấy {normalized_target} ở dòng {line_number} "
            f"(mã xuất hiện {total_matches} lần, cần kiểm tra trùng)."
        )
    return f"Tìm thấy {normalized_target} ở dòng {line_number}."


if __name__ == "__main__":
    codes = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]
    print(search_message(codes, "MM2403"))
    print(search_message(codes, "mm2405 "))
    print(search_message(codes, "MM2402"))
    print(search_message(codes, "MM9999"))
    print(search_message([], "MM2401"))
    print(search_message(codes, "   "))
