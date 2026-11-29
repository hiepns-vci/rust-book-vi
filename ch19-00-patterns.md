<!-- source: https://doc.rust-lang.org/stable/book/ch19-00-patterns.html -->

# Pattern và Matching

Pattern là một cú pháp đặc biệt trong Rust dùng để so khớp (match) với cấu trúc của
các type, cả phức tạp lẫn đơn giản. Dùng pattern kết hợp với biểu thức `match` và các
cấu trúc khác giúp bạn kiểm soát tốt hơn luồng điều khiển của chương trình. Một
pattern bao gồm một số tổ hợp của các thành phần sau:

- Literal (giá trị hằng)
- Array, enum, struct hoặc tuple được destructure (phân rã)
- Biến
- Wildcard (ký tự đại diện)
- Placeholder (chỗ giữ chỗ)

Một số pattern ví dụ bao gồm `x`, `(a, 3)` và `Some(Color::Red)`. Trong những ngữ cảnh
mà pattern hợp lệ, các thành phần này mô tả hình dạng của dữ liệu. Sau đó chương trình
của chúng ta so khớp các giá trị với pattern để xác định xem nó có đúng hình dạng dữ
liệu để tiếp tục chạy một đoạn code cụ thể hay không.

Để dùng một pattern, chúng ta so sánh nó với một giá trị nào đó. Nếu pattern khớp với
giá trị, chúng ta dùng các phần của giá trị đó trong code của mình. Hãy nhớ lại các
biểu thức `match` ở Chương 6 có dùng pattern, chẳng hạn như ví dụ về máy phân loại đồng
xu. Nếu giá trị phù hợp với hình dạng của pattern, chúng ta có thể dùng các phần đã được
đặt tên. Nếu không, code gắn với pattern đó sẽ không chạy.

Chương này là tài liệu tham khảo về mọi thứ liên quan tới pattern. Chúng ta sẽ trình
bày những nơi hợp lệ để dùng pattern, sự khác biệt giữa pattern refutable (có thể không
khớp) và irrefutable (luôn khớp), và các loại cú pháp pattern khác nhau mà bạn có thể
gặp. Đến cuối chương, bạn sẽ biết cách dùng pattern để diễn đạt nhiều khái niệm một
cách rõ ràng.
