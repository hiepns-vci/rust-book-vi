<!-- source: https://doc.rust-lang.org/stable/book/ch19-02-refutability.html -->

## Refutability: Liệu một pattern có thể không khớp hay không

Pattern có hai dạng: refutable (có thể bác bỏ) và irrefutable (không thể bác bỏ). Những pattern sẽ khớp với bất kỳ giá trị nào có thể được truyền vào là *irrefutable*. Một ví dụ là `x` trong câu lệnh `let x = 5;`, vì `x` khớp với mọi thứ và do đó không thể không khớp. Những pattern có thể không khớp với một giá trị khả dĩ nào đó là *refutable*. Một ví dụ là `Some(x)` trong biểu thức `if let Some(x) = a_value`, vì nếu giá trị trong biến `a_value` là `None` thay vì `Some`, pattern `Some(x)` sẽ không khớp.

Tham số hàm, câu lệnh `let`, và vòng lặp `for` chỉ có thể chấp nhận pattern irrefutable vì chương trình không thể làm gì có ý nghĩa khi giá trị không khớp. Các biểu thức `if let` và `while let` cùng câu lệnh `let...else` chấp nhận cả pattern refutable lẫn irrefutable, nhưng compiler sẽ cảnh báo đối với pattern irrefutable vì, theo định nghĩa, chúng được thiết kế để xử lý khả năng thất bại: chức năng của một câu điều kiện nằm ở khả năng hành xử khác nhau tùy thuộc vào thành công hay thất bại.

Nhìn chung, bạn không cần phải lo lắng về sự phân biệt giữa pattern refutable và irrefutable; tuy nhiên, bạn cần quen thuộc với khái niệm refutability để có thể phản ứng khi thấy nó trong một thông báo lỗi. Trong những trường hợp đó, bạn sẽ cần thay đổi hoặc pattern, hoặc cấu trúc mà bạn đang dùng pattern cùng, tùy thuộc vào hành vi mong muốn của code.

Hãy xem một ví dụ về điều gì xảy ra khi chúng ta cố dùng một pattern refutable ở nơi Rust yêu cầu pattern irrefutable và ngược lại. Listing 19-8 cho thấy một câu lệnh `let`, nhưng với pattern, chúng ta đã chỉ định `Some(x)`, một pattern refutable. Như bạn có thể đoán, đoạn code này sẽ không biên dịch được.

```rust
    let Some(x) = some_option_value;
```

[Listing 19-8](#listing-19-8): Cố gắng dùng một pattern refutable với `let`

Nếu `some_option_value` là một giá trị `None`, nó sẽ không khớp với pattern `Some(x)`, nghĩa là pattern này là refutable. Tuy nhiên, câu lệnh `let` chỉ có thể chấp nhận một pattern irrefutable vì không có gì hợp lệ mà code có thể làm với một giá trị `None`. Tại compile time, Rust sẽ phàn nàn rằng chúng ta đã cố dùng một pattern refutable ở nơi yêu cầu pattern irrefutable:

```console
$ cargo run
   Compiling patterns v0.1.0 (file:///projects/patterns)
error[E0005]: refutable pattern in local binding
 --> src/main.rs:3:9
  |
3 |     let Some(x) = some_option_value;
  |         ^^^^^^^ pattern `None` not covered
  |
  = note: `let` bindings require an "irrefutable pattern", like a `struct` or an `enum` with only one variant
  = note: for more information, visit https://doc.rust-lang.org/book/ch19-02-refutability.html
  = note: the matched value is of type `Option<i32>`
help: you might want to use `let...else` to handle the variant that isn't matched
  |
3 |     let Some(x) = some_option_value else { todo!() };
  |                                     ++++++++++++++++

For more information about this error, try `rustc --explain E0005`.
error: could not compile `patterns` (bin "patterns") due to 1 previous error
```

Vì chúng ta đã không bao phủ (và cũng không thể bao phủ!) mọi giá trị hợp lệ bằng pattern `Some(x)`, Rust tạo ra lỗi compiler là hoàn toàn đúng đắn.

Nếu chúng ta có một pattern refutable ở nơi cần pattern irrefutable, chúng ta có thể sửa bằng cách thay đổi code sử dụng pattern đó: thay vì dùng `let`, chúng ta có thể dùng `let...else`. Khi đó, nếu pattern không khớp, code trong cặp ngoặc nhọn sẽ xử lý giá trị. Listing 19-9 cho thấy cách sửa code trong Listing 19-8.

```rust
    let Some(x) = some_option_value else {
        return;
    };
```

[Listing 19-9](#listing-19-9): Dùng `let...else` và một block với pattern refutable thay vì `let`

Chúng ta đã cho code một lối thoát! Đoạn code này hoàn toàn hợp lệ, mặc dù điều đó có nghĩa là chúng ta không thể dùng một pattern irrefutable mà không nhận cảnh báo. Nếu chúng ta đưa cho `let...else` một pattern luôn khớp, chẳng hạn như `x`, như trong Listing 19-10, compiler sẽ đưa ra một cảnh báo.

```rust
    let x = 5 else {
        return;
    };
```

[Listing 19-10](#listing-19-10): Cố gắng dùng một pattern irrefutable với `let...else`

Rust phàn nàn rằng dùng `let...else` với một pattern irrefutable là vô nghĩa vì nhánh `else` sẽ không bao giờ được chạy tới:

```console
$ cargo run
   Compiling patterns v0.1.0 (file:///projects/patterns)
warning: unreachable `else` clause
 --> src/main.rs:2:15
  |
2 |     let x = 5 else {
  |     --------- ^^^^
  |     |
  |     assigning to binding pattern will always succeed
  |
  = note: this pattern always matches, so the else clause is unreachable
  = note: `#[warn(irrefutable_let_patterns)]` on by default

warning: `patterns` (bin "patterns") generated 1 warning
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.39s
     Running `target/debug/patterns`
```

Vì lý do này, các nhánh match phải dùng pattern refutable, ngoại trừ nhánh cuối cùng, nhánh này nên khớp với mọi giá trị còn lại bằng một pattern irrefutable. Rust cho phép chúng ta dùng một pattern irrefutable trong một `match` chỉ có một nhánh, nhưng cú pháp này không đặc biệt hữu ích và có thể được thay bằng một câu lệnh `let` đơn giản hơn.

Giờ bạn đã biết nơi dùng pattern và sự khác biệt giữa pattern refutable và irrefutable, hãy cùng tìm hiểu toàn bộ cú pháp mà chúng ta có thể dùng để tạo pattern.
