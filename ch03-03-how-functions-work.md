<!-- source: https://doc.rust-lang.org/stable/book/ch03-03-how-functions-work.html -->

## Hàm (Functions)

Hàm xuất hiện khắp nơi trong code Rust. Bạn đã thấy một trong những hàm quan trọng nhất của ngôn ngữ: hàm `main`, là điểm vào (entry point) của nhiều chương trình. Bạn cũng đã thấy từ khóa `fn`, cho phép bạn khai báo hàm mới.

Code Rust dùng *snake case* làm quy ước đặt tên cho hàm và biến, trong đó mọi chữ cái đều viết thường và các từ được phân cách bằng dấu gạch dưới. Đây là một chương trình chứa một ví dụ định nghĩa hàm:

Tên file: src/main.rs

```rust
fn main() {
    println!("Hello, world!");

    another_function();
}

fn another_function() {
    println!("Another function.");
}
```

Chúng ta định nghĩa một hàm trong Rust bằng cách viết `fn` theo sau là tên hàm và một cặp ngoặc tròn. Cặp ngoặc nhọn cho compiler biết thân hàm bắt đầu và kết thúc ở đâu.

Chúng ta có thể gọi bất kỳ hàm nào đã định nghĩa bằng cách viết tên của nó theo sau là một cặp ngoặc tròn. Vì `another_function` được định nghĩa trong chương trình, nó có thể được gọi từ bên trong hàm `main`. Lưu ý rằng chúng ta định nghĩa `another_function` *sau* hàm `main` trong mã nguồn; chúng ta cũng có thể định nghĩa nó ở trước. Rust không quan tâm bạn định nghĩa hàm ở đâu, chỉ cần chúng được định nghĩa ở đâu đó trong một scope mà nơi gọi có thể nhìn thấy.

Hãy tạo một dự án binary mới có tên *functions* để tìm hiểu sâu hơn về hàm. Đặt ví dụ `another_function` vào *src/main.rs* và chạy nó. Bạn sẽ thấy output sau:

```console
$ cargo run
   Compiling functions v0.1.0 (file:///projects/functions)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.28s
     Running `target/debug/functions`
Hello, world!
Another function.
```

Các dòng được thực thi theo thứ tự chúng xuất hiện trong hàm `main`. Đầu tiên thông điệp “Hello, world!” được in ra, sau đó `another_function` được gọi và thông điệp của nó được in ra.

### Tham số (Parameters)

Chúng ta có thể định nghĩa hàm có *tham số* (parameter), là những biến đặc biệt thuộc về signature (chữ ký) của hàm. Khi một hàm có tham số, bạn có thể cung cấp cho nó các giá trị cụ thể cho những tham số đó. Về mặt kỹ thuật, các giá trị cụ thể được gọi là *đối số* (argument), nhưng trong giao tiếp thông thường, mọi người hay dùng lẫn lộn hai từ *parameter* và *argument* cho cả các biến trong định nghĩa hàm lẫn các giá trị cụ thể được truyền vào khi bạn gọi hàm.

Trong phiên bản này của `another_function`, chúng ta thêm một tham số:

Tên file: src/main.rs

```rust
fn main() {
    another_function(5);
}

fn another_function(x: i32) {
    println!("The value of x is: {x}");
}
```

Hãy thử chạy chương trình này; bạn sẽ nhận được output sau:

```console
$ cargo run
   Compiling functions v0.1.0 (file:///projects/functions)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 1.21s
     Running `target/debug/functions`
The value of x is: 5
```

Khai báo của `another_function` có một tham số tên là `x`. Kiểu của `x` được chỉ định là `i32`. Khi chúng ta truyền `5` vào `another_function`, macro `println!` đặt `5` vào vị trí của cặp ngoặc nhọn chứa `x` trong chuỗi định dạng (format string).

Trong signature của hàm, bạn *bắt buộc* phải khai báo kiểu của mỗi tham số. Đây là một quyết định có chủ đích trong thiết kế của Rust: Việc bắt buộc type annotation trong định nghĩa hàm có nghĩa là compiler gần như không bao giờ cần bạn dùng chúng ở chỗ khác trong code để hiểu bạn muốn dùng kiểu gì. Compiler cũng có thể đưa ra thông báo lỗi hữu ích hơn nếu nó biết hàm mong đợi những kiểu nào.

Khi định nghĩa nhiều tham số, hãy phân cách các khai báo tham số bằng dấu phẩy, như sau:

Tên file: src/main.rs

```rust
fn main() {
    print_labeled_measurement(5, 'h');
}

fn print_labeled_measurement(value: i32, unit_label: char) {
    println!("The measurement is: {value}{unit_label}");
}
```

