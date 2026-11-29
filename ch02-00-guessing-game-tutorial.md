<!-- source: https://doc.rust-lang.org/stable/book/ch02-00-guessing-game-tutorial.html -->

# Lập trình trò chơi đoán số

Hãy cùng nhảy vào Rust bằng cách thực hiện một dự án thực hành cùng nhau! Chương
này giới thiệu với bạn một vài khái niệm phổ biến của Rust bằng cách chỉ cho bạn cách dùng
chúng trong một chương trình thực tế. Bạn sẽ học về `let`, `match`, method, associated
function, các crate bên ngoài, và nhiều hơn nữa! Trong các chương tiếp theo, chúng ta sẽ khám phá
những ý tưởng này chi tiết hơn. Trong chương này, bạn chỉ cần thực hành những
điều cơ bản.

Chúng ta sẽ implement một bài toán lập trình kinh điển dành cho người mới bắt đầu: trò chơi đoán số. Đây là
cách nó hoạt động: Chương trình sẽ sinh ra một số nguyên ngẫu nhiên trong khoảng từ 1 đến 100. Sau đó nó
sẽ nhắc người chơi nhập một số đoán. Sau khi một số đoán được nhập vào,
chương trình sẽ cho biết số đoán đó quá thấp hay quá cao. Nếu số đoán
đúng, trò chơi sẽ in ra một thông báo chúc mừng và thoát.

## Thiết lập một dự án mới

Để thiết lập một dự án mới, hãy vào thư mục *projects* mà bạn đã tạo ở
Chương 1 và tạo một dự án mới bằng Cargo, như sau:

```console
$ cargo new guessing_game
$ cd guessing_game
```

Lệnh đầu tiên, `cargo new`, nhận tên của dự án (`guessing_game`)
làm đối số đầu tiên. Lệnh thứ hai chuyển vào thư mục của dự án
mới.

Hãy xem file *Cargo.toml* được tạo ra:

Tên file: Cargo.toml

```toml
[package]
name = "guessing_game"
version = "0.1.0"
edition = "2024"

[dependencies]
```

Như bạn đã thấy ở Chương 1, `cargo new` tạo ra một chương trình “Hello, world!” cho
bạn. Hãy xem file *src/main.rs*:

Tên file: src/main.rs

```rust
fn main() {
    println!("Hello, world!");
}
```

Bây giờ hãy compile chương trình “Hello, world!” này và chạy nó trong cùng một bước
bằng lệnh `cargo run`:

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.08s
     Running `target/debug/guessing_game`
Hello, world!
```

Lệnh `run` rất hữu dụng khi bạn cần lặp đi lặp lại nhanh trên một dự án,
như chúng ta sẽ làm trong trò chơi này, nhanh chóng kiểm thử từng lần lặp trước khi chuyển sang
lần tiếp theo.

Mở lại file *src/main.rs*. Bạn sẽ viết toàn bộ code trong file này.

## Xử lý một lần đoán

Phần đầu tiên của chương trình trò chơi đoán số sẽ yêu cầu người dùng nhập dữ liệu, xử lý
dữ liệu đó, và kiểm tra rằng dữ liệu nhập vào có dạng như mong đợi. Để bắt đầu, chúng ta sẽ
cho phép người chơi nhập một số đoán. Nhập code trong Listing 2-1 vào
*src/main.rs*.

Tên file: src/main.rs

```rust
use std::io;

