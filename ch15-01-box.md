<!-- source: https://doc.rust-lang.org/stable/book/ch15-01-box.html -->

## Dùng `Box<T>` để trỏ tới dữ liệu trên heap

Smart pointer đơn giản nhất là box, có type được viết là `Box<T>`. *Box* cho phép bạn lưu dữ liệu trên heap thay vì trên stack. Thứ còn lại trên stack là con trỏ tới dữ liệu trên heap. Hãy xem lại Chương 4 để ôn lại sự khác biệt giữa stack và heap.

Box không tốn chi phí hiệu năng nào, ngoài việc lưu dữ liệu của chúng trên heap thay vì trên stack. Nhưng chúng cũng không có nhiều khả năng bổ sung. Bạn sẽ dùng chúng thường xuyên nhất trong những tình huống sau:

- Khi bạn có một type mà kích thước không thể biết được lúc compile time, và bạn muốn dùng một giá trị của type đó trong một ngữ cảnh đòi hỏi kích thước chính xác
- Khi bạn có một lượng lớn dữ liệu, và bạn muốn chuyển ownership nhưng đảm bảo rằng dữ liệu sẽ không bị sao chép khi làm vậy
- Khi bạn muốn sở hữu một giá trị, và bạn chỉ quan tâm rằng nó là một type implement một trait cụ thể nào đó chứ không phải là một type cụ thể

