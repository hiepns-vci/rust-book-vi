<!-- source: https://doc.rust-lang.org/stable/book/ch05-02-example-structs.html -->

## Một chương trình ví dụ dùng Struct

Để hiểu khi nào chúng ta có thể muốn dùng struct, hãy viết một chương trình
tính diện tích hình chữ nhật. Chúng ta sẽ bắt đầu bằng các biến đơn lẻ
rồi refactor chương trình cho đến khi chuyển sang dùng struct.

Hãy tạo một dự án binary mới bằng Cargo tên là *rectangles*, nhận vào
chiều rộng và chiều cao của một hình chữ nhật tính bằng pixel và tính diện tích
của hình chữ nhật đó. Listing 5-8 cho thấy một chương trình ngắn với một cách làm
chính xác điều đó trong *src/main.rs* của dự án.

Tên file: src/main.rs

```rust
fn main() {
    let width1 = 30;
    let height1 = 50;

    println!(
        "The area of the rectangle is {} square pixels.",
        area(width1, height1)
    );
}

fn area(width: u32, height: u32) -> u32 {
    width * height
}
```

[Listing 5-8](#listing-5-8): Tính diện tích một hình chữ nhật được chỉ định bằng hai biến chiều rộng và chiều cao riêng biệt

Bây giờ, hãy chạy chương trình này bằng `cargo run`:

```console
$ cargo run
   Compiling rectangles v0.1.0 (file:///projects/rectangles)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.42s
     Running `target/debug/rectangles`
The area of the rectangle is 1500 square pixels.
```

Đoạn code này tính được diện tích hình chữ nhật bằng cách gọi
hàm `area` với từng chiều, nhưng chúng ta có thể làm nhiều hơn để code này rõ ràng
và dễ đọc hơn.

Vấn đề của đoạn code này thể hiện rõ trong signature của `area`:

```rust
fn area(width: u32, height: u32) -> u32 {
```

Hàm `area` được cho là tính diện tích của một hình chữ nhật, nhưng
hàm chúng ta viết lại có hai tham số, và không có chỗ nào trong
chương trình cho thấy rõ rằng các tham số này có liên quan với nhau. Sẽ dễ đọc và dễ
quản lý hơn nếu nhóm chiều rộng và chiều cao lại với nhau. Chúng ta đã thảo luận một cách
có thể làm điều đó trong phần [“Kiểu Tuple”](ch03-02-data-types.md#the-tuple-type)
của Chương 3: dùng tuple.

### Refactor bằng Tuple

Listing 5-9 cho thấy một phiên bản khác của chương trình dùng tuple.

Tên file: src/main.rs

```rust
fn main() {
    let rect1 = (30, 50);

    println!(
        "The area of the rectangle is {} square pixels.",
        area(rect1)
    );
}

fn area(dimensions: (u32, u32)) -> u32 {
    dimensions.0 * dimensions.1
}
```

[Listing 5-9](#listing-5-9): Chỉ định chiều rộng và chiều cao của hình chữ nhật bằng một tuple

Xét theo một khía cạnh, chương trình này tốt hơn. Tuple cho phép chúng ta thêm một chút cấu trúc, và
giờ chúng ta chỉ truyền một đối số. Nhưng xét theo khía cạnh khác, phiên bản này kém
rõ ràng hơn: Tuple không đặt tên cho các phần tử, nên chúng ta phải truy cập theo chỉ số vào các phần của
tuple, khiến phép tính kém hiển nhiên hơn.

Nhầm lẫn giữa chiều rộng và chiều cao không quan trọng với phép tính diện tích, nhưng nếu
chúng ta muốn vẽ hình chữ nhật lên màn hình, thì điều đó lại quan trọng! Chúng ta sẽ phải
nhớ rằng `width` là chỉ số `0` của tuple và `height` là chỉ số
`1` của tuple. Nếu người khác dùng code của chúng ta, họ sẽ còn khó tìm hiểu và
ghi nhớ điều này hơn nữa. Vì chúng ta chưa truyền đạt được ý nghĩa của
dữ liệu trong code, nên giờ việc đưa lỗi vào trở nên dễ dàng hơn.

### Refactor bằng Struct

Chúng ta dùng struct để thêm ý nghĩa bằng cách gắn nhãn cho dữ liệu. Chúng ta có thể biến đổi tuple
đang dùng thành một struct có tên cho toàn bộ cũng như tên cho từng
phần, như trong Listing 5-10.

Tên file: src/main.rs

```rust
struct Rectangle {
    width: u32,
    height: u32,
}

fn main() {
    let rect1 = Rectangle {
        width: 30,
        height: 50,
    };

    println!(
        "The area of the rectangle is {} square pixels.",
        area(&rect1)
    );
}

fn area(rectangle: &Rectangle) -> u32 {
    rectangle.width * rectangle.height
}
```

[Listing 5-10](#listing-5-10): Định nghĩa struct `Rectangle`

Ở đây, chúng ta đã định nghĩa một struct và đặt tên là `Rectangle`. Bên trong cặp
ngoặc nhọn, chúng ta định nghĩa các field là `width` và `height`, cả hai đều có
kiểu `u32`. Sau đó, trong `main`, chúng ta tạo một instance cụ thể của `Rectangle`
có chiều rộng `30` và chiều cao `50`.

Hàm `area` giờ được định nghĩa với một tham số, mà chúng ta đặt tên là
`rectangle`, có kiểu là một immutable borrow của một instance struct `Rectangle`.
Như đã đề cập trong Chương 4, chúng ta muốn borrow struct thay vì
lấy ownership của nó. Bằng cách này, `main` giữ lại ownership và có thể tiếp tục
dùng `rect1`, đó là lý do chúng ta dùng `&` trong signature của hàm và
ở chỗ gọi hàm.

Hàm `area` truy cập các field `width` và `height` của instance `Rectangle`
(lưu ý rằng truy cập field của một instance struct được borrow không
move giá trị của field, đó là lý do bạn thường thấy struct được borrow). Signature
của hàm `area` giờ nói chính xác điều chúng ta muốn: Tính diện tích
của `Rectangle`, dùng các field `width` và `height` của nó. Điều này cho thấy
chiều rộng và chiều cao có liên quan với nhau, và nó đặt tên mang tính mô tả cho
các giá trị thay vì dùng chỉ số tuple `0` và `1`. Đây là
một thắng lợi về sự rõ ràng.

### Thêm chức năng bằng Derived Trait

Sẽ rất hữu ích nếu có thể in một instance của `Rectangle` trong khi
debug chương trình và xem giá trị của tất cả các field. Listing 5-11 thử
dùng [macro `println!`](https://doc.rust-lang.org/stable/std/macro.println.html) như chúng ta đã dùng trong
các chương trước. Tuy nhiên, cách này sẽ không hoạt động.

Tên file: src/main.rs

```rust
struct Rectangle {
    width: u32,
    height: u32,
}

fn main() {
    let rect1 = Rectangle {
        width: 30,
        height: 50,
    };

    println!("rect1 is {rect1}");
}
```

[Listing 5-11](#listing-5-11): Thử in một instance `Rectangle`

Khi compile đoạn code này, chúng ta nhận được một lỗi với thông báo chính như sau:

```text
error[E0277]: `Rectangle` doesn't implement `std::fmt::Display`
```

Macro `println!` có thể thực hiện nhiều kiểu định dạng, và mặc định, cặp ngoặc
nhọn bảo `println!` dùng kiểu định dạng gọi là `Display`: output dành cho
người dùng cuối đọc trực tiếp. Các kiểu nguyên thủy chúng ta đã thấy tới giờ
đều implement `Display` mặc định vì chỉ có một cách bạn muốn hiển thị
số `1` hay bất kỳ kiểu nguyên thủy nào khác cho người dùng. Nhưng với struct, cách
`println!` nên định dạng output kém rõ ràng hơn vì có nhiều khả năng
hiển thị hơn: Bạn có muốn dấu phẩy hay không? Bạn có muốn in cặp
ngoặc nhọn không? Có nên hiển thị tất cả các field không? Do sự mơ hồ này, Rust
không cố đoán điều chúng ta muốn, và struct không có sẵn
implementation của `Display` để dùng với `println!` và placeholder `{}`.

Nếu đọc tiếp các lỗi, chúng ta sẽ thấy ghi chú hữu ích này:

```text
help: the trait `std::fmt::Display` is not implemented for `Rectangle`
  --> src/main.rs:1:1
```

Hãy thử xem! Lời gọi macro `println!` giờ sẽ trông như `println!("rect1 is {rect1:?}");`. Đặt specifier `:?` bên trong cặp ngoặc nhọn cho
`println!` biết chúng ta muốn dùng một định dạng output gọi là `Debug`. Trait `Debug`
cho phép chúng ta in struct theo cách hữu ích cho lập trình viên để
có thể thấy giá trị của nó trong khi debug code.

Compile code với thay đổi này. Chán thật! Chúng ta vẫn gặp lỗi:

```text
error[E0277]: `Rectangle` doesn't implement `Debug`
```

Nhưng một lần nữa, compiler lại cho chúng ta một ghi chú hữu ích:

```text
   |                        required by this formatting parameter
   |
```

Rust *thực sự* có chức năng in ra thông tin debug, nhưng chúng ta
phải chủ động bật (opt in) để chức năng đó khả dụng cho struct của mình.
Để làm vậy, chúng ta thêm outer attribute `#[derive(Debug)]` ngay trước
định nghĩa struct, như trong Listing 5-12.

Tên file: src/main.rs

```rust
#[derive(Debug)]
struct Rectangle {
    width: u32,
    height: u32,
}

fn main() {
    let rect1 = Rectangle {
        width: 30,
        height: 50,
    };

    println!("rect1 is {rect1:?}");
}
```

[Listing 5-12](#listing-5-12): Thêm attribute để derive trait `Debug` và in instance `Rectangle` bằng định dạng debug

Giờ khi chạy chương trình, chúng ta sẽ không gặp lỗi nào, và sẽ thấy
output sau:

```console
$ cargo run
   Compiling rectangles v0.1.0 (file:///projects/rectangles)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.48s
     Running `target/debug/rectangles`
rect1 is Rectangle { width: 30, height: 50 }
```

Tuyệt! Đây không phải output đẹp nhất, nhưng nó hiển thị giá trị của tất cả các field
của instance này, điều chắc chắn sẽ giúp ích khi debug. Khi có
struct lớn hơn, sẽ hữu ích nếu có output dễ đọc hơn một chút; trong
những trường hợp đó, chúng ta có thể dùng `{:#?}` thay cho `{:?}` trong chuỗi của `println!`. Trong
ví dụ này, dùng kiểu `{:#?}` sẽ cho ra output sau:

```console
$ cargo run
   Compiling rectangles v0.1.0 (file:///projects/rectangles)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.48s
     Running `target/debug/rectangles`
rect1 is Rectangle {
    width: 30,
    height: 50,
}
```

Một cách khác để in ra một giá trị theo định dạng `Debug` là dùng [macro
`dbg!`](https://doc.rust-lang.org/stable/std/macro.dbg.html), macro này lấy ownership của một biểu thức (trái ngược
với `println!`, vốn nhận một reference), in ra tên file và số dòng nơi
lời gọi macro `dbg!` xuất hiện trong code cùng với giá trị kết quả
của biểu thức đó, rồi trả lại ownership của giá trị.

Lưu ý: Gọi macro `dbg!` sẽ in ra luồng console lỗi chuẩn
(`stderr`), trái ngược với `println!`, vốn in ra luồng console output
chuẩn (`stdout`). Chúng ta sẽ nói thêm về `stderr` và `stdout` trong
[phần “Chuyển hướng lỗi sang Standard Error” ở Chương
12](ch12-06-writing-to-stderr-instead-of-stdout.md).

Đây là một ví dụ mà chúng ta quan tâm đến giá trị được gán cho
field `width`, cũng như giá trị của toàn bộ struct trong `rect1`:

```rust
#[derive(Debug)]
struct Rectangle {
    width: u32,
    height: u32,
}

fn main() {
    let scale = 2;
    let rect1 = Rectangle {
        width: dbg!(30 * scale),
        height: 50,
    };

    dbg!(&rect1);
}
```

Chúng ta có thể đặt `dbg!` bao quanh biểu thức `30 * scale` và, vì `dbg!`
trả lại ownership của giá trị biểu thức, field `width` sẽ nhận
cùng giá trị như khi không có lời gọi `dbg!` ở đó. Chúng ta không muốn `dbg!`
lấy ownership của `rect1`, nên dùng một reference tới `rect1` trong lời gọi tiếp theo.
Đây là output của ví dụ này:

```console
$ cargo run
   Compiling rectangles v0.1.0 (file:///projects/rectangles)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.61s
     Running `target/debug/rectangles`
[src/main.rs:10:16] 30 * scale = 60
[src/main.rs:14:5] &rect1 = Rectangle {
    width: 60,
    height: 50,
}
```

Chúng ta có thể thấy phần output đầu tiên đến từ dòng 10 của *src/main.rs*, nơi chúng ta
debug biểu thức `30 * scale`, và giá trị kết quả của nó là `60` (định dạng
`Debug` được implement cho số nguyên là chỉ in giá trị của chúng). Lời gọi
`dbg!` ở dòng 14 của *src/main.rs* in ra giá trị của `&rect1`, chính là
struct `Rectangle`. Output này dùng định dạng `Debug` đẹp (pretty) của
kiểu `Rectangle`. Macro `dbg!` có thể thực sự hữu ích khi bạn đang cố
tìm hiểu code của mình đang làm gì!

Ngoài trait `Debug`, Rust còn cung cấp một số trait để chúng ta
dùng với attribute `derive`, có thể thêm hành vi hữu ích cho các kiểu tùy
chỉnh. Những trait đó và hành vi của chúng được liệt kê trong [Phụ lục C](appendix-03-derivable-traits.md). Chúng ta sẽ đề cập cách implement những trait này với hành vi tùy chỉnh cũng
như cách tạo trait của riêng bạn trong Chương 10. Ngoài ra còn có nhiều
attribute khác ngoài `derive`; để biết thêm thông tin, hãy xem [phần “Attributes”
của Rust Reference](https://doc.rust-lang.org/stable/reference/attributes.html).

Hàm `area` của chúng ta rất cụ thể: Nó chỉ tính diện tích hình chữ nhật.
Sẽ hữu ích nếu gắn hành vi này chặt chẽ hơn với struct `Rectangle`
vì nó sẽ không hoạt động với kiểu nào khác. Hãy xem cách chúng ta có thể tiếp tục
refactor code này bằng cách biến hàm `area` thành method `area`
được định nghĩa trên kiểu `Rectangle`.
