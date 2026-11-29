<!-- source: https://doc.rust-lang.org/stable/book/ch04-02-references-and-borrowing.html -->

## Reference và borrowing (References and Borrowing)

Vấn đề với đoạn code dùng tuple trong Listing 4-5 là chúng ta phải trả `String` về cho hàm gọi để vẫn có thể dùng `String` sau lời gọi `calculate_length`, vì `String` đã bị move vào `calculate_length`. Thay vào đó, chúng ta có thể cung cấp một reference (tham chiếu) tới giá trị `String`. Một reference giống như một pointer ở chỗ nó là một địa chỉ mà chúng ta có thể đi theo để truy cập dữ liệu được lưu tại địa chỉ đó; dữ liệu đó thuộc sở hữu của một biến khác. Không giống pointer, một reference được đảm bảo luôn trỏ tới một giá trị hợp lệ của một kiểu cụ thể trong suốt thời gian tồn tại của reference đó.

Đây là cách bạn định nghĩa và sử dụng một hàm `calculate_length` nhận một reference tới một đối tượng làm tham số thay vì nhận ownership của giá trị:

Tên file: src/main.rs

```rust
fn main() {
    let s1 = String::from("hello");

    let len = calculate_length(&s1);

    println!("The length of '{s1}' is {len}.");
}

fn calculate_length(s: &String) -> usize {
    s.len()
}
```

Trước tiên, hãy để ý rằng toàn bộ code tuple trong phần khai báo biến và giá trị trả về của hàm đã biến mất. Thứ hai, lưu ý rằng chúng ta truyền `&s1` vào `calculate_length` và, trong định nghĩa của nó, chúng ta nhận `&String` thay vì `String`. Các dấu và (`&`) này biểu thị reference, và chúng cho phép bạn tham chiếu tới một giá trị nào đó mà không nhận ownership của nó. Hình 4-6 mô tả khái niệm này.

