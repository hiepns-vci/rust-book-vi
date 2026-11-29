<!-- source: https://doc.rust-lang.org/stable/book/ch05-03-method-syntax.html -->

## Method

Method tương tự như hàm: Chúng ta khai báo chúng bằng từ khóa `fn` và một
cái tên, chúng có thể có tham số và giá trị trả về, và chúng chứa code
được chạy khi method được gọi từ một nơi khác. Khác với hàm,
method được định nghĩa trong ngữ cảnh của một struct (hoặc một enum hay một trait
object, mà chúng ta sẽ đề cập lần lượt trong [Chương 6](ch06-00-enums.md) và [Chương
18](ch18-02-trait-objects.md)), và tham số đầu tiên của chúng
luôn là `self`, đại diện cho instance của struct mà method đang được
gọi trên đó.

### Cú pháp Method

Hãy thay đổi hàm `area` đang nhận một instance `Rectangle` làm tham số
thành một method `area` được định nghĩa trên struct `Rectangle`, như trong
Listing 5-13.

Tên file: src/main.rs

```rust
#[derive(Debug)]
struct Rectangle {
    width: u32,
    height: u32,
}

impl Rectangle {
    fn area(&self) -> u32 {
        self.width * self.height
    }
}

fn main() {
    let rect1 = Rectangle {
        width: 30,
        height: 50,
    };

    println!(
        "The area of the rectangle is {} square pixels.",
        rect1.area()
    );
}
```