Ví dụ này tạo một hàm tên là `print_labeled_measurement` với hai tham số. Tham số đầu tiên tên là `value` và có kiểu `i32`. Tham số thứ hai tên là `unit_label` và có kiểu `char`. Sau đó hàm in ra đoạn văn bản chứa cả `value` lẫn `unit_label`.

Hãy thử chạy đoạn code này. Thay chương trình hiện có trong file *src/main.rs* của dự án *functions* bằng ví dụ trên và chạy nó bằng `cargo run`:

```console
$ cargo run
   Compiling functions v0.1.0 (file:///projects/functions)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.31s
     Running `target/debug/functions`
The measurement is: 5h
```

Vì chúng ta gọi hàm với `5` làm giá trị cho `value` và `'h'` làm giá trị cho `unit_label`, output của chương trình chứa các giá trị đó.

### Câu lệnh và biểu thức (Statements and Expressions)

Thân hàm được tạo thành từ một chuỗi các câu lệnh (statement), có thể kết thúc bằng một biểu thức (expression). Cho đến giờ, các hàm chúng ta đã xem chưa có biểu thức kết thúc, nhưng bạn đã thấy một biểu thức là một phần của câu lệnh. Vì Rust là một ngôn ngữ dựa trên biểu thức (expression-based), đây là một sự phân biệt quan trọng cần hiểu. Các ngôn ngữ khác không có sự phân biệt tương tự, vì vậy hãy xem câu lệnh và biểu thức là gì và sự khác biệt giữa chúng ảnh hưởng thế nào đến thân hàm.

- *Câu lệnh* (statement) là các chỉ thị thực hiện một hành động nào đó và không trả về giá trị.
- *Biểu thức* (expression) được tính toán ra một giá trị kết quả.

Hãy xem một vài ví dụ.

Thực ra chúng ta đã dùng câu lệnh và biểu thức rồi. Tạo một biến và gán giá trị cho nó bằng từ khóa `let` là một câu lệnh. Trong Listing 3-1, `let y = 6;` là một câu lệnh.

Tên file: src/main.rs

```rust
fn main() {
    let y = 6;
}
```

