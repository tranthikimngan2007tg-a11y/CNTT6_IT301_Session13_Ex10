# Phân tích và thiết kế: đối soát chuyến và thanh toán

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `normalize` | `code`: chuỗi mã chuyến | Chuỗi sau khi bỏ khoảng trắng hai đầu và đổi chữ hoa | Không phải bẫy của hàm này; mã `cx0003 ` thành `CX0003` |
| `reconcile` | `trips`: `list[str]`; `payments`: `list[tuple[str, number]]` | Dict đúng ba khóa, mỗi khóa là `list[str]`, duy nhất và giữ thứ tự xuất hiện | Chuyến lặp không lặp lại; thanh toán lặp đếm đủ; mã hoa/thường có khoảng trắng được chuẩn hóa; list rỗng cho danh sách tương ứng |
| `report` | `result`: dict với ba danh sách kết quả | Ba chuỗi báo cáo theo đúng thứ tự: chưa thanh toán, không có chuyến, thanh toán trùng | Danh sách rỗng hiển thị `không có`; số lượng là số phần tử trong danh sách |

## 2. Chạy tay reconcile của kịch bản

| Bước | Cấu trúc phụ 1 | Cấu trúc phụ 2 | Cấu trúc phụ 3 |
|---|---|---|---|
| Sau khi duyệt `trips` | `trip_set = {"CX0001", "CX0002", "CX0003", "CX0004", "CX0005"}` | `trip_order = ["CX0001", "CX0002", "CX0003", "CX0004", "CX0005"]` | Chưa duyệt thanh toán |
| Sau khi duyệt `payments` | `payment_count = {"CX0001": 3, "CX0003": 1, "CX0009": 2, "CX0005": 1}` | `payment_order = ["CX0001", "CX0003", "CX0009", "CX0005"]` | Kết quả: `chua_thanh_toan=["CX0002","CX0004"]`, `khong_co_chuyen=["CX0009"]`, `thanh_toan_trung=["CX0001","CX0009"]` |

## 3. Thiết kế cấu trúc phụ

- `trip_set: set[str]`: tra xem mã thanh toán có nằm trong danh sách chuyến hay không với thời gian trung bình O(1).
- `trip_order: list[str]`: giữ lần xuất hiện đầu tiên của chuyến để tạo `chua_thanh_toan` theo đúng thứ tự.
- `payment_count: dict[str, int]`: đếm số thanh toán của từng mã, đồng thời cung cấp tra cứu O(1) cho chuyến chưa thanh toán.
- `payment_order: list[str]`: giữ lần xuất hiện đầu tiên của thanh toán để tạo hai danh sách còn lại theo thứ tự.

## 4. Vì sao không dùng list(set(...))

`set` không bảo đảm thứ tự, nên `list(set(...))` có thể tạo thứ tự khác thứ tự dữ liệu ban đầu. Ví dụ trips là `["CX2", "CX1"]` và không có thanh toán thì `list(set(trip_set))` có thể cho `["CX1", "CX2"]`, sai thứ tự mong đợi `["CX2", "CX1"]`. Với danh sách lớn, thứ tự còn phụ thuộc bảng băm và không ổn định theo ý nghĩa nghiệp vụ.

## 5. Chi phí nếu tra trên list

Nếu mỗi chuyến tra xem có thanh toán bằng `payment_code in payment_list`, với cả hai nguồn khoảng 200.000 mã, mỗi phép tra có thể duyệt tới 200.000 phần tử. Trường hợp 200.000 chuyến và 200.000 thanh toán tương ứng, số phép so sánh khoảng 200.000 x 200.000 = 40 tỷ trong trường hợp gần cuối/dọc; tổng độ phức tạp có thể O(T × P).

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `trips=[]`, `payments=[]` | `{"chua_thanh_toan":[],"khong_co_chuyen":[],"thanh_toan_trung":[]}` | `{"chua_thanh_toan":[],"khong_co_chuyen":[],"thanh_toan_trung":[]}` |
| `trips=["CX1","CX1","CX1"]`, `payments=[]` | Chưa thanh toán `["CX1"]` | Chưa thanh toán `["CX1"]` |
| `trips=["CX0001","CX0002","cx0003 ","CX0004","CX0002","CX0005"]`, `payments=[("CX0001",125000),("CX0003",48000),("CX0009",61000),("cx0001",125000),("CX0005",230000),("CX0001",125000),("CX0009",61000)]` | Chưa `["CX0002","CX0004"]`; không có chuyến `["CX0009"]`; trùng `["CX0001","CX0009"]` | Chưa `["CX0002","CX0004"]`; không có chuyến `["CX0009"]`; trùng `["CX0001","CX0009"]` |
| `trips=["A"]`, `payments=[("a",1)]` | Chưa `[]`; không có chuyến `[]`; trùng `[]`; báo cáo đầu `Chưa thanh toán (0): không có` | Chưa `[]`; không có chuyến `[]`; trùng `[]`; báo cáo đầu `Chưa thanh toán (0): không có` |
| `trips=[]`, `payments=[("CX7",1)]` | Chưa `[]`; không có chuyến `["CX7"]`; trùng `[]` | Chưa `[]`; không có chuyến `["CX7"]`; trùng `[]` |
| `trips=["CX2","CX1","CX2"]`, `payments=[("CX3",1),("CX3",2),("CX1",3),("CX1",4),("CX4",5)]` | Chưa `["CX2"]`; không có chuyến `["CX3","CX4"]`; trùng `["CX3","CX1"]` | Chưa `["CX2"]`; không có chuyến `["CX3","CX4"]`; trùng `["CX3","CX1"]` |
| Ngày lớn: 200.000 chuyến, 200.000 thanh toán | Chưa `1000`, bắt đầu `CX000000`; không có chuyến `1000`; trùng `[]` | Chưa `1000`, bắt đầu `CX000000`; không có chuyến `1000`; trùng `[]` |

## 7. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize(code)` | O(k), k là độ dài chuỗi | O(k) cho chuỗi chuẩn hóa |
| `reconcile(trips, payments)` | O(T + P) trung bình, trong đó T là số chuyến và P là số thanh toán | O(T + P) cho `trip_set`, `trip_order`, `payment_count`, `payment_order` và ba danh sách kết quả |
| `report(result)` | O(n), n là tổng số phần tử ở ba danh sách | O(n) cho các chuỗi nối bằng `join` |
