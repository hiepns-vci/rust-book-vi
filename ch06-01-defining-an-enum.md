<!-- source: https://doc.rust-lang.org/stable/book/ch06-01-defining-an-enum.html -->

## Định nghĩa một Enum

Nếu struct cho bạn cách nhóm các field và dữ liệu liên quan lại với nhau, như
một `Rectangle` với `width` và `height` của nó, thì enum cho bạn cách nói rằng một
giá trị là một trong một tập các giá trị có thể có. Ví dụ, chúng ta có thể muốn nói rằng
`Rectangle` là một trong một tập các hình dạng có thể có, bao gồm cả `Circle` và
`Triangle`. Để làm điều này, Rust cho phép chúng ta mã hóa các khả năng này thành một enum.

Hãy xem một tình huống mà chúng ta có thể muốn diễn đạt trong code và xem vì sao enum
hữu ích và phù hợp hơn struct trong trường hợp này. Giả sử chúng ta cần làm việc
với địa chỉ IP. Hiện nay, có hai tiêu chuẩn chính được dùng cho địa chỉ IP:
phiên bản bốn và phiên bản sáu. Vì đây là những khả năng duy nhất cho một
địa chỉ IP mà chương trình của chúng ta sẽ gặp, chúng ta có thể *liệt kê* (enumerate) tất cả các
variant có thể có, và đó chính là nguồn gốc của tên gọi enumeration.

Bất kỳ địa chỉ IP nào cũng có thể là địa chỉ phiên bản bốn hoặc phiên bản sáu, nhưng không
thể là cả hai cùng lúc. Tính chất đó của địa chỉ IP khiến cấu trúc dữ liệu enum
trở nên phù hợp, vì một giá trị enum chỉ có thể là một trong các variant của nó.
Cả địa chỉ phiên bản bốn lẫn phiên bản sáu về cơ bản vẫn là địa chỉ
IP, nên chúng nên được đối xử như cùng một kiểu khi code xử lý
các tình huống áp dụng cho mọi loại địa chỉ IP.

Chúng ta có thể diễn đạt khái niệm này trong code bằng cách định nghĩa một enumeration `IpAddrKind` và
liệt kê các loại mà một địa chỉ IP có thể là, `V4` và `V6`. Đây là
các variant của enum:

```rust
enum IpAddrKind {
    V4,
    V6,
}
```

`IpAddrKind` giờ là một kiểu dữ liệu tùy chỉnh mà chúng ta có thể dùng ở những chỗ khác trong code.

### Giá trị của Enum

Chúng ta có thể tạo instance của từng variant trong hai variant của `IpAddrKind` như sau:

```rust
    let four = IpAddrKind::V4;
    let six = IpAddrKind::V6;
```

Lưu ý rằng các variant của enum nằm trong namespace của định danh của nó, và chúng ta
dùng dấu hai chấm kép để phân tách hai phần. Điều này hữu ích vì giờ cả hai giá trị
`IpAddrKind::V4` và `IpAddrKind::V6` đều có cùng kiểu: `IpAddrKind`. Khi đó
chúng ta có thể, chẳng hạn, định nghĩa một hàm nhận bất kỳ `IpAddrKind` nào:

```rust
fn route(ip_kind: IpAddrKind) {}
```

Và chúng ta có thể gọi hàm này với variant nào cũng được:

```rust
    route(IpAddrKind::V4);
    route(IpAddrKind::V6);
```

Dùng enum còn có nhiều lợi thế hơn nữa. Suy nghĩ kỹ hơn về kiểu địa chỉ IP,
hiện tại chúng ta chưa có cách lưu *dữ liệu* địa chỉ IP thực tế; chúng ta
chỉ biết nó thuộc *loại* nào. Vì bạn vừa học về struct trong
Chương 5, có thể bạn sẽ muốn giải quyết vấn đề này bằng struct như trong
Listing 6-1.

```rust
    enum IpAddrKind {
        V4,
        V6,
    }

    struct IpAddr {
        kind: IpAddrKind,
        address: String,
    }

    let home = IpAddr {
        kind: IpAddrKind::V4,
        address: String::from("127.0.0.1"),
    };

    let loopback = IpAddr {
        kind: IpAddrKind::V6,
        address: String::from("::1"),
    };
```

