<!-- source: https://doc.rust-lang.org/stable/book/ch10-01-syntax.html -->

## Kiểu dữ liệu generic

Chúng ta dùng generics để tạo định nghĩa cho các thành phần như signature của hàm hay struct, rồi sau đó có thể dùng chúng với nhiều kiểu dữ liệu cụ thể khác nhau. Trước tiên hãy xem cách định nghĩa hàm, struct, enum và method bằng generics. Sau đó, chúng ta sẽ thảo luận về việc generics ảnh hưởng như thế nào đến hiệu năng của code.

### Trong định nghĩa hàm

Khi định nghĩa một hàm sử dụng generics, chúng ta đặt generics vào signature của hàm, ở chỗ mà thông thường chúng ta sẽ chỉ định kiểu dữ liệu của tham số và giá trị trả về. Làm như vậy giúp code của chúng ta linh hoạt hơn và cung cấp nhiều chức năng hơn cho những ai gọi hàm, đồng thời tránh được trùng lặp code.

Tiếp tục với hàm `largest`, Listing 10-4 cho thấy hai hàm đều tìm giá trị lớn nhất trong một slice. Sau đó chúng ta sẽ gộp chúng thành một hàm duy nhất sử dụng generics.

Tên file: src/main.rs

```rust
fn largest_i32(list: &[i32]) -> &i32 {
    let mut largest = &list[0];

    for item in list {
        if item > largest {
            largest = item;
        }
    }

    largest
}

fn largest_char(list: &[char]) -> &char {
    let mut largest = &list[0];

    for item in list {
        if item > largest {
            largest = item;
        }
    }

    largest
}

fn main() {
    let number_list = vec![34, 50, 25, 100, 65];

    let result = largest_i32(&number_list);
    println!("The largest number is {result}");

    let char_list = vec!['y', 'm', 'a', 'q'];

    let result = largest_char(&char_list);
    println!("The largest char is {result}");
}
```

