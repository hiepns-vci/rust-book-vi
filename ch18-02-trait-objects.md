<!-- source: https://doc.rust-lang.org/stable/book/ch18-02-trait-objects.html -->

## Dùng trait object để trừu tượng hóa hành vi chung

Ở Chương 8, chúng ta đã đề cập rằng một hạn chế của vector là chúng chỉ có thể lưu
các phần tử thuộc một type duy nhất. Chúng ta đã tạo một cách giải quyết trong Listing
8-9, nơi chúng ta định nghĩa một enum `SpreadsheetCell` có các variant để chứa số
nguyên, số thực và văn bản. Điều này có nghĩa là chúng ta có thể lưu các loại dữ liệu
khác nhau trong mỗi ô mà vẫn có một vector biểu diễn một hàng các ô. Đây là một giải
pháp hoàn toàn tốt khi các phần tử có thể hoán đổi cho nhau của chúng ta là một tập
type cố định mà chúng ta đã biết khi code được biên dịch.

Tuy nhiên, đôi khi chúng ta muốn người dùng thư viện của mình có thể mở rộng tập các
type hợp lệ trong một tình huống cụ thể. Để cho thấy cách chúng ta có thể đạt được
điều này, chúng ta sẽ tạo một ví dụ về công cụ giao diện người dùng đồ họa (GUI) duyệt
qua một danh sách các phần tử, gọi method `draw` trên từng phần tử để vẽ nó lên màn
hình—một kỹ thuật phổ biến của các công cụ GUI. Chúng ta sẽ tạo một library crate tên
là `gui` chứa cấu trúc của một thư viện GUI. Crate này có thể bao gồm một số type để
mọi người sử dụng, chẳng hạn như `Button` hay `TextField`. Ngoài ra, người dùng `gui`
sẽ muốn tạo các type riêng có thể vẽ được: ví dụ, một lập trình viên có thể thêm một
`Image`, và một người khác có thể thêm một `SelectBox`.

Tại thời điểm viết thư viện, chúng ta không thể biết và định nghĩa tất cả các type mà
những lập trình viên khác có thể muốn tạo ra. Nhưng chúng ta biết rằng `gui` cần theo
dõi nhiều giá trị thuộc các type khác nhau, và nó cần gọi method `draw` trên mỗi giá
trị có type khác nhau này. Nó không cần biết chính xác điều gì sẽ xảy ra khi chúng ta
gọi method `draw`, chỉ cần biết rằng giá trị đó sẽ có sẵn method đó để chúng ta gọi.

Để làm điều này trong một ngôn ngữ có kế thừa, chúng ta có thể định nghĩa một class tên
là `Component` có một method tên là `draw`. Các class khác, chẳng hạn như `Button`,
`Image` và `SelectBox`, sẽ kế thừa từ `Component` và do đó kế thừa method `draw`. Mỗi
class có thể override method `draw` để định nghĩa hành vi tùy chỉnh của riêng nó,
nhưng framework có thể coi tất cả các type như thể chúng là các instance `Component`
và gọi `draw` trên chúng. Nhưng vì Rust không có kế thừa, chúng ta cần một cách khác
để cấu trúc thư viện `gui` nhằm cho phép người dùng tạo các type mới tương thích với
thư viện.

### Định nghĩa một trait cho hành vi chung

