<!-- source: https://doc.rust-lang.org/stable/book/ch13-00-functional-features.html -->

# Các tính năng của ngôn ngữ hàm: Iterator và Closure

Thiết kế của Rust lấy cảm hứng từ nhiều ngôn ngữ và kỹ thuật có sẵn, và một ảnh
hưởng quan trọng là *lập trình hàm* (functional programming). Lập trình theo phong
cách hàm thường bao gồm việc dùng hàm như giá trị bằng cách truyền chúng làm đối số,
trả về chúng từ các hàm khác, gán chúng cho biến để thực thi sau, và những việc
tương tự.

Trong chương này, chúng ta sẽ không tranh luận về việc lập trình hàm là gì hay không
phải là gì, mà thay vào đó sẽ thảo luận một số tính năng của Rust tương tự với các
tính năng trong nhiều ngôn ngữ thường được gọi là ngôn ngữ hàm.

Cụ thể hơn, chúng ta sẽ tìm hiểu:

- *Closure*, một cấu trúc giống hàm mà bạn có thể lưu trong một biến
- *Iterator*, một cách xử lý một chuỗi các phần tử
- Cách dùng closure và iterator để cải thiện dự án I/O ở Chương 12
- Hiệu năng của closure và iterator (tiết lộ trước: chúng nhanh hơn bạn nghĩ đấy!)

Chúng ta đã tìm hiểu một số tính năng khác của Rust, chẳng hạn pattern matching và
enum, cũng chịu ảnh hưởng từ phong cách hàm. Vì thành thạo closure và iterator là một
phần quan trọng để viết code Rust nhanh và idiomatic, chúng ta sẽ dành trọn chương
này cho chúng.
