<!-- source: https://doc.rust-lang.org/stable/book/ch01-03-hello-cargo.html -->

## Hello, Cargo!

Cargo là hệ thống build và trình quản lý package của Rust. Hầu hết các Rustacean dùng công cụ này
để quản lý các dự án Rust của mình vì Cargo xử lý rất nhiều tác vụ thay cho bạn,
chẳng hạn như build code, tải về các thư viện mà code của bạn phụ thuộc vào, và
build những thư viện đó. (Chúng ta gọi các thư viện mà code của bạn cần là
*dependency*.)

Những chương trình Rust đơn giản nhất, như chương trình chúng ta đã viết từ đầu đến giờ, không có bất kỳ
dependency nào. Nếu chúng ta đã build dự án “Hello, world!” bằng Cargo, nó sẽ
chỉ dùng phần của Cargo xử lý việc build code của bạn. Khi bạn viết những chương trình Rust
phức tạp hơn, bạn sẽ thêm dependency, và nếu bạn bắt đầu một dự án
bằng Cargo, việc thêm dependency sẽ dễ dàng hơn nhiều.

Vì phần lớn các dự án Rust đều dùng Cargo, phần còn lại của cuốn sách này
giả định rằng bạn cũng đang dùng Cargo. Cargo được cài đặt sẵn cùng với Rust nếu bạn
dùng các trình cài đặt chính thức đã thảo luận trong phần
[“Cài đặt”](ch01-01-installation.md#installation). Nếu bạn cài đặt Rust
bằng cách khác, hãy kiểm tra xem Cargo đã được cài đặt chưa bằng cách nhập
lệnh sau vào terminal:

```console
$ cargo --version
```

Nếu bạn thấy một số phiên bản, nghĩa là bạn đã có nó! Nếu bạn thấy một lỗi, chẳng hạn như `command not found`, hãy xem tài liệu của phương thức cài đặt bạn đã dùng để
xác định cách cài đặt Cargo riêng.

### Tạo dự án với Cargo

Hãy tạo một dự án mới bằng Cargo và xem nó khác với dự án
“Hello, world!” ban đầu của chúng ta như thế nào. Quay lại thư mục *projects* của bạn
(hoặc bất cứ nơi nào bạn quyết định lưu code). Sau đó, trên bất kỳ hệ điều hành nào,
chạy lệnh sau:

```console
$ cargo new hello_cargo
$ cd hello_cargo
```

Lệnh đầu tiên tạo một thư mục và dự án mới tên là *hello\_cargo*.
Chúng ta đã đặt tên dự án là *hello\_cargo*, và Cargo tạo các file của nó trong một
thư mục cùng tên.

Đi vào thư mục *hello\_cargo* và liệt kê các file. Bạn sẽ thấy rằng Cargo
đã tạo ra hai file và một thư mục cho chúng ta: một file *Cargo.toml* và một
thư mục *src* với một file *main.rs* bên trong.

Nó cũng đã khởi tạo một Git repository mới cùng với một file *.gitignore*.
Các file Git sẽ không được tạo ra nếu bạn chạy `cargo new` bên trong một Git
repository đã có sẵn; bạn có thể ghi đè hành vi này bằng cách dùng `cargo new --vcs=git`.

Lưu ý: Git là một hệ thống quản lý phiên bản phổ biến. Bạn có thể thay đổi `cargo new` để
dùng một hệ thống quản lý phiên bản khác hoặc không dùng hệ thống quản lý phiên bản nào bằng cách dùng
flag `--vcs`. Chạy `cargo new --help` để xem các tuỳ chọn có sẵn.

Mở *Cargo.toml* trong trình soạn thảo văn bản bạn chọn. Nó sẽ trông tương tự như
code trong Listing 1-2.

Tên file: Cargo.toml

```toml
[package]
name = "hello_cargo"
version = "0.1.0"
edition = "2024"

[dependencies]
```

[Listing 1-2](#listing-1-2): Nội dung của *Cargo.toml* được tạo ra bởi `cargo new`

File này ở định dạng [*TOML*](https://toml.io) (*Tom’s Obvious, Minimal
Language*), là định dạng cấu hình của Cargo.

Dòng đầu tiên, `[package]`, là một tiêu đề section cho biết rằng
các câu lệnh tiếp theo đang cấu hình một package. Khi thêm nhiều thông tin hơn vào
file này, chúng ta sẽ thêm các section khác.

Ba dòng tiếp theo thiết lập thông tin cấu hình mà Cargo cần để compile
chương trình của bạn: tên, phiên bản và edition của Rust sẽ dùng. Chúng ta sẽ nói
về key `edition` trong [Phụ lục E](appendix-05-editions.md).

Dòng cuối cùng, `[dependencies]`, là điểm bắt đầu của một section để bạn liệt kê
các dependency của dự án. Trong Rust, các package code được gọi là
*crate*. Chúng ta sẽ không cần crate nào khác cho dự án này, nhưng sẽ cần trong
dự án đầu tiên ở Chương 2, nên khi đó chúng ta sẽ dùng section dependencies này.

Bây giờ hãy mở *src/main.rs* và xem thử:

Tên file: src/main.rs

```rust
fn main() {
    println!("Hello, world!");
}
```

Cargo đã tạo ra một chương trình “Hello, world!” cho bạn, giống hệt như chương trình chúng ta
đã viết trong Listing 1-1! Cho đến lúc này, những khác biệt giữa dự án của chúng ta và
dự án do Cargo tạo ra là Cargo đặt code trong thư mục *src*,
và chúng ta có một file cấu hình *Cargo.toml* ở thư mục gốc.

Cargo mong đợi các file nguồn của bạn nằm bên trong thư mục *src*. Thư mục
gốc của dự án chỉ dành cho các file README, thông tin license,
file cấu hình và bất cứ thứ gì khác không liên quan đến code của bạn. Dùng Cargo
giúp bạn tổ chức các dự án của mình. Mọi thứ đều có chỗ của nó, và
mọi thứ đều nằm đúng chỗ.

Nếu bạn đã bắt đầu một dự án không dùng Cargo, như chúng ta đã làm với dự án “Hello,
world!”, bạn có thể chuyển đổi nó thành một dự án có dùng Cargo. Di chuyển
code của dự án vào thư mục *src* và tạo một file *Cargo.toml* phù hợp.
Một cách dễ dàng để có file *Cargo.toml* đó là chạy `cargo init`, lệnh này
sẽ tự động tạo nó cho bạn.

### Build và chạy một dự án Cargo

Bây giờ hãy xem điều gì khác biệt khi chúng ta build và chạy chương trình “Hello, world!”
bằng Cargo! Từ thư mục *hello\_cargo* của bạn, build dự án bằng cách
nhập lệnh sau:

```console
$ cargo build
   Compiling hello_cargo v0.1.0 (file:///projects/hello_cargo)
    Finished dev [unoptimized + debuginfo] target(s) in 2.85 secs
```

Lệnh này tạo một file thực thi trong *target/debug/hello\_cargo* (hoặc
*target\debug\hello\_cargo.exe* trên Windows) thay vì trong thư mục hiện tại
của bạn. Vì build mặc định là một bản debug build, Cargo đặt file binary vào
một thư mục tên là *debug*. Bạn có thể chạy file thực thi bằng lệnh này:

```console
$ ./target/debug/hello_cargo # or .\target\debug\hello_cargo.exe on Windows
Hello, world!
```

Nếu mọi thứ suôn sẻ, `Hello, world!` sẽ được in ra terminal. Chạy `cargo build` lần đầu tiên cũng khiến Cargo tạo ra một file mới ở thư mục
gốc: *Cargo.lock*. File này theo dõi các phiên bản chính xác của
các dependency trong dự án của bạn. Dự án này không có dependency, nên
file khá trống trải. Bạn sẽ không bao giờ cần thay đổi file này thủ công; Cargo
quản lý nội dung của nó cho bạn.

Chúng ta vừa build một dự án bằng `cargo build` và chạy nó bằng
`./target/debug/hello_cargo`, nhưng chúng ta cũng có thể dùng `cargo run` để compile
code rồi chạy file thực thi thu được, tất cả chỉ trong một lệnh:

```console
$ cargo run
    Finished dev [unoptimized + debuginfo] target(s) in 0.0 secs
     Running `target/debug/hello_cargo`
Hello, world!
```

Dùng `cargo run` tiện lợi hơn so với việc phải nhớ chạy `cargo build` rồi dùng toàn bộ đường dẫn tới file binary, vì vậy hầu hết lập trình viên đều dùng `cargo run`.

Lưu ý rằng lần này chúng ta không thấy output cho biết Cargo đang compile
`hello_cargo`. Cargo đã nhận ra rằng các file không thay đổi, nên nó không
build lại mà chỉ chạy file binary. Nếu bạn đã sửa đổi mã nguồn, Cargo
sẽ build lại dự án trước khi chạy nó, và bạn sẽ thấy
output này:

```console
$ cargo run
   Compiling hello_cargo v0.1.0 (file:///projects/hello_cargo)
    Finished dev [unoptimized + debuginfo] target(s) in 0.33 secs
     Running `target/debug/hello_cargo`
Hello, world!
```

Cargo cũng cung cấp một lệnh tên là `cargo check`. Lệnh này nhanh chóng kiểm tra
code của bạn để đảm bảo nó compile được nhưng không tạo ra file thực thi:

```console
$ cargo check
   Checking hello_cargo v0.1.0 (file:///projects/hello_cargo)
    Finished dev [unoptimized + debuginfo] target(s) in 0.32 secs
```

Tại sao bạn lại không muốn có file thực thi? Thường thì `cargo check` nhanh hơn nhiều so với
`cargo build` vì nó bỏ qua bước tạo file thực thi. Nếu bạn
liên tục kiểm tra công việc của mình trong khi viết code, dùng `cargo check` sẽ
tăng tốc quá trình cho bạn biết dự án có còn compile được hay không! Vì
vậy, nhiều Rustacean chạy `cargo check` định kỳ khi viết
chương trình để đảm bảo nó compile được. Sau đó, họ chạy `cargo build` khi đã
sẵn sàng dùng file thực thi.

Hãy tóm tắt lại những gì chúng ta đã học được cho đến giờ về Cargo:

- Chúng ta có thể tạo một dự án bằng `cargo new`.
- Chúng ta có thể build một dự án bằng `cargo build`.
- Chúng ta có thể build và chạy một dự án trong một bước bằng `cargo run`.
- Chúng ta có thể build một dự án mà không tạo ra file binary để kiểm tra lỗi bằng
  `cargo check`.
- Thay vì lưu kết quả build trong cùng thư mục với code của chúng ta,
  Cargo lưu nó trong thư mục *target/debug*.

Một lợi thế bổ sung của việc dùng Cargo là các lệnh đều giống nhau bất kể
bạn đang làm việc trên hệ điều hành nào. Vì vậy, kể từ đây, chúng tôi sẽ không
cung cấp hướng dẫn riêng cho Linux và macOS so với Windows nữa.

### Build để phát hành (release)

Khi dự án của bạn cuối cùng đã sẵn sàng để phát hành, bạn có thể dùng `cargo build --release` để compile nó với các tối ưu hoá. Lệnh này sẽ tạo một
file thực thi trong *target/release* thay vì *target/debug*. Các tối ưu hoá
giúp code Rust của bạn chạy nhanh hơn, nhưng bật chúng lên sẽ kéo dài thời gian
compile chương trình của bạn. Đây là lý do có hai profile khác nhau: một
cho quá trình phát triển, khi bạn muốn build lại nhanh và thường xuyên, và một cho
việc build chương trình cuối cùng mà bạn sẽ đưa cho người dùng, thứ sẽ không bị build lại
liên tục và sẽ chạy nhanh nhất có thể. Nếu bạn đang benchmark
thời gian chạy của code, hãy nhớ chạy `cargo build --release` và benchmark với
file thực thi trong *target/release*.

### Tận dụng các quy ước của Cargo

Với các dự án đơn giản, Cargo không mang lại nhiều giá trị hơn so với việc chỉ dùng
`rustc`, nhưng nó sẽ chứng tỏ giá trị khi chương trình của bạn trở nên phức tạp hơn.
Khi chương trình phát triển thành nhiều file hoặc cần một dependency, việc
để Cargo điều phối quá trình build sẽ dễ dàng hơn nhiều.

Mặc dù dự án `hello_cargo` đơn giản, giờ đây nó đã sử dụng phần lớn
công cụ thực tế mà bạn sẽ dùng trong suốt phần còn lại của sự nghiệp Rust. Trên thực tế, để làm việc với bất kỳ
dự án có sẵn nào, bạn có thể dùng các lệnh sau để lấy code
bằng Git, chuyển tới thư mục của dự án đó và build:

```console
$ git clone example.org/someproject
$ cd someproject
$ cargo build
```

Để biết thêm thông tin về Cargo, hãy xem [tài liệu của nó](https://doc.rust-lang.org/cargo/).

## Tóm tắt

Bạn đã có một khởi đầu tuyệt vời trên hành trình Rust của mình! Trong chương này, bạn
đã học cách:

- Cài đặt phiên bản stable mới nhất của Rust bằng `rustup`.
- Cập nhật lên một phiên bản Rust mới hơn.
- Mở tài liệu được cài đặt cục bộ.
- Viết và chạy một chương trình “Hello, world!” bằng cách dùng trực tiếp `rustc`.
- Tạo và chạy một dự án mới theo các quy ước của Cargo.

Đây là thời điểm tuyệt vời để xây dựng một chương trình lớn hơn nhằm làm quen với việc đọc
và viết code Rust. Vì vậy, trong Chương 2, chúng ta sẽ xây dựng một chương trình trò chơi đoán số.
Nếu bạn muốn bắt đầu bằng việc học cách các khái niệm lập trình phổ biến hoạt động trong
Rust, hãy xem Chương 3 rồi quay lại Chương 2.