[Listing 6-1](#listing-6-1): Lưu dữ liệu và variant `IpAddrKind` của một địa chỉ IP bằng một `struct`

Ở đây, chúng ta đã định nghĩa một struct `IpAddr` có hai field: một field `kind`
có kiểu `IpAddrKind` (enum chúng ta đã định nghĩa trước đó) và một field `address`
có kiểu `String`. Chúng ta có hai instance của struct này. Instance thứ nhất là `home`,
có giá trị `IpAddrKind::V4` làm `kind`, với dữ liệu địa chỉ đi kèm
là `127.0.0.1`. Instance thứ hai là `loopback`. Nó có variant còn lại
của `IpAddrKind` làm giá trị `kind`, là `V6`, và có địa chỉ `::1`
đi kèm. Chúng ta đã dùng một struct để gói các giá trị `kind` và `address`
lại với nhau, nên giờ variant được gắn với giá trị.

Tuy nhiên, biểu diễn cùng khái niệm đó chỉ bằng một enum sẽ ngắn gọn hơn:
Thay vì đặt một enum bên trong một struct, chúng ta có thể đặt dữ liệu trực tiếp vào từng
variant của enum. Định nghĩa mới này của enum `IpAddr` nói rằng cả hai variant `V4` và `V6`
sẽ có giá trị `String` đi kèm:

```rust
    enum IpAddr {
        V4(String),
        V6(String),
    }

    let home = IpAddr::V4(String::from("127.0.0.1"));

    let loopback = IpAddr::V6(String::from("::1"));
```

Chúng ta gắn dữ liệu trực tiếp vào từng variant của enum, nên không cần thêm
một struct nữa. Ở đây, cũng dễ thấy hơn một chi tiết khác về cách enum hoạt động:
Tên của mỗi variant enum mà chúng ta định nghĩa cũng trở thành một hàm
tạo ra một instance của enum. Tức là, `IpAddr::V4()` là một lời gọi hàm
nhận một đối số `String` và trả về một instance của kiểu `IpAddr`. Chúng ta
tự động có được hàm constructor này như một kết quả của việc định nghĩa
enum.

Còn một lợi thế khác khi dùng enum thay vì struct: Mỗi variant
có thể có kiểu và lượng dữ liệu đi kèm khác nhau. Địa chỉ IP phiên bản bốn
luôn có bốn thành phần số với giá trị
nằm trong khoảng 0 đến 255. Nếu chúng ta muốn lưu địa chỉ `V4` dưới dạng bốn giá trị `u8` nhưng
vẫn biểu diễn địa chỉ `V6` dưới dạng một giá trị `String`, chúng ta sẽ không thể làm vậy với
một struct. Enum xử lý trường hợp này một cách dễ dàng:

```rust
    enum IpAddr {
        V4(u8, u8, u8, u8),
        V6(String),
    }

    let home = IpAddr::V4(127, 0, 0, 1);

    let loopback = IpAddr::V6(String::from("::1"));
```

Chúng ta đã cho thấy vài cách khác nhau để định nghĩa cấu trúc dữ liệu lưu địa chỉ IP
phiên bản bốn và phiên bản sáu. Tuy nhiên, hóa ra, nhu cầu lưu
địa chỉ IP và mã hóa loại của chúng phổ biến đến mức [thư viện
chuẩn đã có sẵn một định nghĩa chúng ta có thể dùng!](https://doc.rust-lang.org/stable/std/net/enum.IpAddr.html) Hãy xem cách
thư viện chuẩn định nghĩa `IpAddr`. Nó có đúng enum và các variant mà
chúng ta đã định nghĩa và dùng, nhưng nó nhúng dữ liệu địa chỉ bên trong các variant dưới
dạng hai struct khác nhau, được định nghĩa khác nhau cho từng
variant:

```rust
struct Ipv4Addr {
    // --snip--
}

struct Ipv6Addr {
    // --snip--
}

enum IpAddr {
    V4(Ipv4Addr),
    V6(Ipv6Addr),
}
```

Đoạn code này minh họa rằng bạn có thể đặt bất kỳ loại dữ liệu nào bên trong một variant của enum:
ví dụ như chuỗi, kiểu số, hoặc struct. Bạn thậm chí có thể đặt một
enum khác vào! Ngoài ra, các kiểu trong thư viện chuẩn thường không phức tạp hơn nhiều so với
những gì bạn có thể tự nghĩ ra.

Lưu ý rằng dù thư viện chuẩn có chứa một định nghĩa cho `IpAddr`,
chúng ta vẫn có thể tạo và dùng định nghĩa của riêng mình mà không bị xung đột, vì chúng ta
chưa đưa định nghĩa của thư viện chuẩn vào scope. Chúng ta sẽ nói
thêm về việc đưa kiểu vào scope trong Chương 7.

Hãy xem một ví dụ khác về enum trong Listing 6-2: Enum này có rất nhiều
kiểu khác nhau được nhúng trong các variant của nó.

```rust
enum Message {
    Quit,
    Move { x: i32, y: i32 },
    Write(String),
    ChangeColor(i32, i32, i32),
}
```

[Listing 6-2](#listing-6-2): Enum `Message` có các variant lưu lượng và kiểu giá trị khác nhau

Enum này có bốn variant với các kiểu khác nhau:

- `Quit`: Hoàn toàn không có dữ liệu đi kèm
- `Move`: Có các field được đặt tên, giống như một struct
- `Write`: Chứa một `String` duy nhất
- `ChangeColor`: Chứa ba giá trị `i32`

Định nghĩa một enum với các variant như trong Listing 6-2 tương tự như
định nghĩa nhiều loại struct khác nhau, ngoại trừ việc enum không dùng
từ khóa `struct` và tất cả các variant được nhóm lại dưới kiểu `Message`.
Các struct sau có thể chứa cùng dữ liệu mà các variant enum
ở trên chứa:

```rust
struct QuitMessage; // unit struct
struct MoveMessage {
    x: i32,
    y: i32,
}
struct WriteMessage(String); // tuple struct
struct ChangeColorMessage(i32, i32, i32); // tuple struct
```

Nhưng nếu dùng các struct khác nhau, mỗi struct có kiểu riêng, chúng ta
sẽ không thể dễ dàng định nghĩa một hàm nhận bất kỳ loại message nào trong số này như
khi dùng enum `Message` được định nghĩa trong Listing 6-2, vốn là một kiểu duy nhất.

Còn một điểm tương đồng nữa giữa enum và struct: Cũng như chúng ta có thể
định nghĩa method trên struct bằng `impl`, chúng ta cũng có thể định nghĩa method trên
enum. Đây là một method tên `call` mà chúng ta có thể định nghĩa trên enum `Message`:

```rust
    impl Message {
        fn call(&self) {
            // method body would be defined here
        }
    }

    let m = Message::Write(String::from("hello"));
    m.call();
```

Thân của method sẽ dùng `self` để lấy giá trị mà chúng ta đã gọi
method trên đó. Trong ví dụ này, chúng ta đã tạo một biến `m` có giá trị
`Message::Write(String::from("hello"))`, và đó chính là `self` trong
thân method `call` khi `m.call()` chạy.

Hãy xem một enum khác trong thư viện chuẩn rất phổ biến và
hữu ích: `Option`.

### Enum `Option`

Phần này khám phá một trường hợp nghiên cứu về `Option`, một enum khác được định nghĩa
bởi thư viện chuẩn. Kiểu `Option` mã hóa một tình huống rất phổ biến, trong
đó một giá trị có thể là một thứ gì đó, hoặc có thể không là gì cả.

Ví dụ, nếu bạn yêu cầu phần tử đầu tiên trong một danh sách không rỗng, bạn sẽ nhận được
một giá trị. Nếu bạn yêu cầu phần tử đầu tiên trong một danh sách rỗng, bạn sẽ không nhận được gì.
Diễn đạt khái niệm này bằng hệ thống kiểu nghĩa là compiler có thể
kiểm tra xem bạn đã xử lý tất cả các trường hợp cần xử lý hay chưa; chức năng
này có thể ngăn những bug cực kỳ phổ biến trong các ngôn ngữ lập trình
khác.

Thiết kế ngôn ngữ lập trình thường được nghĩ tới theo hướng những tính năng nào bạn
đưa vào, nhưng những tính năng bạn loại bỏ cũng quan trọng. Rust không có tính năng
null mà nhiều ngôn ngữ khác có. *Null* là một giá trị mang nghĩa không có
giá trị nào ở đó. Trong các ngôn ngữ có null, biến luôn có thể ở một trong
hai trạng thái: null hoặc không null.

Trong bài thuyết trình năm 2009 “Null References: The Billion Dollar Mistake”, Tony
Hoare, người phát minh ra null, đã nói như sau:

> Tôi gọi nó là sai lầm tỷ đô của mình. Vào thời điểm đó, tôi đang thiết kế
> hệ thống kiểu toàn diện đầu tiên cho reference trong một ngôn ngữ hướng đối tượng. Mục
> tiêu của tôi là đảm bảo mọi việc sử dụng reference phải tuyệt đối an toàn, với
> việc kiểm tra được compiler thực hiện tự động. Nhưng tôi đã không cưỡng lại được
> cám dỗ đưa vào null reference, đơn giản vì nó quá dễ
> implement. Điều này đã dẫn tới vô số lỗi, lỗ hổng bảo mật và sự cố
> sập hệ thống, có lẽ đã gây ra thiệt hại và đau đầu cỡ một tỷ đô la trong
> bốn mươi năm qua.

Vấn đề với giá trị null là nếu bạn cố dùng một giá trị null như một
giá trị không null, bạn sẽ gặp một loại lỗi nào đó. Vì tính chất null hoặc không null
này có mặt ở khắp nơi, nên cực kỳ dễ mắc loại lỗi này.

Tuy nhiên, khái niệm mà null cố gắng diễn đạt vẫn là một khái niệm hữu ích: Null
là một giá trị hiện đang không hợp lệ hoặc vắng mặt vì một lý do nào đó.

Vấn đề không thực sự nằm ở khái niệm mà nằm ở cách
implement cụ thể. Vì vậy, Rust không có null, nhưng có một enum
có thể mã hóa khái niệm một giá trị đang có mặt hoặc vắng mặt. Enum này là
`Option<T>`, và nó được [định nghĩa bởi thư viện chuẩn](https://doc.rust-lang.org/stable/std/option/enum.Option.html)
như sau:

```rust
enum Option<T> {
    None,
    Some(T),
}
```

Enum `Option<T>` hữu ích đến mức nó thậm chí được đưa vào prelude; bạn
không cần đưa nó vào scope một cách tường minh. Các variant của nó cũng được đưa vào
prelude: Bạn có thể dùng `Some` và `None` trực tiếp mà không cần tiền tố
`Option::`. Enum `Option<T>` vẫn chỉ là một enum bình thường, và `Some(T)` cùng
`None` vẫn là các variant của kiểu `Option<T>`.

Cú pháp `<T>` là một tính năng của Rust mà chúng ta chưa nói tới. Nó là một
tham số kiểu generic, và chúng ta sẽ tìm hiểu chi tiết hơn về generic trong Chương 10.
Hiện tại, tất cả những gì bạn cần biết là `<T>` có nghĩa variant `Some` của
enum `Option` có thể chứa một phần dữ liệu thuộc bất kỳ kiểu nào, và mỗi
kiểu cụ thể được dùng thay cho `T` sẽ khiến toàn bộ kiểu `Option<T>`
trở thành một kiểu khác. Đây là một số ví dụ dùng giá trị `Option` để chứa
kiểu số và kiểu char:

```rust
    let some_number = Some(5);
    let some_char = Some('e');

    let absent_number: Option<i32> = None;
```

Kiểu của `some_number` là `Option<i32>`. Kiểu của `some_char` là
`Option<char>`, là một kiểu khác. Rust có thể suy luận các kiểu này vì
chúng ta đã chỉ định một giá trị bên trong variant `Some`. Với `absent_number`, Rust
yêu cầu chúng ta chú thích kiểu `Option` tổng thể: Compiler không thể suy luận
kiểu mà variant `Some` tương ứng sẽ chứa nếu chỉ nhìn vào một
giá trị `None`. Ở đây, chúng ta cho Rust biết rằng chúng ta muốn `absent_number` có kiểu
`Option<i32>`.

Khi có một giá trị `Some`, chúng ta biết rằng có một giá trị đang hiện diện, và giá trị đó
được chứa bên trong `Some`. Khi có một giá trị `None`, theo một nghĩa nào đó nó mang
cùng ý nghĩa với null: Chúng ta không có giá trị hợp lệ. Vậy tại sao có `Option<T>`
lại tốt hơn có null?

Nói ngắn gọn, vì `Option<T>` và `T` (trong đó `T` có thể là bất kỳ kiểu nào) là các kiểu
khác nhau, compiler sẽ không cho phép chúng ta dùng một giá trị `Option<T>` như thể nó
chắc chắn là một giá trị hợp lệ. Ví dụ, đoạn code này sẽ không compile được, vì nó
đang cố cộng một `i8` với một `Option<i8>`:

```rust
    let x: i8 = 5;
    let y: Option<i8> = Some(5);

    let sum = x + y;
```

Nếu chạy đoạn code này, chúng ta sẽ nhận được thông báo lỗi như sau:

```console
$ cargo run
   Compiling enums v0.1.0 (file:///projects/enums)
error[E0277]: cannot add `Option<i8>` to `i8`
 --> src/main.rs:5:17
  |
5 |     let sum = x + y;
  |                 ^ no implementation for `i8 + Option<i8>`
  |
  = help: the trait `Add<Option<i8>>` is not implemented for `i8`
help: the following other types implement trait `Add<Rhs>`
 --> /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/ops/arith.rs:98:8
  |
  = note: `i8` implements `Add`
 ::: /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/ops/arith.rs:113:0
  |
  = note: in this macro invocation
 --> /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/internal_macros.rs:22:8
  |
  = note: `&i8` implements `Add<i8>`
 ::: /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/internal_macros.rs:33:8
  |
  = note: `i8` implements `Add<&i8>`
 ::: /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/internal_macros.rs:44:8
  |
  = note: `&i8` implements `Add`
  = note: this error originates in the macro `add_impl` (in Nightly builds, run with -Z macro-backtrace for more info)

For more information about this error, try `rustc --explain E0277`.
error: could not compile `enums` (bin "enums") due to 1 previous error
```

Căng thật! Thực chất, thông báo lỗi này có nghĩa là Rust không hiểu cách
cộng một `i8` với một `Option<i8>`, vì chúng là các kiểu khác nhau. Khi chúng ta
có một giá trị thuộc kiểu như `i8` trong Rust, compiler sẽ đảm bảo rằng chúng ta
luôn có một giá trị hợp lệ. Chúng ta có thể tự tin tiếp tục mà không cần kiểm tra
null trước khi dùng giá trị đó. Chỉ khi có một `Option<i8>` (hoặc
bất kỳ kiểu giá trị nào chúng ta đang làm việc) thì chúng ta mới phải lo về khả năng
không có giá trị, và compiler sẽ đảm bảo chúng ta xử lý trường hợp đó trước khi
dùng giá trị.

Nói cách khác, bạn phải chuyển một `Option<T>` thành một `T` trước khi có thể
thực hiện các thao tác của `T` với nó. Nhìn chung, điều này giúp bắt được một trong những
vấn đề phổ biến nhất với null: giả định rằng một thứ gì đó không phải null trong khi thực tế nó lại là null.

Loại bỏ rủi ro giả định sai về một giá trị không null giúp bạn
tự tin hơn với code của mình. Để có một giá trị có thể là null, bạn
phải chủ động bật (opt in) một cách tường minh bằng cách đặt kiểu của giá trị đó là `Option<T>`. Sau đó, khi
dùng giá trị đó, bạn bắt buộc phải xử lý tường minh trường hợp
giá trị là null. Ở bất kỳ chỗ nào một giá trị có kiểu không phải `Option<T>`,
bạn *có thể* yên tâm giả định rằng giá trị đó không phải null. Đây là một quyết định thiết kế
có chủ ý của Rust nhằm hạn chế sự tràn lan của null và tăng độ an toàn cho code
Rust.

Vậy làm sao để lấy giá trị `T` ra khỏi variant `Some` khi bạn có một giá trị
kiểu `Option<T>` để có thể dùng giá trị đó? Enum `Option<T>` có rất
nhiều method hữu ích trong nhiều tình huống khác nhau; bạn có thể
xem chúng trong [tài liệu của nó](https://doc.rust-lang.org/stable/std/option/enum.Option.html). Làm quen
với các method trên `Option<T>` sẽ cực kỳ hữu ích trong hành trình của bạn với
Rust.

Nhìn chung, để dùng một giá trị `Option<T>`, bạn muốn có code
xử lý từng variant. Bạn muốn có code chỉ chạy khi có một
giá trị `Some(T)`, và code này được phép dùng `T` bên trong. Bạn muốn có code
khác chỉ chạy khi có một giá trị `None`, và code đó không có sẵn
giá trị `T`. Biểu thức `match` là một cấu trúc điều khiển luồng
làm đúng việc này khi dùng với enum: Nó sẽ chạy code khác nhau tùy thuộc vào
variant nào của enum mà nó có, và code đó có thể dùng dữ liệu bên trong
giá trị khớp.
