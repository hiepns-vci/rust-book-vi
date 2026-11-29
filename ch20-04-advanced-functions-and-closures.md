<!-- source: https://doc.rust-lang.org/stable/book/ch20-04-advanced-functions-and-closures.html -->

## Hàm và closure nâng cao

Phần này khám phá một số tính năng nâng cao liên quan đến hàm và closure, bao gồm
function pointer (con trỏ hàm) và việc trả về closure.

### Function pointer

Chúng ta đã nói về cách truyền closure vào hàm; bạn cũng có thể truyền hàm thông
thường vào hàm! Kỹ thuật này hữu ích khi bạn muốn truyền một hàm đã định nghĩa
sẵn thay vì định nghĩa một closure mới. Hàm được ép kiểu (coerce) thành type `fn`
(với chữ *f* viết thường), đừng nhầm với closure trait `Fn`. Type `fn` được gọi
là *function pointer*. Truyền hàm bằng function pointer cho phép bạn dùng hàm làm
đối số cho các hàm khác.

Cú pháp để chỉ định một tham số là function pointer tương tự như cú pháp của
closure, như trong Listing 20-28, nơi chúng ta đã định nghĩa một hàm `add_one`
cộng 1 vào tham số của nó. Hàm `do_twice` nhận hai tham số: một function pointer
trỏ đến bất kỳ hàm nào nhận một tham số `i32` và trả về một `i32`, và một giá
trị `i32`. Hàm `do_twice` gọi hàm `f` hai lần, truyền cho nó giá trị `arg`, rồi
cộng kết quả của hai lần gọi hàm lại với nhau. Hàm `main` gọi `do_twice` với các
đối số `add_one` và `5`.

Tên file: src/main.rs

```rust
fn add_one(x: i32) -> i32 {
    x + 1
}

fn do_twice(f: fn(i32) -> i32, arg: i32) -> i32 {
    f(arg) + f(arg)
}

fn main() {
    let answer = do_twice(add_one, 5);

    println!("The answer is: {answer}");
}
```

