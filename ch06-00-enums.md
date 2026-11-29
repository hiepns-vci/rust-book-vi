<!-- source: https://doc.rust-lang.org/stable/book/ch06-00-enums.html -->

# Enum và Pattern Matching

Trong chương này, chúng ta sẽ tìm hiểu về enumeration (kiểu liệt kê), còn được gọi là *enum*.
Enum cho phép bạn định nghĩa một kiểu bằng cách liệt kê các variant có thể có của nó. Đầu tiên,
chúng ta sẽ định nghĩa và dùng một enum để cho thấy enum có thể mã hóa ý nghĩa cùng với
dữ liệu như thế nào. Tiếp theo, chúng ta sẽ khám phá một enum đặc biệt hữu ích tên là `Option`,
biểu thị rằng một giá trị có thể là một thứ gì đó hoặc không là gì cả. Sau đó, chúng ta sẽ xem
cách pattern matching trong biểu thức `match` giúp dễ dàng chạy code khác nhau
cho các giá trị khác nhau của một enum. Cuối cùng, chúng ta sẽ tìm hiểu cách cấu trúc `if let`
là một idiom tiện lợi và ngắn gọn khác để xử lý enum trong
code của bạn.