[Listing 5-13](#listing-5-13): Định nghĩa method `area` trên struct `Rectangle`

Để định nghĩa hàm trong ngữ cảnh của `Rectangle`, chúng ta mở một khối `impl`
(implementation) cho `Rectangle`. Mọi thứ bên trong khối `impl` này
sẽ được gắn với kiểu `Rectangle`. Sau đó, chúng ta chuyển hàm `area`
vào trong cặp ngoặc nhọn của `impl` và đổi tham số đầu tiên (và trong trường hợp này là duy nhất)
thành `self` trong signature và ở mọi chỗ trong thân hàm. Trong
`main`, nơi chúng ta đã gọi hàm `area` và truyền `rect1` làm đối số,
giờ chúng ta có thể dùng *cú pháp method* để gọi method `area` trên instance `Rectangle`.
Cú pháp method đứng sau một instance: Chúng ta thêm một dấu chấm theo sau là
tên method, cặp ngoặc tròn và các đối số nếu có.

Trong signature của `area`, chúng ta dùng `&self` thay cho `rectangle: &Rectangle`.
`&self` thực ra là cách viết tắt của `self: &Self`. Bên trong một khối `impl`,
kiểu `Self` là alias (bí danh) cho kiểu mà khối `impl` đó dành cho. Method phải
có một tham số tên `self` kiểu `Self` làm tham số đầu tiên, nên Rust
cho phép bạn viết tắt điều này chỉ bằng tên `self` ở vị trí tham số đầu tiên.
Lưu ý rằng chúng ta vẫn cần dùng `&` trước cách viết tắt `self` để
chỉ ra rằng method này borrow instance `Self`, giống như chúng ta đã làm trong
`rectangle: &Rectangle`. Method có thể lấy ownership của `self`, borrow `self`
một cách immutable như chúng ta đã làm ở đây, hoặc borrow `self` một cách mutable, giống như với bất kỳ
tham số nào khác.

Chúng ta chọn `&self` ở đây vì cùng lý do đã dùng `&Rectangle` trong phiên bản
hàm: Chúng ta không muốn lấy ownership, và chỉ muốn đọc dữ liệu trong
struct, không ghi vào nó. Nếu muốn thay đổi instance mà chúng ta
gọi method trên đó như một phần công việc của method, chúng ta sẽ dùng `&mut self` làm
tham số đầu tiên. Việc có một method lấy ownership của instance bằng cách
chỉ dùng `self` làm tham số đầu tiên là hiếm gặp; kỹ thuật này thường
được dùng khi method biến đổi `self` thành một thứ khác và bạn muốn
ngăn caller dùng instance gốc sau khi biến đổi.

Lý do chính để dùng method thay vì hàm, ngoài việc
cung cấp cú pháp method và không phải lặp lại kiểu của `self` trong signature của mọi
method, là để tổ chức code. Chúng ta đã đặt mọi thứ có thể làm
với một instance của một kiểu vào một khối `impl` thay vì bắt những người dùng sau này
của code phải đi tìm các khả năng của `Rectangle` ở nhiều chỗ khác nhau trong
thư viện chúng ta cung cấp.

Lưu ý rằng chúng ta có thể chọn đặt cho method cùng tên với một trong các
field của struct. Ví dụ, chúng ta có thể định nghĩa một method trên `Rectangle` cũng tên là
`width`:

Tên file: src/main.rs

```rust
impl Rectangle {
    fn width(&self) -> bool {
        self.width > 0
    }
}

fn main() {
    let rect1 = Rectangle {
        width: 30,
        height: 50,
    };

    if rect1.width() {
        println!("The rectangle has a nonzero width; it is {}", rect1.width);
    }
}
```

Ở đây, chúng ta chọn cho method `width` trả về `true` nếu giá trị trong
field `width` của instance lớn hơn `0` và `false` nếu giá trị đó là
`0`: Chúng ta có thể dùng một field bên trong method cùng tên cho bất kỳ mục đích nào. Trong
`main`, khi đặt cặp ngoặc tròn sau `rect1.width`, Rust biết chúng ta muốn nói tới
method `width`. Khi không dùng ngoặc tròn, Rust biết chúng ta muốn nói tới field
`width`.

Thường thì, nhưng không phải lúc nào cũng vậy, khi đặt cho method cùng tên với một field, chúng ta muốn
nó chỉ trả về giá trị trong field và không làm gì khác. Những method như vậy
được gọi là *getter*, và Rust không tự động implement chúng cho các field
của struct như một số ngôn ngữ khác. Getter hữu ích vì bạn có thể đặt
field là private nhưng method là public và nhờ đó cho phép truy cập chỉ-đọc tới
field đó như một phần API public của kiểu. Chúng ta sẽ thảo luận public và private
là gì và cách chỉ định một field hay method là public hay private trong [Chương
7](ch07-03-paths-for-referring-to-an-item-in-the-module-tree.md#exposing-paths-with-the-pub-keyword).

### Toán tử `->` đâu rồi?

Trong C và C++, có hai toán tử khác nhau được dùng để gọi method: Bạn dùng
`.` nếu gọi method trực tiếp trên đối tượng và `->` nếu
gọi method trên một con trỏ tới đối tượng và cần dereference
con trỏ trước. Nói cách khác, nếu `object` là một con trỏ,
`object->something()` tương tự như `(*object).something()`.

Rust không có toán tử tương đương với `->`; thay vào đó, Rust có một
tính năng gọi là *tự động tham chiếu và dereference* (automatic referencing and dereferencing). Gọi method là
một trong số ít chỗ trong Rust có hành vi này.

Cách nó hoạt động như sau: Khi bạn gọi một method bằng `object.something()`, Rust
tự động thêm `&`, `&mut` hoặc `*` để `object` khớp với
signature của method. Nói cách khác, hai dòng sau là như nhau:

```rust
p1.distance(&p2);
(&p1).distance(&p2);
```

Dòng đầu tiên trông gọn gàng hơn nhiều. Hành vi tự động tham chiếu này hoạt động được
vì method có một receiver rõ ràng — kiểu của `self`. Với receiver
và tên của method, Rust có thể xác định chắc chắn method đó đang
đọc (`&self`), thay đổi (`&mut self`) hay tiêu thụ (`self`). Việc
Rust làm cho borrowing trở nên ngầm định với receiver của method là một phần quan trọng giúp
ownership trở nên thuận tiện trong thực tế.

### Method có nhiều tham số hơn

Hãy luyện tập dùng method bằng cách implement một method thứ hai trên struct
`Rectangle`. Lần này, chúng ta muốn một instance của `Rectangle` nhận một instance khác
của `Rectangle` và trả về `true` nếu `Rectangle` thứ hai có thể nằm gọn hoàn toàn
bên trong `self` (`Rectangle` thứ nhất); ngược lại, nó nên trả về `false`.
Tức là, sau khi định nghĩa method `can_hold`, chúng ta muốn có thể viết
chương trình như trong Listing 5-14.

Tên file: src/main.rs

```rust
fn main() {
    let rect1 = Rectangle {
        width: 30,
        height: 50,
    };
    let rect2 = Rectangle {
        width: 10,
        height: 40,
    };
    let rect3 = Rectangle {
        width: 60,
        height: 45,
    };

    println!("Can rect1 hold rect2? {}", rect1.can_hold(&rect2));
    println!("Can rect1 hold rect3? {}", rect1.can_hold(&rect3));
}
```

[Listing 5-14](#listing-5-14): Dùng method `can_hold` chưa được viết

Output mong đợi sẽ trông như sau, vì cả hai chiều của
`rect2` đều nhỏ hơn các chiều của `rect1`, nhưng `rect3` lại rộng hơn
`rect1`:

```text
Can rect1 hold rect2? true
Can rect1 hold rect3? false
```

Chúng ta biết mình muốn định nghĩa một method, nên nó sẽ nằm trong khối `impl Rectangle`.
Tên method sẽ là `can_hold`, và nó sẽ nhận một immutable borrow
của một `Rectangle` khác làm tham số. Chúng ta có thể biết kiểu của
tham số bằng cách nhìn vào code gọi method:
`rect1.can_hold(&rect2)` truyền vào `&rect2`, là một immutable borrow tới
`rect2`, một instance của `Rectangle`. Điều này hợp lý vì chúng ta chỉ cần
đọc `rect2` (chứ không ghi, vì ghi thì sẽ cần một mutable borrow),
và chúng ta muốn `main` giữ ownership của `rect2` để có thể dùng lại nó
sau khi gọi method `can_hold`. Giá trị trả về của `can_hold` sẽ là một
Boolean, và implementation sẽ kiểm tra xem chiều rộng và chiều cao của
`self` có lần lượt lớn hơn chiều rộng và chiều cao của `Rectangle` kia hay không.
Hãy thêm method `can_hold` mới vào khối `impl` từ
Listing 5-13, như trong Listing 5-15.

Tên file: src/main.rs

```rust
impl Rectangle {
    fn area(&self) -> u32 {
        self.width * self.height
    }

    fn can_hold(&self, other: &Rectangle) -> bool {
        self.width > other.width && self.height > other.height
    }
}
```

[Listing 5-15](#listing-5-15): Implement method `can_hold` trên `Rectangle` nhận một instance `Rectangle` khác làm tham số

Khi chạy code này với hàm `main` trong Listing 5-14, chúng ta sẽ nhận được
output mong muốn. Method có thể nhận nhiều tham số mà chúng ta thêm vào
signature sau tham số `self`, và những tham số đó hoạt động giống như
tham số trong hàm.

### Associated Function

Tất cả các hàm được định nghĩa bên trong một khối `impl` đều được gọi là *associated function*
(hàm liên kết) vì chúng được gắn với kiểu có tên đứng sau `impl`. Chúng ta có thể định nghĩa
associated function không có `self` làm tham số đầu tiên (và do đó
không phải là method) vì chúng không cần một instance của kiểu để làm việc.
Chúng ta đã từng dùng một hàm như vậy: hàm `String::from` được
định nghĩa trên kiểu `String`.

Associated function không phải là method thường được dùng làm constructor
trả về một instance mới của struct. Chúng thường được đặt tên là `new`, nhưng
`new` không phải là một tên đặc biệt và không được tích hợp sẵn trong ngôn ngữ. Ví dụ, chúng ta
có thể chọn cung cấp một associated function tên `square` nhận
một tham số kích thước và dùng nó làm cả chiều rộng lẫn chiều cao, nhờ đó
dễ tạo một `Rectangle` hình vuông hơn thay vì phải chỉ định cùng một
giá trị hai lần:

Tên file: src/main.rs

```rust
impl Rectangle {
    fn square(size: u32) -> Self {
        Self {
            width: size,
            height: size,
        }
    }
}
```

Các từ khóa `Self` trong kiểu trả về và trong thân hàm là
alias cho kiểu xuất hiện sau từ khóa `impl`, mà trong trường hợp này
là `Rectangle`.

Để gọi associated function này, chúng ta dùng cú pháp `::` với tên struct;
`let sq = Rectangle::square(3);` là một ví dụ. Hàm này nằm trong namespace của
struct: Cú pháp `::` được dùng cho cả associated function lẫn
namespace được tạo bởi module. Chúng ta sẽ thảo luận về module trong [Chương
7](ch07-02-defining-modules-to-control-scope-and-privacy.md).

### Nhiều khối `impl`

Mỗi struct được phép có nhiều khối `impl`. Ví dụ, Listing
5-15 tương đương với code trong Listing 5-16, trong đó mỗi method nằm trong
khối `impl` riêng.

```rust
impl Rectangle {
    fn area(&self) -> u32 {
        self.width * self.height
    }
}

impl Rectangle {
    fn can_hold(&self, other: &Rectangle) -> bool {
        self.width > other.width && self.height > other.height
    }
}
```

[Listing 5-16](#listing-5-16): Viết lại Listing 5-15 bằng nhiều khối `impl`

Ở đây không có lý do gì để tách các method này ra nhiều khối `impl`,
nhưng đây là cú pháp hợp lệ. Chúng ta sẽ thấy một trường hợp mà nhiều khối `impl`
hữu ích trong Chương 10, nơi chúng ta thảo luận về generic type và trait.

## Tóm tắt

Struct cho phép bạn tạo các kiểu tùy chỉnh có ý nghĩa với domain của bạn. Bằng
cách dùng struct, bạn có thể giữ các phần dữ liệu liên quan gắn kết với nhau
và đặt tên cho từng phần để code rõ ràng. Trong các khối `impl`, bạn có thể định nghĩa
các hàm được gắn với kiểu của bạn, và method là một loại
associated function cho phép bạn chỉ định hành vi mà các instance của
struct có.

Nhưng struct không phải là cách duy nhất để tạo kiểu tùy chỉnh: Hãy chuyển sang
tính năng enum của Rust để thêm một công cụ nữa vào hộp đồ nghề của bạn.