Chúng ta sẽ minh họa tình huống đầu tiên trong phần [“Cho phép type đệ quy bằng box”](#enabling-recursive-types-with-boxes). Trong trường hợp thứ hai, việc chuyển ownership của một lượng lớn dữ liệu có thể mất nhiều thời gian vì dữ liệu bị sao chép qua lại trên stack. Để cải thiện hiệu năng trong tình huống này, chúng ta có thể lưu lượng lớn dữ liệu đó trên heap trong một box. Khi đó, chỉ có một lượng nhỏ dữ liệu con trỏ bị sao chép qua lại trên stack, trong khi dữ liệu mà nó tham chiếu tới vẫn nằm yên một chỗ trên heap. Trường hợp thứ ba được gọi là *trait object*, và phần [“Dùng trait object để trừu tượng hóa hành vi dùng chung”](ch18-02-trait-objects.md#using-trait-objects-to-abstract-over-shared-behavior) ở Chương 18 được dành riêng cho chủ đề đó. Vì vậy, những gì bạn học ở đây sẽ được áp dụng lại trong phần đó!

### Lưu dữ liệu trên heap

Trước khi thảo luận về trường hợp dùng `Box<T>` để lưu trữ trên heap, chúng ta sẽ tìm hiểu cú pháp và cách tương tác với các giá trị được lưu bên trong một `Box<T>`.

Listing 15-1 cho thấy cách dùng một box để lưu một giá trị `i32` trên heap.

Tên file: src/main.rs

```rust
fn main() {
    let b = Box::new(5);
    println!("b = {b}");
}
```

[Listing 15-1](#listing-15-1): Lưu một giá trị `i32` trên heap bằng một box

Chúng ta định nghĩa biến `b` có giá trị là một `Box` trỏ tới giá trị `5`, được cấp phát trên heap. Chương trình này sẽ in ra `b = 5`; trong trường hợp này, chúng ta có thể truy cập dữ liệu trong box tương tự như khi dữ liệu này nằm trên stack. Giống như bất kỳ giá trị được sở hữu nào, khi một box ra khỏi scope, như `b` ở cuối `main`, nó sẽ được giải phóng. Việc giải phóng xảy ra cho cả box (được lưu trên stack) lẫn dữ liệu mà nó trỏ tới (được lưu trên heap).

Đặt một giá trị đơn lẻ lên heap không hữu ích lắm, vì vậy bạn sẽ không thường xuyên dùng box riêng lẻ theo cách này. Để các giá trị như một `i32` đơn lẻ trên stack, nơi chúng được lưu theo mặc định, là phù hợp hơn trong phần lớn các tình huống. Hãy xem một trường hợp mà box cho phép chúng ta định nghĩa những type mà chúng ta sẽ không được phép định nghĩa nếu không có box.

### Cho phép type đệ quy bằng box

Một giá trị của *type đệ quy* (recursive type) có thể chứa một giá trị khác cùng type như một phần của chính nó. Type đệ quy gây ra vấn đề vì Rust cần biết lúc compile time một type chiếm bao nhiêu không gian. Tuy nhiên, việc lồng các giá trị của type đệ quy về lý thuyết có thể tiếp diễn vô hạn, nên Rust không thể biết giá trị đó cần bao nhiêu không gian. Vì box có kích thước biết trước, chúng ta có thể cho phép type đệ quy bằng cách chèn một box vào định nghĩa của type đệ quy.

Làm ví dụ về một type đệ quy, hãy cùng khám phá cons list. Đây là một kiểu dữ liệu thường thấy trong các ngôn ngữ lập trình hàm. Type cons list mà chúng ta sẽ định nghĩa khá đơn giản, ngoại trừ phần đệ quy; vì vậy, các khái niệm trong ví dụ mà chúng ta sẽ làm việc cùng sẽ hữu ích bất cứ khi nào bạn gặp những tình huống phức tạp hơn liên quan tới type đệ quy.

#### Tìm hiểu cons list

Một *cons list* là một cấu trúc dữ liệu bắt nguồn từ ngôn ngữ lập trình Lisp và các phương ngữ của nó, được tạo thành từ các cặp lồng nhau, và là phiên bản Lisp của danh sách liên kết (linked list). Tên của nó xuất phát từ hàm `cons` (viết tắt của *construct function*) trong Lisp, hàm này tạo một cặp mới từ hai đối số của nó. Bằng cách gọi `cons` trên một cặp gồm một giá trị và một cặp khác, chúng ta có thể tạo ra các cons list được tạo thành từ các cặp đệ quy.

Ví dụ, đây là cách biểu diễn bằng mã giả (pseudocode) của một cons list chứa danh sách `1, 2, 3`, với mỗi cặp nằm trong dấu ngoặc đơn:

```text
(1, (2, (3, Nil)))
```

Mỗi phần tử trong một cons list chứa hai thành phần: giá trị của phần tử hiện tại và của phần tử tiếp theo. Phần tử cuối cùng trong danh sách chỉ chứa một giá trị gọi là `Nil` mà không có phần tử tiếp theo. Một cons list được tạo ra bằng cách gọi đệ quy hàm `cons`. Tên chuẩn để biểu thị trường hợp cơ sở (base case) của đệ quy là `Nil`. Lưu ý rằng nó không giống với khái niệm “null” hay “nil” được thảo luận ở Chương 6, vốn là một giá trị không hợp lệ hoặc vắng mặt.

Cons list không phải là một cấu trúc dữ liệu được dùng phổ biến trong Rust. Phần lớn thời gian, khi bạn có một danh sách các phần tử trong Rust, `Vec<T>` là lựa chọn tốt hơn. Những kiểu dữ liệu đệ quy khác, phức tạp hơn, *thì* hữu ích trong nhiều tình huống, nhưng bằng cách bắt đầu với cons list trong chương này, chúng ta có thể khám phá cách box cho phép định nghĩa một kiểu dữ liệu đệ quy mà không bị phân tâm nhiều.

Listing 15-2 chứa định nghĩa enum cho một cons list. Lưu ý rằng đoạn code này chưa compile được, vì type `List` không có kích thước biết trước, điều mà chúng ta sẽ minh họa.

Tên file: src/main.rs

```rust
enum List {
    Cons(i32, List),
    Nil,
}
```

[Listing 15-2](#listing-15-2): Lần thử đầu tiên định nghĩa một enum để biểu diễn cấu trúc dữ liệu cons list chứa các giá trị `i32`

Lưu ý: Chúng ta đang implement một cons list chỉ chứa các giá trị `i32` cho mục đích của ví dụ này. Chúng ta hoàn toàn có thể implement nó bằng generic, như đã thảo luận ở Chương 10, để định nghĩa một type cons list có thể lưu giá trị của bất kỳ type nào.

Dùng type `List` để lưu danh sách `1, 2, 3` sẽ trông giống như đoạn code trong Listing 15-3.

Tên file: src/main.rs

```rust
// --snip--

use crate::List::{Cons, Nil};

fn main() {
    let list = Cons(1, Cons(2, Cons(3, Nil)));
}
```

[Listing 15-3](#listing-15-3): Dùng enum `List` để lưu danh sách `1, 2, 3`

Giá trị `Cons` đầu tiên chứa `1` và một giá trị `List` khác. Giá trị `List` này là một giá trị `Cons` khác chứa `2` và một giá trị `List` khác. Giá trị `List` này lại là một giá trị `Cons` nữa chứa `3` và một giá trị `List`, mà cuối cùng là `Nil`, variant không đệ quy báo hiệu điểm kết thúc của danh sách.

Nếu thử compile đoạn code trong Listing 15-3, chúng ta sẽ gặp lỗi như trong Listing 15-4.

```console
$ cargo run
   Compiling cons-list v0.1.0 (file:///projects/cons-list)
error[E0072]: recursive type `List` has infinite size
 --> src/main.rs:1:1
  |
1 | enum List {
  | ^^^^^^^^^
2 |     Cons(i32, List),
  |               ---- recursive without indirection
  |
help: insert some indirection (e.g., a `Box`, `Rc`, or `&`) to break the cycle
  |
2 |     Cons(i32, Box<List>),
  |               ++++    +

For more information about this error, try `rustc --explain E0072`.
error: could not compile `cons-list` (bin "cons-list") due to 1 previous error
```

[Listing 15-4](#listing-15-4): Lỗi chúng ta gặp khi cố định nghĩa một enum đệ quy

Lỗi cho thấy type này “has infinite size” (có kích thước vô hạn). Lý do là chúng ta đã định nghĩa `List` với một variant đệ quy: nó chứa trực tiếp một giá trị khác của chính nó. Kết quả là Rust không thể xác định cần bao nhiêu không gian để lưu một giá trị `List`. Hãy cùng phân tích lý do chúng ta gặp lỗi này. Trước tiên, chúng ta sẽ xem cách Rust quyết định cần bao nhiêu không gian để lưu một giá trị của một type không đệ quy.

#### Tính kích thước của một type không đệ quy

Nhớ lại enum `Message` mà chúng ta đã định nghĩa trong Listing 6-2 khi thảo luận về định nghĩa enum ở Chương 6:

```rust
enum Message {
    Quit,
    Move { x: i32, y: i32 },
    Write(String),
    ChangeColor(i32, i32, i32),
}
```

Để xác định cần cấp phát bao nhiêu không gian cho một giá trị `Message`, Rust duyệt qua từng variant để xem variant nào cần nhiều không gian nhất. Rust thấy rằng `Message::Quit` không cần chút không gian nào, `Message::Move` cần đủ không gian để lưu hai giá trị `i32`, và cứ thế. Vì chỉ một variant sẽ được dùng, không gian lớn nhất mà một giá trị `Message` cần là không gian cần để lưu variant lớn nhất của nó.

Hãy so sánh điều này với những gì xảy ra khi Rust cố xác định một type đệ quy như enum `List` trong Listing 15-2 cần bao nhiêu không gian. Compiler bắt đầu bằng cách xem variant `Cons`, variant này chứa một giá trị có type `i32` và một giá trị có type `List`. Do đó, `Cons` cần một lượng không gian bằng kích thước của một `i32` cộng với kích thước của một `List`. Để tìm ra type `List` cần bao nhiêu bộ nhớ, compiler xem xét các variant, bắt đầu với variant `Cons`. Variant `Cons` chứa một giá trị có type `i32` và một giá trị có type `List`, và quá trình này tiếp diễn vô hạn, như trong Hình 15-1.

![Một Cons list vô hạn: một hình chữ nhật có nhãn 'Cons' được chia thành hai hình chữ nhật nhỏ hơn. Hình chữ nhật nhỏ thứ nhất có nhãn 'i32', và hình chữ nhật nhỏ thứ hai có nhãn 'Cons' cùng một phiên bản nhỏ hơn của hình chữ nhật 'Cons' bên ngoài. Các hình chữ nhật 'Cons' tiếp tục chứa những phiên bản ngày càng nhỏ hơn của chính chúng cho đến khi hình chữ nhật nhỏ nhất còn đủ kích thước chứa một ký hiệu vô cực, cho thấy sự lặp lại này diễn ra mãi mãi.](https://doc.rust-lang.org/stable/book/img/trpl15-01.svg)

Hình 15-1: Một `List` vô hạn bao gồm vô hạn các variant `Cons`

#### Có được một type đệ quy với kích thước biết trước

Vì Rust không thể xác định cần cấp phát bao nhiêu không gian cho các type được định nghĩa đệ quy, compiler đưa ra lỗi kèm gợi ý hữu ích sau:

```text
help: insert some indirection (e.g., a `Box`, `Rc`, or `&`) to break the cycle
  |
2 |     Cons(i32, Box<List>),
  |               ++++    +
```

Trong gợi ý này, *indirection* (gián tiếp) có nghĩa là thay vì lưu trực tiếp một giá trị, chúng ta nên thay đổi cấu trúc dữ liệu để lưu giá trị một cách gián tiếp, bằng cách lưu một con trỏ tới giá trị đó.

Vì `Box<T>` là một con trỏ, Rust luôn biết một `Box<T>` cần bao nhiêu không gian: kích thước của một con trỏ không thay đổi theo lượng dữ liệu mà nó trỏ tới. Điều này có nghĩa là chúng ta có thể đặt một `Box<T>` bên trong variant `Cons` thay vì trực tiếp đặt một giá trị `List` khác. `Box<T>` sẽ trỏ tới giá trị `List` tiếp theo, vốn sẽ nằm trên heap chứ không nằm bên trong variant `Cons`. Về mặt khái niệm, chúng ta vẫn có một danh sách, được tạo bởi các danh sách chứa các danh sách khác, nhưng implementation này giờ giống như đặt các phần tử cạnh nhau hơn là lồng vào bên trong nhau.

Chúng ta có thể thay đổi định nghĩa của enum `List` trong Listing 15-2 và cách dùng `List` trong Listing 15-3 thành đoạn code trong Listing 15-5, đoạn code này sẽ compile được.

Tên file: src/main.rs

```rust
enum List {
    Cons(i32, Box<List>),
    Nil,
}

use crate::List::{Cons, Nil};

fn main() {
    let list = Cons(1, Box::new(Cons(2, Box::new(Cons(3, Box::new(Nil))))));
}
```

[Listing 15-5](#listing-15-5): Định nghĩa của `List` dùng `Box<T>` để có kích thước biết trước

Variant `Cons` cần kích thước của một `i32` cộng với không gian để lưu dữ liệu con trỏ của box. Variant `Nil` không lưu giá trị nào, nên nó cần ít không gian trên stack hơn variant `Cons`. Giờ chúng ta biết rằng bất kỳ giá trị `List` nào cũng sẽ chiếm kích thước của một `i32` cộng với kích thước dữ liệu con trỏ của một box. Bằng cách dùng box, chúng ta đã phá vỡ chuỗi đệ quy vô hạn, nên compiler có thể tính ra kích thước cần để lưu một giá trị `List`. Hình 15-2 cho thấy variant `Cons` giờ trông như thế nào.

![Một hình chữ nhật có nhãn 'Cons' được chia thành hai hình chữ nhật nhỏ hơn. Hình chữ nhật nhỏ thứ nhất có nhãn 'i32', và hình chữ nhật nhỏ thứ hai có nhãn 'Box' với một hình chữ nhật bên trong chứa nhãn 'usize', biểu diễn kích thước hữu hạn của con trỏ của box.](https://doc.rust-lang.org/stable/book/img/trpl15-02.svg)

Hình 15-2: Một `List` không có kích thước vô hạn, vì `Cons` chứa một `Box`

Box chỉ cung cấp tính gián tiếp và việc cấp phát trên heap; chúng không có khả năng đặc biệt nào khác, như những khả năng mà chúng ta sẽ thấy ở các type smart pointer khác. Chúng cũng không phải chịu chi phí hiệu năng mà những khả năng đặc biệt đó gây ra, nên chúng có thể hữu ích trong những trường hợp như cons list, nơi tính gián tiếp là tính năng duy nhất chúng ta cần. Chúng ta sẽ xem thêm các trường hợp sử dụng box ở Chương 18.

Type `Box<T>` là một smart pointer vì nó implement trait `Deref`, trait này cho phép các giá trị `Box<T>` được đối xử như reference. Khi một giá trị `Box<T>` ra khỏi scope, dữ liệu trên heap mà box đang trỏ tới cũng được dọn dẹp nhờ implementation của trait `Drop`. Hai trait này sẽ còn quan trọng hơn nữa đối với chức năng do các type smart pointer khác cung cấp, những type mà chúng ta sẽ thảo luận trong phần còn lại của chương này. Hãy cùng khám phá chi tiết hơn hai trait này.