![Ba bảng: bảng của s chỉ chứa một pointer trỏ tới bảng của s1. Bảng của s1 chứa dữ liệu trên stack của s1 và trỏ tới dữ liệu chuỗi trên heap.](https://doc.rust-lang.org/stable/book/img/trpl04-06.svg)

Hình 4-6: Sơ đồ `&String` `s` trỏ tới `String` `s1`

Lưu ý: Ngược lại với việc tham chiếu bằng `&` là *dereferencing* (giải tham chiếu), được thực hiện bằng toán tử dereference `*`. Chúng ta sẽ thấy một số cách dùng toán tử dereference trong Chương 8 và thảo luận chi tiết về dereferencing trong Chương 15.

Hãy xem kỹ hơn lời gọi hàm ở đây:

```rust
    let s1 = String::from("hello");

    let len = calculate_length(&s1);
```

Cú pháp `&s1` cho phép chúng ta tạo một reference *tham chiếu* tới giá trị của `s1` nhưng không sở hữu nó. Vì reference không sở hữu giá trị, giá trị mà nó trỏ tới sẽ không bị drop khi reference ngừng được sử dụng.

Tương tự, signature của hàm dùng `&` để chỉ ra rằng kiểu của tham số `s` là một reference. Hãy thêm một vài chú thích giải thích:

```rust
fn calculate_length(s: &String) -> usize { // s is a reference to a String
    s.len()
} // Here, s goes out of scope. But because s does not have ownership of what
  // it refers to, the String is not dropped.
```

Scope mà biến `s` hợp lệ cũng giống như scope của bất kỳ tham số hàm nào, nhưng giá trị mà reference trỏ tới không bị drop khi `s` ngừng được sử dụng, vì `s` không có ownership. Khi hàm nhận reference làm tham số thay vì giá trị thực, chúng ta sẽ không cần trả lại giá trị để trao trả ownership, vì chúng ta chưa bao giờ có ownership.

Chúng ta gọi hành động tạo một reference là *borrowing* (mượn). Giống như ngoài đời thực, nếu một người sở hữu một thứ gì đó, bạn có thể mượn nó từ họ. Khi dùng xong, bạn phải trả lại. Bạn không sở hữu nó.

Vậy, điều gì xảy ra nếu chúng ta cố thay đổi thứ mà mình đang mượn? Hãy thử đoạn code trong Listing 4-6. Tiết lộ trước: Nó không hoạt động!

Tên file: src/main.rs

```rust
fn main() {
    let s = String::from("hello");

    change(&s);
}

fn change(some_string: &String) {
    some_string.push_str(", world");
}
```

[Listing 4-6](#listing-4-6): Cố gắng thay đổi một giá trị đang được mượn

Đây là lỗi:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0596]: cannot borrow `*some_string` as mutable, as it is behind a `&` reference
 --> src/main.rs:8:5
  |
8 |     some_string.push_str(", world");
  |     ^^^^^^^^^^^ `some_string` is a `&` reference, so it cannot be borrowed as mutable
  |
help: consider changing this to be a mutable reference
  |
7 | fn change(some_string: &mut String) {
  |                         +++

For more information about this error, try `rustc --explain E0596`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Cũng như biến mặc định là immutable, reference cũng vậy. Chúng ta không được phép thay đổi thứ mà chúng ta chỉ có reference tới.

### Mutable reference (Mutable References)

Chúng ta có thể sửa code trong Listing 4-6 để cho phép thay đổi một giá trị đang được mượn chỉ với vài chỉnh sửa nhỏ, bằng cách dùng *mutable reference* (reference khả biến) thay thế:

Tên file: src/main.rs

```rust
fn main() {
    let mut s = String::from("hello");

    change(&mut s);
}

fn change(some_string: &mut String) {
    some_string.push_str(", world");
}
```

Trước tiên, chúng ta đổi `s` thành `mut`. Sau đó, chúng ta tạo một mutable reference bằng `&mut s` tại chỗ gọi hàm `change` và cập nhật signature của hàm để nhận một mutable reference với `some_string: &mut String`. Điều này làm rõ ràng rằng hàm `change` sẽ thay đổi giá trị mà nó mượn.

Mutable reference có một hạn chế lớn: Nếu bạn có một mutable reference tới một giá trị, bạn không thể có bất kỳ reference nào khác tới giá trị đó. Đoạn code sau cố tạo hai mutable reference tới `s` sẽ thất bại:

Tên file: src/main.rs

```rust
    let mut s = String::from("hello");

    let r1 = &mut s;
    let r2 = &mut s;

    println!("{r1}, {r2}");
```

Đây là lỗi:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0499]: cannot borrow `s` as mutable more than once at a time
 --> src/main.rs:5:14
  |
4 |     let r1 = &mut s;
  |              ------ first mutable borrow occurs here
5 |     let r2 = &mut s;
  |              ^^^^^^ second mutable borrow occurs here
6 |
7 |     println!("{r1}, {r2}");
  |                -- first borrow later used here

For more information about this error, try `rustc --explain E0499`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Lỗi này cho biết đoạn code không hợp lệ vì chúng ta không thể mượn `s` dưới dạng mutable nhiều hơn một lần cùng lúc. Lần mượn mutable đầu tiên nằm trong `r1` và phải kéo dài cho đến khi nó được dùng trong `println!`, nhưng giữa lúc tạo mutable reference đó và lúc sử dụng nó, chúng ta lại cố tạo một mutable reference khác trong `r2` mượn cùng dữ liệu với `r1`.

Hạn chế ngăn nhiều mutable reference tới cùng một dữ liệu tại cùng một thời điểm cho phép thay đổi dữ liệu nhưng theo một cách được kiểm soát rất chặt chẽ. Đây là điều mà các Rustacean mới thường gặp khó khăn, vì hầu hết các ngôn ngữ cho phép bạn thay đổi dữ liệu bất cứ khi nào bạn muốn. Lợi ích của hạn chế này là Rust có thể ngăn chặn data race tại compile time. Một *data race* tương tự như race condition và xảy ra khi có ba hành vi sau:

- Hai hoặc nhiều pointer truy cập cùng một dữ liệu tại cùng một thời điểm.
- Ít nhất một trong các pointer đang được dùng để ghi vào dữ liệu.
- Không có cơ chế nào được dùng để đồng bộ hóa việc truy cập dữ liệu.

Data race gây ra hành vi không xác định (undefined behavior) và có thể khó chẩn đoán và sửa khi bạn cố truy tìm chúng tại runtime; Rust ngăn chặn vấn đề này bằng cách từ chối biên dịch code có data race!

Như thường lệ, chúng ta có thể dùng cặp ngoặc nhọn để tạo một scope mới, cho phép có nhiều mutable reference, chỉ là không *đồng thời*:

```rust
    let mut s = String::from("hello");

    {
        let r1 = &mut s;
    } // r1 goes out of scope here, so we can make a new reference with no problems.

    let r2 = &mut s;
```

Rust áp dụng một quy tắc tương tự cho việc kết hợp mutable reference và immutable reference. Đoạn code sau dẫn đến lỗi:

```rust
    let mut s = String::from("hello");

    let r1 = &s; // no problem
    let r2 = &s; // no problem
    let r3 = &mut s; // BIG PROBLEM

    println!("{r1}, {r2}, and {r3}");
```

Đây là lỗi:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0502]: cannot borrow `s` as mutable because it is also borrowed as immutable
 --> src/main.rs:6:14
  |
4 |     let r1 = &s; // no problem
  |              -- immutable borrow occurs here
5 |     let r2 = &s; // no problem
6 |     let r3 = &mut s; // BIG PROBLEM
  |              ^^^^^^ mutable borrow occurs here
7 |
8 |     println!("{r1}, {r2}, and {r3}");
  |                -- immutable borrow later used here

For more information about this error, try `rustc --explain E0502`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Phù! Chúng ta *cũng* không thể có một mutable reference trong khi đang có một immutable reference tới cùng một giá trị.

Người dùng một immutable reference không hề mong đợi giá trị đột nhiên thay đổi ngay dưới tay họ! Tuy nhiên, nhiều immutable reference thì được phép, vì người chỉ đọc dữ liệu thì không có khả năng ảnh hưởng tới việc đọc dữ liệu của bất kỳ ai khác.

