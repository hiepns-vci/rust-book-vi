## Ảnh hưởng của tải hệ thống đến hiệu năng

Việc cân nhắc cách định nghĩa một index nhiều cột thường dừng lại ngay khi index được sử dụng cho truy vấn đang được tinh chỉnh. Tuy nhiên, optimizer không sử dụng một index vì đó là index “đúng” cho truy vấn, mà vì index đó hiệu quả hơn full table scan. Điều này không có nghĩa đó là index tối ưu cho truy vấn.

Ví dụ trước đã cho thấy khó khăn khi nhận ra thứ tự cột không đúng trong execution plan. Thông tin predicate thường bị ẩn rất kỹ, vì vậy bạn phải chủ động tìm kiếm thông tin đó để xác minh rằng index được sử dụng tối ưu.

Ví dụ, SQL Server Management Studio chỉ hiển thị thông tin predicate dưới dạng tool tip khi di chuyển con trỏ chuột lên operation của index (“hover”). Execution plan sau sử dụng index `SCALE_SLOW`; vì vậy, nó hiển thị điều kiện trên `ID2` dưới dạng filter predicate (chỉ là “Predicate”, không có Seek).

**Hình 3.3. Thông tin predicate dưới dạng tool tip**

![Hình 3.3. Thông tin predicate dưới dạng tool tip](images/fig-03-03.png)

Việc lấy thông tin predicate từ execution plan của MySQL hoặc PostgreSQL thậm chí còn rắc rối hơn. Phụ lục A ở trang 165 có thông tin chi tiết.

<!-- page 95 -->

Cho dù thông tin predicate có vẻ không đáng kể đến đâu trong execution plan, nó vẫn có ảnh hưởng lớn đến hiệu năng, đặc biệt khi hệ thống phát triển. Hãy nhớ rằng không chỉ khối lượng dữ liệu tăng lên mà tần suất truy cập cũng tăng. Đây lại là một tham số khác của hàm khả năng mở rộng.

Hình 3.4 biểu diễn response time dưới dạng một hàm của tần suất truy cập, trong khi khối lượng dữ liệu không đổi. Biểu đồ cho thấy thời gian thực thi của cùng truy vấn trước đó và luôn sử dụng section có khối lượng dữ liệu lớn nhất. Điều đó có nghĩa là điểm cuối cùng trong Hình 3.2 ở trang 81 tương ứng với điểm đầu tiên trong biểu đồ này.

**Hình 3.4. Khả năng mở rộng theo tải hệ thống**

![Hình 3.4. Khả năng mở rộng theo tải hệ thống](images/fig-03-04.png)

Đường nét đứt biểu diễn response time khi sử dụng index `SCALE_SLOW`. Response time tăng lên đến 32 giây nếu có 25 truy vấn chạy cùng lúc. So với response time khi không có tải nền, như trường hợp có thể xảy ra trong môi trường development của bạn, thời gian này dài gấp 30 lần. Ngay cả khi môi trường development có bản sao đầy đủ của database production, tải nền vẫn có thể khiến một truy vấn chạy chậm hơn nhiều trong môi trường production.

Đường liền biểu diễn response time khi sử dụng index `SCALE_FAST`; index này không có bất kỳ filter predicate nào. Response time vẫn thấp hơn nhiều so với hai giây ngay cả khi có 25 truy vấn chạy đồng thời.

> **Ghi chú**
>
> Việc kiểm tra execution plan *cẩn thận* mang lại độ tin cậy cao hơn so với các benchmark *hời hợt*.
>
> Một stress test đầy đủ vẫn đáng thực hiện, nhưng chi phí rất cao.

<!-- page 96 -->

Những response time đáng ngờ thường bị xem nhẹ trong quá trình development. Nguyên nhân chủ yếu là chúng ta kỳ vọng “phần cứng production mạnh hơn” sẽ mang lại hiệu năng tốt hơn. Thông thường, thực tế lại ngược lại vì hạ tầng production phức tạp hơn và tích lũy các latency không xuất hiện trong môi trường development. Ngay cả khi kiểm thử trên hạ tầng tương đương production, tải nền vẫn có thể tạo ra các response time khác nhau. Trong phần tiếp theo, chúng ta sẽ thấy rằng nhìn chung, việc kỳ vọng phản hồi nhanh hơn từ “phần cứng lớn hơn” là không hợp lý.