fn main() {
    println!("Guess the number!");

    println!("Please input your guess.");

    let mut guess = String::new();

    io::stdin()
        .read_line(&mut guess)
        .expect("Failed to read line");

    println!("You guessed: {guess}");
}
```

[Listing 2-1](#listing-2-1): Code nhận một số đoán từ người dùng và in nó ra

Đoạn code này chứa rất nhiều thông tin, vì vậy hãy cùng đi qua từng dòng một. Để
nhận dữ liệu nhập từ người dùng rồi in kết quả ra dưới dạng output, chúng ta cần đưa
thư viện input/output `io` vào scope. Thư viện `io` đến từ thư viện
chuẩn, được biết đến với tên `std`:

```rust
use std::io;
```

Theo mặc định, Rust có một tập hợp các item được định nghĩa trong thư viện chuẩn mà nó
đưa vào scope của mọi chương trình. Tập hợp này được gọi là *prelude*, và
bạn có thể xem mọi thứ trong đó [trong tài liệu của thư viện chuẩn](https://doc.rust-lang.org/stable/std/prelude/index.html).

Nếu một type bạn muốn dùng không có trong prelude, bạn phải đưa type đó
vào scope một cách tường minh bằng câu lệnh `use`. Việc dùng thư viện `std::io`
cung cấp cho bạn một số tính năng hữu ích, bao gồm khả năng nhận
dữ liệu nhập từ người dùng.

Như bạn đã thấy ở Chương 1, hàm `main` là điểm khởi đầu (entry point) của
chương trình:

```rust
fn main() {
```

Cú pháp `fn` khai báo một hàm mới; cặp ngoặc tròn, `()`, cho biết
không có tham số nào; và dấu ngoặc nhọn, `{`, bắt đầu thân hàm.

Như bạn cũng đã học ở Chương 1, `println!` là một macro in một chuỗi ra
màn hình:

```rust
    println!("Guess the number!");

    println!("Please input your guess.");
```

Đoạn code này in ra một lời nhắc cho biết trò chơi là gì và yêu cầu người dùng
nhập dữ liệu.

### Lưu trữ giá trị bằng biến

Tiếp theo, chúng ta sẽ tạo một *biến* để lưu dữ liệu người dùng nhập vào, như sau:

```rust
    let mut guess = String::new();
```

Giờ thì chương trình bắt đầu thú vị rồi đây! Có rất nhiều điều diễn ra trong dòng
nhỏ bé này. Chúng ta dùng câu lệnh `let` để tạo biến. Đây là một ví dụ khác:

```rust
let apples = 5;
```

Dòng này tạo một biến mới tên là `apples` và gắn (bind) nó với giá trị `5`.
Trong Rust, biến là immutable (bất biến) theo mặc định, nghĩa là một khi chúng ta gán cho biến
một giá trị, giá trị đó sẽ không thay đổi. Chúng ta sẽ thảo luận chi tiết về khái niệm này trong
phần [“Biến và tính khả biến”](ch03-01-variables-and-mutability.md#variables-and-mutability)
ở Chương 3. Để làm cho một biến trở thành mutable (khả biến), chúng ta thêm `mut` trước
tên biến:

```rust
let apples = 5; // immutable
let mut bananas = 5; // mutable
```

Lưu ý: Cú pháp `//` bắt đầu một comment kéo dài cho đến cuối
dòng. Rust bỏ qua mọi thứ trong comment. Chúng ta sẽ thảo luận về comment chi tiết
hơn trong [Chương 3](ch03-04-comments.md).

Quay trở lại chương trình trò chơi đoán số, giờ bạn đã biết rằng `let mut guess` sẽ
tạo ra một biến mutable tên là `guess`. Dấu bằng (`=`) cho Rust biết chúng ta
muốn gắn một thứ gì đó với biến ngay bây giờ. Ở bên phải dấu bằng là
giá trị mà `guess` được gắn với, đó là kết quả của việc gọi
`String::new`, một hàm trả về một instance mới của `String`.
[`String`](https://doc.rust-lang.org/stable/std/string/struct.String.html) là một type chuỗi do thư viện chuẩn
cung cấp, là một đoạn văn bản có thể mở rộng, được mã hoá UTF-8.

Cú pháp `::` trong dòng `::new` cho biết `new` là một associated
function của type `String`. Một *associated function* là một hàm được
implement trên một type, trong trường hợp này là `String`. Hàm `new` này tạo ra một
chuỗi mới, rỗng. Bạn sẽ thấy hàm `new` trên nhiều type vì đó là
một cái tên phổ biến cho hàm tạo ra một giá trị mới thuộc một loại nào đó.

Tóm lại, dòng `let mut guess = String::new();` đã tạo ra một biến
mutable hiện đang được gắn với một instance mới, rỗng của `String`. Phù!

### Nhận dữ liệu nhập từ người dùng

Hãy nhớ lại rằng chúng ta đã đưa chức năng input/output từ thư viện
chuẩn vào bằng `use std::io;` ở dòng đầu tiên của chương trình. Bây giờ chúng ta sẽ gọi
hàm `stdin` từ module `io`, hàm này sẽ cho phép chúng ta xử lý dữ liệu
người dùng nhập vào:

```rust
    io::stdin()
        .read_line(&mut guess)
```

Nếu chúng ta không import module `io` bằng `use std::io;` ở đầu
chương trình, chúng ta vẫn có thể dùng hàm này bằng cách viết lời gọi hàm là
`std::io::stdin`. Hàm `stdin` trả về một instance của
[`std::io::Stdin`](https://doc.rust-lang.org/stable/std/io/struct.Stdin.html), là một type đại diện cho một
handle tới standard input (đầu vào chuẩn) của terminal.

Tiếp theo, dòng `.read_line(&mut guess)` gọi method [`read_line`](https://doc.rust-lang.org/stable/std/io/struct.Stdin.html#method.read_line) trên handle đầu vào chuẩn để nhận dữ liệu từ người dùng.
Chúng ta cũng truyền `&mut guess` làm đối số cho `read_line` để cho nó biết
chuỗi nào sẽ dùng để lưu dữ liệu người dùng nhập vào. Toàn bộ công việc của `read_line` là lấy
bất cứ thứ gì người dùng gõ vào standard input và nối nó vào một chuỗi
(mà không ghi đè nội dung của chuỗi đó), vì vậy chúng ta truyền chuỗi đó làm một
đối số. Đối số chuỗi cần phải là mutable để method có thể thay đổi
nội dung của chuỗi.

Dấu `&` cho biết đối số này là một *reference*, thứ cho bạn một cách để
nhiều phần trong code của bạn truy cập cùng một mẩu dữ liệu mà không cần
sao chép dữ liệu đó vào bộ nhớ nhiều lần. Reference là một tính năng phức tạp,
và một trong những lợi thế lớn của Rust là việc dùng reference an toàn và dễ dàng
đến thế nào. Bạn không cần biết nhiều về những chi tiết đó để hoàn thành chương
trình này. Hiện tại, tất cả những gì bạn cần biết là, giống như biến, reference là
immutable theo mặc định. Do đó, bạn cần viết `&mut guess` thay vì
`&guess` để làm cho nó mutable. (Chương 4 sẽ giải thích về reference
kỹ lưỡng hơn.)

### Xử lý khả năng thất bại với `Result`

Chúng ta vẫn đang làm việc với dòng code này. Giờ chúng ta đang thảo luận về dòng
văn bản thứ ba, nhưng lưu ý rằng nó vẫn là một phần của một dòng code logic duy nhất. Phần
tiếp theo là method này:

```rust
        .expect("Failed to read line");
```

Lẽ ra chúng ta cũng có thể viết đoạn code này như sau:

```rust
io::stdin().read_line(&mut guess).expect("Failed to read line");
```

Tuy nhiên, một dòng dài thì khó đọc, nên tốt nhất là chia nó ra. Việc
thêm một dòng mới và các khoảng trắng khác để giúp tách các dòng dài
thường là khôn ngoan khi bạn gọi một method với cú pháp `.method_name()`. Bây giờ hãy
thảo luận xem dòng này làm gì.

Như đã đề cập trước đó, `read_line` đặt bất cứ thứ gì người dùng nhập vào chuỗi
mà chúng ta truyền cho nó, nhưng nó cũng trả về một giá trị `Result`. [`Result`](https://doc.rust-lang.org/stable/std/result/enum.Result.html) là một [*enumeration*](ch06-00-enums.md), thường được gọi là *enum*,
là một type có thể ở một trong nhiều trạng thái khả dĩ. Chúng ta gọi mỗi
trạng thái khả dĩ là một *variant*.

[Chương 6](ch06-00-enums.md) sẽ đề cập đến enum chi tiết hơn. Mục đích
của các type `Result` này là mã hoá thông tin xử lý lỗi.

Các variant của `Result` là `Ok` và `Err`. Variant `Ok` cho biết
thao tác đã thành công, và nó chứa giá trị được tạo ra thành công.
Variant `Err` nghĩa là thao tác đã thất bại, và nó chứa thông tin
về cách thức hoặc lý do thao tác thất bại.

Các giá trị thuộc type `Result`, giống như giá trị của bất kỳ type nào, có các method được định nghĩa trên
chúng. Một instance của `Result` có một [method `expect`](https://doc.rust-lang.org/stable/std/result/enum.Result.html#method.expect)
mà bạn có thể gọi. Nếu instance `Result` này là một giá trị `Err`, `expect`
sẽ khiến chương trình bị crash và hiển thị thông báo mà bạn đã truyền làm
đối số cho `expect`. Nếu method `read_line` trả về một `Err`, nhiều khả năng đó
là kết quả của một lỗi đến từ hệ điều hành bên dưới.
Nếu instance `Result` này là một giá trị `Ok`, `expect` sẽ lấy giá trị trả về
mà `Ok` đang giữ và chỉ trả về giá trị đó cho bạn để bạn có thể
dùng nó. Trong trường hợp này, giá trị đó là số byte trong dữ liệu người dùng nhập vào.

Nếu bạn không gọi `expect`, chương trình vẫn sẽ compile, nhưng bạn sẽ nhận được một cảnh báo:

```console
$ cargo build
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
warning: unused `Result` that must be used
  --> src/main.rs:10:5
   |
10 |     io::stdin().read_line(&mut guess);
   |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
   |
   = note: this `Result` may be an `Err` variant, which should be handled
   = note: `#[warn(unused_must_use)]` (part of `#[warn(unused)]`) on by default
help: use `let _ = ...` to ignore the resulting value
   |
10 |     let _ = io::stdin().read_line(&mut guess);
   |     +++++++

warning: `guessing_game` (bin "guessing_game") generated 1 warning
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.59s
```

Rust cảnh báo rằng bạn chưa dùng giá trị `Result` được trả về từ `read_line`,
cho thấy chương trình chưa xử lý một lỗi có thể xảy ra.

Cách đúng để loại bỏ cảnh báo này là thực sự viết code xử lý lỗi,
nhưng trong trường hợp của chúng ta, chúng ta chỉ muốn chương trình crash khi có vấn đề xảy ra, nên chúng ta
có thể dùng `expect`. Bạn sẽ học về cách khôi phục sau lỗi trong [Chương
9](ch09-02-recoverable-errors-with-result.md).

### In giá trị với placeholder của `println!`

Ngoài dấu ngoặc nhọn đóng, chỉ còn một dòng nữa cần thảo luận trong
đoạn code cho đến giờ:

```rust
    println!("You guessed: {guess}");
```

Dòng này in ra chuỗi hiện đang chứa dữ liệu người dùng nhập vào. Cặp
dấu ngoặc nhọn `{}` là một placeholder: Hãy nghĩ về `{}` như những chiếc càng cua nhỏ giữ
một giá trị tại chỗ. Khi in giá trị của một biến, tên biến có thể
đặt bên trong cặp dấu ngoặc nhọn. Khi in kết quả của việc tính toán một
biểu thức, hãy đặt cặp dấu ngoặc nhọn rỗng trong chuỗi định dạng, rồi theo sau
chuỗi định dạng là một danh sách các biểu thức phân tách bằng dấu phẩy để in vào từng
placeholder ngoặc nhọn rỗng theo đúng thứ tự. In một biến và kết quả
của một biểu thức trong một lần gọi `println!` sẽ trông như thế này:

```rust
let x = 5;
let y = 10;

println!("x = {x} and y + 2 = {}", y + 2);
```

Đoạn code này sẽ in ra `x = 5 and y + 2 = 12`.

### Kiểm thử phần đầu tiên

Hãy kiểm thử phần đầu tiên của trò chơi đoán số. Chạy nó bằng `cargo run`:

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 6.44s
     Running `target/debug/guessing_game`
Guess the number!
Please input your guess.
6
You guessed: 6
```

Đến đây, phần đầu tiên của trò chơi đã hoàn thành: Chúng ta đang nhận dữ liệu nhập từ
bàn phím và sau đó in nó ra.

## Sinh số bí mật

Tiếp theo, chúng ta cần sinh ra một số bí mật mà người dùng sẽ cố gắng đoán. Số
bí mật nên khác nhau mỗi lần để trò chơi thú vị khi chơi
nhiều hơn một lần. Chúng ta sẽ dùng một số ngẫu nhiên trong khoảng từ 1 đến 100 để trò chơi
không quá khó. Rust hiện chưa đưa chức năng sinh số ngẫu nhiên vào
thư viện chuẩn của nó. Tuy nhiên, nhóm Rust có cung cấp một [crate
`rand`](https://crates.io/crates/rand) với chức năng nói trên.

### Mở rộng chức năng bằng một crate

Hãy nhớ rằng một crate là một tập hợp các file mã nguồn Rust. Dự án
chúng ta đang xây dựng là một binary crate, tức là một file thực thi. Crate `rand`
là một library crate, chứa code được dự định để dùng trong các
chương trình khác và không thể tự thực thi.

Việc điều phối các crate bên ngoài chính là nơi Cargo thực sự toả sáng. Trước khi chúng ta
có thể viết code dùng `rand`, chúng ta cần sửa file *Cargo.toml* để
thêm crate `rand` làm một dependency. Hãy mở file đó ngay bây giờ và thêm
dòng sau vào cuối, bên dưới tiêu đề section `[dependencies]` mà
Cargo đã tạo cho bạn. Hãy chắc chắn rằng bạn chỉ định `rand` chính xác như chúng tôi làm ở đây, với
số phiên bản này, nếu không các ví dụ code trong hướng dẫn này có thể không hoạt động:

Tên file: Cargo.toml

```toml
[dependencies]
rand = "0.10.1"
```

Trong file *Cargo.toml*, mọi thứ theo sau một tiêu đề đều thuộc về
section đó, kéo dài cho đến khi một section khác bắt đầu. Trong `[dependencies]`, bạn
cho Cargo biết dự án của bạn phụ thuộc vào những crate bên ngoài nào và bạn yêu cầu những phiên bản nào của
các crate đó. Trong trường hợp này, chúng ta chỉ định crate `rand` với
bộ chỉ định phiên bản ngữ nghĩa (semantic version specifier) `0.10.1`. Cargo hiểu [Semantic
Versioning](http://semver.org) (đôi khi được gọi là *SemVer*), là một
tiêu chuẩn để viết số phiên bản. Bộ chỉ định `0.10.1` thực ra là
cách viết tắt của `^0.10.1`, nghĩa là bất kỳ phiên bản nào tối thiểu là 0.10.1 nhưng
nhỏ hơn 0.11.0.

Cargo coi các phiên bản này có API công khai tương thích với phiên bản
0.10.1, và đặc tả này đảm bảo rằng bạn sẽ nhận được bản phát hành patch mới nhất
mà vẫn compile được với code trong chương này. Bất kỳ phiên bản nào từ 0.11.0 trở
lên đều không được đảm bảo có cùng API với những gì các ví dụ sau đây
sử dụng.

Bây giờ, không thay đổi bất kỳ dòng code nào, hãy build dự án, như trong
Listing 2-2.

```console
$ cargo build
    Updating crates.io index
     Locking 8 packages to latest Rust 1.96.0 compatible versions
  Downloaded rand_core v0.10.1
  Downloaded chacha20 v0.10.1
  Downloaded rand v0.10.1
  Downloaded 3 crates (162.9KiB) in 0.59s
   Compiling libc v0.2.186
   Compiling rand_core v0.10.1
   Compiling getrandom v0.4.3
   Compiling cfg-if v1.0.4
   Compiling chacha20 v0.10.1
   Compiling rand v0.10.1
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 2.03s
```

[Listing 2-2](#listing-2-2): Output khi chạy `cargo build` sau khi thêm crate `rand` làm dependency

Bạn có thể thấy các số phiên bản khác (nhưng tất cả chúng đều sẽ tương thích với
code, nhờ có SemVer!) và các dòng khác (tuỳ thuộc vào hệ điều
hành), và các dòng có thể theo thứ tự khác.

Khi chúng ta thêm một dependency bên ngoài, Cargo sẽ lấy về các phiên bản mới nhất của
mọi thứ mà dependency đó cần từ *registry*, là một bản sao dữ liệu
từ [Crates.io](https://crates.io/). Crates.io là nơi mọi người trong hệ sinh thái Rust
đăng các dự án Rust mã nguồn mở của họ để người khác sử dụng.

Sau khi cập nhật registry, Cargo kiểm tra section `[dependencies]` và
tải về bất kỳ crate nào được liệt kê mà chưa được tải về. Trong trường hợp này,
mặc dù chúng ta chỉ liệt kê `rand` làm dependency, Cargo cũng lấy về các crate khác
mà `rand` phụ thuộc vào để hoạt động. Sau khi tải các crate về, Rust compile
chúng rồi compile dự án với các dependency đã sẵn có.

Nếu bạn ngay lập tức chạy lại `cargo build` mà không thực hiện thay đổi nào, bạn
sẽ không nhận được output nào ngoài dòng `Finished`. Cargo biết rằng nó đã
tải về và compile các dependency, và bạn chưa thay đổi gì
về chúng trong file *Cargo.toml* của mình. Cargo cũng biết rằng bạn chưa thay đổi
gì trong code của mình, nên nó cũng không compile lại code đó. Không có gì để
làm, nó đơn giản là thoát.

Nếu bạn mở file *src/main.rs*, thực hiện một thay đổi nhỏ, rồi lưu lại và
build lần nữa, bạn sẽ chỉ thấy hai dòng output:

```console
$ cargo build
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.13s
```

Những dòng này cho thấy Cargo chỉ cập nhật bản build với thay đổi nhỏ của bạn trong
file *src/main.rs*. Các dependency của bạn không thay đổi, nên Cargo biết nó có thể
dùng lại những gì đã tải về và compile cho chúng.

#### Đảm bảo build có thể tái lập (Reproducible Builds)

Cargo có một cơ chế đảm bảo rằng bạn có thể build lại cùng một artifact mỗi
lần bạn hoặc bất kỳ ai khác build code của bạn: Cargo sẽ chỉ dùng các phiên bản của
dependency mà bạn đã chỉ định cho đến khi bạn chỉ định khác đi. Ví dụ, giả sử
tuần tới phiên bản 0.10.2 của crate `rand` ra mắt, và phiên bản đó
chứa một bản sửa lỗi quan trọng, nhưng nó cũng chứa một regression (lỗi hồi quy) sẽ
làm hỏng code của bạn. Để xử lý điều này, Rust tạo ra file *Cargo.lock* ngay lần đầu
tiên bạn chạy `cargo build`, nên giờ chúng ta đã có file này trong thư mục
*guessing\_game*.

Khi bạn build một dự án lần đầu tiên, Cargo xác định tất cả các phiên bản
của dependency phù hợp với tiêu chí rồi ghi chúng vào file
*Cargo.lock*. Khi bạn build dự án trong tương lai, Cargo sẽ thấy
file *Cargo.lock* đã tồn tại và sẽ dùng các phiên bản được chỉ định ở đó
thay vì thực hiện lại toàn bộ công việc xác định phiên bản. Điều này giúp bạn
tự động có được một bản build có thể tái lập. Nói cách khác, dự án của bạn sẽ
giữ ở phiên bản 0.10.1 cho đến khi bạn nâng cấp một cách tường minh, nhờ có file *Cargo.lock*.
Vì file *Cargo.lock* quan trọng cho các bản build có thể tái lập, nó thường được
check in vào hệ thống quản lý mã nguồn cùng với phần code còn lại trong dự án của bạn.

#### Cập nhật crate để lấy phiên bản mới

Khi bạn *thực sự* muốn cập nhật một crate, Cargo cung cấp lệnh `update`,
lệnh này sẽ bỏ qua file *Cargo.lock* và xác định tất cả các phiên bản mới nhất
phù hợp với đặc tả của bạn trong *Cargo.toml*. Sau đó Cargo sẽ ghi các
phiên bản đó vào file *Cargo.lock*. Nếu không, theo mặc định, Cargo sẽ chỉ tìm
các phiên bản lớn hơn 0.10.1 và nhỏ hơn 0.11.0. Nếu crate `rand` đã
phát hành hai phiên bản mới là 0.10.2 và 0.999.0, bạn sẽ thấy kết quả sau nếu
bạn chạy `cargo update`:

```console
$ cargo update
    Updating crates.io index
     Locking 1 package to latest Rust 1.96.0 compatible version
    Updating rand v0.10.1 -> v0.10.2 (available: v0.999.0)
```

Cargo bỏ qua bản phát hành 0.999.0. Lúc này, bạn cũng sẽ nhận thấy một
thay đổi trong file *Cargo.lock* ghi nhận rằng phiên bản của crate `rand`
bạn đang dùng hiện là 0.10.2. Để dùng `rand` phiên bản 0.999.0 hoặc bất kỳ phiên bản nào trong
loạt 0.999.*x*, bạn sẽ phải cập nhật file *Cargo.toml* để trông như thế này
(đừng thực sự thực hiện thay đổi này vì các ví dụ sau giả định
bạn đang dùng `rand` 0.10):

```toml
[dependencies]
rand = "0.999.0"
```

Lần tiếp theo bạn chạy `cargo build`, Cargo sẽ cập nhật registry các crate
có sẵn và đánh giá lại các yêu cầu về `rand` của bạn theo phiên bản mới
mà bạn đã chỉ định.

Còn rất nhiều điều để nói về [Cargo](https://doc.rust-lang.org/cargo/) và [hệ sinh
thái của nó](https://doc.rust-lang.org/cargo/reference/publishing.html), mà chúng ta sẽ thảo luận trong Chương 14, nhưng
hiện tại, đó là tất cả những gì bạn cần biết. Cargo giúp việc tái sử dụng
thư viện trở nên rất dễ dàng, nên các Rustacean có thể viết những dự án nhỏ hơn được lắp ráp
từ nhiều package.

### Sinh một số ngẫu nhiên

Hãy bắt đầu dùng `rand` để sinh ra một số để đoán. Bước tiếp theo là
cập nhật *src/main.rs*, như trong Listing 2-3.

Tên file: src/main.rs

```rust
use std::io;

use rand::prelude::*;

fn main() {
    println!("Guess the number!");

    let secret_number = rand::rng().random_range(1..=100);

    println!("The secret number is: {secret_number}");

    println!("Please input your guess.");

    let mut guess = String::new();

    io::stdin()
        .read_line(&mut guess)
        .expect("Failed to read line");

    println!("You guessed: {guess}");
}
```

[Listing 2-3](#listing-2-3): Thêm code để sinh một số ngẫu nhiên

Đầu tiên, chúng ta thêm dòng `use rand::prelude::*;`. Module `prelude` chứa
những phần được dùng phổ biến nhất của crate `rand`, và `use` làm cho các item đó
khả dụng trong scope của chương trình chúng ta.

Tiếp theo, chúng ta thêm hai dòng ở giữa. Ở dòng đầu tiên, chúng ta gọi
hàm `rand::rng` để lấy bộ sinh số ngẫu nhiên cụ thể mà chúng ta
sẽ dùng: một bộ sinh cục bộ đối với thread thực thi hiện tại và được
khởi tạo seed bởi hệ điều hành. Sau đó, chúng ta gọi method `random_range` trên
bộ sinh số ngẫu nhiên. Method này được định nghĩa bởi trait `RngExt`, là
một phần của module `rand::prelude` mà chúng ta đã đưa vào scope bằng câu lệnh `use rand::prelude::*;`. Method `random_range` nhận một biểu thức
range làm đối số và sinh ra một số ngẫu nhiên nằm trong range đó. Loại
biểu thức range mà chúng ta dùng ở đây có dạng `start..=end` và
bao gồm cả cận dưới lẫn cận trên, nên chúng ta cần chỉ định `1..=100` để
yêu cầu một số trong khoảng từ 1 đến 100.

Lưu ý: Bạn sẽ không tự nhiên biết được cần đưa những gì vào scope và cần gọi những method,
hàm nào từ một crate, vì vậy mỗi crate đều có tài liệu kèm
hướng dẫn sử dụng. Một tính năng hay khác của Cargo là chạy
lệnh `cargo doc --open` sẽ build tài liệu được cung cấp bởi tất cả
dependency của bạn ngay trên máy và mở nó trong trình duyệt. Nếu bạn quan tâm đến
chức năng khác trong crate `rand` chẳng hạn, hãy chạy `cargo doc --open`
và nhấn vào `rand` ở thanh bên trái.

Dòng mới thứ hai in ra số bí mật. Điều này hữu ích trong lúc chúng ta
phát triển chương trình để có thể kiểm thử nó, nhưng chúng ta sẽ xoá nó khỏi
phiên bản cuối cùng. Sẽ chẳng còn là trò chơi nếu chương trình in ra đáp án ngay khi
vừa bắt đầu!

Hãy thử chạy chương trình vài lần:

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 7
Please input your guess.
4
You guessed: 4

$ cargo run
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 83
Please input your guess.
5
You guessed: 5
```

Bạn sẽ nhận được các số ngẫu nhiên khác nhau, và tất cả chúng đều phải là các số trong khoảng từ
1 đến 100. Nếu bạn nhận được cảnh báo, bạn có thể an tâm bỏ qua chúng. Nếu bạn gặp lỗi,
hãy kiểm tra xem bạn đã có `rand = "0.10.1"` trong *Cargo.toml* chưa, vì các phiên bản
tương lai của `rand` có thể có API khác, nhưng bất kỳ phiên bản nào trong loạt `0.10`
đều sẽ hoạt động với code trong chương này.

## So sánh số đoán với số bí mật

Giờ chúng ta đã có dữ liệu người dùng nhập vào và một số ngẫu nhiên, chúng ta có thể so sánh chúng. Bước đó
được trình bày trong Listing 2-4. Lưu ý rằng đoạn code này hiện tại chưa compile được, như chúng tôi sẽ
giải thích.

Tên file: src/main.rs

```rust
use std::cmp::Ordering;
use std::io;

use rand::prelude::*;

fn main() {
    // --snip--

    println!("You guessed: {guess}");

    match guess.cmp(&secret_number) {
        Ordering::Less => println!("Too small!"),
        Ordering::Greater => println!("Too big!"),
        Ordering::Equal => println!("You win!"),
    }
}
```

[Listing 2-4](#listing-2-4): Xử lý các giá trị trả về có thể có khi so sánh hai số

Đầu tiên, chúng ta thêm một câu lệnh `use` khác, đưa một type tên là
`std::cmp::Ordering` từ thư viện chuẩn vào scope. Type `Ordering`
là một enum khác và có các variant `Less`, `Greater` và `Equal`. Đây là
ba kết quả có thể xảy ra khi bạn so sánh hai giá trị.

Sau đó, chúng ta thêm năm dòng mới ở cuối có sử dụng type `Ordering`. Method
`cmp` so sánh hai giá trị và có thể được gọi trên bất cứ thứ gì có thể
so sánh được. Nó nhận một reference tới bất cứ thứ gì bạn muốn so sánh cùng: Ở đây, nó
đang so sánh `guess` với `secret_number`. Sau đó, nó trả về một variant của
enum `Ordering` mà chúng ta đã đưa vào scope bằng câu lệnh `use`. Chúng ta dùng một
biểu thức [`match`](ch06-02-match.md) để quyết định làm gì tiếp theo dựa trên
variant nào của `Ordering` được trả về từ lời gọi `cmp` với các giá trị
trong `guess` và `secret_number`.

Một biểu thức `match` được tạo thành từ các *arm* (nhánh). Một arm bao gồm một *pattern* để
so khớp, và đoạn code sẽ được chạy nếu giá trị được đưa cho `match`
khớp với pattern của arm đó. Rust lấy giá trị được đưa cho `match` và lần lượt
xem xét pattern của từng arm. Pattern và cấu trúc `match` là
những tính năng mạnh mẽ của Rust: Chúng cho phép bạn diễn đạt nhiều tình huống khác nhau mà code của bạn
có thể gặp phải, và chúng đảm bảo rằng bạn xử lý tất cả các tình huống đó. Những tính năng này sẽ được
đề cập chi tiết lần lượt trong Chương 6 và Chương 19.

Hãy cùng đi qua một ví dụ với biểu thức `match` mà chúng ta dùng ở đây. Giả sử
người dùng đã đoán 50 và số bí mật được sinh ngẫu nhiên lần này là
38.

Khi code so sánh 50 với 38, method `cmp` sẽ trả về
`Ordering::Greater` vì 50 lớn hơn 38. Biểu thức `match` nhận
giá trị `Ordering::Greater` và bắt đầu kiểm tra pattern của từng arm. Nó xem
pattern của arm đầu tiên, `Ordering::Less`, và thấy rằng giá trị
`Ordering::Greater` không khớp với `Ordering::Less`, nên nó bỏ qua code trong
arm đó và chuyển sang arm tiếp theo. Pattern của arm tiếp theo là
`Ordering::Greater`, pattern này *thực sự* khớp với `Ordering::Greater`! Đoạn code
tương ứng trong arm đó sẽ thực thi và in `Too big!` ra màn hình. Biểu thức `match`
kết thúc sau lần khớp thành công đầu tiên, nên nó sẽ không xem đến arm cuối cùng
trong tình huống này.

Tuy nhiên, code trong Listing 2-4 hiện tại chưa compile được. Hãy thử xem:

```console
$ cargo build
   Compiling libc v0.2.186
   Compiling rand_core v0.10.1
   Compiling cfg-if v1.0.0
   Compiling getrandom v0.4.3
   Compiling chacha20 v0.10.1
   Compiling rand v0.10.1
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
error[E0308]: mismatched types
  --> src/main.rs:23:21
   |
23 |     match guess.cmp(&secret_number) {
   |                 --- ^^^^^^^^^^^^^^ expected `&String`, found `&{integer}`
   |                 |
   |                 arguments to this method are incorrect
   |
   = note: expected reference `&String`
              found reference `&{integer}`
note: method defined here
  --> /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/cmp.rs:1000:7

For more information about this error, try `rustc --explain E0308`.
error: could not compile `guessing_game` (bin "guessing_game") due to 1 previous error
```

Cốt lõi của lỗi nói rằng có các *type không khớp* (mismatched types). Rust có một
hệ thống type mạnh và tĩnh. Tuy nhiên, nó cũng có khả năng suy luận type (type inference). Khi chúng ta viết
`let mut guess = String::new()`, Rust đã có thể suy luận rằng `guess` phải là
một `String` và không bắt chúng ta viết type ra. Mặt khác, `secret_number`
lại là một type số. Một vài type số của Rust có thể có giá trị trong khoảng từ 1
đến 100: `i32`, một số 32-bit; `u32`, một số 32-bit không dấu; `i64`, một số
64-bit; cùng với những type khác. Trừ khi được chỉ định khác, Rust mặc định dùng
`i32`, và đó là type của `secret_number` trừ khi bạn thêm thông tin type
ở chỗ khác khiến Rust suy luận ra một type số khác. Nguyên nhân
của lỗi là Rust không thể so sánh một chuỗi với một type số.

Cuối cùng, chúng ta muốn chuyển đổi `String` mà chương trình đọc vào làm input thành một
type số để có thể so sánh nó về mặt số học với số bí mật. Chúng ta làm
điều đó bằng cách thêm dòng này vào thân hàm `main`:

Tên file: src/main.rs

```rust
    // --snip--

    let mut guess = String::new();

    io::stdin()
        .read_line(&mut guess)
        .expect("Failed to read line");

    let guess: u32 = guess.trim().parse().expect("Please type a number!");

    println!("You guessed: {guess}");

    match guess.cmp(&secret_number) {
        Ordering::Less => println!("Too small!"),
        Ordering::Greater => println!("Too big!"),
        Ordering::Equal => println!("You win!"),
    }
```

Dòng đó là:

```rust
let guess: u32 = guess.trim().parse().expect("Please type a number!");
```

Chúng ta tạo một biến tên là `guess`. Nhưng khoan đã, chẳng phải chương trình đã có
một biến tên là `guess` rồi sao? Đúng vậy, nhưng thật tiện là Rust cho phép chúng ta shadow
giá trị trước đó của `guess` bằng một giá trị mới. *Shadowing* cho phép chúng ta dùng lại tên biến
`guess` thay vì buộc chúng ta tạo hai biến riêng biệt, chẳng hạn như
`guess_str` và `guess`. Chúng ta sẽ đề cập chi tiết hơn về điều này trong
[Chương 3](ch03-01-variables-and-mutability.md#shadowing), nhưng hiện tại, hãy biết rằng tính năng này
thường được dùng khi bạn muốn chuyển đổi một giá trị từ type này sang type khác.

Chúng ta gắn biến mới này với biểu thức `guess.trim().parse()`. `guess`
trong biểu thức này tham chiếu tới biến `guess` ban đầu, biến chứa
dữ liệu nhập vào dưới dạng chuỗi. Method `trim` trên một instance `String` sẽ loại bỏ mọi
khoảng trắng ở đầu và cuối, điều chúng ta phải làm trước khi có thể chuyển đổi
chuỗi sang `u32`, type chỉ có thể chứa dữ liệu số. Người dùng phải nhấn
`enter` để thoả mãn `read_line` và nhập số đoán của họ, việc này thêm một
ký tự xuống dòng vào chuỗi. Ví dụ, nếu người dùng gõ `5` và
nhấn `enter`, `guess` sẽ trông như thế này: `5\n`. `\n` đại diện cho
“newline” (xuống dòng). (Trên Windows, nhấn `enter` sẽ tạo ra một ký tự carriage return
và một ký tự xuống dòng, `\r\n`.) Method `trim` loại bỏ `\n` hoặc `\r\n`, kết quả
chỉ còn lại `5`.

[Method `parse` trên chuỗi](https://doc.rust-lang.org/stable/std/primitive.str.html#method.parse) chuyển đổi một chuỗi sang
một type khác. Ở đây, chúng ta dùng nó để chuyển từ một chuỗi sang một số. Chúng ta cần
cho Rust biết chính xác type số mà chúng ta muốn bằng cách dùng `let guess: u32`. Dấu hai chấm
(`:`) sau `guess` cho Rust biết chúng ta sẽ chú thích (annotate) type của biến. Rust có một
vài type số dựng sẵn; `u32` thấy ở đây là một số nguyên 32-bit không dấu.
Đó là một lựa chọn mặc định tốt cho một số dương nhỏ. Bạn sẽ học về
các type số khác trong [Chương 3](ch03-02-data-types.md#integer-types).

Ngoài ra, chú thích `u32` trong chương trình ví dụ này và việc so sánh
với `secret_number` có nghĩa là Rust sẽ suy luận rằng `secret_number` cũng phải là
một `u32`. Vì vậy, giờ phép so sánh sẽ diễn ra giữa hai giá trị cùng
type!

Method `parse` sẽ chỉ hoạt động trên các ký tự có thể được chuyển đổi một cách logic
thành số, và vì vậy rất dễ gây ra lỗi. Ví dụ, nếu chuỗi
chứa `A👍%`, sẽ không có cách nào để chuyển nó thành một số. Vì nó
có thể thất bại, method `parse` trả về một type `Result`, giống như method `read_line`
(đã thảo luận trước đó trong [“Xử lý khả năng thất bại với
`Result`”](#handling-potential-failure-with-result)). Chúng ta sẽ xử lý
`Result` này theo cùng cách bằng cách dùng lại method `expect`. Nếu `parse`
trả về variant `Err` của `Result` vì nó không thể tạo ra một số từ
chuỗi, lời gọi `expect` sẽ làm trò chơi crash và in ra thông báo mà chúng ta đưa cho nó.
Nếu `parse` có thể chuyển đổi thành công chuỗi thành một số, nó sẽ trả về
variant `Ok` của `Result`, và `expect` sẽ trả về con số mà chúng ta muốn từ
giá trị `Ok`.

Giờ hãy chạy chương trình:

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.26s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 58
Please input your guess.
  76
You guessed: 76
Too big!
```

Tuyệt! Mặc dù có các khoảng trắng được thêm vào trước số đoán, chương trình vẫn nhận
ra rằng người dùng đã đoán 76. Hãy chạy chương trình vài lần để kiểm chứng các
hành vi khác nhau với các loại dữ liệu nhập khác nhau: Đoán đúng số,
đoán một số quá cao, và đoán một số quá thấp.

Giờ chúng ta đã có phần lớn trò chơi hoạt động, nhưng người dùng chỉ có thể đoán một lần.
Hãy thay đổi điều đó bằng cách thêm một vòng lặp!

## Cho phép đoán nhiều lần với vòng lặp

Từ khóa `loop` tạo ra một vòng lặp vô hạn. Chúng ta sẽ thêm một vòng lặp để cho người dùng
thêm nhiều cơ hội đoán số:

Tên file: src/main.rs

```rust
    // --snip--

    println!("The secret number is: {secret_number}");

    loop {
        println!("Please input your guess.");

        // --snip--

        match guess.cmp(&secret_number) {
            Ordering::Less => println!("Too small!"),
            Ordering::Greater => println!("Too big!"),
            Ordering::Equal => println!("You win!"),
        }
    }
}
```

Như bạn có thể thấy, chúng ta đã chuyển mọi thứ từ lời nhắc nhập số đoán trở đi vào
trong một vòng lặp. Hãy nhớ thụt lề các dòng bên trong vòng lặp thêm bốn khoảng trắng mỗi dòng
và chạy lại chương trình. Giờ chương trình sẽ hỏi số đoán tiếp theo mãi mãi,
điều này thực ra lại gây ra một vấn đề mới. Có vẻ như người dùng không thể thoát ra được!

Người dùng luôn có thể ngắt chương trình bằng tổ hợp phím
`ctrl`-`C`. Nhưng còn một cách khác để thoát khỏi con quái vật
vô độ này, như đã đề cập trong phần thảo luận về `parse` ở [“So sánh số đoán với
số bí mật”](#comparing-the-guess-to-the-secret-number): Nếu
người dùng nhập một câu trả lời không phải là số, chương trình sẽ crash. Chúng ta có thể
tận dụng điều đó để cho phép người dùng thoát, như minh hoạ ở đây:

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.23s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 59
Please input your guess.
45
You guessed: 45
Too small!
Please input your guess.
60
You guessed: 60
Too big!
Please input your guess.
59
You guessed: 59
You win!
Please input your guess.
quit

thread 'main' (6694925) panicked at src/main.rs:28:47:
Please type a number!: ParseIntError { kind: InvalidDigit }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Gõ `quit` sẽ thoát khỏi trò chơi, nhưng như bạn sẽ nhận thấy, nhập bất kỳ
dữ liệu không phải số nào khác cũng vậy. Nói nhẹ nhất thì điều này chưa tối ưu; chúng ta muốn trò chơi
cũng dừng lại khi đoán đúng số.

### Thoát sau khi đoán đúng

Hãy lập trình để trò chơi thoát khi người dùng thắng bằng cách thêm một câu lệnh `break`:

Tên file: src/main.rs

```rust
        // --snip--

        match guess.cmp(&secret_number) {
            Ordering::Less => println!("Too small!"),
            Ordering::Greater => println!("Too big!"),
            Ordering::Equal => {
                println!("You win!");
                break;
            }
        }
    }
}
```

Thêm dòng `break` sau `You win!` khiến chương trình thoát khỏi vòng lặp khi
người dùng đoán đúng số bí mật. Thoát khỏi vòng lặp cũng có nghĩa là
thoát khỏi chương trình, vì vòng lặp là phần cuối cùng của `main`.

### Xử lý dữ liệu nhập không hợp lệ

Để tinh chỉnh thêm hành vi của trò chơi, thay vì làm chương trình crash khi
người dùng nhập vào một giá trị không phải số, hãy làm cho trò chơi bỏ qua giá trị không phải số đó để
người dùng có thể tiếp tục đoán. Chúng ta có thể làm điều đó bằng cách sửa dòng mà
`guess` được chuyển đổi từ `String` sang `u32`, như trong Listing 2-5.

Tên file: src/main.rs

```rust
        // --snip--

        io::stdin()
            .read_line(&mut guess)
            .expect("Failed to read line");

        let guess: u32 = match guess.trim().parse() {
            Ok(num) => num,
            Err(_) => continue,
        };

        println!("You guessed: {guess}");

        // --snip--
```

[Listing 2-5](#listing-2-5): Bỏ qua số đoán không phải là số và yêu cầu đoán lại thay vì làm chương trình crash

Chúng ta chuyển từ lời gọi `expect` sang một biểu thức `match` để chuyển từ việc crash
khi gặp lỗi sang việc xử lý lỗi. Hãy nhớ rằng `parse` trả về một type `Result`
và `Result` là một enum có các variant `Ok` và `Err`. Chúng ta đang dùng
một biểu thức `match` ở đây, giống như đã làm với kết quả `Ordering` của method
`cmp`.

Nếu `parse` có thể chuyển đổi thành công chuỗi thành một số, nó sẽ
trả về một giá trị `Ok` chứa con số kết quả. Giá trị `Ok` đó sẽ
khớp với pattern của arm đầu tiên, và biểu thức `match` sẽ chỉ trả về
giá trị `num` mà `parse` đã tạo ra và đặt bên trong giá trị `Ok`. Con số đó
sẽ nằm đúng chỗ chúng ta muốn trong biến `guess` mới mà chúng ta đang tạo.

Nếu `parse` *không* thể chuyển chuỗi thành một số, nó sẽ trả về một
giá trị `Err` chứa thêm thông tin về lỗi. Giá trị `Err`
không khớp với pattern `Ok(num)` trong arm `match` đầu tiên, nhưng nó lại
khớp với pattern `Err(_)` trong arm thứ hai. Dấu gạch dưới, `_`, là một
giá trị bắt-tất-cả (catch-all); trong ví dụ này, chúng ta đang nói rằng chúng ta muốn khớp với mọi giá trị
`Err`, bất kể chúng chứa thông tin gì bên trong. Vì vậy, chương trình sẽ
thực thi code của arm thứ hai, `continue`, câu lệnh bảo chương trình chuyển sang
lần lặp tiếp theo của `loop` và hỏi một số đoán khác. Vậy nên, về thực chất,
chương trình bỏ qua mọi lỗi mà `parse` có thể gặp phải!

Giờ mọi thứ trong chương trình sẽ hoạt động như mong đợi. Hãy thử xem:

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.13s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 61
Please input your guess.
10
You guessed: 10
Too small!
Please input your guess.
99
You guessed: 99
Too big!
Please input your guess.
foo
Please input your guess.
61
You guessed: 61
You win!
```

Tuyệt vời! Chỉ với một chỉnh sửa nhỏ cuối cùng, chúng ta sẽ hoàn thành trò chơi đoán số. Hãy nhớ lại
rằng chương trình vẫn đang in ra số bí mật. Điều đó hữu ích cho
việc kiểm thử, nhưng nó làm hỏng trò chơi. Hãy xoá dòng `println!` in ra
số bí mật. Listing 2-6 trình bày code cuối cùng.

Tên file: src/main.rs

```rust
use std::cmp::Ordering;
use std::io;

use rand::prelude::*;

fn main() {
    println!("Guess the number!");

    let secret_number = rand::rng().random_range(1..=100);

    loop {
        println!("Please input your guess.");

        let mut guess = String::new();

        io::stdin()
            .read_line(&mut guess)
            .expect("Failed to read line");

        let guess: u32 = match guess.trim().parse() {
            Ok(num) => num,
            Err(_) => continue,
        };

        println!("You guessed: {guess}");

        match guess.cmp(&secret_number) {
            Ordering::Less => println!("Too small!"),
            Ordering::Greater => println!("Too big!"),
            Ordering::Equal => {
                println!("You win!");
                break;
            }
        }
    }
}
```

[Listing 2-6](#listing-2-6): Code hoàn chỉnh của trò chơi đoán số

Đến đây, bạn đã xây dựng thành công trò chơi đoán số. Xin chúc mừng!

## Tóm tắt

Dự án này là một cách thực hành để giới thiệu với bạn nhiều khái niệm mới của Rust:
`let`, `match`, hàm, việc sử dụng các crate bên ngoài, và nhiều hơn nữa. Trong vài
chương tiếp theo, bạn sẽ học về những khái niệm này chi tiết hơn. Chương 3
đề cập đến các khái niệm mà hầu hết ngôn ngữ lập trình đều có, chẳng hạn như biến, kiểu
dữ liệu và hàm, và chỉ ra cách dùng chúng trong Rust. Chương 4 khám phá
ownership, một tính năng khiến Rust khác biệt với các ngôn ngữ khác. Chương 5
thảo luận về struct và cú pháp method, và Chương 6 giải thích cách enum hoạt động.
