# Chương 2: Mệnh đề Where

Chương trước đã mô tả cấu trúc của index và giải thích nguyên nhân khiến index có hiệu năng kém. Ở bước tiếp theo, chúng ta sẽ học cách phát hiện và tránh những vấn đề này trong các câu lệnh SQL. Chúng ta bắt đầu bằng việc xem xét mệnh đề `where`.

Mệnh đề `where` xác định điều kiện tìm kiếm của một câu lệnh SQL, do đó nó thuộc phạm vi chức năng cốt lõi của index: tìm dữ liệu nhanh chóng. Mặc dù mệnh đề `where` có tác động rất lớn đến hiệu năng, nó thường được viết một cách bất cẩn khiến database phải quét một phần lớn index. Kết quả là: mệnh đề `where` được viết kém chính là thành phần đầu tiên tạo nên một truy vấn chậm.

Chương này giải thích cách các toán tử khác nhau ảnh hưởng đến việc sử dụng index và cách đảm bảo index có thể được dùng cho nhiều truy vấn nhất có thể. Phần cuối trình bày các anti-pattern phổ biến và đưa ra những giải pháp thay thế có hiệu năng tốt hơn.
