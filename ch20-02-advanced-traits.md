<!-- source: https://doc.rust-lang.org/stable/book/ch20-02-advanced-traits.html -->

## Trait nâng cao (Advanced Traits)

Chúng ta đã lần đầu đề cập đến trait trong phần [“Định nghĩa hành vi chung bằng
Trait”](ch10-02-traits.md) ở Chương 10, nhưng khi đó chúng ta chưa bàn đến các
chi tiết nâng cao hơn. Giờ đây khi bạn đã biết nhiều hơn về Rust, chúng ta có
thể đi sâu vào những chi tiết tỉ mỉ.

### Định nghĩa trait với associated type

*Associated type* (kiểu liên kết) kết nối một kiểu giữ chỗ (type placeholder)
với một trait sao cho các định nghĩa method của trait có thể dùng những kiểu giữ
chỗ này trong signature của chúng. Bên implement trait sẽ chỉ định kiểu cụ thể
được dùng thay cho kiểu giữ chỗ trong implementation cụ thể đó. Bằng cách này,
chúng ta có thể định nghĩa một trait sử dụng một số type mà không cần biết chính
xác các type đó là gì cho đến khi trait được implement.

Chúng tôi đã mô tả phần lớn các tính năng nâng cao trong chương này là hiếm khi
cần đến. Associated type nằm ở khoảng giữa: Chúng được dùng ít hơn các tính năng
được giải thích trong phần còn lại của cuốn sách, nhưng phổ biến hơn nhiều tính
năng khác được bàn đến trong chương này.

Một ví dụ về trait có associated type là trait `Iterator` mà thư viện chuẩn cung
cấp. Associated type được đặt tên là `Item` và đại diện cho type của các giá trị
mà type implement trait `Iterator` đang duyệt qua. Định nghĩa của trait
`Iterator` được thể hiện trong Listing 20-13.

```rust
pub trait Iterator {
    type Item;

    fn next(&mut self) -> Option<Self::Item>;
}
```

