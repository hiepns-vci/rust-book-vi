<!-- source: https://doc.rust-lang.org/stable/book/ch20-03-advanced-types.html -->

## Type nâng cao (Advanced Types)

Hệ thống type của Rust có một số tính năng mà đến giờ chúng ta mới chỉ nhắc đến
chứ chưa bàn kỹ. Chúng ta sẽ bắt đầu bằng việc bàn về newtype nói chung khi xem
xét lý do chúng hữu ích với vai trò là type. Sau đó, chúng ta sẽ chuyển sang
type alias, một tính năng tương tự newtype nhưng có ngữ nghĩa hơi khác. Chúng ta
cũng sẽ bàn về type `!` và các dynamically sized type (type có kích thước động).

### An toàn type và trừu tượng hóa với Newtype Pattern

Phần này giả định bạn đã đọc phần trước đó [“Implement trait bên ngoài với
Newtype
Pattern”](ch20-02-advanced-traits.md#implementing-external-traits-with-the-newtype-pattern).
Newtype pattern cũng hữu ích cho những công việc vượt ra ngoài những gì chúng ta
đã bàn đến giờ, bao gồm việc đảm bảo một cách tĩnh (statically) rằng các giá trị
không bao giờ bị nhầm lẫn và thể hiện đơn vị của một giá trị. Bạn đã thấy một ví
dụ dùng newtype để thể hiện đơn vị trong Listing 20-16: Hãy nhớ lại rằng các
struct `Millimeters` và `Meters` bọc các giá trị `u32` trong một newtype. Nếu
viết một hàm có tham số type `Millimeters`, chúng ta sẽ không thể biên dịch một
chương trình vô tình cố gọi hàm đó với một giá trị type `Meters` hoặc một `u32`
thuần.

Chúng ta cũng có thể dùng newtype pattern để trừu tượng hóa một số chi tiết
implementation của một type: Type mới có thể đưa ra một API public khác với API
của type bên trong vốn là private.

Newtype cũng có thể che giấu implementation bên trong. Ví dụ, chúng ta có thể
cung cấp một type `People` để bọc một `HashMap<i32, String>` lưu ID của một người
gắn với tên của họ. Code dùng `People` sẽ chỉ tương tác với API public mà chúng
ta cung cấp, chẳng hạn một method để thêm một chuỗi tên vào collection `People`;
code đó sẽ không cần biết rằng bên trong chúng ta gán một ID kiểu `i32` cho các
tên. Newtype pattern là một cách nhẹ nhàng để đạt được tính đóng gói
(encapsulation) nhằm che giấu chi tiết implementation, điều mà chúng ta đã bàn
trong phần [“Đóng gói để che giấu chi tiết
implementation”](ch18-01-what-is-oo.md#encapsulation-that-hides-implementation-details)
ở Chương 18.

### Type đồng nghĩa và type alias

Rust cung cấp khả năng khai báo một *type alias* (bí danh type) để đặt cho một
type có sẵn một cái tên khác. Để làm điều này, chúng ta dùng từ khóa `type`. Ví
dụ, chúng ta có thể tạo alias `Kilometers` cho `i32` như sau:

```rust
    type Kilometers = i32;
```

Giờ đây alias `Kilometers` là một *từ đồng nghĩa* (synonym) của `i32`; khác với
các type `Millimeters` và `Meters` mà chúng ta đã tạo trong Listing 20-16,
`Kilometers` không phải là một type mới, riêng biệt. Các giá trị có type
`Kilometers` sẽ được đối xử giống hệt các giá trị type `i32`:

```rust
    type Kilometers = i32;

    let x: i32 = 5;
    let y: Kilometers = 5;

    println!("x + y = {}", x + y);
```

Vì `Kilometers` và `i32` là cùng một type, chúng ta có thể cộng giá trị của cả
hai type và có thể truyền giá trị `Kilometers` vào các hàm nhận tham số `i32`.
Tuy nhiên, với cách này, chúng ta không có được lợi ích kiểm tra type như với
newtype pattern đã bàn trước đó. Nói cách khác, nếu chúng ta lẫn lộn giá trị
`Kilometers` và `i32` ở đâu đó, compiler sẽ không báo lỗi cho chúng ta.

Trường hợp sử dụng chính của type đồng nghĩa là giảm lặp lại. Ví dụ, chúng ta có
thể có một type dài dòng như sau:

```rust
Box<dyn Fn() + Send + 'static>
```

Viết type dài dòng này trong signature của hàm và làm chú thích type khắp nơi
trong code có thể gây mệt mỏi và dễ sai sót. Hãy tưởng tượng một dự án đầy code
giống như trong Listing 20-25.

```rust
    let f: Box<dyn Fn() + Send + 'static> = Box::new(|| println!("hi"));

    fn takes_long_type(f: Box<dyn Fn() + Send + 'static>) {
        // --snip--
    }

    fn returns_long_type() -> Box<dyn Fn() + Send + 'static> {
        // --snip--
    }
```

[Listing 20-25](#listing-20-25): Dùng một type dài ở nhiều nơi

Type alias giúp đoạn code này dễ quản lý hơn bằng cách giảm lặp lại. Trong
Listing 20-26, chúng ta đã giới thiệu một alias tên là `Thunk` cho type dài dòng
kia và có thể thay mọi chỗ dùng type đó bằng alias ngắn hơn `Thunk`.

```rust
    type Thunk = Box<dyn Fn() + Send + 'static>;

    let f: Thunk = Box::new(|| println!("hi"));

    fn takes_long_type(f: Thunk) {
        // --snip--
    }

    fn returns_long_type() -> Thunk {
        // --snip--
    }
```

[Listing 20-26](#listing-20-26): Giới thiệu một type alias, `Thunk`, để giảm lặp lại

Đoạn code này dễ đọc và dễ viết hơn nhiều! Việc chọn một cái tên có ý nghĩa cho
type alias cũng có thể giúp truyền đạt ý định của bạn (*thunk* là từ chỉ đoạn
code sẽ được tính toán vào một thời điểm sau, nên đây là cái tên phù hợp cho một
closure được lưu trữ lại).

Type alias cũng thường được dùng với type `Result<T, E>` để giảm lặp lại. Hãy xem
module `std::io` trong thư viện chuẩn. Các thao tác I/O thường trả về
`Result<T, E>` để xử lý những tình huống thao tác thất bại. Thư viện này có một
struct `std::io::Error` đại diện cho mọi lỗi I/O có thể xảy ra. Nhiều hàm trong
`std::io` sẽ trả về `Result<T, E>` trong đó `E` là `std::io::Error`, chẳng hạn
các hàm sau trong trait `Write`:

```rust
use std::fmt;
use std::io::Error;

pub trait Write {
    fn write(&mut self, buf: &[u8]) -> Result<usize, Error>;
    fn flush(&mut self) -> Result<(), Error>;

    fn write_all(&mut self, buf: &[u8]) -> Result<(), Error>;
    fn write_fmt(&mut self, fmt: fmt::Arguments) -> Result<(), Error>;
}
```

`Result<..., Error>` bị lặp lại rất nhiều. Vì vậy, `std::io` có khai báo type
alias này:

```rust
type Result<T> = std::result::Result<T, std::io::Error>;
```

Vì khai báo này nằm trong module `std::io`, chúng ta có thể dùng alias đầy đủ
`std::io::Result<T>`; tức là một `Result<T, E>` với `E` được điền sẵn là
`std::io::Error`. Signature của các hàm trong trait `Write` rốt cuộc trông như
sau:

```rust
pub trait Write {
    fn write(&mut self, buf: &[u8]) -> Result<usize>;
    fn flush(&mut self) -> Result<()>;

    fn write_all(&mut self, buf: &[u8]) -> Result<()>;
    fn write_fmt(&mut self, fmt: fmt::Arguments) -> Result<()>;
}
```

Type alias giúp ích theo hai cách: Nó làm code dễ viết hơn *và* cho chúng ta một
interface nhất quán trên toàn bộ `std::io`. Vì nó là một alias, nó chỉ là một
`Result<T, E>` khác, nghĩa là chúng ta có thể dùng với nó bất kỳ method nào hoạt
động trên `Result<T, E>`, cũng như cú pháp đặc biệt như toán tử `?`.

### Never type — type không bao giờ trả về

Rust có một type đặc biệt tên là `!`, trong thuật ngữ lý thuyết type được gọi là
*empty type* (type rỗng) vì nó không có giá trị nào. Chúng tôi thích gọi nó là
*never type* hơn vì nó đứng ở vị trí của kiểu trả về khi một hàm sẽ không bao giờ
trả về. Đây là một ví dụ:

```rust
fn bar() -> ! {
    // --snip--
}
```

Đoạn code này được đọc là “hàm `bar` trả về never.” Các hàm trả về never được gọi
là *diverging function* (hàm phân kỳ). Chúng ta không thể tạo giá trị của type
`!`, nên `bar` không bao giờ có thể trả về.

Nhưng một type mà bạn không bao giờ có thể tạo giá trị thì có ích gì? Hãy nhớ lại
đoạn code từ Listing 2-5, một phần của trò chơi đoán số; chúng tôi đã tái hiện
một phần của nó ở đây trong Listing 20-27.

```rust
        let guess: u32 = match guess.trim().parse() {
            Ok(num) => num,
            Err(_) => continue,
        };
```

[Listing 20-27](#listing-20-27): Một `match` với một nhánh kết thúc bằng `continue`

Lúc đó, chúng ta đã bỏ qua một số chi tiết trong đoạn code này. Trong phần
[“Cấu trúc điều khiển luồng
`match`”](ch06-02-match.md#the-match-control-flow-construct) ở Chương 6, chúng
ta đã bàn rằng các nhánh `match` đều phải trả về cùng một type. Vì vậy, ví dụ,
đoạn code sau không hoạt động:

```rust
    let guess = match guess.trim().parse() {
        Ok(_) => 5,
        Err(_) => "hello",
    };
```

Type của `guess` trong đoạn code này sẽ phải vừa là số nguyên *vừa* là chuỗi, mà
Rust yêu cầu `guess` chỉ có một type. Vậy `continue` trả về gì? Làm sao chúng ta
được phép trả về một `u32` từ một nhánh và có một nhánh khác kết thúc bằng
`continue` trong Listing 20-27?

Như bạn có thể đã đoán, `continue` có giá trị `!`. Tức là, khi Rust tính type của
`guess`, nó xem xét cả hai nhánh match, nhánh trước có giá trị `u32` và nhánh sau
có giá trị `!`. Vì `!` không bao giờ có thể có giá trị, Rust quyết định rằng type
của `guess` là `u32`.

Cách mô tả chính thức cho hành vi này là các biểu thức có type `!` có thể được ép
kiểu (coerce) thành bất kỳ type nào khác. Chúng ta được phép kết thúc nhánh
`match` này bằng `continue` vì `continue` không trả về giá trị; thay vào đó, nó
chuyển quyền điều khiển trở lại đầu vòng lặp, nên trong trường hợp `Err`, chúng
ta không bao giờ gán giá trị cho `guess`.

Never type cũng hữu ích với macro `panic!`. Hãy nhớ lại hàm `unwrap` mà chúng ta
gọi trên các giá trị `Option<T>` để tạo ra một giá trị hoặc panic, với định nghĩa
như sau:

```rust
impl<T> Option<T> {
    pub fn unwrap(self) -> T {
        match self {
            Some(val) => val,
            None => panic!("called `Option::unwrap()` on a `None` value"),
        }
    }
}
```

Trong đoạn code này, điều tương tự xảy ra như với `match` trong Listing 20-27:
Rust thấy rằng `val` có type `T` và `panic!` có type `!`, nên kết quả của toàn
bộ biểu thức `match` là `T`. Đoạn code này hoạt động vì `panic!` không tạo ra giá
trị; nó kết thúc chương trình. Trong trường hợp `None`, chúng ta sẽ không trả về
giá trị từ `unwrap`, nên đoạn code này hợp lệ.

Một biểu thức cuối cùng có type `!` là vòng lặp `loop`:

```rust
    print!("forever ");

    loop {
        print!("and ever ");
    }
```

Ở đây, vòng lặp không bao giờ kết thúc, nên `!` là giá trị của biểu thức. Tuy
nhiên, điều này sẽ không đúng nếu chúng ta thêm một `break`, vì vòng lặp sẽ kết
thúc khi chạy đến `break`.

### Dynamically sized type và trait `Sized`

Rust cần biết một số chi tiết về các type của nó, chẳng hạn cần cấp phát bao
nhiêu không gian cho một giá trị của một type cụ thể. Điều này khiến một góc
trong hệ thống type của nó thoạt đầu hơi khó hiểu: khái niệm *dynamically sized
type* (type có kích thước động). Đôi khi được gọi là *DST* hoặc *unsized type*,
những type này cho phép chúng ta viết code dùng các giá trị mà kích thước chỉ có
thể biết được lúc runtime.

Hãy đi sâu vào chi tiết của một dynamically sized type tên là `str`, thứ mà chúng
ta đã dùng xuyên suốt cuốn sách. Đúng vậy, không phải `&str`, mà chính `str` tự
nó là một DST. Trong nhiều trường hợp, chẳng hạn khi lưu văn bản do người dùng
nhập, chúng ta không thể biết chuỗi dài bao nhiêu cho đến lúc runtime. Điều đó
nghĩa là chúng ta không thể tạo một biến type `str`, cũng không thể nhận một đối
số type `str`. Hãy xem đoạn code sau, vốn không hoạt động:

```rust
    let s1: str = "Hello there!";
    let s2: str = "How's it going?";
```

Rust cần biết phải cấp phát bao nhiêu bộ nhớ cho bất kỳ giá trị nào của một type
cụ thể, và mọi giá trị của một type phải dùng cùng một lượng bộ nhớ. Nếu Rust cho
phép chúng ta viết đoạn code này, hai giá trị `str` này sẽ cần chiếm cùng một
lượng không gian. Nhưng chúng có độ dài khác nhau: `s1` cần 12 byte để lưu trữ
còn `s2` cần 15. Đây là lý do không thể tạo một biến chứa một dynamically sized
type.

Vậy chúng ta làm gì? Trong trường hợp này, bạn đã biết câu trả lời: Chúng ta cho
type của `s1` và `s2` là string slice (`&str`) thay vì `str`. Hãy nhớ lại từ phần
[“String Slice”](ch04-03-slices.md#string-slices) ở Chương 4 rằng cấu trúc dữ
liệu slice chỉ lưu vị trí bắt đầu và độ dài của slice. Vì vậy, trong khi `&T` là
một giá trị duy nhất lưu địa chỉ bộ nhớ nơi `T` nằm, thì một string slice là
*hai* giá trị: địa chỉ của `str` và độ dài của nó. Do đó, chúng ta có thể biết
kích thước của một giá trị string slice ở compile time: Nó gấp đôi độ dài của một
`usize`. Tức là, chúng ta luôn biết kích thước của một string slice, bất kể chuỗi
mà nó tham chiếu dài bao nhiêu. Nói chung, đây là cách dynamically sized type
được dùng trong Rust: Chúng có thêm một chút metadata lưu kích thước của thông
tin động. Quy tắc vàng của dynamically sized type là chúng ta phải luôn đặt giá
trị của dynamically sized type phía sau một loại pointer nào đó.

Chúng ta có thể kết hợp `str` với đủ loại pointer: ví dụ, `Box<str>` hoặc
`Rc<str>`. Thực ra, bạn đã từng thấy điều này nhưng với một dynamically sized
type khác: trait. Mọi trait đều là một dynamically sized type mà chúng ta có thể
tham chiếu đến bằng tên của trait. Trong phần [“Dùng trait object để trừu tượng
hóa hành vi
chung”](ch18-02-trait-objects.md#using-trait-objects-to-abstract-over-shared-behavior)
ở Chương 18, chúng ta đã nhắc rằng để dùng trait làm trait object, chúng ta phải
đặt chúng phía sau một pointer, chẳng hạn `&dyn Trait` hoặc `Box<dyn Trait>`
(`Rc<dyn Trait>` cũng được).

Để làm việc với DST, Rust cung cấp trait `Sized` để xác định kích thước của một
type có được biết ở compile time hay không. Trait này được tự động implement cho
mọi thứ có kích thước được biết ở compile time. Ngoài ra, Rust ngầm thêm một
bound `Sized` vào mọi hàm generic. Tức là, một định nghĩa hàm generic như sau:

```rust
fn generic<T>(t: T) {
    // --snip--
}
```

thực ra được xử lý như thể chúng ta đã viết thế này:

```rust
fn generic<T: Sized>(t: T) {
    // --snip--
}
```

Theo mặc định, các hàm generic sẽ chỉ hoạt động với những type có kích thước được
biết ở compile time. Tuy nhiên, bạn có thể dùng cú pháp đặc biệt sau để nới lỏng
giới hạn này:

```rust
fn generic<T: ?Sized>(t: &T) {
    // --snip--
}
```

Một trait bound `?Sized` có nghĩa là “`T` có thể là `Sized` hoặc không,” và ký
hiệu này ghi đè mặc định rằng generic type phải có kích thước được biết ở compile
time. Cú pháp `?Trait` với ý nghĩa này chỉ có sẵn cho `Sized`, không cho bất kỳ
trait nào khác.

Cũng lưu ý rằng chúng ta đã đổi type của tham số `t` từ `T` thành `&T`. Vì type
có thể không phải `Sized`, chúng ta cần dùng nó phía sau một loại pointer nào đó.
Trong trường hợp này, chúng ta đã chọn một reference.

Tiếp theo, chúng ta sẽ nói về hàm và closure!
