<!-- source: https://doc.rust-lang.org/stable/book/ch15-02-deref.html -->

## Đối xử với smart pointer như reference thông thường

Việc implement trait `Deref` cho phép bạn tùy chỉnh hành vi của *toán tử dereference* `*` (đừng nhầm với toán tử nhân hay toán tử glob). Bằng cách implement `Deref` theo cách mà một smart pointer có thể được đối xử như một reference thông thường, bạn có thể viết code thao tác trên reference và dùng chính đoạn code đó với smart pointer.

Trước tiên, hãy xem toán tử dereference hoạt động như thế nào với reference thông thường. Sau đó, chúng ta sẽ thử định nghĩa một type tùy chỉnh hoạt động giống `Box<T>` và xem tại sao toán tử dereference không hoạt động như với reference trên type mới được định nghĩa của chúng ta. Chúng ta sẽ khám phá cách việc implement trait `Deref` giúp smart pointer có thể hoạt động theo những cách tương tự reference. Sau đó, chúng ta sẽ xem tính năng deref coercion của Rust và cách nó cho phép chúng ta làm việc với cả reference lẫn smart pointer.

### Đi theo reference tới giá trị

Một reference thông thường là một loại con trỏ, và một cách để hình dung con trỏ là như một mũi tên chỉ tới một giá trị được lưu ở nơi khác. Trong Listing 15-6, chúng ta tạo một reference tới một giá trị `i32` rồi dùng toán tử dereference để đi theo reference tới giá trị đó.

Tên file: src/main.rs

```rust
fn main() {
    let x = 5;
    let y = &x;

    assert_eq!(5, x);
    assert_eq!(5, *y);
}
```