[Listing 3-1](#listing-3-1): Một khai báo hàm `main` chứa một câu lệnh

Định nghĩa hàm cũng là câu lệnh; toàn bộ ví dụ trên tự nó là một câu lệnh. (Tuy nhiên, như chúng ta sẽ thấy ngay sau đây, việc gọi một hàm thì không phải là câu lệnh.)

Câu lệnh không trả về giá trị. Do đó, bạn không thể gán một câu lệnh `let` cho một biến khác, như đoạn code sau cố gắng làm; bạn sẽ gặp lỗi:

Tên file: src/main.rs

```rust
fn main() {
    let x = (let y = 6);
}
```

Khi bạn chạy chương trình này, lỗi bạn nhận được trông như sau:

```console
$ cargo run
   Compiling functions v0.1.0 (file:///projects/functions)
error: expected expression, found `let` statement
 --> src/main.rs:2:14
  |
2 |     let x = (let y = 6);
  |              ^^^
  |
  = note: only supported directly in conditions of `if` and `while` expressions

warning: unnecessary parentheses around assigned value
 --> src/main.rs:2:13
  |
2 |     let x = (let y = 6);
  |             ^         ^
  |
  = note: `#[warn(unused_parens)]` (part of `#[warn(unused)]`) on by default
help: remove these parentheses
  |
2 -     let x = (let y = 6);
2 +     let x = let y = 6;
  |

warning: `functions` (bin "functions") generated 1 warning
error: could not compile `functions` (bin "functions") due to 1 previous error; 1 warning emitted
```

Câu lệnh `let y = 6` không trả về giá trị, nên không có gì để gắn (bind) với `x`. Điều này khác với những gì xảy ra trong các ngôn ngữ khác, chẳng hạn C và Ruby, nơi phép gán trả về giá trị được gán. Trong những ngôn ngữ đó, bạn có thể viết `x = y = 6` và cả `x` lẫn `y` đều có giá trị `6`; trong Rust thì không như vậy.

Biểu thức được tính toán ra một giá trị và chiếm phần lớn phần code còn lại mà bạn sẽ viết trong Rust. Hãy xét một phép toán, chẳng hạn `5 + 6`, là một biểu thức được tính ra giá trị `11`. Biểu thức có thể là một phần của câu lệnh: Trong Listing 3-1, `6` trong câu lệnh `let y = 6;` là một biểu thức được tính ra giá trị `6`. Gọi một hàm là một biểu thức. Gọi một macro là một biểu thức. Một khối scope mới được tạo bằng cặp ngoặc nhọn cũng là một biểu thức, ví dụ:

Tên file: src/main.rs

```rust
fn main() {
    let y = {
        let x = 3;
        x + 1
    };

    println!("The value of y is: {y}");
}
```

Biểu thức này:

```rust
{
    let x = 3;
    x + 1
}
```

là một khối mà trong trường hợp này được tính ra `4`. Giá trị đó được gán vào `y` như một phần của câu lệnh `let`. Lưu ý dòng `x + 1` không có dấu chấm phẩy ở cuối, khác với hầu hết các dòng bạn đã thấy cho đến giờ. Biểu thức không có dấu chấm phẩy ở cuối. Nếu bạn thêm dấu chấm phẩy vào cuối một biểu thức, bạn biến nó thành một câu lệnh, và khi đó nó sẽ không trả về giá trị. Hãy ghi nhớ điều này khi tiếp theo bạn tìm hiểu về giá trị trả về của hàm và biểu thức.

### Hàm có giá trị trả về (Functions with Return Values)

Hàm có thể trả về giá trị cho code gọi chúng. Chúng ta không đặt tên cho giá trị trả về, nhưng phải khai báo kiểu của chúng sau một mũi tên (`->`). Trong Rust, giá trị trả về của hàm đồng nghĩa với giá trị của biểu thức cuối cùng trong khối thân hàm. Bạn có thể trả về sớm từ một hàm bằng từ khóa `return` và chỉ định một giá trị, nhưng hầu hết các hàm trả về biểu thức cuối cùng một cách ngầm định. Đây là ví dụ về một hàm trả về giá trị:

Tên file: src/main.rs

```rust
fn five() -> i32 {
    5
}

fn main() {
    let x = five();

    println!("The value of x is: {x}");
}
```

Không có lời gọi hàm, macro, hay thậm chí câu lệnh `let` nào trong hàm `five` — chỉ có mỗi số `5`. Đó là một hàm hoàn toàn hợp lệ trong Rust. Lưu ý rằng kiểu trả về của hàm cũng được chỉ định, là `-> i32`. Hãy thử chạy đoạn code này; output sẽ trông như sau:

```console
$ cargo run
   Compiling functions v0.1.0 (file:///projects/functions)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.30s
     Running `target/debug/functions`
The value of x is: 5
```

`5` trong `five` là giá trị trả về của hàm, đó là lý do kiểu trả về là `i32`. Hãy xem xét kỹ hơn. Có hai điểm quan trọng: Thứ nhất, dòng `let x = five();` cho thấy chúng ta đang dùng giá trị trả về của một hàm để khởi tạo một biến. Vì hàm `five` trả về `5`, dòng đó tương đương với dòng sau:

```rust
let x = 5;
```

Thứ hai, hàm `five` không có tham số và định nghĩa kiểu của giá trị trả về, nhưng thân hàm chỉ có một số `5` đơn độc không có dấu chấm phẩy vì đó là một biểu thức mà chúng ta muốn trả về giá trị của nó.

Hãy xem một ví dụ khác:

Tên file: src/main.rs

```rust
fn main() {
    let x = plus_one(5);

    println!("The value of x is: {x}");
}

fn plus_one(x: i32) -> i32 {
    x + 1
}
```

Chạy đoạn code này sẽ in ra `The value of x is: 6`. Nhưng điều gì xảy ra nếu chúng ta đặt dấu chấm phẩy ở cuối dòng chứa `x + 1`, biến nó từ một biểu thức thành một câu lệnh?

Tên file: src/main.rs

```rust
fn main() {
    let x = plus_one(5);

    println!("The value of x is: {x}");
}

fn plus_one(x: i32) -> i32 {
    x + 1;
}
```

Biên dịch đoạn code này sẽ sinh ra lỗi như sau:

```console
$ cargo run
   Compiling functions v0.1.0 (file:///projects/functions)
error[E0308]: mismatched types
 --> src/main.rs:7:24
  |
7 | fn plus_one(x: i32) -> i32 {
  |    --------            ^^^ expected `i32`, found `()`
  |    |
  |    implicitly returns `()` as its body has no tail or `return` expression
8 |     x + 1;
  |          - help: remove this semicolon to return this value

For more information about this error, try `rustc --explain E0308`.
error: could not compile `functions` (bin "functions") due to 1 previous error
```

Thông báo lỗi chính, `mismatched types`, cho thấy vấn đề cốt lõi của đoạn code này. Định nghĩa của hàm `plus_one` nói rằng nó sẽ trả về một `i32`, nhưng câu lệnh không được tính ra giá trị nào, điều này được biểu diễn bằng `()`, kiểu unit. Do đó, không có gì được trả về, mâu thuẫn với định nghĩa hàm và dẫn đến lỗi. Trong output này, Rust đưa ra một thông điệp có thể giúp khắc phục vấn đề: Nó gợi ý bỏ dấu chấm phẩy, điều này sẽ sửa được lỗi.