[Listing 20-28](#listing-20-28): Dùng type `fn` để nhận một function pointer làm đối số

Đoạn code này in ra `The answer is: 12`. Chúng ta chỉ định rằng tham số `f` trong
`do_twice` là một `fn` nhận một tham số type `i32` và trả về một `i32`. Sau đó
chúng ta có thể gọi `f` trong thân của `do_twice`. Trong `main`, chúng ta có thể
truyền tên hàm `add_one` làm đối số đầu tiên cho `do_twice`.

Khác với closure, `fn` là một type chứ không phải một trait, nên chúng ta chỉ
định `fn` trực tiếp làm type của tham số thay vì khai báo một tham số generic
type với một trong các trait `Fn` làm trait bound.

Function pointer implement cả ba closure trait (`Fn`, `FnMut`, và `FnOnce`),
nghĩa là bạn luôn có thể truyền một function pointer làm đối số cho một hàm mong
đợi một closure. Tốt nhất là viết hàm dùng một generic type và một trong các
closure trait để hàm của bạn có thể nhận cả hàm lẫn closure.

Dù vậy, một ví dụ về trường hợp bạn chỉ muốn nhận `fn` mà không nhận closure là
khi giao tiếp với code bên ngoài không có closure: Các hàm C có thể nhận hàm làm
đối số, nhưng C không có closure.

Để làm ví dụ về trường hợp bạn có thể dùng hoặc một closure định nghĩa inline
hoặc một hàm có tên, hãy xem cách dùng method `map` do trait `Iterator` trong thư
viện chuẩn cung cấp. Để dùng method `map` biến một vector số thành một vector
chuỗi, chúng ta có thể dùng một closure, như trong Listing 20-29.

```rust
    let list_of_numbers = vec![1, 2, 3];
    let list_of_strings: Vec<String> =
        list_of_numbers.iter().map(|i| i.to_string()).collect();
```

[Listing 20-29](#listing-20-29): Dùng closure với method `map` để chuyển số thành chuỗi

Hoặc chúng ta có thể truyền tên một hàm làm đối số cho `map` thay vì closure.
Listing 20-30 cho thấy cách viết đó trông như thế nào.

```rust
    let list_of_numbers = vec![1, 2, 3];
    let list_of_strings: Vec<String> =
        list_of_numbers.iter().map(ToString::to_string).collect();
```

[Listing 20-30](#listing-20-30): Dùng hàm `String::to_string` với method `map` để chuyển số thành chuỗi

Lưu ý rằng chúng ta phải dùng cú pháp đầy đủ (fully qualified syntax) mà chúng ta
đã nói đến trong phần [“Trait nâng cao”](ch20-02-advanced-traits.md#advanced-traits)
vì có nhiều hàm có sẵn cùng tên `to_string`.

Ở đây, chúng ta đang dùng hàm `to_string` được định nghĩa trong trait
`ToString`, mà thư viện chuẩn đã implement cho mọi type implement `Display`.

Hãy nhớ lại từ phần [“Giá trị enum”](ch06-01-defining-an-enum.md#enum-values) ở
Chương 6 rằng tên của mỗi enum variant mà chúng ta định nghĩa cũng trở thành một
hàm khởi tạo (initializer function). Chúng ta có thể dùng các hàm khởi tạo này
làm function pointer implement các closure trait, nghĩa là chúng ta có thể chỉ
định các hàm khởi tạo làm đối số cho các method nhận closure, như trong Listing
20-31.

```rust
    enum Status {
        Value(u32),
        Stop,
    }

    let list_of_statuses: Vec<Status> = (0u32..20).map(Status::Value).collect();
```

[Listing 20-31](#listing-20-31): Dùng hàm khởi tạo của enum với method `map` để tạo instance `Status` từ các số

Ở đây, chúng ta tạo các instance `Status::Value` từ mỗi giá trị `u32` trong
range mà `map` được gọi trên đó, bằng cách dùng hàm khởi tạo của
`Status::Value`. Một số người thích phong cách này, một số khác lại thích dùng
closure. Chúng biên dịch ra cùng một code, nên hãy dùng phong cách nào rõ ràng
hơn với bạn.

### Trả về closure

Closure được biểu diễn bằng trait, nghĩa là bạn không thể trả về closure một cách
trực tiếp. Trong hầu hết các trường hợp bạn muốn trả về một trait, bạn có thể
dùng type cụ thể implement trait đó làm giá trị trả về của hàm. Tuy nhiên, thường
thì bạn không thể làm vậy với closure vì chúng không có một type cụ thể có thể
trả về được; ví dụ, bạn không được phép dùng function pointer `fn` làm kiểu trả
về nếu closure capture bất kỳ giá trị nào từ scope của nó.

Thay vào đó, bạn thường sẽ dùng cú pháp `impl Trait` mà chúng ta đã học ở
Chương 10. Bạn có thể trả về bất kỳ function type nào, dùng `Fn`, `FnOnce`, và `FnMut`.
Ví dụ, đoạn code trong Listing 20-32 sẽ biên dịch bình thường.

```rust
fn returns_closure() -> impl Fn(i32) -> i32 {
    |x| x + 1
}
```

[Listing 20-32](#listing-20-32): Trả về một closure từ một hàm bằng cú pháp `impl Trait`

Tuy nhiên, như chúng ta đã lưu ý trong phần [“Suy luận và chú thích type của
closure”](ch13-01-closures.md#closure-type-inference-and-annotation) ở Chương 13,
mỗi closure cũng là một type riêng biệt của chính nó. Nếu cần làm việc với nhiều
hàm có cùng signature nhưng implementation khác nhau, bạn sẽ cần dùng trait
object cho chúng. Hãy xem điều gì xảy ra nếu bạn viết code như trong Listing
20-33.

Tên file: src/main.rs

```rust
fn main() {
    let handlers = vec![returns_closure(), returns_initialized_closure(123)];
    for handler in handlers {
        let output = handler(5);
        println!("{output}");
    }
}

fn returns_closure() -> impl Fn(i32) -> i32 {
    |x| x + 1
}

fn returns_initialized_closure(init: i32) -> impl Fn(i32) -> i32 {
    move |x| x + init
}
```

[Listing 20-33](#listing-20-33): Tạo một `Vec<T>` chứa các closure được định nghĩa bởi những hàm trả về type `impl Fn`

Ở đây chúng ta có hai hàm, `returns_closure` và `returns_initialized_closure`,
cả hai đều trả về `impl Fn(i32) -> i32`. Hãy để ý rằng các closure mà chúng trả
về là khác nhau, dù chúng implement cùng một type. Nếu cố biên dịch đoạn này,
Rust sẽ cho chúng ta biết rằng nó không hoạt động:

```text
$ cargo build
   Compiling functions-example v0.1.0 (file:///projects/functions-example)
error[E0308]: mismatched types
  --> src/main.rs:2:44
   |
 2 |     let handlers = vec![returns_closure(), returns_initialized_closure(123)];
   |                                            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ expected opaque type, found a different opaque type
...
 9 | fn returns_closure() -> impl Fn(i32) -> i32 {
   |                         ------------------- the expected opaque type
...
13 | fn returns_initialized_closure(init: i32) -> impl Fn(i32) -> i32 {
   |                                              ------------------- the found opaque type
   |
   = note: expected opaque type `impl Fn(i32) -> i32`
              found opaque type `impl Fn(i32) -> i32`
   = note: distinct uses of `impl Trait` result in different opaque types

For more information about this error, try `rustc --explain E0308`.
error: could not compile `functions-example` (bin "functions-example") due to 1 previous error
```

Thông báo lỗi cho chúng ta biết rằng mỗi khi trả về một `impl Trait`, Rust tạo ra
một *opaque type* (type mờ) duy nhất, một type mà chúng ta không thể nhìn vào chi
tiết những gì Rust xây dựng cho mình, cũng không thể đoán được type mà Rust sẽ
sinh ra để tự viết. Vì vậy, dù các hàm này trả về những closure implement cùng
một trait, `Fn(i32) -> i32`, các opaque type mà Rust sinh ra cho mỗi hàm là khác
nhau. (Điều này tương tự cách Rust tạo ra các type cụ thể khác nhau cho các async
block riêng biệt ngay cả khi chúng có cùng output type, như chúng ta đã thấy
trong [“Type `Pin` và trait `Unpin`”](ch17-03-more-futures.md) ở Chương 17.)
Chúng ta đã thấy giải pháp cho vấn đề này vài lần rồi: Chúng ta có thể dùng một
trait object, như trong Listing 20-34.

```rust
fn returns_closure() -> Box<dyn Fn(i32) -> i32> {
    Box::new(|x| x + 1)
}

fn returns_initialized_closure(init: i32) -> Box<dyn Fn(i32) -> i32> {
    Box::new(move |x| x + init)
}
```

[Listing 20-34](#listing-20-34): Tạo một `Vec<T>` chứa các closure được định nghĩa bởi những hàm trả về `Box<dyn Fn>` để chúng có cùng type

Đoạn code này sẽ biên dịch bình thường. Để biết thêm về trait object, hãy tham
khảo phần [“Dùng trait object để trừu tượng hóa hành vi
chung”](ch18-02-trait-objects.md) ở Chương 18.

Tiếp theo, hãy cùng xem macro!