[Listing 15-6](#listing-15-6): Dùng toán tử dereference để đi theo một reference tới một giá trị `i32`

Biến `x` chứa một giá trị `i32` là `5`. Chúng ta gán `y` bằng một reference tới `x`. Chúng ta có thể assert rằng `x` bằng `5`. Tuy nhiên, nếu muốn assert về giá trị trong `y`, chúng ta phải dùng `*y` để đi theo reference tới giá trị mà nó đang trỏ tới (vì vậy mới gọi là *dereference*) để compiler có thể so sánh giá trị thực sự. Một khi dereference `y`, chúng ta có quyền truy cập tới giá trị số nguyên mà `y` đang trỏ tới, giá trị mà chúng ta có thể so sánh với `5`.

Nếu thay vào đó chúng ta thử viết `assert_eq!(5, y);`, chúng ta sẽ gặp lỗi compile sau:

```console
$ cargo run
   Compiling deref-example v0.1.0 (file:///projects/deref-example)
error[E0277]: can't compare `{integer}` with `&{integer}`
 --> src/main.rs:6:5
  |
6 |     assert_eq!(5, y);
  |     ^^^^^^^^^^^^^^^^ no implementation for `{integer} == &{integer}`
  |
  = help: the trait `PartialEq<&{integer}>` is not implemented for `{integer}`
  = help: the following other types implement trait `PartialEq<Rhs>`:
            f128
            f16
            f32
            f64
            i128
            i16
            i32
            i64
          and 8 others

For more information about this error, try `rustc --explain E0277`.
error: could not compile `deref-example` (bin "deref-example") due to 1 previous error
```

Việc so sánh một số với một reference tới một số là không được phép vì chúng là các type khác nhau. Chúng ta phải dùng toán tử dereference để đi theo reference tới giá trị mà nó đang trỏ tới.

### Dùng `Box<T>` như một reference

Chúng ta có thể viết lại đoạn code trong Listing 15-6 để dùng `Box<T>` thay vì reference; toán tử dereference được dùng trên `Box<T>` trong Listing 15-7 hoạt động theo cùng cách với toán tử dereference được dùng trên reference trong Listing 15-6.

Tên file: src/main.rs

```rust
fn main() {
    let x = 5;
    let y = Box::new(x);

    assert_eq!(5, x);
    assert_eq!(5, *y);
}
```

[Listing 15-7](#listing-15-7): Dùng toán tử dereference trên một `Box<i32>`

Khác biệt chính giữa Listing 15-7 và Listing 15-6 là ở đây chúng ta gán `y` thành một instance của box trỏ tới một bản sao giá trị của `x`, thay vì một reference trỏ tới giá trị của `x`. Trong assertion cuối cùng, chúng ta có thể dùng toán tử dereference để đi theo con trỏ của box theo cùng cách mà chúng ta đã làm khi `y` là một reference. Tiếp theo, chúng ta sẽ khám phá điều gì đặc biệt ở `Box<T>` cho phép chúng ta dùng toán tử dereference, bằng cách định nghĩa type box của riêng mình.

### Định nghĩa smart pointer của riêng chúng ta

Hãy xây dựng một wrapper type tương tự type `Box<T>` do thư viện chuẩn cung cấp để trải nghiệm việc các type smart pointer mặc định hoạt động khác với reference như thế nào. Sau đó, chúng ta sẽ xem cách thêm khả năng dùng toán tử dereference.

Lưu ý: Có một khác biệt lớn giữa type `MyBox<T>` mà chúng ta sắp xây dựng và `Box<T>` thật: phiên bản của chúng ta sẽ không lưu dữ liệu trên heap. Ví dụ này tập trung vào `Deref`, nên việc dữ liệu thực sự được lưu ở đâu ít quan trọng hơn hành vi giống con trỏ.

Type `Box<T>` về cơ bản được định nghĩa là một tuple struct với một phần tử, vì vậy Listing 15-8 định nghĩa một type `MyBox<T>` theo cùng cách. Chúng ta cũng sẽ định nghĩa một hàm `new` tương ứng với hàm `new` được định nghĩa trên `Box<T>`.

Tên file: src/main.rs

```rust
struct MyBox<T>(T);

impl<T> MyBox<T> {
    fn new(x: T) -> MyBox<T> {
        MyBox(x)
    }
}
```

[Listing 15-8](#listing-15-8): Định nghĩa một type `MyBox<T>`

Chúng ta định nghĩa một struct tên là `MyBox` và khai báo một generic parameter `T` vì chúng ta muốn type của mình chứa được giá trị thuộc bất kỳ type nào. Type `MyBox` là một tuple struct với một phần tử kiểu `T`. Hàm `MyBox::new` nhận một tham số kiểu `T` và trả về một instance `MyBox` chứa giá trị được truyền vào.

Hãy thử thêm hàm `main` trong Listing 15-7 vào Listing 15-8 và thay đổi nó để dùng type `MyBox<T>` mà chúng ta đã định nghĩa thay vì `Box<T>`. Đoạn code trong Listing 15-9 sẽ không compile được, vì Rust không biết cách dereference `MyBox`.

Tên file: src/main.rs

```rust
fn main() {
    let x = 5;
    let y = MyBox::new(x);

    assert_eq!(5, x);
    assert_eq!(5, *y);
}
```

[Listing 15-9](#listing-15-9): Thử dùng `MyBox<T>` theo cùng cách chúng ta đã dùng reference và `Box<T>`

Đây là lỗi compile nhận được:

```console
$ cargo run
   Compiling deref-example v0.1.0 (file:///projects/deref-example)
error[E0614]: type `MyBox<{integer}>` cannot be dereferenced
  --> src/main.rs:14:19
   |
14 |     assert_eq!(5, *y);
   |                   ^^ can't be dereferenced

For more information about this error, try `rustc --explain E0614`.
error: could not compile `deref-example` (bin "deref-example") due to 1 previous error
```

Type `MyBox<T>` của chúng ta không thể bị dereference vì chúng ta chưa implement khả năng đó cho type của mình. Để cho phép dereference bằng toán tử `*`, chúng ta implement trait `Deref`.

### Implement trait `Deref`

Như đã thảo luận trong phần [“Implement một trait cho một type”](ch10-02-traits.md#implementing-a-trait-on-a-type) ở Chương 10, để implement một trait, chúng ta cần cung cấp implementation cho các method bắt buộc của trait đó. Trait `Deref`, do thư viện chuẩn cung cấp, yêu cầu chúng ta implement một method tên là `deref`, method này borrow `self` và trả về một reference tới dữ liệu bên trong. Listing 15-10 chứa một implementation của `Deref` để thêm vào định nghĩa của `MyBox<T>`.

Tên file: src/main.rs

```rust
use std::ops::Deref;

impl<T> Deref for MyBox<T> {
    type Target = T;

    fn deref(&self) -> &Self::Target {
        &self.0
    }
}
```

[Listing 15-10](#listing-15-10): Implement `Deref` cho `MyBox<T>`

Cú pháp `type Target = T;` định nghĩa một associated type để trait `Deref` sử dụng. Associated type là một cách hơi khác để khai báo một generic parameter, nhưng hiện tại bạn không cần lo về chúng; chúng ta sẽ tìm hiểu chi tiết hơn ở Chương 20.

Chúng ta điền vào thân method `deref` bằng `&self.0` để `deref` trả về một reference tới giá trị mà chúng ta muốn truy cập bằng toán tử `*`; nhớ lại từ phần [“Tạo các type khác nhau với tuple struct”](ch05-01-defining-structs.md#creating-different-types-with-tuple-structs) ở Chương 5 rằng `.0` truy cập giá trị đầu tiên trong một tuple struct. Hàm `main` trong Listing 15-9 gọi `*` trên giá trị `MyBox<T>` giờ đã compile được, và các assertion đều pass!

Không có trait `Deref`, compiler chỉ có thể dereference các reference `&`. Method `deref` cho compiler khả năng lấy một giá trị thuộc bất kỳ type nào implement `Deref` và gọi method `deref` để lấy một reference mà nó biết cách dereference.

Khi chúng ta viết `*y` trong Listing 15-9, phía sau hậu trường Rust thực sự đã chạy đoạn code này:

```rust
*(y.deref())
```

Rust thay thế toán tử `*` bằng một lời gọi tới method `deref` rồi một phép dereference thông thường, để chúng ta không phải nghĩ xem mình có cần gọi method `deref` hay không. Tính năng này của Rust cho phép chúng ta viết code hoạt động giống hệt nhau dù chúng ta có một reference thông thường hay một type implement `Deref`.

Lý do method `deref` trả về một reference tới một giá trị, và phép dereference thông thường bên ngoài cặp ngoặc trong `*(y.deref())` vẫn cần thiết, có liên quan tới hệ thống ownership. Nếu method `deref` trả về trực tiếp giá trị thay vì một reference tới giá trị, giá trị đó sẽ bị move ra khỏi `self`. Chúng ta không muốn lấy ownership của giá trị bên trong `MyBox<T>` trong trường hợp này hay trong hầu hết các trường hợp chúng ta dùng toán tử dereference.

Lưu ý rằng toán tử `*` được thay thế bằng một lời gọi tới method `deref` rồi một lời gọi tới toán tử `*` chỉ một lần, mỗi khi chúng ta dùng một `*` trong code. Vì việc thay thế toán tử `*` không đệ quy vô hạn, cuối cùng chúng ta nhận được dữ liệu kiểu `i32`, khớp với `5` trong `assert_eq!` ở Listing 15-9.

### Dùng deref coercion trong hàm và method

*Deref coercion* (ép kiểu tự động qua deref) chuyển một reference tới một type implement trait `Deref` thành một reference tới một type khác. Ví dụ, deref coercion có thể chuyển `&String` thành `&str` vì `String` implement trait `Deref` sao cho nó trả về `&str`. Deref coercion là một tiện ích mà Rust thực hiện trên các đối số của hàm và method, và nó chỉ hoạt động trên các type implement trait `Deref`. Nó xảy ra tự động khi chúng ta truyền một reference tới giá trị của một type cụ thể làm đối số cho một hàm hoặc method mà type đó không khớp với type của tham số trong định nghĩa hàm hoặc method. Một chuỗi các lời gọi tới method `deref` sẽ chuyển type mà chúng ta cung cấp thành type mà tham số cần.

Deref coercion được thêm vào Rust để những lập trình viên viết các lời gọi hàm và method không cần thêm quá nhiều phép tham chiếu và dereference tường minh với `&` và `*`. Tính năng deref coercion cũng cho phép chúng ta viết nhiều code hơn có thể hoạt động với cả reference lẫn smart pointer.

Để thấy deref coercion hoạt động, hãy dùng type `MyBox<T>` mà chúng ta đã định nghĩa trong Listing 15-8 cũng như implementation của `Deref` mà chúng ta đã thêm trong Listing 15-10. Listing 15-11 cho thấy định nghĩa của một hàm có tham số là string slice.

Tên file: src/main.rs

```rust
fn hello(name: &str) {
    println!("Hello, {name}!");
}
```

[Listing 15-11](#listing-15-11): Một hàm `hello` có tham số `name` kiểu `&str`

Ví dụ, chúng ta có thể gọi hàm `hello` với một string slice làm đối số, chẳng hạn `hello("Rust");`. Deref coercion giúp có thể gọi `hello` với một reference tới một giá trị kiểu `MyBox<String>`, như trong Listing 15-12.

Tên file: src/main.rs

```rust
fn main() {
    let m = MyBox::new(String::from("Rust"));
    hello(&m);
}
```

[Listing 15-12](#listing-15-12): Gọi `hello` với một reference tới một giá trị `MyBox<String>`, chạy được nhờ deref coercion

Ở đây chúng ta gọi hàm `hello` với đối số `&m`, là một reference tới một giá trị `MyBox<String>`. Vì chúng ta đã implement trait `Deref` cho `MyBox<T>` trong Listing 15-10, Rust có thể biến `&MyBox<String>` thành `&String` bằng cách gọi `deref`. Thư viện chuẩn cung cấp một implementation của `Deref` cho `String` trả về một string slice, và điều này có trong tài liệu API của `Deref`. Rust gọi `deref` một lần nữa để biến `&String` thành `&str`, khớp với định nghĩa của hàm `hello`.

Nếu Rust không implement deref coercion, chúng ta sẽ phải viết đoạn code trong Listing 15-13 thay vì đoạn code trong Listing 15-12 để gọi `hello` với một giá trị kiểu `&MyBox<String>`.

Tên file: src/main.rs

```rust
fn main() {
    let m = MyBox::new(String::from("Rust"));
    hello(&(*m)[..]);
}
```

[Listing 15-13](#listing-15-13): Đoạn code chúng ta sẽ phải viết nếu Rust không có deref coercion

`(*m)` dereference `MyBox<String>` thành một `String`. Sau đó, `&` và `[..]` lấy một string slice của `String` bằng toàn bộ chuỗi để khớp với signature của `hello`. Đoạn code không có deref coercion này khó đọc, khó viết và khó hiểu hơn với tất cả những ký hiệu liên quan. Deref coercion cho phép Rust tự động xử lý những chuyển đổi này cho chúng ta.

Khi trait `Deref` được định nghĩa cho các type liên quan, Rust sẽ phân tích các type và dùng `Deref::deref` bao nhiêu lần tùy cần thiết để có được một reference khớp với type của tham số. Số lần cần chèn `Deref::deref` được xác định lúc compile time, vì vậy không có chi phí nào lúc runtime khi tận dụng deref coercion!

### Xử lý deref coercion với mutable reference

Tương tự cách bạn dùng trait `Deref` để ghi đè toán tử `*` trên immutable reference, bạn có thể dùng trait `DerefMut` để ghi đè toán tử `*` trên mutable reference.

Rust thực hiện deref coercion khi nó tìm thấy các type và implementation trait trong ba trường hợp:

1. Từ `&T` sang `&U` khi `T: Deref<Target=U>`
2. Từ `&mut T` sang `&mut U` khi `T: DerefMut<Target=U>`
3. Từ `&mut T` sang `&U` khi `T: Deref<Target=U>`

Hai trường hợp đầu giống nhau, ngoại trừ việc trường hợp thứ hai liên quan tới tính mutable. Trường hợp đầu tiên nói rằng nếu bạn có một `&T`, và `T` implement `Deref` tới một type `U` nào đó, bạn có thể nhận được một `&U` một cách trong suốt. Trường hợp thứ hai nói rằng deref coercion tương tự cũng xảy ra với mutable reference.

Trường hợp thứ ba phức tạp hơn: Rust cũng sẽ ép một mutable reference thành một immutable reference. Nhưng điều ngược lại thì *không* thể: immutable reference sẽ không bao giờ bị ép thành mutable reference. Do các quy tắc borrowing, nếu bạn có một mutable reference, mutable reference đó phải là reference duy nhất tới dữ liệu đó (nếu không, chương trình sẽ không compile được). Chuyển một mutable reference thành một immutable reference sẽ không bao giờ vi phạm các quy tắc borrowing. Chuyển một immutable reference thành một mutable reference sẽ đòi hỏi immutable reference ban đầu phải là immutable reference duy nhất tới dữ liệu đó, nhưng các quy tắc borrowing không đảm bảo điều đó. Vì vậy, Rust không thể giả định rằng việc chuyển một immutable reference thành một mutable reference là khả thi.
