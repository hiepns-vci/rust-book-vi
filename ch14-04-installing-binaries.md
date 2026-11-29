<!-- source: https://doc.rust-lang.org/stable/book/ch14-04-installing-binaries.html -->

## Cài đặt binary với `cargo install`

Lệnh `cargo install` cho phép bạn cài đặt và dùng các binary crate trên máy cục bộ. Lệnh này không nhằm thay thế các package của hệ thống; nó được thiết kế như một cách tiện lợi để các lập trình viên Rust cài đặt những công cụ mà người khác đã chia sẻ trên [crates.io](https://crates.io/). Lưu ý rằng bạn chỉ có thể cài đặt những package có binary target. Một *binary target* là chương trình có thể chạy được, được tạo ra nếu crate có file *src/main.rs* hoặc một file khác được chỉ định là binary, trái ngược với library target vốn không tự chạy được nhưng phù hợp để đưa vào bên trong các chương trình khác. Thông thường, các crate có thông tin trong file README về việc crate đó là một thư viện, có binary target, hay cả hai.

Tất cả các binary được cài đặt bằng `cargo install` đều được lưu trong thư mục *bin* của thư mục gốc cài đặt (installation root). Nếu bạn cài Rust bằng *rustup.rs* và không có cấu hình tùy chỉnh nào, thư mục này sẽ là *$HOME/.cargo/bin*. Hãy đảm bảo thư mục này nằm trong `$PATH` của bạn để có thể chạy các chương trình đã cài đặt bằng `cargo install`.

Ví dụ, ở Chương 12 chúng ta đã nhắc rằng có một implementation bằng Rust của công cụ `grep` tên là `ripgrep` dùng để tìm kiếm trong file. Để cài đặt `ripgrep`, chúng ta có thể chạy lệnh sau:

```console
$ cargo install ripgrep
    Updating crates.io index
  Downloaded ripgrep v14.1.1
  Downloaded 1 crate (213.6 KB) in 0.40s
  Installing ripgrep v14.1.1
--snip--
   Compiling grep v0.3.2
    Finished `release` profile [optimized + debuginfo] target(s) in 6.73s
  Installing ~/.cargo/bin/rg
   Installed package `ripgrep v14.1.1` (executable `rg`)
```

Dòng áp chót của output cho thấy vị trí và tên của binary đã được cài đặt, trong trường hợp của `ripgrep` là `rg`. Miễn là thư mục cài đặt nằm trong `$PATH` của bạn như đã đề cập trước đó, bạn có thể chạy `rg --help` và bắt đầu dùng một công cụ tìm kiếm file nhanh hơn, "đậm chất Rust" hơn!
