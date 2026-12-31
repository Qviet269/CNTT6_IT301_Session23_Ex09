"""Bảng test cho hàm lọc hàng sắp hết trên KiotViet, và công cụ đánh giá một bảng test."""

GROUPS = ["rỗng", "một phần tử", "có trùng", "đã xếp hoặc đảo ngược", "không tồn tại"]


def low_stock(stock, threshold):
    """Có sẵn. Bản đúng: list mã hàng có tồn nhỏ hơn threshold, theo mã tăng dần; stock là list (mã, tồn)."""
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v1(stock, threshold):
    """Có sẵn. Bản lỗi 1."""
    return sorted(code for code, quantity in stock if quantity <= threshold)


def low_stock_v2(stock, threshold):
    """Có sẵn. Bản lỗi 2."""
    return [code for code, quantity in stock if quantity < threshold]


def low_stock_v3(stock, threshold):
    """Có sẵn. Bản lỗi 3."""
    if min(quantity for code, quantity in stock) >= threshold:
        return []
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v4(stock, threshold):
    """Có sẵn. Bản lỗi 4."""
    return sorted(code for code, quantity in stock if 0 < quantity < threshold)


BUGGY = [low_stock_v1, low_stock_v2, low_stock_v3, low_stock_v4]
WEAK = [(([("SP01", 2), ("SP02", 9)], 5), ["SP01"]), (([("SP01", 1), ("SP02", 3), ("SP03", 8)], 4), ["SP01", "SP02"])]

CASES = [
    # Dòng 1: nhóm [rỗng] | bắt bản lỗi 3 (min() trên list rỗng gây ValueError)
    (([], 5), []),
    # Dòng 2: nhóm [một phần tử, không tồn tại]
    (([("SP01", 9)], 5), []),
    # Dòng 3: nhóm [một phần tử, không tồn tại] | bắt bản lỗi 1 (quantity <= threshold)
    (([("SP01", 5)], 5), []),
    # Dòng 4: nhóm [có trùng] | bắt bản lỗi 2 (không sort mã) và bản lỗi 4 (bỏ sót tồn bằng 0)
    (([("SP03", 0), ("SP01", 0), ("SP02", 8)], 5), ["SP01", "SP03"]),
    # Dòng 5: nhóm [đã xếp hoặc đảo ngược, không tồn tại]
    (([("SP01", 6), ("SP02", 7)], 5), []),
]


def groups_of(case):
    """Các nhóm biên mà một dòng ((stock, threshold), expected) thuộc về, theo thứ tự của GROUPS."""
    (stock, _threshold), expected = case
    found = []
    if not stock:
        found.append("rỗng")
    if len(stock) == 1:
        found.append("một phần tử")
    quantities = [quantity for _code, quantity in stock]
    if len(quantities) != len(set(quantities)):
        found.append("có trùng")
    if len(stock) >= 2:
        codes = [code for code, _quantity in stock]
        if codes == sorted(codes) or codes == sorted(codes, reverse=True):
            found.append("đã xếp hoặc đảo ngược")
    if stock and not expected:
        found.append("không tồn tại")
    return found


def missing_groups(cases):
    """Các nhóm biên chưa có dòng nào trong bảng, theo thứ tự của GROUPS."""
    present = set()
    for case in cases:
        present.update(groups_of(case))
    return [group for group in GROUPS if group not in present]


def first_kill(cases, func):
    """Số thứ tự (từ 1) của dòng đầu tiên làm func trả khác kết quả mong đợi hoặc báo lỗi; không có thì None."""
    for index, ((stock, threshold), expected) in enumerate(cases, 1):
        try:
            actual = func(list(stock), threshold)
        except Exception:
            return index
        if actual != expected:
            return index
    return None


def table_report(cases, reference, buggy):
    """Các dòng đánh giá bảng test: bản đúng, nhóm còn thiếu, từng bản lỗi bị bắt ở dòng nào."""
    lines = []
    ref_kill = first_kill(cases, reference)
    if ref_kill is None:
        lines.append(f"{len(cases)} dòng, bản đúng: đạt cả")
    else:
        lines.append(f"{len(cases)} dòng, bản đúng: sai ở dòng {ref_kill}")

    missing = missing_groups(cases)
    missing_text = ", ".join(missing) if missing else "không"
    lines.append(f"nhóm còn thiếu: {missing_text}")

    for number, func in enumerate(buggy, 1):
        kill = first_kill(cases, func)
        status = "LỌT" if kill is None else f"bị bắt ở dòng {kill}"
        lines.append(f"bản lỗi {number}: {status}")
    return lines


if __name__ == "__main__":
    print("Bảng của đồng nghiệp:")
    for line in table_report(WEAK, low_stock, BUGGY):
        print(" ", line)
    print("Bảng của bạn:")
    for line in table_report(CASES, low_stock, BUGGY):
        print(" ", line)