Lưu ý rằng scope của một reference bắt đầu từ nơi nó được tạo ra và kéo dài đến lần cuối cùng reference đó được sử dụng. Ví dụ, đoạn code sau sẽ biên dịch được vì lần sử dụng cuối cùng của các immutable reference là trong `println!`, trước khi mutable reference được tạo ra:

```rust
    let mut s = String::from("hello");

    let r1 = &s; // no problem
    let r2 = &s; // no problem
    println!("{r1} and {r2}");
    // Variables r1 and r2 will not be used after this point.

    let r3 = &mut s; // no problem
    println!("{r3}");
```

Scope của các immutable reference `r1` và `r2` kết thúc sau `println!` nơi chúng được dùng lần cuối, tức là trước khi mutable reference `r3` được tạo ra. Các scope này không chồng lấn nhau, nên đoạn code này được phép: Compiler có thể nhận biết rằng reference không còn được sử dụng tại một thời điểm trước khi kết thúc scope.

Mặc dù đôi khi các lỗi borrowing có thể gây bực bội, hãy nhớ rằng đó là Rust compiler đang chỉ ra một bug tiềm ẩn từ sớm (tại compile time thay vì tại runtime) và cho bạn thấy chính xác vấn đề nằm ở đâu. Nhờ vậy, bạn không phải truy tìm xem tại sao dữ liệu của mình không như bạn nghĩ.

### Dangling reference (Dangling References)

Trong các ngôn ngữ có pointer, rất dễ vô tình tạo ra một *dangling pointer* (con trỏ treo) — một pointer tham chiếu tới một vị trí trong bộ nhớ có thể đã được giao cho ai khác — bằng cách giải phóng một vùng bộ nhớ trong khi vẫn giữ lại pointer tới vùng bộ nhớ đó. Ngược lại, trong Rust, compiler đảm bảo rằng reference sẽ không bao giờ là dangling reference: Nếu bạn có một reference tới một dữ liệu nào đó, compiler sẽ đảm bảo rằng dữ liệu đó sẽ không ra khỏi scope trước khi reference tới dữ liệu đó ra khỏi scope.

Hãy thử tạo một dangling reference để xem Rust ngăn chặn chúng bằng lỗi compile-time như thế nào:

Tên file: src/main.rs

```rust
fn main() {
    let reference_to_nothing = dangle();
}

fn dangle() -> &String {
    let s = String::from("hello");

    &s
}
```

Đây là lỗi:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0106]: missing lifetime specifier
 --> src/main.rs:5:16
  |
5 | fn dangle() -> &String {
  |                ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but there is no value for it to be borrowed from
help: consider using the `'static` lifetime, but this is uncommon unless you're returning a borrowed value from a `const` or a `static`
  |
5 | fn dangle() -> &'static String {
  |                 +++++++
help: instead, you are more likely to want to return an owned value
  |
5 - fn dangle() -> &String {
5 + fn dangle() -> String {
  |

For more information about this error, try `rustc --explain E0106`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Thông báo lỗi này đề cập đến một tính năng mà chúng ta chưa tìm hiểu: lifetime. Chúng ta sẽ thảo luận chi tiết về lifetime trong Chương 10. Nhưng nếu bạn bỏ qua những phần nói về lifetime, thông báo này có chứa chìa khóa giải thích tại sao đoạn code này có vấn đề:

```text
this function's return type contains a borrowed value, but there is no value
for it to be borrowed from
```

Hãy xem kỹ hơn chính xác điều gì đang xảy ra ở từng giai đoạn trong code `dangle` của chúng ta:

Tên file: src/main.rs

```rust
fn dangle() -> &String { // dangle returns a reference to a String

    let s = String::from("hello"); // s is a new String

    &s // we return a reference to the String, s
} // Here, s goes out of scope and is dropped, so its memory goes away.
  // Danger!
```

Vì `s` được tạo bên trong `dangle`, khi code của `dangle` kết thúc, `s` sẽ bị giải phóng. Nhưng chúng ta lại cố trả về một reference tới nó. Điều đó có nghĩa là reference này sẽ trỏ tới một `String` không hợp lệ. Như vậy là không ổn! Rust sẽ không cho phép chúng ta làm điều này.

Giải pháp ở đây là trả về trực tiếp `String`:

```rust
fn no_dangle() -> String {
    let s = String::from("hello");

    s
}
```

Cách này hoạt động mà không gặp vấn đề gì. Ownership được move ra ngoài, và không có gì bị giải phóng.

### Các quy tắc của reference (The Rules of References)

Hãy tóm tắt lại những gì chúng ta đã thảo luận về reference:

- Tại bất kỳ thời điểm nào, bạn có thể có *hoặc* một mutable reference *hoặc* bất kỳ số lượng immutable reference nào.
- Reference phải luôn hợp lệ.

Tiếp theo, chúng ta sẽ xem xét một loại reference khác: slice.
