<!-- source: https://doc.rust-lang.org/stable/book/ch03-02-data-types.html -->

## Các kiểu dữ liệu (Data Types)

Mỗi giá trị trong Rust đều thuộc một *kiểu dữ liệu* (data type) nhất định, cho Rust biết loại dữ liệu nào đang được chỉ định để nó biết cách làm việc với dữ liệu đó. Chúng ta sẽ xem xét hai nhóm kiểu dữ liệu: scalar (vô hướng) và compound (phức hợp).

Hãy nhớ rằng Rust là một ngôn ngữ *statically typed* (kiểu tĩnh), nghĩa là nó phải biết kiểu của mọi biến tại compile time. Compiler thường có thể suy ra kiểu mà chúng ta muốn dùng dựa trên giá trị và cách chúng ta sử dụng nó. Trong những trường hợp có nhiều kiểu khả dĩ, chẳng hạn như khi chúng ta chuyển một `String` sang kiểu số bằng `parse` trong phần [“So sánh số đoán với số bí mật”](ch02-00-guessing-game-tutorial.md#comparing-the-guess-to-the-secret-number) ở Chương 2, chúng ta phải thêm một type annotation (chú thích kiểu), như sau:

```rust
let guess: u32 = "42".parse().expect("Not a number!");
```

Nếu chúng ta không thêm type annotation `: u32` như trong đoạn code trên, Rust sẽ hiển thị lỗi sau, nghĩa là compiler cần thêm thông tin từ chúng ta để biết chúng ta muốn dùng kiểu nào:

```console
$ cargo build
   Compiling no_type_annotations v0.1.0 (file:///projects/no_type_annotations)
error[E0284]: type annotations needed
 --> src/main.rs:2:9
  |
2 |     let guess = "42".parse().expect("Not a number!");
  |         ^^^^^        ----- type must be known at this point
  |
  = note: cannot satisfy `<_ as FromStr>::Err == _`
help: consider giving `guess` an explicit type
  |
2 |     let guess: /* Type */ = "42".parse().expect("Not a number!");
  |              ++++++++++++

For more information about this error, try `rustc --explain E0284`.
error: could not compile `no_type_annotations` (bin "no_type_annotations") due to 1 previous error
```

Bạn sẽ thấy các type annotation khác nhau cho những kiểu dữ liệu khác.

### Các kiểu scalar (Scalar Types)

Một kiểu *scalar* biểu diễn một giá trị đơn lẻ. Rust có bốn kiểu scalar chính: số nguyên, số thực dấu phẩy động, Boolean và ký tự. Bạn có thể đã quen với chúng từ các ngôn ngữ lập trình khác. Hãy cùng tìm hiểu cách chúng hoạt động trong Rust.

#### Các kiểu số nguyên (Integer Types)

Một *integer* (số nguyên) là một số không có phần thập phân. Chúng ta đã dùng một kiểu số nguyên trong Chương 2, đó là kiểu `u32`. Khai báo kiểu này cho biết giá trị gắn với nó phải là một số nguyên không dấu (các kiểu số nguyên có dấu bắt đầu bằng `i` thay vì `u`) chiếm 32 bit bộ nhớ. Bảng 3-1 liệt kê các kiểu số nguyên có sẵn trong Rust. Chúng ta có thể dùng bất kỳ variant nào trong số này để khai báo kiểu của một giá trị số nguyên.

Bảng 3-1: Các kiểu số nguyên trong Rust

| Độ dài | Có dấu | Không dấu |
| --- | --- | --- |
| 8-bit | `i8` | `u8` |
| 16-bit | `i16` | `u16` |
| 32-bit | `i32` | `u32` |
| 64-bit | `i64` | `u64` |
| 128-bit | `i128` | `u128` |
| Phụ thuộc kiến trúc | `isize` | `usize` |

Mỗi variant có thể là có dấu hoặc không dấu và có kích thước xác định rõ ràng. *Signed* (có dấu) và *unsigned* (không dấu) chỉ việc số đó có thể âm hay không — nói cách khác, số đó có cần mang theo dấu (signed) hay nó sẽ luôn dương và do đó có thể được biểu diễn mà không cần dấu (unsigned). Điều này giống như viết số trên giấy: Khi dấu quan trọng, một số được viết kèm dấu cộng hoặc dấu trừ; tuy nhiên, khi có thể yên tâm giả định số đó dương, nó được viết không kèm dấu. Các số có dấu được lưu trữ bằng cách biểu diễn [bù hai (two’s complement)](https://en.wikipedia.org/wiki/Two%27s_complement).

Mỗi variant có dấu có thể lưu các số từ −(2n − 1) đến 2n − 1 − 1 (bao gồm cả hai đầu), trong đó *n* là số bit mà variant đó sử dụng. Vì vậy, một `i8` có thể lưu các số từ −(27) đến 27 − 1, tức là từ −128 đến 127. Các variant không dấu có thể lưu các số từ 0 đến 2n − 1, nên một `u8` có thể lưu các số từ 0 đến 28 − 1, tức là từ 0 đến 255.

Ngoài ra, các kiểu `isize` và `usize` phụ thuộc vào kiến trúc của máy tính mà chương trình của bạn đang chạy: 64 bit nếu bạn dùng kiến trúc 64-bit và 32 bit nếu bạn dùng kiến trúc 32-bit.

Bạn có thể viết các integer literal (hằng số nguyên) theo bất kỳ dạng nào trong Bảng 3-2. Lưu ý rằng các number literal có thể thuộc nhiều kiểu số khác nhau cho phép thêm hậu tố kiểu, chẳng hạn `57u8`, để chỉ định kiểu. Number literal cũng có thể dùng `_` làm ký tự phân cách trực quan giúp số dễ đọc hơn, chẳng hạn `1_000`, có cùng giá trị như khi bạn viết `1000`.

Bảng 3-2: Các integer literal trong Rust

| Number literal | Ví dụ |
| --- | --- |
| Thập phân | `98_222` |
| Thập lục phân (Hex) | `0xff` |
| Bát phân (Octal) | `0o77` |
| Nhị phân (Binary) | `0b1111_0000` |
| Byte (chỉ `u8`) | `b'A'` |

Vậy làm sao bạn biết nên dùng kiểu số nguyên nào? Nếu bạn không chắc chắn, các giá trị mặc định của Rust nói chung là điểm khởi đầu tốt: Kiểu số nguyên mặc định là `i32`. Trường hợp chủ yếu mà bạn sẽ dùng `isize` hoặc `usize` là khi đánh chỉ số (index) vào một loại collection nào đó.

##### Tràn số nguyên (Integer Overflow)

Giả sử bạn có một biến kiểu `u8` có thể chứa các giá trị từ 0 đến
255. Nếu bạn cố thay đổi biến đó thành một giá trị nằm ngoài khoảng này, chẳng hạn 256, *integer overflow* (tràn số nguyên) sẽ xảy ra, có thể dẫn đến một trong hai hành vi. Khi bạn biên dịch ở chế độ debug, Rust thêm các kiểm tra integer overflow khiến chương trình của bạn *panic* tại runtime nếu hành vi này xảy ra. Rust dùng thuật ngữ *panicking* khi một chương trình thoát kèm lỗi; chúng ta sẽ thảo luận sâu hơn về panic trong phần [“Lỗi không thể phục hồi với `panic!`”](ch09-01-unrecoverable-errors-with-panic.md) ở Chương 9.

Khi bạn biên dịch ở chế độ release với cờ `--release`, Rust *không* thêm các kiểm tra integer overflow gây panic. Thay vào đó, nếu overflow xảy ra, Rust thực hiện *two’s complement wrapping* (quay vòng theo bù hai). Nói ngắn gọn, các giá trị lớn hơn giá trị tối đa mà kiểu có thể chứa sẽ “quay vòng” về giá trị nhỏ nhất mà kiểu đó có thể chứa. Trong trường hợp `u8`, giá trị 256 trở thành 0, giá trị 257 trở thành 1, và cứ thế. Chương trình sẽ không panic, nhưng biến sẽ mang một giá trị có lẽ không phải là giá trị bạn mong đợi. Việc dựa vào hành vi quay vòng của integer overflow được xem là một lỗi.

Để xử lý tường minh khả năng overflow, bạn có thể dùng các nhóm method sau do thư viện chuẩn cung cấp cho các kiểu số nguyên thủy:

- Quay vòng trong mọi chế độ biên dịch với các method `wrapping_*`, chẳng hạn `wrapping_add`.
- Trả về giá trị `None` nếu có overflow với các method `checked_*`.
- Trả về giá trị kèm một Boolean cho biết có overflow hay không với các method `overflowing_*`.
- Bão hòa (saturate) ở giá trị nhỏ nhất hoặc lớn nhất của kiểu với các method `saturating_*`.

#### Các kiểu số thực dấu phẩy động (Floating-Point Types)

Rust cũng có hai kiểu nguyên thủy cho *số thực dấu phẩy động* (floating-point number), tức là các số có phần thập phân. Các kiểu floating-point của Rust là `f32` và `f64`, có kích thước lần lượt là 32 bit và 64 bit. Kiểu mặc định là `f64` vì trên các CPU hiện đại, nó có tốc độ gần tương đương `f32` nhưng có độ chính xác cao hơn. Tất cả các kiểu floating-point đều có dấu.

Đây là một ví dụ minh họa số thực dấu phẩy động khi sử dụng:

Tên file: src/main.rs

```rust
fn main() {
    let x = 2.0; // f64

    let y: f32 = 3.0; // f32
}
```

Số thực dấu phẩy động được biểu diễn theo chuẩn IEEE-754.

#### Các phép toán số học (Numeric Operations)

Rust hỗ trợ các phép toán cơ bản mà bạn mong đợi cho mọi kiểu số: cộng, trừ, nhân, chia và lấy phần dư. Phép chia số nguyên làm tròn về phía 0 đến số nguyên gần nhất. Đoạn code sau cho thấy cách bạn dùng từng phép toán số học trong một câu lệnh `let`:

Tên file: src/main.rs

```rust
fn main() {
    // addition
    let sum = 5 + 10;

    // subtraction
    let difference = 95.5 - 4.3;

    // multiplication
    let product = 4 * 30;

    // division
    let quotient = 56.7 / 32.2;
    let truncated = -5 / 3; // Results in -1

    // remainder
    let remainder = 43 % 5;
}
```

Mỗi biểu thức trong các câu lệnh này dùng một toán tử toán học và được tính ra một giá trị duy nhất, giá trị này sau đó được gán (bind) vào một biến. [Phụ lục B](appendix-02-operators.md) có danh sách tất cả các toán tử mà Rust cung cấp.

#### Kiểu Boolean (The Boolean Type)

Như trong hầu hết các ngôn ngữ lập trình khác, kiểu Boolean trong Rust có hai giá trị khả dĩ: `true` và `false`. Boolean có kích thước một byte. Kiểu Boolean trong Rust được chỉ định bằng `bool`. Ví dụ:

Tên file: src/main.rs

```rust
fn main() {
    let t = true;

    let f: bool = false; // with explicit type annotation
}
```

Cách chính để sử dụng giá trị Boolean là thông qua các điều kiện, chẳng hạn như biểu thức `if`. Chúng ta sẽ tìm hiểu cách biểu thức `if` hoạt động trong Rust ở phần [“Luồng điều khiển”](ch03-05-control-flow.md#control-flow).

#### Kiểu ký tự (The Character Type)

Kiểu `char` của Rust là kiểu chữ cái nguyên thủy nhất của ngôn ngữ. Dưới đây là một số ví dụ khai báo giá trị `char`:

Tên file: src/main.rs

```rust
fn main() {
    let c = 'z';
    let z: char = 'ℤ'; // with explicit type annotation
    let heart_eyed_cat = '😻';
}
```

Lưu ý rằng chúng ta chỉ định `char` literal bằng dấu nháy đơn, khác với string literal dùng dấu nháy kép. Kiểu `char` của Rust có kích thước 4 byte và biểu diễn một Unicode scalar value, nghĩa là nó có thể biểu diễn nhiều hơn rất nhiều so với chỉ ASCII. Các chữ cái có dấu; ký tự tiếng Trung, tiếng Nhật và tiếng Hàn; emoji; và các khoảng trắng có độ rộng bằng 0 đều là giá trị `char` hợp lệ trong Rust. Unicode scalar value nằm trong khoảng từ `U+0000` đến `U+D7FF` và từ `U+E000` đến `U+10FFFF` (bao gồm cả hai đầu). Tuy nhiên, “ký tự” thực ra không phải là một khái niệm trong Unicode, nên trực giác của bạn về “ký tự” có thể không khớp với `char` trong Rust. Chúng ta sẽ thảo luận chi tiết chủ đề này trong phần [“Lưu trữ văn bản mã hóa UTF-8 bằng String”](ch08-02-strings.md#storing-utf-8-encoded-text-with-strings) ở Chương 8.

### Các kiểu compound (Compound Types)

*Compound type* (kiểu phức hợp) có thể nhóm nhiều giá trị vào một kiểu. Rust có hai kiểu compound nguyên thủy: tuple và array (mảng).

#### Kiểu tuple (The Tuple Type)

Một *tuple* là cách tổng quát để nhóm một số giá trị có nhiều kiểu khác nhau vào một kiểu phức hợp. Tuple có độ dài cố định: Một khi đã khai báo, chúng không thể tăng hay giảm kích thước.

Chúng ta tạo một tuple bằng cách viết một danh sách các giá trị phân cách bởi dấu phẩy bên trong cặp ngoặc tròn. Mỗi vị trí trong tuple có một kiểu, và kiểu của các giá trị khác nhau trong tuple không nhất thiết phải giống nhau. Chúng ta đã thêm các type annotation tùy chọn trong ví dụ này:

Tên file: src/main.rs

```rust
fn main() {
    let tup: (i32, f64, u8) = (500, 6.4, 1);
}
```

Biến `tup` được gán (bind) vào toàn bộ tuple vì một tuple được xem là một phần tử phức hợp duy nhất. Để lấy từng giá trị riêng lẻ ra khỏi tuple, chúng ta có thể dùng pattern matching để destructure (phân rã) giá trị tuple, như sau:

Tên file: src/main.rs

```rust
fn main() {
    let tup = (500, 6.4, 1);

    let (x, y, z) = tup;

    println!("The value of y is: {y}");
}
```

Chương trình này trước tiên tạo một tuple và gán nó vào biến `tup`. Sau đó nó dùng một pattern với `let` để lấy `tup` và biến nó thành ba biến riêng biệt `x`, `y` và `z`. Việc này gọi là *destructuring* (phân rã) vì nó tách một tuple duy nhất thành ba phần. Cuối cùng, chương trình in ra giá trị của `y`, là `6.4`.

Chúng ta cũng có thể truy cập trực tiếp một phần tử của tuple bằng dấu chấm (`.`) theo sau là chỉ số của giá trị mà chúng ta muốn truy cập. Ví dụ:

Tên file: src/main.rs

```rust
fn main() {
    let x: (i32, f64, u8) = (500, 6.4, 1);

    let five_hundred = x.0;

    let six_point_four = x.1;

    let one = x.2;
}
```

Chương trình này tạo tuple `x` rồi truy cập từng phần tử của tuple bằng các chỉ số tương ứng. Như hầu hết các ngôn ngữ lập trình, chỉ số đầu tiên trong một tuple là 0.

Tuple không chứa giá trị nào có một tên đặc biệt là *unit*. Giá trị này và kiểu tương ứng của nó đều được viết là `()` và biểu diễn một giá trị rỗng hoặc một kiểu trả về rỗng. Các biểu thức ngầm định trả về giá trị unit nếu chúng không trả về giá trị nào khác.

#### Kiểu array (The Array Type)

Một cách khác để có một collection gồm nhiều giá trị là dùng *array* (mảng). Không giống tuple, mọi phần tử của array phải có cùng kiểu. Không giống array trong một số ngôn ngữ khác, array trong Rust có độ dài cố định.

Chúng ta viết các giá trị trong một array dưới dạng danh sách phân cách bởi dấu phẩy bên trong cặp ngoặc vuông:

Tên file: src/main.rs

```rust
fn main() {
    let a = [1, 2, 3, 4, 5];
}
```

Array hữu ích khi bạn muốn dữ liệu được cấp phát trên stack, giống như các kiểu khác mà chúng ta đã thấy cho đến giờ, thay vì trên heap (chúng ta sẽ thảo luận thêm về stack và heap trong [Chương 4](ch04-01-what-is-ownership.md#the-stack-and-the-heap)) hoặc khi bạn muốn đảm bảo luôn có một số lượng phần tử cố định. Tuy nhiên, array không linh hoạt bằng kiểu vector. Vector là một kiểu collection tương tự do thư viện chuẩn cung cấp, *được phép* tăng hoặc giảm kích thước vì nội dung của nó nằm trên heap. Nếu bạn không chắc nên dùng array hay vector, nhiều khả năng bạn nên dùng vector. [Chương 8](ch08-01-vectors.md) thảo luận chi tiết hơn về vector.

Tuy nhiên, array hữu ích hơn khi bạn biết số lượng phần tử sẽ không cần thay đổi. Ví dụ, nếu bạn dùng tên các tháng trong một chương trình, có lẽ bạn sẽ dùng array thay vì vector vì bạn biết nó sẽ luôn chứa 12 phần tử:

```rust
let months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"];
```

Bạn viết kiểu của một array bằng cặp ngoặc vuông chứa kiểu của mỗi phần tử, một dấu chấm phẩy, rồi đến số lượng phần tử trong array, như sau:

```rust
let a: [i32; 5] = [1, 2, 3, 4, 5];
```

Ở đây, `i32` là kiểu của mỗi phần tử. Sau dấu chấm phẩy, số `5` cho biết array chứa năm phần tử.

Bạn cũng có thể khởi tạo một array chứa cùng một giá trị cho mọi phần tử bằng cách chỉ định giá trị ban đầu, theo sau là dấu chấm phẩy, rồi đến độ dài của array trong cặp ngoặc vuông, như sau:

```rust
let a = [3; 5];
```

Array có tên `a` sẽ chứa `5` phần tử, tất cả ban đầu đều được đặt giá trị `3`. Điều này tương đương với việc viết `let a = [3, 3, 3, 3, 3];` nhưng ngắn gọn hơn.

#### Truy cập phần tử của array (Array Element Access)

Một array là một khối bộ nhớ duy nhất có kích thước cố định, biết trước, có thể được cấp phát trên stack. Bạn có thể truy cập các phần tử của array bằng cách đánh chỉ số (indexing), như sau:

Tên file: src/main.rs

```rust
fn main() {
    let a = [1, 2, 3, 4, 5];

    let first = a[0];
    let second = a[1];
}
```

Trong ví dụ này, biến có tên `first` sẽ nhận giá trị `1` vì đó là giá trị tại chỉ số `[0]` trong array. Biến có tên `second` sẽ nhận giá trị `2` từ chỉ số `[1]` trong array.

#### Truy cập phần tử array không hợp lệ (Invalid Array Element Access)

Hãy xem điều gì xảy ra nếu bạn cố truy cập một phần tử của array nằm ngoài phần cuối của array. Giả sử bạn chạy đoạn code này, tương tự trò chơi đoán số ở Chương 2, để lấy một chỉ số array từ người dùng:

Tên file: src/main.rs

```rust
use std::io;

fn main() {
    let a = [1, 2, 3, 4, 5];

    println!("Please enter an array index.");

    let mut index = String::new();

    io::stdin()
        .read_line(&mut index)
        .expect("Failed to read line");

    let index: usize = index
        .trim()
        .parse()
        .expect("Index entered was not a number");

    let element = a[index];

    println!("The value of the element at index {index} is: {element}");
}
```

Đoạn code này biên dịch thành công. Nếu bạn chạy code này bằng `cargo run` và nhập `0`, `1`, `2`, `3` hoặc `4`, chương trình sẽ in ra giá trị tương ứng tại chỉ số đó trong array. Nếu thay vào đó bạn nhập một số vượt quá phần cuối của array, chẳng hạn `10`, bạn sẽ thấy output như sau:

```console
thread 'main' panicked at src/main.rs:19:19:
index out of bounds: the len is 5 but the index is 10
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Chương trình gặp lỗi runtime tại thời điểm dùng một giá trị không hợp lệ trong phép đánh chỉ số. Chương trình thoát với một thông báo lỗi và không thực thi câu lệnh `println!` cuối cùng. Khi bạn cố truy cập một phần tử bằng cách đánh chỉ số, Rust sẽ kiểm tra rằng chỉ số bạn chỉ định nhỏ hơn độ dài của array. Nếu chỉ số lớn hơn hoặc bằng độ dài, Rust sẽ panic. Việc kiểm tra này phải diễn ra tại runtime, đặc biệt trong trường hợp này, vì compiler không thể nào biết được người dùng sẽ nhập giá trị gì khi họ chạy code sau này.

Đây là một ví dụ về các nguyên tắc an toàn bộ nhớ (memory safety) của Rust trong thực tế. Trong nhiều ngôn ngữ cấp thấp, việc kiểm tra kiểu này không được thực hiện, và khi bạn cung cấp một chỉ số sai, bộ nhớ không hợp lệ có thể bị truy cập. Rust bảo vệ bạn khỏi loại lỗi này bằng cách thoát ngay lập tức thay vì cho phép truy cập bộ nhớ và tiếp tục chạy. Chương 9 thảo luận thêm về cách xử lý lỗi của Rust và cách bạn có thể viết code dễ đọc, an toàn, không panic cũng không cho phép truy cập bộ nhớ không hợp lệ.
