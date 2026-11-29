<!-- source: https://doc.rust-lang.org/stable/book/appendix-04-useful-development-tools.html -->

## Phụ lục D: Các công cụ phát triển hữu ích

Trong phụ lục này, chúng ta sẽ nói về một số công cụ phát triển hữu ích mà dự án Rust cung cấp. Chúng ta sẽ xem qua việc định dạng tự động, các cách nhanh chóng để áp dụng bản sửa cho cảnh báo, một linter, và việc tích hợp với IDE.

### Định dạng tự động với `rustfmt`

Công cụ `rustfmt` định dạng lại code của bạn theo phong cách code của cộng đồng. Nhiều dự án cộng tác dùng `rustfmt` để tránh tranh cãi về việc dùng phong cách nào khi viết Rust: mọi người đều định dạng code bằng công cụ này.

Các bản cài đặt Rust bao gồm `rustfmt` theo mặc định, nên hẳn bạn đã có sẵn các chương trình `rustfmt` và `cargo-fmt` trên hệ thống. Hai lệnh này tương tự như `rustc` và `cargo` ở chỗ `rustfmt` cho phép kiểm soát chi tiết hơn, còn `cargo-fmt` hiểu các quy ước của một dự án dùng Cargo. Để định dạng bất kỳ dự án Cargo nào, hãy nhập lệnh sau:

```console
$ cargo fmt
```

Chạy lệnh này sẽ định dạng lại toàn bộ code Rust trong crate hiện tại. Việc này chỉ nên thay đổi phong cách code, không thay đổi ngữ nghĩa của code. Để biết thêm thông tin về `rustfmt`, hãy xem [tài liệu của nó](https://github.com/rust-lang/rustfmt).

### Sửa code với `rustfix`

Công cụ `rustfix` đi kèm với các bản cài đặt Rust và có thể tự động sửa các cảnh báo của compiler khi có một cách rõ ràng để khắc phục vấn đề, nhiều khả năng đúng với điều bạn muốn. Có lẽ bạn đã từng thấy cảnh báo của compiler trước đây. Ví dụ, hãy xem code này:

Tên file: src/main.rs

```rust
fn main() {
    let mut x = 42;
    println!("{x}");
}
```

Ở đây, chúng ta định nghĩa biến `x` là mutable, nhưng thực ra chúng ta không bao giờ thay đổi nó. Rust cảnh báo chúng ta về điều đó:

```console
$ cargo build
   Compiling myprogram v0.1.0 (file:///projects/myprogram)
warning: variable does not need to be mutable
 --> src/main.rs:2:9
  |
2 |     let mut x = 0;
  |         ----^
  |         |
  |         help: remove this `mut`
  |
  = note: `#[warn(unused_mut)]` on by default
```

Cảnh báo gợi ý rằng chúng ta nên bỏ từ khóa `mut`. Chúng ta có thể tự động áp dụng gợi ý đó bằng công cụ `rustfix` thông qua việc chạy lệnh `cargo fix`:

```console
$ cargo fix
    Checking myprogram v0.1.0 (file:///projects/myprogram)
      Fixing src/main.rs (1 fix)
    Finished dev [unoptimized + debuginfo] target(s) in 0.59s
```

Khi xem lại *src/main.rs*, chúng ta sẽ thấy `cargo fix` đã thay đổi code:

Tên file: src/main.rs

```rust
fn main() {
    let x = 42;
    println!("{x}");
}
```

Biến `x` giờ là immutable, và cảnh báo không còn xuất hiện nữa.

Bạn cũng có thể dùng lệnh `cargo fix` để chuyển code của mình giữa các Rust edition khác nhau. Các edition được trình bày trong [Phụ lục E](appendix-05-editions.md).

### Thêm nhiều lint với Clippy

Công cụ Clippy là một tập hợp các lint để phân tích code của bạn, giúp bạn phát hiện các lỗi thường gặp và cải thiện code Rust. Clippy đi kèm với các bản cài đặt Rust tiêu chuẩn.

Để chạy các lint của Clippy trên bất kỳ dự án Cargo nào, hãy nhập lệnh sau:

```console
$ cargo clippy
```

Ví dụ, giả sử bạn viết một chương trình dùng giá trị xấp xỉ của một hằng số toán học, chẳng hạn như pi, như chương trình này:

Tên file: src/main.rs

```rust
fn main() {
    let x = 3.1415;
    let r = 8.0;
    println!("the area of the circle is {}", x * r * r);
}
```

Chạy `cargo clippy` trên dự án này sẽ cho ra lỗi sau:

```text
error: approximate value of `f{32, 64}::consts::PI` found
 --> src/main.rs:2:13
  |
2 |     let x = 3.1415;
  |             ^^^^^^
  |
  = note: `#[deny(clippy::approx_constant)]` on by default
  = help: consider using the constant directly
  = help: for further information visit https://rust-lang.github.io/rust-clippy/master/index.html#approx_constant
```

Lỗi này cho bạn biết rằng Rust đã định nghĩa sẵn một hằng số `PI` chính xác hơn, và chương trình của bạn sẽ đúng đắn hơn nếu bạn dùng hằng số đó thay thế. Khi đó bạn sẽ sửa code để dùng hằng số `PI`.

Code sau đây không gây ra lỗi hay cảnh báo nào từ Clippy:

Tên file: src/main.rs

```rust
fn main() {
    let x = std::f64::consts::PI;
    let r = 8.0;
    println!("the area of the circle is {}", x * r * r);
}
```

Để biết thêm thông tin về Clippy, hãy xem [tài liệu của nó](https://github.com/rust-lang/rust-clippy).

### Tích hợp IDE bằng `rust-analyzer`

Để hỗ trợ tích hợp với IDE, cộng đồng Rust khuyến nghị dùng [`rust-analyzer`](https://rust-analyzer.github.io). Công cụ này là một bộ tiện ích xoay quanh compiler, giao tiếp bằng [Language Server Protocol](http://langserver.org/), một đặc tả để các IDE và ngôn ngữ lập trình giao tiếp với nhau. Nhiều client khác nhau có thể dùng `rust-analyzer`, chẳng hạn như [plug-in Rust analyzer cho Visual Studio Code](https://marketplace.visualstudio.com/items?itemName=rust-lang.rust-analyzer).

Hãy truy cập [trang chủ](https://rust-analyzer.github.io) của dự án `rust-analyzer` để xem hướng dẫn cài đặt, sau đó cài đặt phần hỗ trợ language server trong IDE cụ thể của bạn. IDE của bạn sẽ có thêm các khả năng như tự động hoàn thành (autocompletion), nhảy tới định nghĩa (jump to definition) và hiển thị lỗi ngay trong dòng (inline error).
