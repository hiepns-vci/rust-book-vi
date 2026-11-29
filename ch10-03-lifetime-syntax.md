<!-- source: https://doc.rust-lang.org/stable/book/ch10-03-lifetime-syntax.html -->

## Kiểm tra tính hợp lệ của reference bằng lifetime

Lifetime là một loại generic khác mà chúng ta đã và đang sử dụng. Thay vì
đảm bảo rằng một type có hành vi mà chúng ta mong muốn, lifetime đảm bảo rằng
các reference luôn hợp lệ trong suốt khoảng thời gian chúng ta cần đến chúng.

Một chi tiết mà chúng ta chưa bàn đến trong phần [“References và
Borrowing”](ch04-02-references-and-borrowing.md#references-and-borrowing) ở Chương 4 là
mọi reference trong Rust đều có một lifetime (vòng đời), tức là scope mà trong đó
reference ấy hợp lệ. Phần lớn thời gian, lifetime là ngầm định và được suy luận ra,
giống như phần lớn thời gian type cũng được suy luận ra. Chúng ta chỉ bắt buộc phải
chú thích type khi có thể có nhiều type khác nhau. Tương tự như vậy, chúng ta phải
chú thích lifetime khi lifetime của các reference có thể liên hệ với nhau theo một vài
cách khác nhau. Rust yêu cầu chúng ta chú thích các mối quan hệ đó bằng các tham số
lifetime generic để đảm bảo rằng các reference thực sự được dùng lúc runtime chắc chắn
sẽ hợp lệ.

Việc chú thích lifetime thậm chí còn không phải là một khái niệm mà hầu hết các ngôn ngữ
lập trình khác có, vì vậy điều này sẽ khiến bạn cảm thấy xa lạ. Mặc dù chúng ta sẽ không
đề cập lifetime một cách đầy đủ trong chương này, chúng ta sẽ bàn về những cách phổ biến
mà bạn có thể bắt gặp cú pháp lifetime để bạn có thể làm quen với khái niệm này.

### Dangling reference

Mục đích chính của lifetime là ngăn chặn dangling reference (reference treo), thứ mà nếu
được phép tồn tại sẽ khiến một chương trình tham chiếu tới dữ liệu khác với dữ liệu mà
nó định tham chiếu. Hãy xem chương trình trong Listing 10-16, có một scope bên ngoài
và một scope bên trong.

```rust
fn main() {
    let r;

    {
        let x = 5;
        r = &x;
    }

    println!("r: {r}");
}
```

[Listing 10-16](#listing-10-16): Một nỗ lực sử dụng một reference mà giá trị của nó đã ra khỏi scope

Lưu ý: Các ví dụ trong Listing 10-16, 10-17 và 10-23 khai báo biến mà không gán
cho chúng một giá trị khởi tạo, vì vậy tên biến tồn tại trong scope bên ngoài. Thoạt
nhìn, điều này có vẻ mâu thuẫn với việc Rust không có giá trị null. Tuy nhiên, nếu
chúng ta cố dùng một biến trước khi gán giá trị cho nó, chúng ta sẽ nhận được một lỗi
compile time, điều này cho thấy Rust quả thật không cho phép giá trị null.

Scope bên ngoài khai báo một biến tên là `r` không có giá trị khởi tạo, và scope bên
trong khai báo một biến tên là `x` với giá trị khởi tạo là `5`. Bên trong scope bên
trong, chúng ta cố gắng gán giá trị của `r` là một reference tới `x`. Sau đó, scope
bên trong kết thúc, và chúng ta cố gắng in giá trị trong `r`. Đoạn code này sẽ không
compile được, vì giá trị mà `r` đang tham chiếu tới đã ra khỏi scope trước khi chúng
ta cố gắng sử dụng nó. Đây là thông báo lỗi:

```console
$ cargo run
   Compiling chapter10 v0.1.0 (file:///projects/chapter10)
error[E0597]: `x` does not live long enough
 --> src/main.rs:6:13
  |
5 |         let x = 5;
  |             - binding `x` declared here
6 |         r = &x;
  |             ^^ borrowed value does not live long enough
7 |     }
  |     - `x` dropped here while still borrowed
8 |
9 |     println!("r: {r}");
  |                   - borrow later used here

For more information about this error, try `rustc --explain E0597`.
error: could not compile `chapter10` (bin "chapter10") due to 1 previous error
```

Thông báo lỗi nói rằng biến `x` “does not live long enough” (không sống đủ lâu). Lý
do là `x` sẽ ra khỏi scope khi scope bên trong kết thúc ở dòng 7. Nhưng `r` vẫn hợp
lệ trong scope bên ngoài; vì scope của nó lớn hơn, chúng ta nói rằng nó “sống lâu
hơn”. Nếu Rust cho phép đoạn code này chạy, `r` sẽ tham chiếu tới vùng bộ nhớ đã bị
giải phóng khi `x` ra khỏi scope, và bất cứ điều gì chúng ta cố làm với `r` sẽ không
hoạt động đúng. Vậy Rust xác định đoạn code này không hợp lệ bằng cách nào? Nó dùng
một borrow checker.

### Borrow checker

Compiler của Rust có một *borrow checker* so sánh các scope để xác định xem mọi
borrow có hợp lệ hay không. Listing 10-17 cho thấy cùng đoạn code như Listing 10-16
nhưng có thêm chú thích thể hiện lifetime của các biến.

```rust
fn main() {
    let r;                // ---------+-- 'a
                          //          |
    {                     //          |
        let x = 5;        // -+-- 'b  |
        r = &x;           //  |       |
    }                     // -+       |
                          //          |
    println!("r: {r}");   //          |
}                         // ---------+
```

[Listing 10-17](#listing-10-17): Chú thích lifetime của `r` và `x`, lần lượt được đặt tên là `'a` và `'b`

Ở đây, chúng ta đã chú thích lifetime của `r` bằng `'a` và lifetime của `x` bằng
`'b`. Như bạn có thể thấy, khối `'b` bên trong nhỏ hơn nhiều so với khối lifetime
`'a` bên ngoài. Tại compile time, Rust so sánh kích thước của hai lifetime và thấy
rằng `r` có lifetime là `'a` nhưng nó lại tham chiếu tới vùng bộ nhớ có lifetime là
`'b`. Chương trình bị từ chối vì `'b` ngắn hơn `'a`: Đối tượng được tham chiếu không
sống lâu bằng reference.

Listing 10-18 sửa đoạn code để nó không còn dangling reference và compile được mà
không có lỗi nào.

```rust
fn main() {
    let x = 5;            // ----------+-- 'b
                          //           |
    let r = &x;           // --+-- 'a  |
                          //   |       |
    println!("r: {r}");   //   |       |
                          // --+       |
}                         // ----------+
```

[Listing 10-18](#listing-10-18): Một reference hợp lệ vì dữ liệu có lifetime dài hơn reference

Ở đây, `x` có lifetime `'b`, trong trường hợp này lớn hơn `'a`. Điều này có nghĩa là
`r` có thể tham chiếu tới `x` vì Rust biết rằng reference trong `r` sẽ luôn hợp lệ
trong khi `x` còn hợp lệ.

Giờ bạn đã biết lifetime của các reference nằm ở đâu và Rust phân tích lifetime như
thế nào để đảm bảo rằng reference sẽ luôn hợp lệ, hãy cùng khám phá lifetime generic
trong tham số và giá trị trả về của hàm.

### Lifetime generic trong hàm

Chúng ta sẽ viết một hàm trả về string slice dài hơn trong hai string slice. Hàm này
sẽ nhận hai string slice và trả về một string slice duy nhất. Sau khi chúng ta đã
implement hàm `longest`, đoạn code trong Listing 10-19 sẽ in ra
`The longest string is abcd`.

Tên file: src/main.rs

```rust
fn main() {
    let string1 = String::from("abcd");
    let string2 = "xyz";

    let result = longest(string1.as_str(), string2);
    println!("The longest string is {result}");
}
```

[Listing 10-19](#listing-10-19): Một hàm `main` gọi hàm `longest` để tìm string slice dài hơn trong hai string slice

Lưu ý rằng chúng ta muốn hàm nhận string slice, vốn là reference, thay vì string, vì
chúng ta không muốn hàm `longest` lấy ownership của các tham số. Hãy xem lại phần
[“String Slice làm tham số”](ch04-03-slices.md#string-slices-as-parameters) ở Chương 4
để hiểu thêm vì sao các tham số chúng ta dùng trong Listing 10-19 là những tham số mà
chúng ta muốn.

Nếu chúng ta thử implement hàm `longest` như trong Listing 10-20, nó sẽ không compile
được.

Tên file: src/main.rs

```rust
fn longest(x: &str, y: &str) -> &str {
    if x.len() > y.len() { x } else { y }
}
```

[Listing 10-20](#listing-10-20): Một implementation của hàm `longest` trả về string slice dài hơn trong hai string slice nhưng chưa compile được

Thay vào đó, chúng ta nhận được lỗi sau nói về lifetime:

```console
$ cargo run
   Compiling chapter10 v0.1.0 (file:///projects/chapter10)
error[E0106]: missing lifetime specifier
 --> src/main.rs:9:33
  |
9 | fn longest(x: &str, y: &str) -> &str {
  |               ----     ----     ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `x` or `y`
help: consider introducing a named lifetime parameter
  |
9 | fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
  |           ++++     ++          ++          ++

For more information about this error, try `rustc --explain E0106`.
error: could not compile `chapter10` (bin "chapter10") due to 1 previous error
```

Đoạn văn bản trợ giúp cho thấy kiểu trả về cần một tham số lifetime generic vì Rust
không thể biết reference được trả về đang tham chiếu tới `x` hay `y`. Thực ra, chính
chúng ta cũng không biết, vì khối `if` trong thân hàm này trả về một reference tới
`x` còn khối `else` thì trả về một reference tới `y`!

Khi định nghĩa hàm này, chúng ta không biết các giá trị cụ thể sẽ được truyền vào hàm,
nên chúng ta không biết nhánh `if` hay nhánh `else` sẽ được thực thi. Chúng ta cũng
không biết lifetime cụ thể của các reference sẽ được truyền vào, nên không thể nhìn
vào các scope như đã làm ở Listing 10-17 và 10-18 để xác định xem reference mà chúng
ta trả về có luôn hợp lệ hay không. Borrow checker cũng không thể xác định điều này,
vì nó không biết lifetime của `x` và `y` liên hệ thế nào với lifetime của giá trị trả
về. Để sửa lỗi này, chúng ta sẽ thêm các tham số lifetime generic định nghĩa mối quan
hệ giữa các reference để borrow checker có thể thực hiện việc phân tích của nó.

### Cú pháp chú thích lifetime

Chú thích lifetime không thay đổi thời gian sống của bất kỳ reference nào. Thay vào
đó, chúng mô tả mối quan hệ giữa lifetime của nhiều reference với nhau mà không ảnh
hưởng tới các lifetime đó. Giống như hàm có thể nhận bất kỳ type nào khi signature chỉ
định một tham số type generic, hàm có thể nhận các reference với bất kỳ lifetime nào
bằng cách chỉ định một tham số lifetime generic.

Chú thích lifetime có cú pháp hơi khác thường: Tên của tham số lifetime phải bắt đầu
bằng dấu nháy đơn (`'`) và thường viết thường toàn bộ, rất ngắn, giống như generic
type. Hầu hết mọi người dùng tên `'a` cho chú thích lifetime đầu tiên. Chúng ta đặt
chú thích tham số lifetime sau dấu `&` của một reference, dùng một dấu cách để tách
chú thích khỏi type của reference.

Dưới đây là vài ví dụ—một reference tới `i32` không có tham số lifetime, một reference
tới `i32` có tham số lifetime tên là `'a`, và một mutable reference tới `i32` cũng có
lifetime `'a`:

```rust
&i32        // a reference
&'a i32     // a reference with an explicit lifetime
&'a mut i32 // a mutable reference with an explicit lifetime
```

Bản thân một chú thích lifetime đứng riêng lẻ không có nhiều ý nghĩa, vì các chú thích
này nhằm cho Rust biết các tham số lifetime generic của nhiều reference liên hệ với
nhau như thế nào. Hãy xem các chú thích lifetime liên hệ với nhau ra sao trong ngữ
cảnh của hàm `longest`.

### Trong signature của hàm

Để dùng chú thích lifetime trong signature của hàm, chúng ta cần khai báo các tham số
lifetime generic bên trong cặp dấu ngoặc nhọn, nằm giữa tên hàm và danh sách tham số,
giống như cách chúng ta đã làm với tham số type generic.

Chúng ta muốn signature thể hiện ràng buộc sau: Reference được trả về sẽ hợp lệ chừng
nào cả hai tham số đều còn hợp lệ. Đây là mối quan hệ giữa lifetime của các tham số và
giá trị trả về. Chúng ta sẽ đặt tên lifetime là `'a` rồi thêm nó vào từng reference,
như trong Listing 10-21.

Tên file: src/main.rs

```rust
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() { x } else { y }
}
```

[Listing 10-21](#listing-10-21): Định nghĩa hàm `longest` chỉ rõ rằng mọi reference trong signature phải có cùng lifetime `'a`

Đoạn code này sẽ compile được và cho ra kết quả mà chúng ta muốn khi dùng nó với hàm
`main` trong Listing 10-19.

Signature của hàm giờ cho Rust biết rằng với một lifetime `'a` nào đó, hàm nhận hai
tham số, cả hai đều là string slice sống ít nhất lâu bằng lifetime `'a`. Signature
của hàm cũng cho Rust biết rằng string slice được trả về từ hàm sẽ sống ít nhất lâu
bằng lifetime `'a`. Trong thực tế, điều đó có nghĩa là lifetime của reference được trả
về bởi hàm `longest` bằng với lifetime nhỏ hơn trong số lifetime của các giá trị được
tham chiếu bởi các đối số của hàm. Những mối quan hệ này chính là điều chúng ta muốn
Rust sử dụng khi phân tích đoạn code này.

Hãy nhớ rằng, khi chúng ta chỉ định tham số lifetime trong signature của hàm này,
chúng ta không thay đổi lifetime của bất kỳ giá trị nào được truyền vào hay trả về.
Thay vào đó, chúng ta đang chỉ định rằng borrow checker nên từ chối mọi giá trị không
tuân thủ các ràng buộc này. Lưu ý rằng hàm `longest` không cần biết chính xác `x` và
`y` sẽ sống bao lâu, mà chỉ cần biết có một scope nào đó có thể thay thế cho `'a` mà
thỏa mãn signature này.

Khi chú thích lifetime trong hàm, các chú thích nằm trong signature của hàm, không
nằm trong thân hàm. Chú thích lifetime trở thành một phần trong “hợp đồng” của hàm,
giống như các type trong signature. Việc signature của hàm chứa hợp đồng về lifetime
có nghĩa là việc phân tích mà compiler Rust thực hiện có thể đơn giản hơn. Nếu có vấn
đề với cách một hàm được chú thích hoặc cách nó được gọi, lỗi của compiler có thể chỉ
ra phần code của chúng ta và các ràng buộc một cách chính xác hơn. Ngược lại, nếu
compiler Rust tự suy luận nhiều hơn về việc chúng ta muốn các lifetime có mối quan hệ
như thế nào, compiler có thể chỉ chỉ ra được một chỗ sử dụng code của chúng ta cách
nguyên nhân gây ra vấn đề rất nhiều bước.

Khi chúng ta truyền các reference cụ thể vào `longest`, lifetime cụ thể được thay thế
cho `'a` là phần scope của `x` trùng với scope của `y`. Nói cách khác, lifetime
generic `'a` sẽ nhận lifetime cụ thể bằng với lifetime nhỏ hơn trong số lifetime của
`x` và `y`. Vì chúng ta đã chú thích reference được trả về bằng cùng tham số lifetime
`'a`, reference được trả về cũng sẽ hợp lệ trong khoảng thời gian của lifetime nhỏ
hơn giữa `x` và `y`.

Hãy xem các chú thích lifetime giới hạn hàm `longest` như thế nào bằng cách truyền
vào các reference có lifetime cụ thể khác nhau. Listing 10-22 là một ví dụ đơn giản.

Tên file: src/main.rs

```rust
fn main() {
    let string1 = String::from("long string is long");

    {
        let string2 = String::from("xyz");
        let result = longest(string1.as_str(), string2.as_str());
        println!("The longest string is {result}");
    }
}
```

[Listing 10-22](#listing-10-22): Dùng hàm `longest` với các reference tới giá trị `String` có lifetime cụ thể khác nhau

Trong ví dụ này, `string1` hợp lệ cho tới cuối scope bên ngoài, `string2` hợp lệ cho
tới cuối scope bên trong, và `result` tham chiếu tới một thứ hợp lệ cho tới cuối scope
bên trong. Hãy chạy đoạn code này và bạn sẽ thấy borrow checker chấp thuận; nó sẽ
compile và in ra `The longest string is long string is long`.

Tiếp theo, hãy thử một ví dụ cho thấy lifetime của reference trong `result` phải là
lifetime nhỏ hơn của hai đối số. Chúng ta sẽ chuyển khai báo của biến `result` ra
ngoài scope bên trong nhưng giữ việc gán giá trị cho biến `result` bên trong scope
có `string2`. Sau đó, chúng ta sẽ chuyển `println!` dùng `result` ra ngoài scope bên
trong, sau khi scope bên trong đã kết thúc. Đoạn code trong Listing 10-23 sẽ không
compile được.

Tên file: src/main.rs

```rust
fn main() {
    let string1 = String::from("long string is long");
    let result;
    {
        let string2 = String::from("xyz");
        result = longest(string1.as_str(), string2.as_str());
    }
    println!("The longest string is {result}");
}
```

[Listing 10-23](#listing-10-23): Cố gắng dùng `result` sau khi `string2` đã ra khỏi scope

Khi thử compile đoạn code này, chúng ta nhận được lỗi sau:

```console
$ cargo run
   Compiling chapter10 v0.1.0 (file:///projects/chapter10)
error[E0597]: `string2` does not live long enough
 --> src/main.rs:6:44
  |
5 |         let string2 = String::from("xyz");
  |             ------- binding `string2` declared here
6 |         result = longest(string1.as_str(), string2.as_str());
  |                                            ^^^^^^^ borrowed value does not live long enough
7 |     }
  |     - `string2` dropped here while still borrowed
8 |     println!("The longest string is {result}");
  |                                      ------ borrow later used here

For more information about this error, try `rustc --explain E0597`.
error: could not compile `chapter10` (bin "chapter10") due to 1 previous error
```

Lỗi này cho thấy để `result` hợp lệ cho câu lệnh `println!`, `string2` sẽ cần phải
hợp lệ cho tới cuối scope bên ngoài. Rust biết điều này vì chúng ta đã chú thích
lifetime của các tham số hàm và giá trị trả về bằng cùng một tham số lifetime `'a`.

Là con người, chúng ta có thể nhìn vào đoạn code này và thấy rằng `string1` dài hơn
`string2`, và do đó `result` sẽ chứa một reference tới `string1`. Vì `string1` chưa
ra khỏi scope, một reference tới `string1` vẫn sẽ hợp lệ cho câu lệnh `println!`. Tuy
nhiên, compiler không thể thấy được reference là hợp lệ trong trường hợp này. Chúng ta
đã nói với Rust rằng lifetime của reference được trả về bởi hàm `longest` bằng với
lifetime nhỏ hơn trong số lifetime của các reference được truyền vào. Vì vậy, borrow
checker không cho phép đoạn code trong Listing 10-23 vì nó có khả năng chứa một
reference không hợp lệ.

Hãy thử thiết kế thêm các thí nghiệm thay đổi giá trị và lifetime của các reference
được truyền vào hàm `longest` cũng như cách reference được trả về được sử dụng. Hãy
đưa ra giả thuyết về việc liệu các thí nghiệm của bạn có vượt qua borrow checker hay
không trước khi compile; sau đó, kiểm tra xem bạn có đúng không!

### Các mối quan hệ

Cách bạn cần chỉ định tham số lifetime phụ thuộc vào việc hàm của bạn đang làm gì. Ví
dụ, nếu chúng ta thay đổi implementation của hàm `longest` để luôn trả về tham số đầu
tiên thay vì string slice dài nhất, chúng ta sẽ không cần chỉ định lifetime cho tham số
`y`. Đoạn code sau sẽ compile được:

Tên file: src/main.rs

```rust
fn longest<'a>(x: &'a str, y: &str) -> &'a str {
    x
}
```

Chúng ta đã chỉ định một tham số lifetime `'a` cho tham số `x` và kiểu trả về, nhưng
không cho tham số `y`, vì lifetime của `y` không có bất kỳ mối quan hệ nào với lifetime
của `x` hay giá trị trả về.

Khi trả về một reference từ một hàm, tham số lifetime của kiểu trả về cần khớp với tham
số lifetime của một trong các tham số. Nếu reference được trả về *không* tham chiếu tới
một trong các tham số, nó phải tham chiếu tới một giá trị được tạo ra bên trong hàm
này. Tuy nhiên, đây sẽ là một dangling reference vì giá trị đó sẽ ra khỏi scope ở cuối
hàm. Hãy xem thử implementation sau của hàm `longest`, thứ sẽ không compile được:

Tên file: src/main.rs

```rust
fn longest<'a>(x: &str, y: &str) -> &'a str {
    let result = String::from("really long string");
    result.as_str()
}
```

Ở đây, mặc dù chúng ta đã chỉ định một tham số lifetime `'a` cho kiểu trả về,
implementation này sẽ không compile được vì lifetime của giá trị trả về hoàn toàn
không liên quan gì tới lifetime của các tham số. Đây là thông báo lỗi chúng ta nhận
được:

```console
$ cargo run
   Compiling chapter10 v0.1.0 (file:///projects/chapter10)
error[E0515]: cannot return value referencing local variable `result`
  --> src/main.rs:11:5
   |
11 |     result.as_str()
   |     ------^^^^^^^^^
   |     |
   |     returns a value referencing data owned by the current function
   |     `result` is borrowed here

For more information about this error, try `rustc --explain E0515`.
error: could not compile `chapter10` (bin "chapter10") due to 1 previous error
```

Vấn đề là `result` ra khỏi scope và bị dọn dẹp ở cuối hàm `longest`. Chúng ta lại còn
đang cố trả về một reference tới `result` từ hàm. Không có cách nào để chỉ định tham số
lifetime có thể thay đổi được dangling reference này, và Rust sẽ không cho phép chúng ta
tạo ra một dangling reference. Trong trường hợp này, cách sửa tốt nhất là trả về một
kiểu dữ liệu có ownership thay vì một reference, để hàm gọi chịu trách nhiệm dọn dẹp
giá trị đó.

Suy cho cùng, cú pháp lifetime là để kết nối lifetime của các tham số và giá trị trả về
của hàm. Một khi chúng đã được kết nối, Rust có đủ thông tin để cho phép các thao tác
an toàn về bộ nhớ và không cho phép các thao tác sẽ tạo ra dangling pointer hoặc vi
phạm an toàn bộ nhớ theo cách khác.

### Trong định nghĩa struct

Cho đến giờ, các struct chúng ta định nghĩa đều chứa các type có ownership. Chúng ta có
thể định nghĩa struct để chứa reference, nhưng trong trường hợp đó, chúng ta cần thêm
chú thích lifetime cho mọi reference trong định nghĩa của struct. Listing 10-24 có một
struct tên là `ImportantExcerpt` chứa một string slice.

Tên file: src/main.rs

```rust
struct ImportantExcerpt<'a> {
    part: &'a str,
}

fn main() {
    let novel = String::from("Call me Ishmael. Some years ago...");
    let first_sentence = novel.split('.').next().unwrap();
    let i = ImportantExcerpt {
        part: first_sentence,
    };
}
```

[Listing 10-24](#listing-10-24): Một struct chứa một reference, đòi hỏi chú thích lifetime

Struct này có một field duy nhất là `part` chứa một string slice, vốn là một
reference. Giống như với các kiểu dữ liệu generic, chúng ta khai báo tên của tham số
lifetime generic bên trong cặp dấu ngoặc nhọn sau tên của struct để có thể dùng tham
số lifetime đó trong thân định nghĩa struct. Chú thích này có nghĩa là một instance
của `ImportantExcerpt` không thể sống lâu hơn reference mà nó giữ trong field `part`.

Hàm `main` ở đây tạo một instance của struct `ImportantExcerpt` giữ một reference tới
câu đầu tiên của `String` thuộc sở hữu của biến `novel`. Dữ liệu trong `novel` tồn tại
trước khi instance `ImportantExcerpt` được tạo ra. Ngoài ra, `novel` không ra khỏi
scope cho tới sau khi `ImportantExcerpt` ra khỏi scope, nên reference trong instance
`ImportantExcerpt` là hợp lệ.

### Lifetime elision

Bạn đã học được rằng mọi reference đều có lifetime và rằng bạn cần chỉ định tham số
lifetime cho các hàm hoặc struct sử dụng reference. Tuy nhiên, chúng ta đã có một hàm
trong Listing 4-9, được trình bày lại trong Listing 10-25, compile được mà không cần
chú thích lifetime.

Tên file: src/lib.rs

```rust
fn first_word(s: &str) -> &str {
    let bytes = s.as_bytes();

    for (i, &item) in bytes.iter().enumerate() {
        if item == b' ' {
            return &s[0..i];
        }
    }

    &s[..]
}
```

[Listing 10-25](#listing-10-25): Một hàm chúng ta đã định nghĩa trong Listing 4-9 compile được mà không cần chú thích lifetime, mặc dù tham số và kiểu trả về đều là reference

Lý do hàm này compile được mà không cần chú thích lifetime mang tính lịch sử: Trong các
phiên bản đầu (trước 1.0) của Rust, đoạn code này sẽ không compile được, vì mọi
reference đều cần một lifetime tường minh. Vào thời điểm đó, signature của hàm sẽ được
viết như sau:

```rust
fn first_word<'a>(s: &'a str) -> &'a str {
```

Sau khi viết rất nhiều code Rust, đội ngũ Rust nhận thấy rằng các lập trình viên Rust
cứ nhập đi nhập lại cùng những chú thích lifetime trong một số tình huống nhất định.
Những tình huống này có thể dự đoán được và tuân theo một vài pattern mang tính xác
định. Các nhà phát triển đã lập trình những pattern này vào code của compiler để
borrow checker có thể suy luận lifetime trong những tình huống này và không cần chú
thích tường minh.

Đoạn lịch sử này của Rust có liên quan vì có khả năng sẽ có thêm nhiều pattern xác
định xuất hiện và được thêm vào compiler. Trong tương lai, số chú thích lifetime cần
thiết có thể còn ít hơn nữa.

Các pattern được lập trình vào việc phân tích reference của Rust được gọi là *quy tắc
lifetime elision* (lifetime elision rules — quy tắc lược bỏ lifetime). Đây không phải
là các quy tắc mà lập trình viên phải tuân theo; chúng là một tập hợp các trường hợp
cụ thể mà compiler sẽ xem xét, và nếu code của bạn khớp với những trường hợp này, bạn
không cần viết lifetime một cách tường minh.

Các quy tắc elision không cung cấp khả năng suy luận đầy đủ. Nếu sau khi Rust áp dụng
các quy tắc mà vẫn còn sự mơ hồ về việc các reference có lifetime gì, compiler sẽ không
đoán lifetime của các reference còn lại nên là gì. Thay vì đoán, compiler sẽ đưa ra
cho bạn một lỗi mà bạn có thể giải quyết bằng cách thêm chú thích lifetime.

Lifetime trên tham số của hàm hoặc method được gọi là *input lifetime* (lifetime đầu
vào), còn lifetime trên giá trị trả về được gọi là *output lifetime* (lifetime đầu ra).

Compiler dùng ba quy tắc để xác định lifetime của các reference khi không có chú thích
tường minh. Quy tắc thứ nhất áp dụng cho input lifetime, còn quy tắc thứ hai và thứ ba
áp dụng cho output lifetime. Nếu compiler đi hết ba quy tắc mà vẫn còn reference mà nó
không xác định được lifetime, compiler sẽ dừng lại với một lỗi. Các quy tắc này áp
dụng cho định nghĩa `fn` cũng như các khối `impl`.

Quy tắc thứ nhất là compiler gán một tham số lifetime cho mỗi tham số là reference.
Nói cách khác, một hàm có một tham số sẽ nhận một tham số lifetime:
`fn foo<'a>(x: &'a i32)`; một hàm có hai tham số sẽ nhận hai tham số lifetime riêng
biệt: `fn foo<'a, 'b>(x: &'a i32, y: &'b i32)`; và cứ thế tiếp tục.

Quy tắc thứ hai là, nếu có đúng một tham số input lifetime, lifetime đó được gán cho
mọi tham số output lifetime: `fn foo<'a>(x: &'a i32) -> &'a i32`.

Quy tắc thứ ba là, nếu có nhiều tham số input lifetime, nhưng một trong số đó là
`&self` hoặc `&mut self` vì đây là một method, thì lifetime của `self` được gán cho
mọi tham số output lifetime. Quy tắc thứ ba này giúp method dễ đọc và dễ viết hơn
nhiều vì cần ít ký hiệu hơn.

Hãy giả vờ chúng ta là compiler. Chúng ta sẽ áp dụng các quy tắc này để xác định
lifetime của các reference trong signature của hàm `first_word` trong Listing 10-25.
Signature bắt đầu mà không có lifetime nào gắn với các reference:

```rust
fn first_word(s: &str) -> &str {
```

Sau đó, compiler áp dụng quy tắc thứ nhất, quy định rằng mỗi tham số nhận lifetime
riêng của nó. Chúng ta sẽ gọi nó là `'a` như thường lệ, nên giờ signature trở thành:

```rust
fn first_word<'a>(s: &'a str) -> &str {
```

Quy tắc thứ hai được áp dụng vì có đúng một input lifetime. Quy tắc thứ hai quy định
rằng lifetime của tham số đầu vào duy nhất được gán cho output lifetime, nên giờ
signature trở thành:

```rust
fn first_word<'a>(s: &'a str) -> &'a str {
```

Giờ thì mọi reference trong signature của hàm này đều đã có lifetime, và compiler có
thể tiếp tục phân tích mà không cần lập trình viên chú thích lifetime trong signature
của hàm này.

Hãy xem một ví dụ khác, lần này dùng hàm `longest` vốn không có tham số lifetime nào
khi chúng ta bắt đầu làm việc với nó trong Listing 10-20:

```rust
fn longest(x: &str, y: &str) -> &str {
```

Hãy áp dụng quy tắc thứ nhất: Mỗi tham số nhận lifetime riêng của nó. Lần này chúng ta
có hai tham số thay vì một, nên chúng ta có hai lifetime:

```rust
fn longest<'a, 'b>(x: &'a str, y: &'b str) -> &str {
```

Bạn có thể thấy rằng quy tắc thứ hai không áp dụng được, vì có nhiều hơn một input
lifetime. Quy tắc thứ ba cũng không áp dụng được, vì `longest` là một hàm chứ không
phải method, nên không có tham số nào là `self`. Sau khi đi qua cả ba quy tắc, chúng ta
vẫn chưa xác định được lifetime của kiểu trả về là gì. Đây là lý do chúng ta gặp lỗi
khi cố compile đoạn code trong Listing 10-20: Compiler đã đi qua các quy tắc lifetime
elision nhưng vẫn không xác định được tất cả lifetime của các reference trong signature.

Vì quy tắc thứ ba thực sự chỉ áp dụng trong signature của method, tiếp theo chúng ta sẽ
xem xét lifetime trong ngữ cảnh đó để thấy vì sao quy tắc thứ ba giúp chúng ta không
phải chú thích lifetime trong signature của method thường xuyên.

### Trong định nghĩa method

Khi implement method trên một struct có lifetime, chúng ta dùng cùng cú pháp như với
tham số type generic, như trong Listing 10-11. Việc chúng ta khai báo và sử dụng tham
số lifetime ở đâu phụ thuộc vào việc chúng liên quan tới các field của struct hay tới
tham số và giá trị trả về của method.

Tên lifetime cho các field của struct luôn cần được khai báo sau từ khóa `impl` và sau
đó được dùng sau tên của struct, vì những lifetime đó là một phần của type của struct.

Trong signature của method bên trong khối `impl`, reference có thể gắn với lifetime
của các reference trong field của struct, hoặc có thể độc lập. Ngoài ra, các quy tắc
lifetime elision thường khiến việc chú thích lifetime trong signature của method trở
nên không cần thiết. Hãy xem vài ví dụ dùng struct tên là `ImportantExcerpt` mà chúng
ta đã định nghĩa trong Listing 10-24.

Đầu tiên, chúng ta sẽ dùng một method tên là `level` có tham số duy nhất là một
reference tới `self` và giá trị trả về là một `i32`, vốn không phải là reference tới
bất cứ thứ gì:

```rust
impl<'a> ImportantExcerpt<'a> {
    fn level(&self) -> i32 {
        3
    }
}
```

Việc khai báo tham số lifetime sau `impl` và sử dụng nó sau tên type là bắt buộc,
nhưng nhờ quy tắc elision thứ nhất, chúng ta không bắt buộc phải chú thích lifetime
của reference tới `self`.

Đây là một ví dụ mà quy tắc lifetime elision thứ ba được áp dụng:

```rust
impl<'a> ImportantExcerpt<'a> {
    fn announce_and_return_part(&self, announcement: &str) -> &str {
        println!("Attention please: {announcement}");
        self.part
    }
}
```

Có hai input lifetime, nên Rust áp dụng quy tắc lifetime elision thứ nhất và cho cả
`&self` lẫn `announcement` lifetime riêng của chúng. Sau đó, vì một trong các tham số
là `&self`, kiểu trả về nhận lifetime của `&self`, và mọi lifetime đều đã được xác
định.

### Static lifetime

Một lifetime đặc biệt mà chúng ta cần bàn tới là `'static`, biểu thị rằng reference
bị ảnh hưởng *có thể* sống trong suốt toàn bộ thời gian chạy của chương trình. Mọi
string literal đều có lifetime `'static`, mà chúng ta có thể chú thích như sau:

```rust
let s: &'static str = "I have a static lifetime.";
```

Nội dung của chuỗi này được lưu trực tiếp trong file binary của chương trình, thứ luôn
luôn sẵn có. Do đó, lifetime của mọi string literal là `'static`.

Bạn có thể thấy các gợi ý trong thông báo lỗi khuyên dùng lifetime `'static`. Nhưng
trước khi chỉ định `'static` làm lifetime cho một reference, hãy suy nghĩ xem reference
mà bạn có thực sự sống trong toàn bộ thời gian sống của chương trình hay không, và bạn
có muốn như vậy không. Phần lớn thời gian, một thông báo lỗi gợi ý lifetime `'static`
xuất phát từ việc cố tạo ra một dangling reference hoặc sự không khớp giữa các lifetime
hiện có. Trong những trường hợp như vậy, giải pháp là sửa những vấn đề đó, chứ không
phải chỉ định lifetime `'static`.

## Tham số type generic, trait bound và lifetime

Hãy cùng xem qua cú pháp chỉ định tham số type generic, trait bound và lifetime, tất cả
trong cùng một hàm!

```rust
use std::fmt::Display;

fn longest_with_an_announcement<'a, T>(
    x: &'a str,
    y: &'a str,
    ann: T,
) -> &'a str
where
    T: Display,
{
    println!("Announcement! {ann}");
    if x.len() > y.len() { x } else { y }
}
```

Đây là hàm `longest` từ Listing 10-21, trả về string slice dài hơn trong hai string
slice. Nhưng giờ nó có thêm một tham số tên là `ann` có generic type `T`, có thể được
điền bằng bất kỳ type nào implement trait `Display` như được chỉ định trong mệnh đề
`where`. Tham số bổ sung này sẽ được in ra bằng `{}`, đó là lý do trait bound `Display`
là cần thiết. Vì lifetime là một loại generic, khai báo của tham số lifetime `'a` và
tham số type generic `T` nằm trong cùng một danh sách bên trong cặp dấu ngoặc nhọn sau
tên hàm.

## Tóm tắt

Chúng ta đã đề cập rất nhiều thứ trong chương này! Giờ bạn đã biết về tham số type
generic, trait và trait bound, cũng như tham số lifetime generic, bạn đã sẵn sàng viết
code không lặp lại mà hoạt động được trong nhiều tình huống khác nhau. Tham số type
generic cho phép bạn áp dụng code cho các type khác nhau. Trait và trait bound đảm bảo
rằng dù type là generic, chúng vẫn có hành vi mà code cần. Bạn đã học cách dùng chú
thích lifetime để đảm bảo rằng code linh hoạt này sẽ không có dangling reference nào.
Và toàn bộ việc phân tích này diễn ra tại compile time, nên không ảnh hưởng tới hiệu
năng lúc runtime!

Dù tin hay không, vẫn còn nhiều điều nữa để học về các chủ đề chúng ta đã bàn trong
chương này: Chương 18 bàn về trait object, một cách khác để sử dụng trait. Cũng có
những tình huống phức tạp hơn liên quan đến chú thích lifetime mà bạn chỉ cần tới
trong những trường hợp rất nâng cao; với những trường hợp đó, bạn nên đọc
[Rust Reference](https://doc.rust-lang.org/stable/reference/trait-bounds.html). Nhưng tiếp theo, bạn sẽ học cách viết
test trong Rust để có thể đảm bảo code của mình hoạt động đúng như mong đợi.