Để implement hành vi mà chúng ta muốn `gui` có, chúng ta sẽ định nghĩa một trait tên là
`Draw` có một method tên là `draw`. Sau đó, chúng ta có thể định nghĩa một vector nhận
một trait object. Một *trait object* trỏ tới cả một instance của một type implement
trait mà chúng ta chỉ định lẫn một bảng dùng để tra cứu các method của trait trên type
đó lúc runtime. Chúng ta tạo một trait object bằng cách chỉ định một loại con trỏ nào
đó, chẳng hạn như một reference hoặc một smart pointer `Box<T>`, rồi đến từ khóa
`dyn`, và sau đó chỉ định trait liên quan. (Chúng ta sẽ nói về lý do trait object phải
dùng con trỏ trong phần [“Dynamically Sized Type và trait
`Sized`”](ch20-03-advanced-types.md#dynamically-sized-types-and-the-sized-trait) ở Chương 20.) Chúng ta có thể dùng
trait object thay cho một generic type hoặc một type cụ thể. Ở bất cứ đâu chúng ta dùng
trait object, hệ thống type của Rust sẽ bảo đảm tại compile time rằng mọi giá trị được
dùng trong ngữ cảnh đó đều sẽ implement trait của trait object. Do đó, chúng ta không
cần biết tất cả các type khả dĩ tại compile time.

Chúng ta đã đề cập rằng, trong Rust, chúng ta tránh gọi struct và enum là “đối tượng”
để phân biệt chúng với đối tượng của các ngôn ngữ khác. Trong một struct hoặc enum, dữ
liệu trong các field của struct và hành vi trong các block `impl` được tách biệt, trong
khi ở các ngôn ngữ khác, dữ liệu và hành vi được kết hợp thành một khái niệm thường
được gọi là đối tượng. Trait object khác với đối tượng trong các ngôn ngữ khác ở chỗ
chúng ta không thể thêm dữ liệu vào một trait object. Trait object không hữu ích một
cách tổng quát như đối tượng trong các ngôn ngữ khác: mục đích cụ thể của chúng là cho
phép trừu tượng hóa trên các hành vi chung.

Listing 18-3 cho thấy cách định nghĩa một trait tên là `Draw` với một method tên là
`draw`.

Tên file: src/lib.rs

```rust
pub trait Draw {
    fn draw(&self);
}
```

[Listing 18-3](#listing-18-3): Định nghĩa của trait `Draw`

Cú pháp này hẳn trông quen thuộc từ các thảo luận của chúng ta về cách định nghĩa trait
ở Chương 10. Tiếp theo là một số cú pháp mới: Listing 18-4 định nghĩa một struct tên là
`Screen` chứa một vector tên là `components`. Vector này có type `Box<dyn Draw>`, là
một trait object; nó đại diện cho bất kỳ type nào bên trong một `Box` mà implement
trait `Draw`.

Tên file: src/lib.rs

```rust
pub struct Screen {
    pub components: Vec<Box<dyn Draw>>,
}
```

[Listing 18-4](#listing-18-4): Định nghĩa của struct `Screen` với field `components` chứa một vector các trait object implement trait `Draw`

Trên struct `Screen`, chúng ta sẽ định nghĩa một method tên là `run` sẽ gọi method
`draw` trên mỗi phần tử trong `components` của nó, như trong Listing 18-5.

Tên file: src/lib.rs

```rust
impl Screen {
    pub fn run(&self) {
        for component in self.components.iter() {
            component.draw();
        }
    }
}
```

[Listing 18-5](#listing-18-5): Một method `run` trên `Screen` gọi method `draw` trên từng component

Điều này hoạt động khác với việc định nghĩa một struct dùng generic type parameter với
trait bound. Một generic type parameter chỉ có thể được thay thế bằng một type cụ thể
tại một thời điểm, trong khi trait object cho phép nhiều type cụ thể đóng vai trò trait
object lúc runtime. Ví dụ, chúng ta có thể đã định nghĩa struct `Screen` bằng một
generic type và một trait bound, như trong Listing 18-6.

Tên file: src/lib.rs

```rust
pub struct Screen<T: Draw> {
    pub components: Vec<T>,
}

impl<T> Screen<T>
where
    T: Draw,
{
    pub fn run(&self) {
        for component in self.components.iter() {
            component.draw();
        }
    }
}
```

[Listing 18-6](#listing-18-6): Một implementation thay thế của struct `Screen` và method `run` của nó dùng generic và trait bound

Cách này giới hạn chúng ta ở một instance `Screen` có danh sách các component đều có
type `Button` hoặc đều có type `TextField`. Nếu bạn chỉ luôn có các collection đồng
nhất, dùng generic và trait bound sẽ tốt hơn vì các định nghĩa sẽ được monomorphize
tại compile time để dùng các type cụ thể.

Mặt khác, với method dùng trait object, một instance `Screen` có thể chứa một `Vec<T>`
bao gồm cả một `Box<Button>` lẫn một `Box<TextField>`. Hãy xem cách điều này hoạt
động, rồi sau đó chúng ta sẽ nói về những tác động tới hiệu năng lúc runtime.

### Implement trait

Giờ chúng ta sẽ thêm một số type implement trait `Draw`. Chúng ta sẽ cung cấp type
`Button`. Một lần nữa, việc thực sự implement một thư viện GUI nằm ngoài phạm vi cuốn
sách này, nên method `draw` sẽ không có implementation hữu ích nào trong phần thân của
nó. Để hình dung implementation có thể trông như thế nào, một struct `Button` có thể có
các field `width`, `height` và `label`, như trong Listing 18-7.

Tên file: src/lib.rs

```rust
pub struct Button {
    pub width: u32,
    pub height: u32,
    pub label: String,
}

impl Draw for Button {
    fn draw(&self) {
        // code to actually draw a button
    }
}
```

[Listing 18-7](#listing-18-7): Một struct `Button` implement trait `Draw`

Các field `width`, `height` và `label` trên `Button` sẽ khác với các field trên những
component khác; ví dụ, một type `TextField` có thể có các field giống vậy cộng thêm một
field `placeholder`. Mỗi type mà chúng ta muốn vẽ lên màn hình sẽ implement trait
`Draw` nhưng sẽ dùng code khác nhau trong method `draw` để định nghĩa cách vẽ type cụ
thể đó, như `Button` có ở đây (không có code GUI thực tế, như đã đề cập). Ví dụ, type
`Button` có thể có thêm một block `impl` chứa các method liên quan tới điều xảy ra khi
người dùng nhấn nút. Những loại method này sẽ không áp dụng cho các type như
`TextField`.

Nếu ai đó dùng thư viện của chúng ta quyết định implement một struct `SelectBox` có các
field `width`, `height` và `options`, họ cũng sẽ implement trait `Draw` trên type
`SelectBox`, như trong Listing 18-8.

Tên file: src/main.rs

```rust
use gui::Draw;

struct SelectBox {
    width: u32,
    height: u32,
    options: Vec<String>,
}

impl Draw for SelectBox {
    fn draw(&self) {
        // code to actually draw a select box
    }
}
```

[Listing 18-8](#listing-18-8): Một crate khác dùng `gui` và implement trait `Draw` trên một struct `SelectBox`

Người dùng thư viện của chúng ta giờ có thể viết hàm `main` để tạo một instance
`Screen`. Vào instance `Screen`, họ có thể thêm một `SelectBox` và một `Button` bằng
cách đặt mỗi cái vào một `Box<T>` để trở thành một trait object. Sau đó họ có thể gọi
method `run` trên instance `Screen`, method này sẽ gọi `draw` trên từng component.
Listing 18-9 cho thấy implementation này.

Tên file: src/main.rs

```rust
use gui::{Button, Screen};

fn main() {
    let screen = Screen {
        components: vec![
            Box::new(SelectBox {
                width: 75,
                height: 10,
                options: vec![
                    String::from("Yes"),
                    String::from("Maybe"),
                    String::from("No"),
                ],
            }),
            Box::new(Button {
                width: 50,
                height: 10,
                label: String::from("OK"),
            }),
        ],
    };

    screen.run();
}
```

[Listing 18-9](#listing-18-9): Dùng trait object để lưu các giá trị thuộc các type khác nhau cùng implement một trait

Khi viết thư viện, chúng ta không biết rằng ai đó có thể thêm type `SelectBox`, nhưng
implementation `Screen` của chúng ta vẫn có thể thao tác trên type mới và vẽ nó, vì
`SelectBox` implement trait `Draw`, nghĩa là nó implement method `draw`.

Khái niệm này—chỉ quan tâm tới những message mà một giá trị phản hồi thay vì type cụ
thể của giá trị—tương tự khái niệm *duck typing* trong các ngôn ngữ dynamically typed:
nếu nó đi như vịt và kêu như vịt, thì nó hẳn là vịt! Trong implementation của `run`
trên `Screen` ở Listing 18-5, `run` không cần biết type cụ thể của từng component là
gì. Nó không kiểm tra xem một component là instance của `Button` hay `SelectBox`, nó
chỉ gọi method `draw` trên component. Bằng cách chỉ định `Box<dyn Draw>` làm type của
các giá trị trong vector `components`, chúng ta đã định nghĩa `Screen` cần các giá trị
mà chúng ta có thể gọi method `draw` trên đó.

Ưu điểm của việc dùng trait object và hệ thống type của Rust để viết code tương tự như
code dùng duck typing là chúng ta không bao giờ phải kiểm tra lúc runtime xem một giá
trị có implement một method cụ thể hay không, hoặc lo lắng về việc gặp lỗi nếu một giá
trị không implement một method nhưng chúng ta vẫn gọi nó. Rust sẽ không compile code
của chúng ta nếu các giá trị không implement các trait mà trait object cần.

Ví dụ, Listing 18-10 cho thấy điều gì xảy ra nếu chúng ta thử tạo một `Screen` với một
`String` làm component.

Tên file: src/main.rs

```rust
use gui::Screen;

fn main() {
    let screen = Screen {
        components: vec![Box::new(String::from("Hi"))],
    };

    screen.run();
}
```

[Listing 18-10](#listing-18-10): Thử dùng một type không implement trait của trait object

Chúng ta sẽ gặp lỗi này vì `String` không implement trait `Draw`:

```console
$ cargo run
   Compiling gui v0.1.0 (file:///projects/gui)
error[E0277]: the trait bound `String: Draw` is not satisfied
  --> src/main.rs:5:26
   |
 5 |         components: vec![Box::new(String::from("Hi"))],
   |                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^ the trait `Draw` is not implemented for `String`
   |
help: the trait `Draw` is implemented for `Button`
  --> src/lib.rs:23:1
   |
23 | impl Draw for Button {
   | ^^^^^^^^^^^^^^^^^^^^
   = note: required for the cast from `Box<String>` to `Box<dyn Draw>`

For more information about this error, try `rustc --explain E0277`.
error: could not compile `gui` (bin "gui") due to 1 previous error
```

Lỗi này cho chúng ta biết rằng hoặc là chúng ta đang truyền vào `Screen` một thứ mà
mình không định truyền và do đó nên truyền một type khác, hoặc là chúng ta nên
implement `Draw` trên `String` để `Screen` có thể gọi `draw` trên nó.

### Thực hiện dynamic dispatch

Hãy nhớ lại phần [“Hiệu năng của code dùng
generic”](ch10-01-syntax.md#performance-of-code-using-generics) ở Chương 10, nơi chúng
ta thảo luận về quá trình monomorphization mà compiler thực hiện trên generic:
compiler sinh ra các implementation không generic của hàm và method cho mỗi type cụ
thể mà chúng ta dùng thay cho một generic type parameter. Code thu được từ
monomorphization đang thực hiện *static dispatch*, tức là khi compiler biết bạn đang
gọi method nào tại compile time. Điều này trái ngược với *dynamic dispatch*, tức là
khi compiler không thể biết tại compile time bạn đang gọi method nào. Trong các trường
hợp dynamic dispatch, compiler sinh ra code mà lúc runtime sẽ biết cần gọi method nào.

Khi chúng ta dùng trait object, Rust phải dùng dynamic dispatch. Compiler không biết
tất cả các type có thể được dùng với code đang dùng trait object, nên nó không biết
cần gọi method nào được implement trên type nào. Thay vào đó, lúc runtime, Rust dùng
các con trỏ bên trong trait object để biết cần gọi method nào. Việc tra cứu này phát
sinh chi phí lúc runtime mà static dispatch không có. Dynamic dispatch cũng ngăn
compiler lựa chọn inline code của một method, điều này đến lượt nó lại ngăn cản một số
tối ưu hóa, và Rust có một số quy tắc về nơi bạn có thể và không thể dùng dynamic
dispatch, được gọi là *dyn compatibility*. Những quy tắc đó nằm ngoài phạm vi thảo
luận này, nhưng bạn có thể đọc thêm về chúng
[trong tài liệu reference](https://doc.rust-lang.org/reference/items/traits.html#dyn-compatibility). Tuy nhiên, chúng ta đã có
được thêm sự linh hoạt trong code mà chúng ta viết ở Listing 18-5 và có thể hỗ trợ
trong Listing 18-9, nên đây là một sự đánh đổi cần cân nhắc.
