<!-- source: https://doc.rust-lang.org/stable/book/ch04-03-slices.html -->

## Kiểu Slice

*Slice* cho phép bạn tham chiếu (reference) tới một dãy phần tử liền kề trong một
[collection](ch08-00-common-collections.md). Slice là một loại
reference, vì vậy nó không có ownership.

Đây là một bài toán lập trình nhỏ: Viết một hàm nhận vào một chuỗi gồm các
từ phân cách bởi dấu cách và trả về từ đầu tiên mà nó tìm thấy trong chuỗi đó.
Nếu hàm không tìm thấy dấu cách nào trong chuỗi, thì cả chuỗi phải là
một từ duy nhất, nên toàn bộ chuỗi sẽ được trả về.

Lưu ý: Để giới thiệu slice, trong phần này chúng ta giả định chỉ dùng ASCII;
phần thảo luận kỹ hơn về cách xử lý UTF-8 nằm ở phần
[“Lưu trữ văn bản mã hóa UTF-8 bằng String”](ch08-02-strings.md#storing-utf-8-encoded-text-with-strings)
của Chương 8.

Hãy cùng xem cách chúng ta viết signature của hàm này mà không dùng
slice, để hiểu vấn đề mà slice sẽ giải quyết:

```rust
fn first_word(s: &String) -> ?
```

Hàm `first_word` có một tham số kiểu `&String`. Chúng ta không cần
ownership, nên như vậy là ổn. (Trong Rust viết theo phong cách chuẩn (idiomatic), các hàm không lấy ownership
của đối số trừ khi cần, và lý do của điều đó sẽ trở nên
rõ ràng khi chúng ta tiếp tục.) Nhưng chúng ta nên trả về gì? Chúng ta không thực sự có cách nào
để nói về *một phần* của một chuỗi. Tuy nhiên, chúng ta có thể trả về chỉ số (index) của vị trí kết thúc
từ, được đánh dấu bởi một dấu cách. Hãy thử cách đó, như trong Listing 4-7.

Tên file: src/main.rs

```rust
fn first_word(s: &String) -> usize {
    let bytes = s.as_bytes();

    for (i, &item) in bytes.iter().enumerate() {
        if item == b' ' {
            return i;
        }
    }

    s.len()
}
```

[Listing 4-7](#listing-4-7): Hàm `first_word` trả về một giá trị chỉ số byte trong tham số `String`

Vì chúng ta cần duyệt qua `String` từng phần tử một và kiểm tra xem
một giá trị có phải là dấu cách hay không, chúng ta sẽ chuyển `String` thành một mảng byte bằng
method `as_bytes`.

```rust
    let bytes = s.as_bytes();
```

Tiếp theo, chúng ta tạo một iterator trên mảng byte bằng method `iter`:

```rust
    for (i, &item) in bytes.iter().enumerate() {
```

Chúng ta sẽ thảo luận chi tiết hơn về iterator trong [Chương 13](ch13-02-iterators.md).
Hiện tại, bạn chỉ cần biết rằng `iter` là một method trả về từng phần tử trong một collection
và `enumerate` bọc kết quả của `iter` và thay vào đó trả về mỗi phần tử như
một phần của một tuple. Phần tử đầu tiên của tuple trả về từ
`enumerate` là chỉ số, và phần tử thứ hai là một reference tới phần tử đó.
Cách này tiện hơn một chút so với việc tự tính chỉ số.

Vì method `enumerate` trả về một tuple, chúng ta có thể dùng pattern để
phân rã (destructure) tuple đó. Chúng ta sẽ thảo luận thêm về pattern trong [Chương
6](ch06-02-match.md#patterns-that-bind-to-values). Trong vòng lặp `for`, chúng ta chỉ định một pattern có `i`
cho chỉ số trong tuple và `&item` cho byte đơn lẻ trong tuple.
Vì chúng ta nhận được một reference tới phần tử từ `.iter().enumerate()`, chúng ta dùng
`&` trong pattern.

Bên trong vòng lặp `for`, chúng ta tìm byte biểu diễn dấu cách bằng
cú pháp byte literal. Nếu tìm thấy dấu cách, chúng ta trả về vị trí đó.
Ngược lại, chúng ta trả về độ dài của chuỗi bằng `s.len()`.

```rust
        if item == b' ' {
            return i;
        }
    }

    s.len()
```

Giờ chúng ta đã có cách tìm ra chỉ số vị trí kết thúc của từ đầu tiên trong
chuỗi, nhưng có một vấn đề. Chúng ta đang trả về một `usize` riêng lẻ, nhưng nó
chỉ là một con số có ý nghĩa trong ngữ cảnh của `&String`. Nói cách khác,
vì nó là một giá trị tách biệt khỏi `String`, không có gì đảm bảo rằng nó
sẽ vẫn hợp lệ trong tương lai. Hãy xem chương trình trong Listing 4-8
dùng hàm `first_word` từ Listing 4-7.

Tên file: src/main.rs

```rust
fn main() {
    let mut s = String::from("hello world");

    let word = first_word(&s); // word will get the value 5

    s.clear(); // this empties the String, making it equal to ""

    // word still has the value 5 here, but s no longer has any content that we
    // could meaningfully use with the value 5, so word is now totally invalid!
}
```

[Listing 4-8](#listing-4-8): Lưu kết quả của việc gọi hàm `first_word` rồi sau đó thay đổi nội dung của `String`

Chương trình này compile mà không có lỗi nào và cũng sẽ như vậy nếu chúng ta dùng `word`
sau khi gọi `s.clear()`. Vì `word` hoàn toàn không gắn kết với trạng thái của `s`,
`word` vẫn chứa giá trị `5`. Chúng ta có thể dùng giá trị `5` đó với
biến `s` để cố trích xuất từ đầu tiên, nhưng đó sẽ là một bug
vì nội dung của `s` đã thay đổi kể từ khi chúng ta lưu `5` vào `word`.

Phải lo lắng chuyện chỉ số trong `word` bị lệch so với dữ liệu trong
`s` thật tẻ nhạt và dễ sinh lỗi! Việc quản lý các chỉ số này còn mong manh hơn nữa nếu
chúng ta viết hàm `second_word`. Signature của nó sẽ phải trông như thế này:

```rust
fn second_word(s: &String) -> (usize, usize) {
```

Giờ chúng ta phải theo dõi cả chỉ số bắt đầu *và* chỉ số kết thúc, và chúng ta có thêm nhiều
giá trị được tính từ dữ liệu ở một trạng thái cụ thể nhưng lại hoàn toàn không gắn với
trạng thái đó. Chúng ta có ba biến không liên quan trôi nổi xung quanh mà cần
được giữ đồng bộ với nhau.

May mắn thay, Rust có một giải pháp cho vấn đề này: string slice.

### String Slice

Một *string slice* là một reference tới một dãy liền kề các phần tử của một
`String`, và nó trông như thế này:

```rust
    let s = String::from("hello world");

    let hello = &s[0..5];
    let world = &s[6..11];
```

Thay vì là một reference tới toàn bộ `String`, `hello` là một reference tới một
phần của `String`, được chỉ định trong đoạn `[0..5]` thêm vào. Chúng ta tạo slice
bằng một khoảng (range) bên trong cặp ngoặc vuông bằng cách chỉ định
`[starting_index..ending_index]`, trong đó *`starting_index`* là vị trí đầu tiên
trong slice và *`ending_index`* là vị trí lớn hơn vị trí cuối cùng
trong slice một đơn vị. Bên trong, cấu trúc dữ liệu slice lưu vị trí bắt đầu
và độ dài của slice, tương ứng với *`ending_index`* trừ
*`starting_index`*. Vì vậy, trong trường hợp `let world = &s[6..11];`, `world` sẽ
là một slice chứa một con trỏ tới byte ở chỉ số 6 của `s` với giá trị
độ dài là `5`.

Hình 4-7 minh họa điều này bằng sơ đồ.

![Ba bảng: một bảng biểu diễn dữ liệu trên stack của s, trỏ
tới byte ở chỉ số 0 trong một bảng chứa dữ liệu chuỗi "hello world" trên
heap. Bảng thứ ba biểu diễn dữ liệu trên stack của slice world, có
giá trị độ dài là 5 và trỏ tới byte 6 của bảng dữ liệu trên heap.](https://doc.rust-lang.org/stable/book/img/trpl04-07.svg)

Hình 4-7: Một string slice tham chiếu tới một phần của một
`String`

Với cú pháp range `..` của Rust, nếu bạn muốn bắt đầu từ chỉ số 0, bạn có thể bỏ
giá trị đứng trước hai dấu chấm. Nói cách khác, hai cách sau là như nhau:

```rust
let s = String::from("hello");

let slice = &s[0..2];
let slice = &s[..2];
```

Tương tự, nếu slice của bạn bao gồm byte cuối cùng của `String`, bạn
có thể bỏ con số ở phía sau. Nghĩa là hai cách sau là như nhau:

```rust
let s = String::from("hello");

let len = s.len();

let slice = &s[3..len];
let slice = &s[3..];
```

Bạn cũng có thể bỏ cả hai giá trị để lấy một slice của toàn bộ chuỗi. Vì vậy, hai cách sau
là như nhau:

```rust
let s = String::from("hello");

let len = s.len();

let slice = &s[0..len];
let slice = &s[..];
```

Lưu ý: Các chỉ số range của string slice phải nằm ở ranh giới ký tự UTF-8
hợp lệ. Nếu bạn cố tạo một string slice ở giữa một
ký tự nhiều byte, chương trình của bạn sẽ thoát với một lỗi.

Với tất cả những thông tin này, hãy viết lại `first_word` để trả về một
slice. Kiểu biểu thị “string slice” được viết là `&str`:

Tên file: src/main.rs

```rust
fn first_word(s: &String) -> &str {
    let bytes = s.as_bytes();

    for (i, &item) in bytes.iter().enumerate() {
        if item == b' ' {
            return &s[0..i];
        }
    }

    &s[..]
}
```

Chúng ta lấy chỉ số vị trí kết thúc của từ theo cách giống như trong Listing 4-7, bằng
cách tìm lần xuất hiện đầu tiên của dấu cách. Khi tìm thấy một dấu cách, chúng ta trả về một
string slice dùng vị trí đầu chuỗi và chỉ số của dấu cách làm
chỉ số bắt đầu và kết thúc.

Bây giờ khi gọi `first_word`, chúng ta nhận lại một giá trị duy nhất gắn liền với
dữ liệu bên dưới. Giá trị đó gồm một reference tới điểm bắt đầu của
slice và số phần tử trong slice.

Trả về một slice cũng sẽ hoạt động cho hàm `second_word`:

```rust
fn second_word(s: &String) -> &str {
```

Giờ chúng ta có một API đơn giản và khó dùng sai hơn nhiều, vì
compiler sẽ đảm bảo các reference trỏ vào `String` luôn hợp lệ.
Bạn còn nhớ bug trong chương trình ở Listing 4-8 không, khi chúng ta lấy chỉ số tới
cuối từ đầu tiên nhưng sau đó lại xóa chuỗi khiến chỉ số trở nên không hợp lệ?
Đoạn code đó sai về mặt logic nhưng không hiển thị lỗi nào ngay lập tức. Các
vấn đề sẽ xuất hiện sau đó nếu chúng ta tiếp tục cố dùng chỉ số của từ đầu tiên với
một chuỗi đã bị làm rỗng. Slice khiến bug này không thể xảy ra và cho chúng ta biết sớm hơn nhiều
rằng code của mình có vấn đề. Dùng phiên bản slice của `first_word`
sẽ gây ra một lỗi ở compile time:

Tên file: src/main.rs

```rust
fn main() {
    let mut s = String::from("hello world");

    let word = first_word(&s);

    s.clear(); // error!

    println!("the first word is: {word}");
}
```

Đây là lỗi của compiler:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0502]: cannot borrow `s` as mutable because it is also borrowed as immutable
  --> src/main.rs:18:5
   |
16 |     let word = first_word(&s);
   |                           -- immutable borrow occurs here
17 |
18 |     s.clear(); // error!
   |     ^^^^^^^^^ mutable borrow occurs here
19 |
20 |     println!("the first word is: {word}");
   |                                   ---- immutable borrow later used here

For more information about this error, try `rustc --explain E0502`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Hãy nhớ lại các quy tắc borrowing: nếu chúng ta có một immutable reference tới
một thứ gì đó, chúng ta không thể đồng thời lấy một mutable reference. Vì `clear` cần
cắt ngắn `String`, nó cần lấy một mutable reference. `println!`
sau lời gọi `clear` sử dụng reference trong `word`, nên immutable
reference vẫn phải còn hiệu lực tại thời điểm đó. Rust không cho phép mutable
reference trong `clear` và immutable reference trong `word` tồn tại cùng
lúc, và quá trình compile thất bại. Rust không chỉ khiến API của chúng ta dễ dùng hơn,
mà còn loại bỏ cả một lớp lỗi ngay ở compile time!

#### String literal là slice

Hãy nhớ lại rằng chúng ta đã nói về việc string literal được lưu bên trong file binary. Giờ
khi đã biết về slice, chúng ta có thể hiểu đúng về string literal:

```rust
let s = "Hello, world!";
```

Kiểu của `s` ở đây là `&str`: Nó là một slice trỏ tới vị trí cụ thể đó của
file binary. Đây cũng là lý do string literal là immutable; `&str` là một
immutable reference.

#### String slice làm tham số

Biết rằng bạn có thể lấy slice của literal và của giá trị `String` dẫn chúng ta tới
thêm một cải tiến cho `first_word`, đó là signature của nó:

```rust
fn first_word(s: &String) -> &str {
```

Một Rustacean giàu kinh nghiệm hơn sẽ viết signature như trong Listing 4-9
thay vào đó, vì nó cho phép chúng ta dùng cùng một hàm cho cả giá trị `&String`
và giá trị `&str`.

```rust
fn first_word(s: &str) -> &str {
```

[Listing 4-9](#listing-4-9): Cải tiến hàm `first_word` bằng cách dùng string slice làm kiểu cho tham số `s`

Nếu chúng ta có một string slice, chúng ta có thể truyền trực tiếp nó vào. Nếu có một `String`, chúng ta
có thể truyền một slice của `String` đó hoặc một reference tới `String` đó. Sự
linh hoạt này tận dụng deref coercion, một tính năng chúng ta sẽ đề cập trong
phần [“Sử dụng Deref Coercion trong hàm và method”](ch15-02-deref.md#using-deref-coercions-in-functions-and-methods) của Chương 15.

Định nghĩa một hàm nhận string slice thay vì một reference tới `String`
giúp API của chúng ta tổng quát và hữu ích hơn mà không mất đi chức năng nào:

Tên file: src/main.rs

```rust
fn main() {
    let my_string = String::from("hello world");

    // `first_word` works on slices of `String`s, whether partial or whole.
    let word = first_word(&my_string[0..6]);
    let word = first_word(&my_string[..]);
    // `first_word` also works on references to `String`s, which are equivalent
    // to whole slices of `String`s.
    let word = first_word(&my_string);

    let my_string_literal = "hello world";

    // `first_word` works on slices of string literals, whether partial or
    // whole.
    let word = first_word(&my_string_literal[0..6]);
    let word = first_word(&my_string_literal[..]);

    // Because string literals *are* string slices already,
    // this works too, without the slice syntax!
    let word = first_word(my_string_literal);
}
```

### Các loại slice khác

String slice, như bạn có thể hình dung, là dành riêng cho chuỗi. Nhưng cũng có một
kiểu slice tổng quát hơn. Hãy xem mảng này:

```rust
let a = [1, 2, 3, 4, 5];
```

Cũng giống như khi muốn tham chiếu tới một phần của chuỗi, chúng ta có thể muốn tham chiếu tới
một phần của mảng. Chúng ta sẽ làm như sau:

```rust
let a = [1, 2, 3, 4, 5];

let slice = &a[1..3];

assert_eq!(slice, &[2, 3]);
```

Slice này có kiểu `&[i32]`. Nó hoạt động giống như string slice, bằng cách
lưu một reference tới phần tử đầu tiên và một độ dài. Bạn sẽ dùng loại
slice này cho đủ loại collection khác. Chúng ta sẽ thảo luận chi tiết về các collection này
khi nói về vector trong Chương 8.

## Tóm tắt

Các khái niệm ownership, borrowing và slice đảm bảo an toàn bộ nhớ cho chương trình Rust
ngay tại compile time. Ngôn ngữ Rust cho bạn quyền kiểm soát việc sử dụng bộ nhớ
giống như các ngôn ngữ lập trình hệ thống khác. Nhưng việc để
chủ sở hữu (owner) của dữ liệu tự động dọn dẹp dữ liệu đó khi owner ra khỏi scope
có nghĩa là bạn không phải viết và debug thêm code để có được quyền kiểm soát này.

Ownership ảnh hưởng tới cách hoạt động của rất nhiều phần khác trong Rust, vì vậy chúng ta sẽ nói thêm về
các khái niệm này xuyên suốt phần còn lại của cuốn sách. Hãy chuyển sang
Chương 5 và xem cách nhóm các phần dữ liệu lại với nhau trong một `struct`.
