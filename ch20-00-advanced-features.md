<!-- source: https://doc.rust-lang.org/stable/book/ch20-00-advanced-features.html -->

# Các tính năng nâng cao

Đến giờ, bạn đã học những phần được dùng phổ biến nhất của ngôn ngữ lập trình Rust. Trước khi làm thêm một dự án nữa ở Chương 21, chúng ta sẽ xem xét một vài khía cạnh của ngôn ngữ mà thỉnh thoảng bạn có thể gặp nhưng có lẽ không dùng hằng ngày. Bạn có thể dùng chương này làm tài liệu tham khảo khi gặp bất kỳ điều gì chưa biết. Các tính năng được đề cập ở đây hữu ích trong những tình huống rất cụ thể. Dù có thể bạn không thường xuyên dùng đến chúng, chúng tôi muốn đảm bảo bạn nắm được tất cả các tính năng mà Rust cung cấp.

Trong chương này, chúng ta sẽ tìm hiểu:

- Unsafe Rust: Cách từ bỏ một số đảm bảo của Rust và tự chịu trách nhiệm duy trì thủ công những đảm bảo đó
- Trait nâng cao: Associated type, tham số type mặc định, cú pháp fully qualified, supertrait, và newtype pattern trong mối liên hệ với trait
- Type nâng cao: Thêm về newtype pattern, type alias, never type, và dynamically sized type
- Hàm và closure nâng cao: Con trỏ hàm (function pointer) và trả về closure
- Macro: Những cách định nghĩa code mà sẽ định nghĩa thêm code khác tại compile time

Đây là cả một kho tính năng của Rust, ai cũng sẽ tìm thấy thứ gì đó cho mình! Hãy cùng bắt đầu!
