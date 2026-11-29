<!-- source: https://doc.rust-lang.org/stable/book/ch05-01-defining-structs.html -->

## Định nghĩa và khởi tạo Struct

Struct tương tự như tuple, đã được thảo luận trong phần [“Kiểu Tuple”](ch03-02-data-types.md#the-tuple-type), ở chỗ cả hai đều chứa nhiều giá trị có liên quan. Giống như tuple, các
phần của một struct có thể có kiểu khác nhau. Khác với tuple, trong struct
bạn sẽ đặt tên cho từng phần dữ liệu để thấy rõ các giá trị có ý nghĩa gì. Việc thêm những
tên này khiến struct linh hoạt hơn tuple: Bạn không phải dựa
vào thứ tự của dữ liệu để chỉ định hoặc truy cập các giá trị của một instance.

Để định nghĩa một struct, chúng ta dùng từ khóa `struct` và đặt tên cho toàn bộ struct. Tên
của struct nên mô tả ý nghĩa của các phần dữ liệu được
nhóm lại với nhau. Sau đó, bên trong cặp ngoặc nhọn, chúng ta định nghĩa tên và kiểu của
các phần dữ liệu, mà chúng ta gọi là *field*. Ví dụ, Listing 5-1 cho thấy một
struct lưu trữ thông tin về một tài khoản người dùng.

Tên file: src/main.rs

```rust
struct User {
    active: bool,
    username: String,
    email: String,
    sign_in_count: u64,
}
```

[Listing 5-1](#listing-5-1): Định nghĩa struct `User`

Để dùng một struct sau khi đã định nghĩa, chúng ta tạo một *instance* (thể hiện) của struct đó
bằng cách chỉ định giá trị cụ thể cho từng field. Chúng ta tạo một instance bằng cách
ghi tên của struct rồi thêm cặp ngoặc nhọn chứa các cặp *`key: value`*, trong đó key là tên các field và value là
dữ liệu chúng ta muốn lưu trong các field đó. Chúng ta không phải chỉ định các field theo
đúng thứ tự mà chúng ta đã khai báo chúng trong struct. Nói cách khác, định nghĩa
struct giống như một khuôn mẫu chung cho kiểu, và các instance điền
vào khuôn mẫu đó bằng dữ liệu cụ thể để tạo ra giá trị của kiểu. Ví
dụ, chúng ta có thể khai báo một người dùng cụ thể như trong Listing 5-2.

Tên file: src/main.rs

```rust
fn main() {
    let user1 = User {
        active: true,
        username: String::from("someusername123"),
        email: String::from("someone@example.com"),
        sign_in_count: 1,
    };
}
```

[Listing 5-2](#listing-5-2): Tạo một instance của struct `User`

Để lấy một giá trị cụ thể từ struct, chúng ta dùng ký pháp dấu chấm. Ví dụ, để
truy cập địa chỉ email của người dùng này, chúng ta dùng `user1.email`. Nếu instance là
mutable, chúng ta có thể thay đổi một giá trị bằng cách dùng ký pháp dấu chấm và gán vào một
field cụ thể. Listing 5-3 cho thấy cách thay đổi giá trị trong field `email`
của một instance `User` mutable.

Tên file: src/main.rs

```rust
fn main() {
    let mut user1 = User {
        active: true,
        username: String::from("someusername123"),
        email: String::from("someone@example.com"),
        sign_in_count: 1,
    };

    user1.email = String::from("anotheremail@example.com");
}
```

[Listing 5-3](#listing-5-3): Thay đổi giá trị trong field `email` của một instance `User`

Lưu ý rằng toàn bộ instance phải là mutable; Rust không cho phép chúng ta đánh dấu
chỉ một số field nhất định là mutable. Như với mọi biểu thức, chúng ta có thể tạo một
instance mới của struct làm biểu thức cuối cùng trong thân hàm để
ngầm trả về instance mới đó.

Listing 5-4 cho thấy một hàm `build_user` trả về một instance `User` với
email và username được truyền vào. Field `active` nhận giá trị `true`, và
`sign_in_count` nhận giá trị `1`.

Tên file: src/main.rs

```rust
fn build_user(email: String, username: String) -> User {
    User {
        active: true,
        username: username,
        email: email,
        sign_in_count: 1,
    }
}
```

[Listing 5-4](#listing-5-4): Hàm `build_user` nhận một email và username rồi trả về một instance `User`

Việc đặt tên tham số của hàm trùng với tên các field của struct là hợp lý,
nhưng phải lặp lại tên field và biến `email` và `username`
thì hơi tẻ nhạt. Nếu struct có nhiều field hơn, việc lặp lại từng tên
sẽ còn khó chịu hơn nữa. May mắn thay, có một cách viết tắt tiện lợi!

### Dùng cú pháp viết tắt khởi tạo field (Field Init Shorthand)

Vì tên tham số và tên field của struct hoàn toàn giống nhau trong
Listing 5-4, chúng ta có thể dùng cú pháp *field init shorthand* để viết lại
`build_user` sao cho nó hoạt động y hệt nhưng không có
sự lặp lại của `username` và `email`, như trong Listing 5-5.

Tên file: src/main.rs

```rust
fn build_user(email: String, username: String) -> User {
    User {
        active: true,
        username,
        email,
        sign_in_count: 1,
    }
}
```

[Listing 5-5](#listing-5-5): Hàm `build_user` dùng field init shorthand vì các tham số `username` và `email` có cùng tên với các field của struct

Ở đây, chúng ta đang tạo một instance mới của struct `User`, có một field
tên là `email`. Chúng ta muốn đặt giá trị của field `email` bằng giá trị trong
tham số `email` của hàm `build_user`. Vì field `email` và
tham số `email` có cùng tên, chúng ta chỉ cần viết `email` thay
vì `email: email`.

### Tạo instance bằng cú pháp cập nhật struct (Struct Update Syntax)

Thường thì sẽ rất hữu ích khi tạo một instance mới của struct bao gồm hầu hết
các giá trị từ một instance khác cùng kiểu, nhưng thay đổi một vài giá trị trong đó.
Bạn có thể làm điều này bằng struct update syntax.

Đầu tiên, trong Listing 5-6 chúng ta cho thấy cách tạo một instance `User` mới trong `user2` theo
cách thông thường, không dùng update syntax. Chúng ta đặt giá trị mới cho `email` nhưng
ngoài ra dùng các giá trị giống như từ `user1` mà chúng ta đã tạo trong Listing 5-2.

Tên file: src/main.rs

```rust
fn main() {
    // --snip--

    let user2 = User {
        active: user1.active,
        username: user1.username,
        email: String::from("another@example.com"),
        sign_in_count: user1.sign_in_count,
    };
}
```

[Listing 5-6](#listing-5-6): Tạo một instance `User` mới dùng tất cả giá trị từ `user1` trừ một giá trị

Dùng struct update syntax, chúng ta có thể đạt được hiệu quả tương tự với ít code hơn, như
trong Listing 5-7. Cú pháp `..` chỉ định rằng các field còn lại không được
đặt tường minh sẽ có cùng giá trị với các field trong instance được chỉ định.

Tên file: src/main.rs

```rust
fn main() {
    // --snip--

    let user2 = User {
        email: String::from("another@example.com"),
        ..user1
    };
}
```

[Listing 5-7](#listing-5-7): Dùng struct update syntax để đặt giá trị `email` mới cho một instance `User` nhưng dùng các giá trị còn lại từ `user1`

Code trong Listing 5-7 cũng tạo một instance trong `user2` có
giá trị khác cho `email` nhưng có cùng giá trị cho các field `username`,
`active` và `sign_in_count` từ `user1`. `..user1` phải đứng cuối cùng
để chỉ định rằng mọi field còn lại sẽ lấy giá trị từ các
field tương ứng trong `user1`, nhưng chúng ta có thể chọn chỉ định giá trị cho bao nhiêu
field tùy thích theo thứ tự bất kỳ, bất kể thứ tự của các field trong
định nghĩa struct.

Lưu ý rằng struct update syntax dùng `=` giống như một phép gán; đó là vì
nó move dữ liệu, giống như chúng ta đã thấy trong phần [“Biến và dữ liệu tương tác bằng
Move”](ch04-01-what-is-ownership.md#variables-and-data-interacting-with-move). Trong ví dụ này, chúng ta không còn dùng được
`user1` sau khi tạo `user2` vì `String` trong field `username` của
`user1` đã bị move vào `user2`. Nếu chúng ta đã cho `user2` các giá trị `String` mới cho
cả `email` và `username`, và do đó chỉ dùng các giá trị `active` và `sign_in_count`
từ `user1`, thì `user1` vẫn sẽ hợp lệ sau khi tạo `user2`.
Cả `active` và `sign_in_count` đều là các kiểu implement trait `Copy`, nên
hành vi chúng ta đã thảo luận trong phần [“Dữ liệu chỉ nằm trên stack: Copy”](ch04-01-what-is-ownership.md#stack-only-data-copy)
sẽ được áp dụng. Trong ví dụ này chúng ta vẫn có thể dùng `user1.email`,
vì giá trị của nó không bị move ra khỏi `user1`.

### Tạo các kiểu khác nhau bằng Tuple Struct

Rust cũng hỗ trợ các struct trông giống tuple, gọi là *tuple struct*.
Tuple struct có thêm ý nghĩa mà tên struct mang lại nhưng không có
tên gắn với các field của nó; thay vào đó, chúng chỉ có kiểu của các
field. Tuple struct hữu ích khi bạn muốn đặt tên cho cả tuple
và khiến tuple đó là một kiểu khác với các tuple khác, và khi việc đặt tên cho từng
field như trong struct thông thường sẽ dài dòng hoặc thừa thãi.

Để định nghĩa một tuple struct, hãy bắt đầu bằng từ khóa `struct` và tên struct,
theo sau là các kiểu trong tuple. Ví dụ, ở đây chúng ta định nghĩa và dùng hai
tuple struct tên là `Color` và `Point`:

Tên file: src/main.rs

```rust
struct Color(i32, i32, i32);
struct Point(i32, i32, i32);

fn main() {
    let black = Color(0, 0, 0);
    let origin = Point(0, 0, 0);
}
```

Lưu ý rằng các giá trị `black` và `origin` có kiểu khác nhau vì chúng là
instance của các tuple struct khác nhau. Mỗi struct bạn định nghĩa là một kiểu riêng,
dù các field bên trong struct có thể có cùng kiểu. Ví
dụ, một hàm nhận tham số kiểu `Color` không thể nhận một
`Point` làm đối số, dù cả hai kiểu đều được tạo thành từ ba giá trị `i32`.
Ngoài điều đó ra, instance của tuple struct tương tự như tuple ở chỗ bạn có thể
destructure chúng thành từng phần riêng lẻ, và bạn có thể dùng `.` theo sau
là chỉ số để truy cập một giá trị riêng lẻ. Khác với tuple, tuple struct
yêu cầu bạn ghi tên kiểu của struct khi destructure chúng. Ví
dụ, chúng ta sẽ viết `let Point(x, y, z) = origin;` để destructure các
giá trị trong điểm `origin` thành các biến tên `x`, `y` và `z`.

### Định nghĩa Unit-Like Struct

Bạn cũng có thể định nghĩa struct không có field nào! Chúng được gọi là
*unit-like struct* vì chúng hoạt động tương tự như `()`, kiểu unit mà
chúng ta đã đề cập trong phần [“Kiểu Tuple”](ch03-02-data-types.md#the-tuple-type). Unit-like
struct có thể hữu ích khi bạn cần implement một trait trên một kiểu nào đó nhưng không
có dữ liệu nào muốn lưu trong chính kiểu đó. Chúng ta sẽ thảo luận về trait
trong Chương 10. Đây là ví dụ về khai báo và khởi tạo một unit struct
tên là `AlwaysEqual`:

Tên file: src/main.rs

```rust
struct AlwaysEqual;

fn main() {
    let subject = AlwaysEqual;
}
```

Để định nghĩa `AlwaysEqual`, chúng ta dùng từ khóa `struct`, tên mong muốn, rồi
một dấu chấm phẩy. Không cần ngoặc nhọn hay ngoặc tròn! Sau đó, chúng ta có thể lấy
một instance của `AlwaysEqual` trong biến `subject` theo cách tương tự: dùng
tên chúng ta đã định nghĩa, không có ngoặc nhọn hay ngoặc tròn nào. Hãy tưởng tượng rằng
sau này chúng ta sẽ implement hành vi cho kiểu này sao cho mọi instance của
`AlwaysEqual` luôn bằng mọi instance của bất kỳ kiểu nào khác, có lẽ để
có một kết quả biết trước cho mục đích test. Chúng ta sẽ không cần dữ liệu nào để
implement hành vi đó! Bạn sẽ thấy trong Chương 10 cách định nghĩa trait và
implement chúng trên bất kỳ kiểu nào, kể cả unit-like struct.

### Ownership của dữ liệu trong Struct

Trong định nghĩa struct `User` ở Listing 5-1, chúng ta đã dùng kiểu `String` có ownership
thay vì kiểu string slice `&str`. Đây là một lựa chọn có chủ ý
vì chúng ta muốn mỗi instance của struct này sở hữu toàn bộ dữ liệu của nó và
dữ liệu đó hợp lệ chừng nào toàn bộ struct còn hợp lệ.

Struct cũng có thể lưu reference tới dữ liệu được sở hữu bởi thứ gì
khác, nhưng để làm vậy cần dùng *lifetime*, một tính năng của Rust mà chúng ta sẽ
thảo luận trong Chương 10. Lifetime đảm bảo rằng dữ liệu được struct tham chiếu
vẫn hợp lệ chừng nào struct còn hợp lệ. Giả sử bạn cố lưu một reference
trong struct mà không chỉ định lifetime, như đoạn sau trong
*src/main.rs*; cách này sẽ không hoạt động:

Tên file: src/main.rs

```rust
struct User {
    active: bool,
    username: &str,
    email: &str,
    sign_in_count: u64,
}

fn main() {
    let user1 = User {
        active: true,
        username: "someusername123",
        email: "someone@example.com",
        sign_in_count: 1,
    };
}
```

Compiler sẽ phàn nàn rằng nó cần lifetime specifier:

```console
$ cargo run
   Compiling structs v0.1.0 (file:///projects/structs)
error[E0106]: missing lifetime specifier
 --> src/main.rs:3:15
  |
3 |     username: &str,
  |               ^ expected named lifetime parameter
  |
help: consider introducing a named lifetime parameter
  |
1 ~ struct User<'a> {
2 |     active: bool,
3 ~     username: &'a str,
  |

error[E0106]: missing lifetime specifier
 --> src/main.rs:4:12
  |
4 |     email: &str,
  |            ^ expected named lifetime parameter
  |
help: consider introducing a named lifetime parameter
  |
1 ~ struct User<'a> {
2 |     active: bool,
3 |     username: &str,
4 ~     email: &'a str,
  |

For more information about this error, try `rustc --explain E0106`.
error: could not compile `structs` (bin "structs") due to 2 previous errors
```

Trong Chương 10, chúng ta sẽ thảo luận cách sửa những lỗi này để bạn có thể lưu
reference trong struct, nhưng hiện tại, chúng ta sẽ sửa những lỗi như thế này bằng cách dùng các kiểu
có ownership như `String` thay vì reference như `&str`.
