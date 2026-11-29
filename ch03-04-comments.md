<!-- source: https://doc.rust-lang.org/stable/book/ch03-04-comments.html -->

## Chú thích (Comments)

Mọi lập trình viên đều cố gắng làm cho code của mình dễ hiểu, nhưng đôi khi cần có thêm lời giải thích. Trong những trường hợp này, lập trình viên để lại *chú thích* (comment) trong mã nguồn — compiler sẽ bỏ qua chúng, nhưng những người đọc mã nguồn có thể thấy chúng hữu ích.

Đây là một chú thích đơn giản:

```rust
// hello, world
```

Trong Rust, phong cách chú thích chuẩn (idiomatic) bắt đầu một chú thích bằng hai dấu gạch chéo, và chú thích kéo dài đến cuối dòng. Với những chú thích dài hơn một dòng, bạn cần thêm `//` ở mỗi dòng, như sau:

```rust
// So we're doing something complicated here, long enough that we need
// multiple lines of comments to do it! Whew! Hopefully, this comment will
// explain what's going on.
```

Chú thích cũng có thể được đặt ở cuối các dòng chứa code:

Tên file: src/main.rs

```rust
fn main() {
    let lucky_number = 7; // I'm feeling lucky today
}
```

Nhưng bạn sẽ thường thấy chúng được dùng theo dạng này hơn, với chú thích nằm trên một dòng riêng phía trên đoạn code mà nó giải thích:

Tên file: src/main.rs

```rust
fn main() {
    // I'm feeling lucky today
    let lucky_number = 7;
}
```

Rust còn có một loại chú thích khác là documentation comment (chú thích tài liệu), mà chúng ta sẽ thảo luận trong phần [“Xuất bản một crate lên Crates.io”](ch14-02-publishing-to-crates-io.md) ở Chương 14.
