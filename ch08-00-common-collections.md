<!-- source: https://doc.rust-lang.org/stable/book/ch08-00-common-collections.html -->

# Các collection thông dụng

Thư viện chuẩn của Rust bao gồm một số cấu trúc dữ liệu rất hữu ích được gọi là *collection* (tập hợp). Hầu hết các kiểu dữ liệu khác biểu diễn một giá trị cụ thể, nhưng collection có thể chứa nhiều giá trị. Không giống như các type array và tuple có sẵn, dữ liệu mà các collection này trỏ tới được lưu trên heap, nghĩa là lượng dữ liệu không cần được biết tại compile time và có thể tăng hoặc giảm khi chương trình chạy. Mỗi loại collection có khả năng và chi phí khác nhau, và việc chọn loại phù hợp cho tình huống hiện tại là một kỹ năng mà bạn sẽ phát triển theo thời gian. Trong chương này, chúng ta sẽ bàn về ba collection được dùng rất thường xuyên trong các chương trình Rust:

- Một *vector* cho phép bạn lưu một số lượng giá trị thay đổi được, nằm cạnh nhau.
- Một *string* là một collection các ký tự. Chúng ta đã đề cập đến type `String` trước đây, nhưng trong chương này, chúng ta sẽ nói về nó một cách chi tiết.
- Một *hash map* cho phép bạn gắn một giá trị với một khóa (key) cụ thể. Nó là một cách triển khai cụ thể của một cấu trúc dữ liệu tổng quát hơn gọi là *map*.

Để tìm hiểu về các loại collection khác mà thư viện chuẩn cung cấp, hãy xem [tài liệu](https://doc.rust-lang.org/stable/std/collections/index.html).

Chúng ta sẽ bàn về cách tạo và cập nhật vector, string và hash map, cũng như điều gì làm cho mỗi loại trở nên đặc biệt.
