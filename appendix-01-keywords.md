<!-- source: https://doc.rust-lang.org/stable/book/appendix-01-keywords.html -->

## Phụ lục A: Từ khóa

Các danh sách sau chứa những từ khóa được ngôn ngữ Rust dành riêng cho việc sử dụng hiện tại hoặc trong tương lai. Vì vậy, chúng không thể được dùng làm định danh (identifier) (ngoại trừ dưới dạng raw identifier, như chúng ta sẽ bàn trong phần [“Raw identifier”](#raw-identifiers)). *Định danh* là tên của hàm, biến, tham số, field của struct, module, crate, hằng số, macro, giá trị static, attribute, type, trait hoặc lifetime.

### Các từ khóa đang được sử dụng

Sau đây là danh sách các từ khóa đang được sử dụng, kèm mô tả chức năng của chúng.

- **`as`**: Thực hiện ép kiểu nguyên thủy, phân định rõ trait cụ thể chứa một item, hoặc đổi tên item trong câu lệnh `use`.
- **`async`**: Trả về một `Future` thay vì block thread hiện tại.
- **`await`**: Tạm dừng thực thi cho đến khi kết quả của một `Future` sẵn sàng.
- **`break`**: Thoát khỏi vòng lặp ngay lập tức.
- **`const`**: Định nghĩa các item hằng hoặc các raw pointer hằng.
- **`continue`**: Tiếp tục sang lần lặp kế tiếp của vòng lặp.
- **`crate`**: Trong một đường dẫn module, tham chiếu tới gốc của crate (crate root).
- **`dyn`**: Dynamic dispatch (điều phối động) tới một trait object.
- **`else`**: Nhánh dự phòng cho các cấu trúc điều khiển luồng `if` và `if let`.
- **`enum`**: Định nghĩa một kiểu liệt kê (enumeration).
- **`extern`**: Liên kết một hàm hoặc biến bên ngoài.
- **`false`**: Literal Boolean false (sai).
- **`fn`**: Định nghĩa một hàm hoặc kiểu con trỏ hàm (function pointer).
- **`for`**: Lặp qua các phần tử từ một iterator, triển khai một trait, hoặc chỉ định một higher ranked lifetime.
- **`if`**: Rẽ nhánh dựa trên kết quả của một biểu thức điều kiện.
- **`impl`**: Triển khai chức năng vốn có (inherent) hoặc chức năng của trait.
- **`in`**: Một phần của cú pháp vòng lặp `for`.
- **`let`**: Bind (gắn) một biến.
- **`loop`**: Lặp vô điều kiện.
- **`match`**: So khớp một giá trị với các pattern.
- **`mod`**: Định nghĩa một module.
- **`move`**: Khiến một closure lấy ownership của mọi thứ nó capture.
- **`mut`**: Biểu thị tính khả biến (mutability) trong reference, raw pointer hoặc pattern binding.
- **`pub`**: Biểu thị khả năng truy cập public trong field của struct, khối `impl` hoặc module.
- **`ref`**: Bind theo reference.
- **`return`**: Trả về từ hàm.
- **`Self`**: Một type alias cho type mà chúng ta đang định nghĩa hoặc triển khai.
- **`self`**: Chủ thể của method hoặc module hiện tại.
- **`static`**: Biến toàn cục hoặc lifetime kéo dài suốt quá trình thực thi chương trình.
- **`struct`**: Định nghĩa một cấu trúc (structure).
- **`super`**: Module cha của module hiện tại.
- **`trait`**: Định nghĩa một trait.
- **`true`**: Literal Boolean true (đúng).
- **`type`**: Định nghĩa một type alias hoặc associated type.
- **`union`**: Định nghĩa một [union](https://doc.rust-lang.org/stable/reference/items/unions.html); chỉ là từ khóa khi được dùng trong khai báo union.
- **`unsafe`**: Biểu thị code, hàm, trait hoặc implementation unsafe.
- **`use`**: Đưa các ký hiệu (symbol) vào scope.
- **`where`**: Biểu thị các mệnh đề ràng buộc một type.
- **`while`**: Lặp có điều kiện dựa trên kết quả của một biểu thức.

### Các từ khóa được dành riêng cho tương lai

Các từ khóa sau chưa có chức năng nào nhưng được Rust dành riêng cho khả năng sử dụng trong tương lai:

- `abstract`
- `become`
- `box`
- `do`
- `final`
- `gen`
- `macro`
- `override`
- `priv`
- `try`
- `typeof`
- `unsized`
- `virtual`
- `yield`

### Raw identifier

*Raw identifier* (định danh thô) là cú pháp cho phép bạn dùng từ khóa ở những chỗ mà thông thường không được phép. Bạn dùng raw identifier bằng cách thêm tiền tố `r#` trước một từ khóa.

Ví dụ, `match` là một từ khóa. Nếu bạn thử compile hàm sau, vốn dùng `match` làm tên:

Tên file: src/main.rs

```rust
fn match(needle: &str, haystack: &str) -> bool {
    haystack.contains(needle)
}
```

bạn sẽ nhận được lỗi này:

```text
error: expected identifier, found keyword `match`
 --> src/main.rs:4:4
  |
4 | fn match(needle: &str, haystack: &str) -> bool {
  |    ^^^^^ expected identifier, found keyword
```

Lỗi cho thấy bạn không thể dùng từ khóa `match` làm định danh của hàm. Để dùng `match` làm tên hàm, bạn cần dùng cú pháp raw identifier, như sau:

Tên file: src/main.rs

```rust
fn r#match(needle: &str, haystack: &str) -> bool {
    haystack.contains(needle)
}

fn main() {
    assert!(r#match("foo", "foobar"));
}
```

Code này sẽ compile mà không có lỗi nào. Lưu ý tiền tố `r#` trên tên hàm ở chỗ định nghĩa cũng như ở chỗ hàm được gọi trong `main`.

Raw identifier cho phép bạn dùng bất kỳ từ nào bạn chọn làm định danh, kể cả khi từ đó tình cờ là một từ khóa được dành riêng. Điều này cho chúng ta nhiều tự do hơn khi chọn tên định danh, đồng thời cho phép chúng ta tích hợp với các chương trình viết bằng một ngôn ngữ mà những từ này không phải là từ khóa. Ngoài ra, raw identifier cho phép bạn dùng các thư viện được viết bằng một Rust edition khác với edition mà crate của bạn dùng. Ví dụ, `try` không phải là từ khóa trong edition 2015 nhưng lại là từ khóa trong các edition 2018, 2021 và 2024. Nếu bạn phụ thuộc vào một thư viện được viết bằng edition 2015 và có một hàm `try`, bạn sẽ cần dùng cú pháp raw identifier, trong trường hợp này là `r#try`, để gọi hàm đó từ code của bạn ở các edition sau này. Xem [Phụ lục E](appendix-05-editions.md) để biết thêm thông tin về các edition.
