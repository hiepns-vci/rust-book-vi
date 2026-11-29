<!-- source: https://doc.rust-lang.org/stable/book/ch14-05-extending-cargo.html -->

## Mở rộng Cargo bằng lệnh tùy chỉnh

Cargo được thiết kế để bạn có thể mở rộng nó bằng các subcommand mới mà không phải sửa đổi nó. Nếu một binary trong `$PATH` của bạn có tên là `cargo-something`, bạn có thể chạy nó như thể nó là một subcommand của Cargo bằng cách chạy `cargo something`. Các lệnh tùy chỉnh như thế này cũng được liệt kê khi bạn chạy `cargo --list`. Việc có thể dùng `cargo install` để cài đặt các phần mở rộng rồi chạy chúng y như các công cụ có sẵn của Cargo là một lợi ích cực kỳ tiện lợi từ thiết kế của Cargo!

## Tóm tắt

Chia sẻ code với Cargo và [crates.io](https://crates.io/) là một phần lý do khiến hệ sinh thái Rust hữu ích cho nhiều tác vụ khác nhau. Thư viện chuẩn của Rust nhỏ gọn và ổn định, nhưng các crate rất dễ chia sẻ, sử dụng và cải tiến theo một lộ trình thời gian khác với lộ trình của ngôn ngữ. Đừng ngại chia sẻ những đoạn code hữu ích với bạn lên [crates.io](https://crates.io/); rất có thể nó cũng sẽ hữu ích với người khác!