[Listing 20-13](#listing-20-13): Định nghĩa của trait `Iterator` có một associated type `Item`

Type `Item` là một kiểu giữ chỗ, và định nghĩa của method `next` cho thấy nó sẽ
trả về các giá trị có type `Option<Self::Item>`. Những bên implement trait
`Iterator` sẽ chỉ định kiểu cụ thể cho `Item`, và method `next` sẽ trả về một
`Option` chứa giá trị thuộc kiểu cụ thể đó.

Associated type có vẻ giống một khái niệm tương tự generic, ở chỗ generic cho
phép chúng ta định nghĩa một hàm mà không cần chỉ định nó có thể xử lý những type
nào. Để xem xét sự khác biệt giữa hai khái niệm này, chúng ta sẽ xem một
implementation của trait `Iterator` trên một type tên là `Counter`, trong đó chỉ
định type `Item` là `u32`:

Tên file: src/lib.rs

```rust
impl Iterator for Counter {
    type Item = u32;

    fn next(&mut self) -> Option<Self::Item> {
        // --snip--
```

Cú pháp này có vẻ tương đương với cú pháp của generic. Vậy tại sao không định
nghĩa trait `Iterator` bằng generic, như trong Listing 20-14?

```rust
pub trait Iterator<T> {
    fn next(&mut self) -> Option<T>;
}
```

[Listing 20-14](#listing-20-14): Một định nghĩa giả định của trait `Iterator` sử dụng generic

Điểm khác biệt là khi dùng generic, như trong Listing 20-14, chúng ta phải chú
thích type trong mỗi implementation; vì chúng ta cũng có thể implement
`Iterator<String> for Counter` hoặc bất kỳ type nào khác, nên chúng ta có thể có
nhiều implementation của `Iterator` cho `Counter`. Nói cách khác, khi một trait
có tham số generic, nó có thể được implement cho một type nhiều lần, mỗi lần thay
đổi kiểu cụ thể của các tham số generic type. Khi dùng method `next` trên
`Counter`, chúng ta sẽ phải cung cấp chú thích type để cho biết muốn dùng
implementation nào của `Iterator`.

Với associated type, chúng ta không cần chú thích type, vì không thể implement
một trait trên một type nhiều lần. Trong Listing 20-13 với định nghĩa dùng
associated type, chúng ta chỉ có thể chọn type của `Item` một lần duy nhất vì chỉ
có thể có một `impl Iterator for Counter`. Chúng ta không phải chỉ định rằng mình
muốn một iterator gồm các giá trị `u32` ở mọi nơi gọi `next` trên `Counter`.

Associated type cũng trở thành một phần trong "hợp đồng" của trait: Bên
implement trait phải cung cấp một type để thay thế cho kiểu giữ chỗ associated
type. Associated type thường có tên mô tả cách type đó sẽ được dùng, và việc viết
tài liệu cho associated type trong tài liệu API là một thực hành tốt.

### Dùng tham số generic mặc định và nạp chồng toán tử (Operator Overloading)

Khi dùng tham số generic type, chúng ta có thể chỉ định một kiểu cụ thể mặc định
cho generic type đó. Điều này giúp bên implement trait không cần chỉ định kiểu cụ
thể nếu kiểu mặc định đã phù hợp. Bạn chỉ định kiểu mặc định khi khai báo một
generic type bằng cú pháp `<PlaceholderType=ConcreteType>`.

Một ví dụ tuyệt vời về tình huống mà kỹ thuật này hữu ích là *nạp chồng toán tử*
(operator overloading), trong đó bạn tùy chỉnh hành vi của một toán tử (chẳng hạn
`+`) trong những tình huống cụ thể.

Rust không cho phép bạn tạo toán tử của riêng mình hoặc nạp chồng các toán tử
tùy ý. Nhưng bạn có thể nạp chồng các phép toán và trait tương ứng được liệt kê
trong `std::ops` bằng cách implement các trait gắn với toán tử đó. Ví dụ, trong
Listing 20-15, chúng ta nạp chồng toán tử `+` để cộng hai instance `Point` với
nhau. Chúng ta làm điều này bằng cách implement trait `Add` trên struct `Point`.

Tên file: src/main.rs

```rust
use std::ops::Add;

#[derive(Debug, Copy, Clone, PartialEq)]
struct Point {
    x: i32,
    y: i32,
}

impl Add for Point {
    type Output = Point;

    fn add(self, other: Point) -> Point {
        Point {
            x: self.x + other.x,
            y: self.y + other.y,
        }
    }
}

fn main() {
    assert_eq!(
        Point { x: 1, y: 0 } + Point { x: 2, y: 3 },
        Point { x: 3, y: 3 }
    );
}
```

[Listing 20-15](#listing-20-15): Implement trait `Add` để nạp chồng toán tử `+` cho các instance `Point`

Method `add` cộng các giá trị `x` của hai instance `Point` và các giá trị `y`
của hai instance `Point` để tạo ra một `Point` mới. Trait `Add` có một associated
type tên là `Output`, xác định type được trả về từ method `add`.

Generic type mặc định trong đoạn code này nằm trong trait `Add`. Đây là định
nghĩa của nó:

```rust
trait Add<Rhs=Self> {
    type Output;

    fn add(self, rhs: Rhs) -> Self::Output;
}
```

Đoạn code này nhìn chung trông quen thuộc: một trait với một method và một
associated type. Phần mới là `Rhs=Self`: Cú pháp này được gọi là *tham số type
mặc định* (default type parameters). Tham số generic type `Rhs` (viết tắt của
“right-hand side” — vế phải) định nghĩa type của tham số `rhs` trong method
`add`. Nếu chúng ta không chỉ định kiểu cụ thể cho `Rhs` khi implement trait
`Add`, type của `Rhs` sẽ mặc định là `Self`, tức là type mà chúng ta đang
implement `Add` lên.

Khi implement `Add` cho `Point`, chúng ta đã dùng giá trị mặc định cho `Rhs` vì
muốn cộng hai instance `Point`. Hãy xem một ví dụ implement trait `Add` trong đó
chúng ta muốn tùy chỉnh type `Rhs` thay vì dùng mặc định.

Chúng ta có hai struct, `Millimeters` và `Meters`, chứa các giá trị theo những
đơn vị khác nhau. Việc bọc mỏng một type có sẵn trong một struct khác như thế
này được gọi là *newtype pattern*, mà chúng tôi mô tả chi tiết hơn trong phần
[“Implement trait bên ngoài với Newtype
Pattern”](ch20-02-advanced-traits.md#implementing-external-traits-with-the-newtype-pattern).
Chúng ta muốn cộng giá trị tính bằng milimét với giá trị tính bằng mét và để
implementation của `Add` thực hiện việc chuyển đổi một cách chính xác. Chúng ta
có thể implement `Add` cho `Millimeters` với `Meters` là `Rhs`, như trong
Listing 20-16.

Tên file: src/lib.rs

```rust
use std::ops::Add;

struct Millimeters(u32);
struct Meters(u32);

impl Add<Meters> for Millimeters {
    type Output = Millimeters;

    fn add(self, other: Meters) -> Millimeters {
        Millimeters(self.0 + (other.0 * 1000))
    }
}
```

[Listing 20-16](#listing-20-16): Implement trait `Add` trên `Millimeters` để cộng `Millimeters` với `Meters`

Để cộng `Millimeters` và `Meters`, chúng ta chỉ định `impl Add<Meters>` để đặt
giá trị cho tham số type `Rhs` thay vì dùng giá trị mặc định `Self`.

Bạn sẽ dùng tham số type mặc định theo hai cách chính:

1. Để mở rộng một type mà không làm hỏng code hiện có
2. Để cho phép tùy chỉnh trong những trường hợp cụ thể mà phần lớn người dùng sẽ không cần

Trait `Add` của thư viện chuẩn là một ví dụ cho mục đích thứ hai: Thông thường,
bạn sẽ cộng hai type giống nhau, nhưng trait `Add` cung cấp khả năng tùy chỉnh
vượt ra ngoài điều đó. Việc dùng tham số type mặc định trong định nghĩa trait
`Add` nghĩa là phần lớn thời gian bạn không phải chỉ định tham số bổ sung. Nói
cách khác, không cần một chút code mẫu (boilerplate) trong implementation, giúp
trait dễ dùng hơn.

Mục đích thứ nhất tương tự mục đích thứ hai nhưng theo chiều ngược lại: Nếu bạn
muốn thêm một tham số type vào một trait có sẵn, bạn có thể cho nó một giá trị
mặc định để cho phép mở rộng chức năng của trait mà không làm hỏng code
implementation hiện có.

### Phân biệt giữa các method trùng tên

Không có gì trong Rust ngăn một trait có method trùng tên với method của một
trait khác, Rust cũng không ngăn bạn implement cả hai trait trên cùng một type.
Bạn cũng có thể implement một method trực tiếp trên type với tên trùng với các
method từ trait.

Khi gọi các method trùng tên, bạn sẽ cần cho Rust biết bạn muốn dùng method nào.
Hãy xem đoạn code trong Listing 20-17, nơi chúng ta đã định nghĩa hai trait,
`Pilot` và `Wizard`, cả hai đều có một method tên là `fly`. Sau đó chúng ta
implement cả hai trait trên type `Human`, vốn đã có sẵn một method tên `fly`
được implement trên nó. Mỗi method `fly` làm một việc khác nhau.

Tên file: src/main.rs

```rust
trait Pilot {
    fn fly(&self);
}

trait Wizard {
    fn fly(&self);
}

struct Human;

impl Pilot for Human {
    fn fly(&self) {
        println!("This is your captain speaking.");
    }
}

impl Wizard for Human {
    fn fly(&self) {
        println!("Up!");
    }
}

impl Human {
    fn fly(&self) {
        println!("*waving arms furiously*");
    }
}
```

[Listing 20-17](#listing-20-17): Hai trait được định nghĩa có method `fly` và được implement trên type `Human`, đồng thời một method `fly` được implement trực tiếp trên `Human`.

Khi gọi `fly` trên một instance của `Human`, compiler mặc định gọi method được
implement trực tiếp trên type, như trong Listing 20-18.

Tên file: src/main.rs

```rust
fn main() {
    let person = Human;
    person.fly();
}
```

[Listing 20-18](#listing-20-18): Gọi `fly` trên một instance của `Human`

Chạy đoạn code này sẽ in ra `*waving arms furiously*`, cho thấy Rust đã gọi
method `fly` được implement trực tiếp trên `Human`.

Để gọi các method `fly` từ trait `Pilot` hoặc trait `Wizard`, chúng ta cần dùng
cú pháp tường minh hơn để chỉ định method `fly` nào mà chúng ta muốn nói đến.
Listing 20-19 minh họa cú pháp này.

Tên file: src/main.rs

```rust
fn main() {
    let person = Human;
    Pilot::fly(&person);
    Wizard::fly(&person);
    person.fly();
}
```

[Listing 20-19](#listing-20-19): Chỉ định method `fly` của trait nào mà chúng ta muốn gọi

Việc chỉ định tên trait trước tên method giúp Rust hiểu rõ implementation nào của
`fly` mà chúng ta muốn gọi. Chúng ta cũng có thể viết `Human::fly(&person)`, tương
đương với `person.fly()` mà chúng ta đã dùng trong Listing 20-19, nhưng cách này
viết dài hơn một chút nếu chúng ta không cần phân biệt.

Chạy đoạn code này sẽ in ra như sau:

```console
$ cargo run
   Compiling traits-example v0.1.0 (file:///projects/traits-example)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.46s
     Running `target/debug/traits-example`
This is your captain speaking.
Up!
*waving arms furiously*
```

Vì method `fly` nhận một tham số `self`, nên nếu chúng ta có hai *type* cùng
implement một *trait*, Rust có thể tìm ra implementation nào của trait cần dùng
dựa trên type của `self`.

Tuy nhiên, các associated function không phải method thì không có tham số
`self`. Khi có nhiều type hoặc trait định nghĩa các hàm không phải method với
cùng tên hàm, Rust không phải lúc nào cũng biết bạn muốn nói đến type nào trừ khi
bạn dùng cú pháp đầy đủ (fully qualified syntax). Ví dụ, trong Listing 20-20,
chúng ta tạo một trait cho một trại cứu hộ động vật muốn đặt tên cho tất cả chó
con là Spot. Chúng ta tạo trait `Animal` với một associated function không phải
method là `baby_name`. Trait `Animal` được implement cho struct `Dog`, trên đó
chúng ta cũng cung cấp trực tiếp một associated function không phải method là
`baby_name`.

Tên file: src/main.rs

```rust
trait Animal {
    fn baby_name() -> String;
}

struct Dog;

impl Dog {
    fn baby_name() -> String {
        String::from("Spot")
    }
}

impl Animal for Dog {
    fn baby_name() -> String {
        String::from("puppy")
    }
}

fn main() {
    println!("A baby dog is called a {}", Dog::baby_name());
}
```

[Listing 20-20](#listing-20-20): Một trait có associated function và một type có associated function trùng tên cũng đồng thời implement trait đó

Chúng ta implement code đặt tên tất cả chó con là Spot trong associated function
`baby_name` được định nghĩa trên `Dog`. Type `Dog` cũng implement trait
`Animal`, vốn mô tả những đặc điểm mà mọi loài động vật đều có. Chó con được gọi
là puppy, và điều đó được thể hiện trong implementation của trait `Animal` trên
`Dog`, ở hàm `baby_name` gắn với trait `Animal`.

Trong `main`, chúng ta gọi hàm `Dog::baby_name`, hàm này gọi associated function
được định nghĩa trực tiếp trên `Dog`. Đoạn code này in ra như sau:

```console
$ cargo run
   Compiling traits-example v0.1.0 (file:///projects/traits-example)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.54s
     Running `target/debug/traits-example`
A baby dog is called a Spot
```

Kết quả này không phải điều chúng ta muốn. Chúng ta muốn gọi hàm `baby_name` là
một phần của trait `Animal` mà chúng ta đã implement trên `Dog` để code in ra
`A baby dog is called a puppy`. Kỹ thuật chỉ định tên trait mà chúng ta dùng
trong Listing 20-19 không giúp được ở đây; nếu đổi `main` thành đoạn code trong
Listing 20-21, chúng ta sẽ gặp lỗi biên dịch.

Tên file: src/main.rs

```rust
fn main() {
    println!("A baby dog is called a {}", Animal::baby_name());
}
```

[Listing 20-21](#listing-20-21): Cố gọi hàm `baby_name` từ trait `Animal`, nhưng Rust không biết nên dùng implementation nào

Vì `Animal::baby_name` không có tham số `self`, và có thể có các type khác cũng
implement trait `Animal`, nên Rust không thể xác định implementation nào của
`Animal::baby_name` mà chúng ta muốn. Chúng ta sẽ nhận lỗi compiler sau:

```console
$ cargo run
   Compiling traits-example v0.1.0 (file:///projects/traits-example)
error[E0790]: cannot call associated function on trait without specifying the corresponding `impl` type
  --> src/main.rs:20:43
   |
 2 |     fn baby_name() -> String;
   |     ------------------------- `Animal::baby_name` defined here
...
20 |     println!("A baby dog is called a {}", Animal::baby_name());
   |                                           ^^^^^^^^^^^^^^^^^^^ cannot call associated function of trait
   |
help: use the fully-qualified path to the only available implementation
   |
20 |     println!("A baby dog is called a {}", <Dog as Animal>::baby_name());
   |                                           +++++++       +

For more information about this error, try `rustc --explain E0790`.
error: could not compile `traits-example` (bin "traits-example") due to 1 previous error
```

Để phân biệt và cho Rust biết rằng chúng ta muốn dùng implementation của
`Animal` cho `Dog` chứ không phải implementation của `Animal` cho một type nào
khác, chúng ta cần dùng cú pháp đầy đủ. Listing 20-22 minh họa cách dùng cú pháp
đầy đủ.

Tên file: src/main.rs

```rust
fn main() {
    println!("A baby dog is called a {}", <Dog as Animal>::baby_name());
}
```

[Listing 20-22](#listing-20-22): Dùng cú pháp đầy đủ để chỉ định rằng chúng ta muốn gọi hàm `baby_name` từ trait `Animal` như được implement trên `Dog`

Chúng ta đang cung cấp cho Rust một chú thích type bên trong cặp ngoặc nhọn, cho
biết chúng ta muốn gọi method `baby_name` từ trait `Animal` như được implement
trên `Dog`, bằng cách nói rằng chúng ta muốn coi type `Dog` là một `Animal` cho
lần gọi hàm này. Giờ đây đoạn code sẽ in ra điều chúng ta muốn:

```console
$ cargo run
   Compiling traits-example v0.1.0 (file:///projects/traits-example)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.48s
     Running `target/debug/traits-example`
A baby dog is called a puppy
```

Nói chung, cú pháp đầy đủ được định nghĩa như sau:

```rust
<Type as Trait>::function(receiver_if_method, next_arg, ...);
```

Với các associated function không phải method, sẽ không có `receiver`: Chỉ có
danh sách các đối số còn lại. Bạn có thể dùng cú pháp đầy đủ ở mọi nơi gọi hàm
hoặc method. Tuy nhiên, bạn được phép bỏ qua bất kỳ phần nào của cú pháp này mà
Rust có thể suy ra từ thông tin khác trong chương trình. Bạn chỉ cần dùng cú pháp
dài dòng hơn này trong những trường hợp có nhiều implementation dùng cùng một
tên và Rust cần được giúp để xác định implementation nào bạn muốn gọi.

### Sử dụng supertrait

Đôi khi bạn có thể viết một định nghĩa trait phụ thuộc vào một trait khác: Để
một type implement trait thứ nhất, bạn muốn yêu cầu type đó cũng implement trait
thứ hai. Bạn làm vậy để định nghĩa trait của bạn có thể sử dụng các associated
item của trait thứ hai. Trait mà định nghĩa trait của bạn dựa vào được gọi là
*supertrait* của trait đó.

Ví dụ, giả sử chúng ta muốn tạo một trait `OutlinePrint` với method
`outline_print` sẽ in một giá trị đã cho được định dạng sao cho nó được đóng
khung bằng dấu sao. Tức là, với một struct `Point` implement trait `Display` của
thư viện chuẩn để cho ra `(x, y)`, khi gọi `outline_print` trên một instance
`Point` có `1` cho `x` và `3` cho `y`, nó sẽ in ra như sau:

```text
**********
*        *
* (1, 3) *
*        *
**********
```

Trong implementation của method `outline_print`, chúng ta muốn dùng chức năng
của trait `Display`. Vì vậy, chúng ta cần chỉ định rằng trait `OutlinePrint` chỉ
hoạt động với các type cũng implement `Display` và cung cấp chức năng mà
`OutlinePrint` cần. Chúng ta có thể làm điều đó trong định nghĩa trait bằng cách
chỉ định `OutlinePrint: Display`. Kỹ thuật này tương tự như việc thêm một trait
bound vào trait. Listing 20-23 cho thấy một implementation của trait
`OutlinePrint`.

Tên file: src/main.rs

```rust
use std::fmt;

trait OutlinePrint: fmt::Display {
    fn outline_print(&self) {
        let output = self.to_string();
        let len = output.len();
        println!("{}", "*".repeat(len + 4));
        println!("*{}*", " ".repeat(len + 2));
        println!("* {output} *");
        println!("*{}*", " ".repeat(len + 2));
        println!("{}", "*".repeat(len + 4));
    }
}
```

[Listing 20-23](#listing-20-23): Implement trait `OutlinePrint` yêu cầu chức năng từ `Display`

Vì chúng ta đã chỉ định rằng `OutlinePrint` yêu cầu trait `Display`, nên chúng
ta có thể dùng hàm `to_string` vốn được tự động implement cho mọi type implement
`Display`. Nếu chúng ta cố dùng `to_string` mà không thêm dấu hai chấm và chỉ
định trait `Display` sau tên trait, chúng ta sẽ nhận lỗi báo rằng không tìm thấy
method nào tên `to_string` cho type `&Self` trong scope hiện tại.

Hãy xem điều gì xảy ra khi chúng ta cố implement `OutlinePrint` trên một type
không implement `Display`, chẳng hạn struct `Point`:

Tên file: src/main.rs

```rust
struct Point {
    x: i32,
    y: i32,
}

impl OutlinePrint for Point {}
```

Chúng ta nhận lỗi báo rằng `Display` là bắt buộc nhưng chưa được implement:

```console
$ cargo run
   Compiling traits-example v0.1.0 (file:///projects/traits-example)
error[E0277]: `Point` doesn't implement `std::fmt::Display`
  --> src/main.rs:20:23
   |
20 | impl OutlinePrint for Point {}
   |                       ^^^^^ unsatisfied trait bound
   |
help: the trait `std::fmt::Display` is not implemented for `Point`
  --> src/main.rs:15:1
   |
15 | struct Point {
   | ^^^^^^^^^^^^
note: required by a bound in `OutlinePrint`
  --> src/main.rs:3:21
   |
 3 | trait OutlinePrint: fmt::Display {
   |                     ^^^^^^^^^^^^ required by this bound in `OutlinePrint`

error[E0277]: `Point` doesn't implement `std::fmt::Display`
  --> src/main.rs:24:7
   |
24 |     p.outline_print();
   |       ^^^^^^^^^^^^^ unsatisfied trait bound
   |
help: the trait `std::fmt::Display` is not implemented for `Point`
  --> src/main.rs:15:1
   |
15 | struct Point {
   | ^^^^^^^^^^^^
note: required by a bound in `OutlinePrint::outline_print`
  --> src/main.rs:3:21
   |
 3 | trait OutlinePrint: fmt::Display {
   |                     ^^^^^^^^^^^^ required by this bound in `OutlinePrint::outline_print`
 4 |     fn outline_print(&self) {
   |        ------------- required by a bound in this associated function

For more information about this error, try `rustc --explain E0277`.
error: could not compile `traits-example` (bin "traits-example") due to 2 previous errors
```

Để sửa lỗi này, chúng ta implement `Display` trên `Point` và thỏa mãn ràng buộc
mà `OutlinePrint` yêu cầu, như sau:

Tên file: src/main.rs

```rust
use std::fmt;

impl fmt::Display for Point {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "({}, {})", self.x, self.y)
    }
}
```

Khi đó, việc implement trait `OutlinePrint` trên `Point` sẽ biên dịch thành
công, và chúng ta có thể gọi `outline_print` trên một instance `Point` để hiển
thị nó bên trong một khung viền bằng dấu sao.

### Implement trait bên ngoài với Newtype Pattern

Trong phần [“Implement một trait trên một
type”](ch10-02-traits.md#implementing-a-trait-on-a-type) ở Chương 10, chúng ta
đã nhắc đến orphan rule (quy tắc mồ côi), quy định rằng chúng ta chỉ được phép
implement một trait trên một type nếu trait hoặc type, hoặc cả hai, là cục bộ
trong crate của chúng ta. Có thể vượt qua giới hạn này bằng newtype pattern, tức
là tạo một type mới trong một tuple struct. (Chúng ta đã đề cập đến tuple struct
trong phần [“Tạo các type khác nhau bằng Tuple
Struct”](ch05-01-defining-structs.md#creating-different-types-with-tuple-structs)
ở Chương 5.) Tuple struct này sẽ có một field và là một lớp bọc mỏng quanh type
mà chúng ta muốn implement trait. Khi đó, type bọc (wrapper) là cục bộ trong
crate của chúng ta, và chúng ta có thể implement trait trên wrapper đó. *Newtype*
là một thuật ngữ bắt nguồn từ ngôn ngữ lập trình Haskell. Không có chi phí hiệu
năng nào lúc runtime khi dùng pattern này, và type wrapper được loại bỏ ở compile
time.

Ví dụ, giả sử chúng ta muốn implement `Display` trên `Vec<T>`, điều mà orphan
rule ngăn chúng ta làm trực tiếp vì trait `Display` và type `Vec<T>` được định
nghĩa bên ngoài crate của chúng ta. Chúng ta có thể tạo một struct `Wrapper` chứa
một instance của `Vec<T>`; sau đó, chúng ta có thể implement `Display` trên
`Wrapper` và dùng giá trị `Vec<T>`, như trong Listing 20-24.

Tên file: src/main.rs

```rust
use std::fmt;

struct Wrapper(Vec<String>);

impl fmt::Display for Wrapper {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "[{}]", self.0.join(", "))
    }
}

fn main() {
    let w = Wrapper(vec![String::from("hello"), String::from("world")]);
    println!("w = {w}");
}
```

[Listing 20-24](#listing-20-24): Tạo một type `Wrapper` bao quanh `Vec<String>` để implement `Display`

Implementation của `Display` dùng `self.0` để truy cập `Vec<T>` bên trong vì
`Wrapper` là một tuple struct và `Vec<T>` là phần tử ở chỉ số 0 trong tuple. Sau
đó, chúng ta có thể dùng chức năng của trait `Display` trên `Wrapper`.

Nhược điểm của kỹ thuật này là `Wrapper` là một type mới, nên nó không có các
method của giá trị mà nó đang chứa. Chúng ta sẽ phải implement tất cả các method
của `Vec<T>` trực tiếp trên `Wrapper` sao cho các method đó ủy thác cho `self.0`,
điều này sẽ cho phép chúng ta đối xử với `Wrapper` y hệt như một `Vec<T>`. Nếu
muốn type mới có mọi method mà type bên trong có, việc implement trait `Deref`
trên `Wrapper` để trả về type bên trong sẽ là một giải pháp (chúng ta đã bàn về
việc implement trait `Deref` trong phần [“Đối xử với Smart Pointer như Reference
thông thường”](ch15-02-deref.md#treating-smart-pointers-like-regular-references)
ở Chương 15). Nếu không muốn type `Wrapper` có tất cả method của type bên
trong — ví dụ, để giới hạn hành vi của type `Wrapper` — chúng ta sẽ phải tự
implement thủ công chỉ những method mà mình thực sự muốn.

Newtype pattern này cũng hữu ích ngay cả khi không liên quan đến trait. Hãy
chuyển hướng và xem xét một số cách nâng cao để tương tác với hệ thống type của
Rust.
