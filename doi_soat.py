"""Đối soát cuối ngày giữa nhật ký chuyến đi và nhật ký thanh toán của Xanh SM."""


def normalize(code):
    """Có sẵn. Mã chuyến chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def reconcile(trips, payments):
    """Trả dict ba danh sách: "chua_thanh_toan", "khong_co_chuyen", "thanh_toan_trung"."""
    trip_set = set()
    trip_order = []

    for code in trips:
        normalized_code = normalize(code)
        if normalized_code not in trip_set:
            trip_set.add(normalized_code)
            trip_order.append(normalized_code)

    payment_count = {}
    payment_order = []

    for code, _amount in payments:
        normalized_code = normalize(code)
        if normalized_code not in payment_count:
            payment_count[normalized_code] = 0
            payment_order.append(normalized_code)
        payment_count[normalized_code] += 1

    chua_thanh_toan = [
        code for code in trip_order if code not in payment_count
    ]
    khong_co_chuyen = [
        code for code in payment_order if code not in trip_set
    ]
    thanh_toan_trung = [
        code for code in payment_order if payment_count[code] >= 2
    ]

    return {
        "chua_thanh_toan": chua_thanh_toan,
        "khong_co_chuyen": khong_co_chuyen,
        "thanh_toan_trung": thanh_toan_trung,
    }


def report(result):
    """Các dòng báo cáo đối soát (list chuỗi)."""
    chua_thanh_toan = result["chua_thanh_toan"]
    khong_co_chuyen = result["khong_co_chuyen"]
    thanh_toan_trung = result["thanh_toan_trung"]

    return [
        "Chưa thanh toán ({}): {}".format(
            len(chua_thanh_toan),
            ", ".join(chua_thanh_toan) if chua_thanh_toan else "không có",
        ),
        "Thanh toán không có chuyến ({}): {}".format(
            len(khong_co_chuyen),
            ", ".join(khong_co_chuyen) if khong_co_chuyen else "không có",
        ),
        "Thanh toán trùng ({}): {}".format(
            len(thanh_toan_trung),
            ", ".join(thanh_toan_trung) if thanh_toan_trung else "không có",
        ),
    ]


if __name__ == "__main__":
    trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]
    payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000),
                ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]
    for line in report(reconcile(trips, payments)):
        print(line)
    big_trips = ["CX%06d" % i for i in range(200000)]
    big_payments = [("CX%06d" % i, 50000) for i in range(1000, 201000)]
    big = reconcile(big_trips, big_payments)
    print("Ngày lớn:", len(big["chua_thanh_toan"]), len(big["khong_co_chuyen"]), len(big["thanh_toan_trung"]))