[Listing 10-4](#listing-10-4): Hai hàm chỉ khác nhau ở tên và ở các type trong signature của chúng

Hàm `largest_i32` là hàm chúng ta đã tách ra trong Listing 10-3, tìm `i32` lớn nhất trong một slice. Hàm `largest_char` tìm `char` lớn nhất trong một slice. Thân của hai hàm có cùng code, vậy hãy loại bỏ sự trùng lặp bằng cách đưa vào một tham số kiểu generic trong một hàm duy nhất.

Để tham số hóa các type trong một hàm mới duy nhất, chúng ta cần đặt tên cho tham số kiểu (type parameter), giống như cách chúng ta làm với các tham số giá trị của hàm. Bạn có thể dùng bất kỳ định danh nào làm tên tham số kiểu. Nhưng chúng ta sẽ dùng `T` vì theo quy ước, tên tham số kiểu trong Rust thường ngắn, thường chỉ một chữ cái, và quy ước đặt tên type của Rust là UpperCamelCase. Là viết tắt của *type*, `T` là lựa chọn mặc định của hầu hết lập trình viên Rust.

Khi dùng một tham số trong thân hàm, chúng ta phải khai báo tên tham số trong signature để compiler biết tên đó có nghĩa là gì. Tương tự, khi dùng một tên tham số kiểu trong signature của hàm, chúng ta phải khai báo tên tham số kiểu đó trước khi dùng nó. Để định nghĩa hàm generic `largest`, chúng ta đặt các khai báo tên type bên trong cặp dấu ngoặc nhọn, `<>`, giữa tên hàm và danh sách tham số, như sau:

```rust
fn largest<T>(list: &[T]) -> &T {
```

Chúng ta đọc định nghĩa này là “Hàm `largest` là generic trên một type `T` nào đó.” Hàm này có một tham số tên là `list`, là một slice các giá trị có type `T`. Hàm `largest` sẽ trả về một reference tới một giá trị có cùng type `T`.

Listing 10-5 cho thấy định nghĩa hàm `largest` đã gộp, sử dụng kiểu dữ liệu generic trong signature. Listing cũng cho thấy cách chúng ta có thể gọi hàm với một slice các giá trị `i32` hoặc các giá trị `char`. Lưu ý rằng đoạn code này vẫn chưa compile được.

Tên file: src/main.rs

```rust
fn largest<T>(list: &[T]) -> &T {
    let mut largest = &list[0];

    for item in list {
        if item > largest {
            largest = item;
        }
    }

    largest
}

fn main() {
    let number_list = vec![34, 50, 25, 100, 65];

    let result = largest(&number_list);
    println!("The largest number is {result}");

    let char_list = vec!['y', 'm', 'a', 'q'];

    let result = largest(&char_list);
    println!("The largest char is {result}");
}
```

[Listing 10-5](#listing-10-5): Hàm `largest` dùng các tham số kiểu generic; đoạn code này chưa compile được

Nếu compile đoạn code này ngay bây giờ, chúng ta sẽ gặp lỗi sau:

```console
$ cargo run
   Compiling chapter10 v0.1.0 (file:///projects/chapter10)
error[E0369]: binary operation `>` cannot be applied to type `&T`
 --> src/main.rs:5:17
  |
5 |         if item > largest {
  |            ---- ^ ------- &T
  |            |
  |            &T
  |
help: consider restricting type parameter `T` with trait `PartialOrd`
  |
1 | fn largest<T: std::cmp::PartialOrd>(list: &[T]) -> &T {
  |             ++++++++++++++++++++++

For more information about this error, try `rustc --explain E0369`.
error: could not compile `chapter10` (bin "chapter10") due to 1 previous error
```

Đoạn văn bản gợi ý (help) có nhắc đến `std::cmp::PartialOrd`, vốn là một trait, và chúng ta sẽ nói về trait trong phần tiếp theo. Hiện tại, hãy biết rằng lỗi này nói rằng thân của `largest` sẽ không hoạt động với mọi type có thể có của `T`. Vì chúng ta muốn so sánh các giá trị có type `T` trong thân hàm, chúng ta chỉ có thể dùng các type mà giá trị của chúng có thể sắp thứ tự được. Để cho phép so sánh, thư viện chuẩn có trait `std::cmp::PartialOrd` mà bạn có thể implement trên các type (xem Phụ lục C để biết thêm về trait này). Để sửa Listing 10-5, chúng ta có thể làm theo gợi ý trong đoạn help và giới hạn các type hợp lệ cho `T` chỉ còn những type implement `PartialOrd`. Khi đó listing sẽ compile được, vì thư viện chuẩn đã implement `PartialOrd` cho cả `i32` và `char`.

### Trong định nghĩa struct

Chúng ta cũng có thể định nghĩa struct sử dụng một tham số kiểu generic trong một hoặc nhiều field bằng cú pháp `<>`. Listing 10-6 định nghĩa một struct `Point<T>` để chứa các giá trị tọa độ `x` và `y` thuộc bất kỳ type nào.

Tên file: src/main.rs

```rust
struct Point<T> {
    x: T,
    y: T,
}

fn main() {
    let integer = Point { x: 5, y: 10 };
    let float = Point { x: 1.0, y: 4.0 };
}
```

[Listing 10-6](#listing-10-6): Một struct `Point<T>` chứa các giá trị `x` và `y` có type `T`

Cú pháp dùng generics trong định nghĩa struct tương tự như cú pháp dùng trong định nghĩa hàm. Đầu tiên, chúng ta khai báo tên của tham số kiểu bên trong cặp dấu ngoặc nhọn ngay sau tên struct. Sau đó, chúng ta dùng type generic trong định nghĩa struct ở những chỗ mà lẽ ra chúng ta sẽ chỉ định kiểu dữ liệu cụ thể.

Lưu ý rằng vì chúng ta chỉ dùng một type generic để định nghĩa `Point<T>`, định nghĩa này nói rằng struct `Point<T>` là generic trên một type `T` nào đó, và các field `x` và `y` *đều* có cùng type đó, bất kể type đó là gì. Nếu chúng ta tạo một instance của `Point<T>` có các giá trị thuộc các type khác nhau, như trong Listing 10-7, code của chúng ta sẽ không compile được.

Tên file: src/main.rs

```rust
struct Point<T> {
    x: T,
    y: T,
}

fn main() {
    let wont_work = Point { x: 5, y: 4.0 };
}
```

[Listing 10-7](#listing-10-7): Các field `x` và `y` phải có cùng type vì cả hai đều có cùng kiểu dữ liệu generic `T`.

Trong ví dụ này, khi gán giá trị số nguyên `5` cho `x`, chúng ta cho compiler biết rằng type generic `T` sẽ là số nguyên đối với instance này của `Point<T>`. Sau đó, khi chỉ định `4.0` cho `y`, field mà chúng ta đã định nghĩa có cùng type với `x`, chúng ta sẽ gặp lỗi không khớp type như sau:

```console
$ cargo run
   Compiling chapter10 v0.1.0 (file:///projects/chapter10)
error[E0308]: mismatched types
 --> src/main.rs:7:38
  |
7 |     let wont_work = Point { x: 5, y: 4.0 };
  |                                      ^^^ expected integer, found floating-point number

For more information about this error, try `rustc --explain E0308`.
error: could not compile `chapter10` (bin "chapter10") due to 1 previous error
```

Để định nghĩa một struct `Point` trong đó `x` và `y` đều là generic nhưng có thể có các type khác nhau, chúng ta có thể dùng nhiều tham số kiểu generic. Ví dụ, trong Listing 10-8, chúng ta thay đổi định nghĩa của `Point` để nó là generic trên các type `T` và `U`, trong đó `x` có type `T` và `y` có type `U`.

Tên file: src/main.rs

```rust
struct Point<T, U> {
    x: T,
    y: U,
}

fn main() {
    let both_integer = Point { x: 5, y: 10 };
    let both_float = Point { x: 1.0, y: 4.0 };
    let integer_and_float = Point { x: 5, y: 4.0 };
}
```

[Listing 10-8](#listing-10-8): Một `Point<T, U>` generic trên hai type để `x` và `y` có thể là các giá trị thuộc các type khác nhau

Giờ thì tất cả các instance của `Point` ở trên đều được cho phép! Bạn có thể dùng bao nhiêu tham số kiểu generic trong một định nghĩa tùy thích, nhưng dùng nhiều hơn một vài cái sẽ khiến code khó đọc. Nếu bạn thấy mình cần rất nhiều type generic trong code, điều đó có thể cho thấy code của bạn cần được tái cấu trúc thành những phần nhỏ hơn.

### Trong định nghĩa enum

Giống như với struct, chúng ta có thể định nghĩa enum để chứa các kiểu dữ liệu generic trong các variant của chúng. Hãy xem lại enum `Option<T>` do thư viện chuẩn cung cấp, thứ mà chúng ta đã dùng trong Chương 6:

```rust
enum Option<T> {
    Some(T),
    None,
}
```

Định nghĩa này giờ hẳn đã dễ hiểu hơn với bạn. Như bạn có thể thấy, enum `Option<T>` là generic trên type `T` và có hai variant: `Some`, chứa một giá trị có type `T`, và variant `None` không chứa giá trị nào. Bằng cách dùng enum `Option<T>`, chúng ta có thể diễn đạt khái niệm trừu tượng về một giá trị tùy chọn (optional), và vì `Option<T>` là generic, chúng ta có thể dùng sự trừu tượng này bất kể type của giá trị tùy chọn là gì.

Enum cũng có thể dùng nhiều type generic. Định nghĩa của enum `Result` mà chúng ta đã dùng trong Chương 9 là một ví dụ:

```rust
enum Result<T, E> {
    Ok(T),
    Err(E),
}
```

Enum `Result` là generic trên hai type, `T` và `E`, và có hai variant: `Ok`, chứa một giá trị có type `T`, và `Err`, chứa một giá trị có type `E`. Định nghĩa này giúp việc dùng enum `Result` trở nên tiện lợi ở bất kỳ đâu chúng ta có một thao tác có thể thành công (trả về một giá trị có type `T` nào đó) hoặc thất bại (trả về một lỗi có type `E` nào đó). Thực tế, đây chính là thứ chúng ta đã dùng để mở file trong Listing 9-3, trong đó `T` được điền bằng type `std::fs::File` khi file được mở thành công và `E` được điền bằng type `std::io::Error` khi có vấn đề trong việc mở file.

Khi bạn nhận ra những tình huống trong code có nhiều định nghĩa struct hoặc enum chỉ khác nhau ở type của các giá trị mà chúng chứa, bạn có thể tránh trùng lặp bằng cách dùng type generic thay thế.

### Trong định nghĩa method

Chúng ta có thể implement method trên struct và enum (như đã làm trong Chương 5) và cũng dùng type generic trong định nghĩa của chúng. Listing 10-9 cho thấy struct `Point<T>` mà chúng ta đã định nghĩa trong Listing 10-6 với một method tên là `x` được implement trên nó.

Tên file: src/main.rs

```rust
struct Point<T> {
    x: T,
    y: T,
}

impl<T> Point<T> {
    fn x(&self) -> &T {
        &self.x
    }
}

fn main() {
    let p = Point { x: 5, y: 10 };

    println!("p.x = {}", p.x());
}
```

[Listing 10-9](#listing-10-9): Implement một method tên là `x` trên struct `Point<T>`, method này sẽ trả về một reference tới field `x` có type `T`

Ở đây, chúng ta đã định nghĩa một method tên là `x` trên `Point<T>` trả về một reference tới dữ liệu trong field `x`.

Lưu ý rằng chúng ta phải khai báo `T` ngay sau `impl` để có thể dùng `T` nhằm chỉ ra rằng chúng ta đang implement method trên type `Point<T>`. Bằng cách khai báo `T` là một type generic sau `impl`, Rust có thể xác định rằng type trong cặp ngoặc nhọn của `Point` là một type generic chứ không phải một type cụ thể. Chúng ta có thể chọn một tên khác cho tham số generic này so với tham số generic được khai báo trong định nghĩa struct, nhưng dùng cùng một tên là cách làm theo quy ước. Nếu bạn viết một method bên trong một `impl` có khai báo type generic, method đó sẽ được định nghĩa trên mọi instance của type, bất kể type cụ thể nào cuối cùng thay thế cho type generic.

Chúng ta cũng có thể chỉ định các ràng buộc trên type generic khi định nghĩa method trên type. Ví dụ, chúng ta có thể implement method chỉ trên các instance `Point<f32>` thay vì trên các instance `Point<T>` với bất kỳ type generic nào. Trong Listing 10-10, chúng ta dùng type cụ thể `f32`, nghĩa là chúng ta không khai báo type nào sau `impl`.

Tên file: src/main.rs

```rust
impl Point<f32> {
    fn distance_from_origin(&self) -> f32 {
        (self.x.powi(2) + self.y.powi(2)).sqrt()
    }
}
```

[Listing 10-10](#listing-10-10): Một khối `impl` chỉ áp dụng cho struct có một type cụ thể nhất định cho tham số kiểu generic `T`

Đoạn code này có nghĩa là type `Point<f32>` sẽ có method `distance_from_origin`; các instance khác của `Point<T>` mà `T` không phải type `f32` sẽ không có method này. Method này đo xem điểm của chúng ta cách điểm có tọa độ (0.0, 0.0) bao xa và dùng các phép toán chỉ có sẵn cho các type số thực dấu phẩy động (floating-point).

Các tham số kiểu generic trong định nghĩa struct không phải lúc nào cũng giống với những tham số mà bạn dùng trong signature của các method của chính struct đó. Listing 10-11 dùng các type generic `X1` và `Y1` cho struct `Point` và `X2` và `Y2` cho signature của method `mixup` để làm ví dụ rõ ràng hơn. Method này tạo một instance `Point` mới với giá trị `x` lấy từ `Point` `self` (có type `X1`) và giá trị `y` lấy từ `Point` được truyền vào (có type `Y2`).

Tên file: src/main.rs

```rust
struct Point<X1, Y1> {
    x: X1,
    y: Y1,
}

impl<X1, Y1> Point<X1, Y1> {
    fn mixup<X2, Y2>(self, other: Point<X2, Y2>) -> Point<X1, Y2> {
        Point {
            x: self.x,
            y: other.y,
        }
    }
}

fn main() {
    let p1 = Point { x: 5, y: 10.4 };
    let p2 = Point { x: "Hello", y: 'c' };

    let p3 = p1.mixup(p2);

    println!("p3.x = {}, p3.y = {}", p3.x, p3.y);
}
```

[Listing 10-11](#listing-10-11): Một method sử dụng các type generic khác với định nghĩa struct của nó

Trong `main`, chúng ta đã định nghĩa một `Point` có `i32` cho `x` (với giá trị `5`) và `f64` cho `y` (với giá trị `10.4`). Biến `p2` là một struct `Point` có string slice cho `x` (với giá trị `"Hello"`) và `char` cho `y` (với giá trị `c`). Gọi `mixup` trên `p1` với đối số `p2` cho chúng ta `p3`, biến này sẽ có `i32` cho `x` vì `x` đến từ `p1`. Biến `p3` sẽ có `char` cho `y` vì `y` đến từ `p2`. Lời gọi macro `println!` sẽ in ra `p3.x = 5, p3.y = c`.

Mục đích của ví dụ này là minh họa một tình huống trong đó một số tham số generic được khai báo cùng `impl` và một số được khai báo cùng định nghĩa method. Ở đây, các tham số generic `X1` và `Y1` được khai báo sau `impl` vì chúng đi cùng định nghĩa struct. Các tham số generic `X2` và `Y2` được khai báo sau `fn mixup` vì chúng chỉ liên quan đến method.

### Hiệu năng của code sử dụng generics

Có thể bạn đang tự hỏi liệu có tốn chi phí lúc runtime khi dùng tham số kiểu generic hay không. Tin tốt là việc dùng type generic sẽ không khiến chương trình của bạn chạy chậm hơn so với khi dùng type cụ thể.

Rust đạt được điều này bằng cách thực hiện monomorphization cho code dùng generics tại compile time. *Monomorphization* (đơn hình hóa) là quá trình biến code generic thành code cụ thể bằng cách điền vào các type cụ thể được dùng khi compile. Trong quá trình này, compiler làm ngược lại các bước mà chúng ta đã dùng để tạo hàm generic trong Listing 10-5: compiler xem xét tất cả những chỗ mà code generic được gọi và sinh code cho các type cụ thể được dùng khi gọi code generic đó.

Hãy xem cách việc này hoạt động bằng cách dùng enum generic `Option<T>` của thư viện chuẩn:

```rust
let integer = Some(5);
let float = Some(5.0);
```

Khi Rust compile đoạn code này, nó thực hiện monomorphization. Trong quá trình đó, compiler đọc các giá trị đã được dùng trong các instance `Option<T>` và xác định hai loại `Option<T>`: một loại là `i32` và loại kia là `f64`. Do đó, nó mở rộng định nghĩa generic của `Option<T>` thành hai định nghĩa được chuyên biệt hóa cho `i32` và `f64`, qua đó thay thế định nghĩa generic bằng các định nghĩa cụ thể.

Phiên bản đã được monomorphize của code trông tương tự như sau (compiler dùng những cái tên khác với những tên mà chúng ta dùng ở đây để minh họa):

Tên file: src/main.rs

```rust
enum Option_i32 {
    Some(i32),
    None,
}

enum Option_f64 {
    Some(f64),
    None,
}

fn main() {
    let integer = Option_i32::Some(5);
    let float = Option_f64::Some(5.0);
}
```

`Option<T>` generic được thay thế bằng các định nghĩa cụ thể do compiler tạo ra. Vì Rust compile code generic thành code chỉ định type trong từng trường hợp, chúng ta không phải trả bất kỳ chi phí runtime nào cho việc dùng generics. Khi code chạy, nó hoạt động y như khi chúng ta tự tay sao chép từng định nghĩa. Quá trình monomorphization làm cho generics của Rust cực kỳ hiệu quả tại runtime.
