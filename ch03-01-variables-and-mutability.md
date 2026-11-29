<!-- source: https://doc.rust-lang.org/stable/book/ch03-01-variables-and-mutability.html -->

## Biến và tính khả biến (Mutability)

Như đã đề cập trong phần [“Lưu trữ giá trị bằng
biến”](ch02-00-guessing-game-tutorial.md#storing-values-with-variables), theo mặc định,
biến là immutable (bất biến). Đây là một trong nhiều cách Rust khuyến khích bạn viết
code theo hướng tận dụng được sự an toàn và khả năng lập trình đồng thời dễ dàng mà
Rust mang lại. Tuy nhiên, bạn vẫn có lựa chọn làm cho biến của mình trở thành mutable (khả biến).
Hãy cùng khám phá cách thức và lý do Rust khuyến khích bạn ưu tiên tính bất biến, và lý do
đôi khi bạn có thể muốn không dùng nó.

Khi một biến là immutable, một khi giá trị đã được gắn (bind) với một cái tên, bạn không thể thay đổi
giá trị đó. Để minh hoạ điều này, hãy tạo một dự án mới tên là *variables* trong
thư mục *projects* của bạn bằng cách dùng `cargo new variables`.

Sau đó, trong thư mục *variables* mới, mở *src/main.rs* và thay thế
code của nó bằng đoạn code sau, đoạn code này hiện tại chưa compile được:

Tên file: src/main.rs

```rust
fn main() {
    let x = 5;
    println!("The value of x is: {x}");
    x = 6;
    println!("The value of x is: {x}");
}
```

Lưu lại và chạy chương trình bằng `cargo run`. Bạn sẽ nhận được một thông báo lỗi
liên quan đến lỗi bất biến, như trong output sau:

```console
$ cargo run
   Compiling variables v0.1.0 (file:///projects/variables)
error[E0384]: cannot assign twice to immutable variable `x`
 --> src/main.rs:4:5
  |
2 |     let x = 5;
  |         - first assignment to `x`
3 |     println!("The value of x is: {x}");
4 |     x = 6;
  |     ^^^^^ cannot assign twice to immutable variable
  |
help: consider making this binding mutable
  |
2 |     let mut x = 5;
  |         +++

For more information about this error, try `rustc --explain E0384`.
error: could not compile `variables` (bin "variables") due to 1 previous error
```

Ví dụ này cho thấy compiler giúp bạn tìm ra lỗi trong chương trình như thế nào.
Lỗi compiler có thể gây bực bội, nhưng thực ra chúng chỉ có nghĩa là chương trình của bạn
chưa thực hiện điều bạn muốn một cách an toàn mà thôi; chúng *không* có nghĩa là bạn
không phải là một lập trình viên giỏi! Những Rustacean giàu kinh nghiệm vẫn gặp lỗi compiler.

Bạn nhận được thông báo lỗi `` cannot assign twice to immutable variable `x` `` vì bạn đã cố gán một giá trị thứ hai cho biến immutable `x`.

Việc chúng ta nhận được lỗi ở compile time khi cố thay đổi một
giá trị đã được chỉ định là immutable là rất quan trọng, vì chính tình huống này có thể dẫn đến
bug. Nếu một phần code của chúng ta hoạt động dựa trên giả định rằng một giá trị sẽ
không bao giờ thay đổi và một phần khác của code lại thay đổi giá trị đó, rất có thể
phần code đầu tiên sẽ không làm đúng những gì nó được thiết kế để làm. Nguyên nhân
của loại bug này có thể khó truy ra sau khi sự việc đã xảy ra, đặc biệt là
khi đoạn code thứ hai chỉ thay đổi giá trị *thỉnh thoảng*. Compiler Rust
đảm bảo rằng khi bạn tuyên bố một giá trị sẽ không thay đổi, nó thực sự sẽ
không thay đổi, nên bạn không phải tự mình theo dõi điều đó. Nhờ vậy code của bạn
dễ suy luận hơn.

Nhưng tính khả biến có thể rất hữu ích và có thể giúp việc viết code thuận tiện hơn.
Mặc dù biến là immutable theo mặc định, bạn có thể làm cho chúng mutable bằng cách
thêm `mut` vào trước tên biến như bạn đã làm trong [Chương
2](ch02-00-guessing-game-tutorial.md#storing-values-with-variables). Việc thêm `mut` cũng truyền đạt
ý định tới những người đọc code sau này, bằng cách chỉ ra rằng các phần khác của code
sẽ thay đổi giá trị của biến này.

Ví dụ, hãy thay đổi *src/main.rs* thành như sau:

Tên file: src/main.rs

```rust
fn main() {
    let mut x = 5;
    println!("The value of x is: {x}");
    x = 6;
    println!("The value of x is: {x}");
}
```

Khi chạy chương trình bây giờ, chúng ta nhận được kết quả này:

```console
$ cargo run
   Compiling variables v0.1.0 (file:///projects/variables)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.30s
     Running `target/debug/variables`
The value of x is: 5
The value of x is: 6
```

Chúng ta được phép thay đổi giá trị gắn với `x` từ `5` thành `6` khi dùng
`mut`. Suy cho cùng, việc quyết định có dùng tính khả biến hay không là tuỳ bạn và
phụ thuộc vào điều bạn cho là rõ ràng nhất trong tình huống cụ thể đó.

### Khai báo hằng số (Constants)

Giống như biến immutable, *hằng số* (constant) là những giá trị được gắn với một cái tên và
không được phép thay đổi, nhưng có một vài khác biệt giữa hằng số
và biến.

Thứ nhất, bạn không được phép dùng `mut` với hằng số. Hằng số không chỉ
immutable theo mặc định—chúng luôn luôn immutable. Bạn khai báo hằng số bằng từ khóa
`const` thay vì từ khóa `let`, và type của giá trị *bắt buộc*
phải được chú thích (annotate). Chúng ta sẽ đề cập đến type và type annotation trong phần tiếp theo,
[“Kiểu dữ liệu”](ch03-02-data-types.md#data-types), nên đừng lo lắng về các chi tiết
lúc này. Bạn chỉ cần biết rằng bạn luôn phải chú thích type.

Hằng số có thể được khai báo trong bất kỳ scope nào, kể cả global scope, điều này khiến
chúng hữu ích cho những giá trị mà nhiều phần của code cần biết đến.

Khác biệt cuối cùng là hằng số chỉ có thể được gán bằng một biểu thức hằng,
chứ không phải kết quả của một giá trị chỉ có thể được tính toán ở runtime.

Đây là một ví dụ về khai báo hằng số:

```rust
const THREE_HOURS_IN_SECONDS: u32 = 60 * 60 * 3;
```

Tên của hằng số là `THREE_HOURS_IN_SECONDS`, và giá trị của nó được gán bằng
kết quả của phép nhân 60 (số giây trong một phút) với 60 (số
phút trong một giờ) với 3 (số giờ mà chúng ta muốn đếm trong chương
trình này). Quy ước đặt tên hằng số của Rust là viết hoa toàn bộ với
dấu gạch dưới giữa các từ. Compiler có thể tính toán một tập hợp giới hạn các
phép toán ở compile time, điều này cho phép chúng ta chọn viết giá trị này theo
cách dễ hiểu và dễ kiểm chứng hơn, thay vì gán hằng số này
bằng giá trị 10,800. Xem [phần về constant
evaluation trong Rust Reference](https://doc.rust-lang.org/stable/reference/const_eval.html) để biết thêm thông tin về những phép toán có thể dùng
khi khai báo hằng số.

Hằng số có hiệu lực trong suốt thời gian chương trình chạy, bên trong scope mà
chúng được khai báo. Đặc tính này khiến hằng số hữu ích cho các giá trị trong
miền ứng dụng (application domain) mà nhiều phần của chương trình có thể cần biết
đến, chẳng hạn như số điểm tối đa mà bất kỳ người chơi nào của một trò chơi được phép
đạt được, hay tốc độ ánh sáng.

Việc đặt tên cho các giá trị hardcode được dùng xuyên suốt chương trình dưới dạng hằng số rất hữu ích trong
việc truyền đạt ý nghĩa của giá trị đó tới những người bảo trì code sau này. Nó cũng
giúp chỉ có duy nhất một chỗ trong code mà bạn cần thay đổi nếu
giá trị hardcode cần được cập nhật trong tương lai.

### Shadowing

Như bạn đã thấy trong hướng dẫn trò chơi đoán số ở [Chương
2](ch02-00-guessing-game-tutorial.md#comparing-the-guess-to-the-secret-number), bạn có thể khai báo một
biến mới có cùng tên với một biến trước đó. Các Rustacean nói rằng
biến đầu tiên bị *shadow* (che khuất) bởi biến thứ hai, nghĩa là biến
thứ hai là thứ mà compiler sẽ nhìn thấy khi bạn dùng tên của biến đó.
Thực tế, biến thứ hai che lấp biến thứ nhất, nhận về mình mọi lần sử dụng
tên biến đó cho đến khi chính nó bị shadow hoặc scope kết thúc.
Chúng ta có thể shadow một biến bằng cách dùng cùng tên biến đó và lặp lại
việc dùng từ khóa `let` như sau:

Tên file: src/main.rs

```rust
fn main() {
    let x = 5;

    let x = x + 1;

    {
        let x = x * 2;
        println!("The value of x in the inner scope is: {x}");
    }

    println!("The value of x is: {x}");
}
```

Chương trình này đầu tiên gắn `x` với giá trị `5`. Sau đó, nó tạo một biến mới
`x` bằng cách lặp lại `let x =`, lấy giá trị ban đầu và cộng thêm `1` để
giá trị của `x` là `6`. Rồi, trong một scope lồng bên trong được tạo bởi cặp
dấu ngoặc nhọn, câu lệnh `let` thứ ba cũng shadow `x` và tạo một
biến mới, nhân giá trị trước đó với `2` để cho `x` giá trị `12`.
Khi scope đó kết thúc, việc shadowing bên trong cũng kết thúc và `x` trở lại là `6`.
Khi chạy chương trình này, nó sẽ xuất ra kết quả sau:

```console
$ cargo run
   Compiling variables v0.1.0 (file:///projects/variables)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.31s
     Running `target/debug/variables`
The value of x in the inner scope is: 12
The value of x is: 6
```

Shadowing khác với việc đánh dấu một biến là `mut` vì chúng ta sẽ gặp
lỗi compile time nếu vô tình cố gán lại giá trị cho biến này mà không
dùng từ khóa `let`. Bằng cách dùng `let`, chúng ta có thể thực hiện một vài phép biến đổi
trên một giá trị nhưng vẫn giữ biến là immutable sau khi các phép biến đổi đó đã
hoàn tất.

Khác biệt còn lại giữa `mut` và shadowing là vì về bản chất chúng ta
đang tạo ra một biến mới khi dùng lại từ khóa `let`, chúng ta có thể
thay đổi type của giá trị nhưng vẫn dùng lại cùng một tên. Ví dụ, giả sử chương trình
của chúng ta yêu cầu người dùng cho biết họ muốn bao nhiêu khoảng trắng giữa một đoạn văn bản bằng cách
nhập các ký tự khoảng trắng, và sau đó chúng ta muốn lưu input đó dưới dạng một số:

```rust
    let spaces = "   ";
    let spaces = spaces.len();
```

Biến `spaces` đầu tiên có type là string, và biến `spaces` thứ hai
có type là số. Nhờ vậy shadowing giúp chúng ta không phải nghĩ ra
những cái tên khác nhau, chẳng hạn như `spaces_str` và `spaces_num`; thay vào đó, chúng ta có thể dùng lại
cái tên đơn giản hơn là `spaces`. Tuy nhiên, nếu chúng ta cố dùng `mut` cho việc này, như minh hoạ
ở đây, chúng ta sẽ gặp lỗi compile time:

```rust
    let mut spaces = "   ";
    spaces = spaces.len();
```

Lỗi cho biết chúng ta không được phép thay đổi type của một biến:

```console
$ cargo run
   Compiling variables v0.1.0 (file:///projects/variables)
error[E0308]: mismatched types
 --> src/main.rs:3:14
  |
2 |     let mut spaces = "   ";
  |                      ----- expected due to this value
3 |     spaces = spaces.len();
  |              ^^^^^^^^^^^^ expected `&str`, found `usize`

For more information about this error, try `rustc --explain E0308`.
error: could not compile `variables` (bin "variables") due to 1 previous error
```

Giờ chúng ta đã khám phá cách biến hoạt động, hãy cùng xem thêm các kiểu dữ liệu mà chúng
có thể có.
