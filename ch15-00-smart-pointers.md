<!-- source: https://doc.rust-lang.org/stable/book/ch15-00-smart-pointers.html -->

# Smart Pointer

Con trỏ (pointer) là một khái niệm chung chỉ một biến chứa một địa chỉ trong bộ nhớ. Địa chỉ này tham chiếu tới, hay “trỏ tới”, một dữ liệu nào đó khác. Loại con trỏ phổ biến nhất trong Rust là reference, thứ mà bạn đã học ở Chương 4. Reference được biểu thị bằng ký hiệu `&` và borrow giá trị mà chúng trỏ tới. Chúng không có khả năng đặc biệt nào ngoài việc tham chiếu tới dữ liệu, và chúng không tốn chi phí phụ (overhead) nào.

Ngược lại, *smart pointer* (con trỏ thông minh) là các cấu trúc dữ liệu hoạt động giống như một con trỏ nhưng có thêm metadata và các khả năng bổ sung. Khái niệm smart pointer không phải chỉ có ở Rust: smart pointer bắt nguồn từ C++ và cũng tồn tại trong các ngôn ngữ khác. Rust có nhiều loại smart pointer được định nghĩa trong thư viện chuẩn, cung cấp các chức năng vượt ra ngoài những gì reference cung cấp. Để khám phá khái niệm chung này, chúng ta sẽ xem một vài ví dụ khác nhau về smart pointer, bao gồm một type smart pointer *đếm tham chiếu* (reference counting). Con trỏ này cho phép dữ liệu có nhiều chủ sở hữu (owner) bằng cách theo dõi số lượng owner và, khi không còn owner nào, dọn dẹp dữ liệu đó.

Trong Rust, với khái niệm ownership và borrowing, còn có thêm một khác biệt giữa reference và smart pointer: trong khi reference chỉ borrow dữ liệu, thì trong nhiều trường hợp smart pointer *sở hữu* dữ liệu mà chúng trỏ tới.

Smart pointer thường được implement bằng struct. Khác với một struct thông thường, smart pointer implement các trait `Deref` và `Drop`. Trait `Deref` cho phép một instance của struct smart pointer hoạt động giống như một reference, nhờ đó bạn có thể viết code hoạt động được với cả reference lẫn smart pointer. Trait `Drop` cho phép bạn tùy chỉnh đoạn code được chạy khi một instance của smart pointer ra khỏi scope. Trong chương này, chúng ta sẽ thảo luận cả hai trait này và minh họa tại sao chúng quan trọng đối với smart pointer.

Vì smart pointer pattern là một design pattern tổng quát được dùng thường xuyên trong Rust, chương này sẽ không đề cập tới mọi smart pointer hiện có. Nhiều thư viện có smart pointer riêng của chúng, và bạn thậm chí có thể tự viết smart pointer của mình. Chúng ta sẽ đề cập tới những smart pointer phổ biến nhất trong thư viện chuẩn:

- `Box<T>`, để cấp phát giá trị trên heap
- `Rc<T>`, một type đếm tham chiếu cho phép nhiều ownership
- `Ref<T>` và `RefMut<T>`, được truy cập thông qua `RefCell<T>`, một type áp đặt các quy tắc borrowing lúc runtime thay vì lúc compile time

Ngoài ra, chúng ta sẽ đề cập tới pattern *interior mutability* (khả biến nội tại), trong đó một type immutable cung cấp một API để thay đổi một giá trị bên trong. Chúng ta cũng sẽ thảo luận về reference cycle (chu trình tham chiếu): chúng có thể gây rò rỉ bộ nhớ như thế nào và cách ngăn chặn chúng.

Hãy cùng bắt đầu!
