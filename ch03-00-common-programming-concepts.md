<!-- source: https://doc.rust-lang.org/stable/book/ch03-00-common-programming-concepts.html -->

# Các khái niệm lập trình phổ biến

Chương này đề cập đến các khái niệm xuất hiện trong hầu hết mọi ngôn ngữ lập trình
và cách chúng hoạt động trong Rust. Nhiều ngôn ngữ lập trình có rất nhiều điểm chung ở
phần cốt lõi. Không khái niệm nào được trình bày trong chương này là độc quyền của Rust,
nhưng chúng ta sẽ thảo luận về chúng trong ngữ cảnh của Rust và giải thích các quy ước
xoay quanh việc sử dụng chúng.

Cụ thể, bạn sẽ học về biến, các type cơ bản, hàm, comment
và luồng điều khiển (control flow). Những nền tảng này sẽ có mặt trong mọi chương trình Rust, và học
chúng sớm sẽ cho bạn một nền móng vững chắc để bắt đầu.

#### Từ khóa (Keywords)

Ngôn ngữ Rust có một tập hợp các *từ khóa* (keyword) được dành riêng cho
ngôn ngữ sử dụng, giống như trong các ngôn ngữ khác. Hãy nhớ rằng bạn không thể dùng
những từ này làm tên biến hay tên hàm. Phần lớn các từ khóa có
ý nghĩa đặc biệt, và bạn sẽ dùng chúng để thực hiện nhiều tác vụ khác nhau trong các chương trình
Rust của mình; một số ít hiện chưa có chức năng nào gắn với chúng nhưng đã
được dành riêng cho các chức năng có thể sẽ được thêm vào Rust trong tương lai. Bạn
có thể tìm danh sách các từ khóa trong [Phụ lục A](appendix-01-keywords.md).
