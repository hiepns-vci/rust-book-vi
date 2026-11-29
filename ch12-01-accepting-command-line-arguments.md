<!-- source: https://doc.rust-lang.org/stable/book/ch12-01-accepting-command-line-arguments.html -->

## Nhận đối số dòng lệnh (Command Line Arguments)

Như mọi khi, hãy tạo một dự án mới bằng `cargo new`. Chúng ta sẽ đặt tên dự án là
`minigrep` để phân biệt nó với công cụ `grep` mà có thể bạn đã có sẵn trên hệ
thống của mình:

```console
$ cargo new minigrep
     Created binary (application) `minigrep` project
$ cd minigrep
```

Nhiệm vụ đầu tiên là làm cho `minigrep` nhận hai đối số dòng lệnh của nó: đường
dẫn file và một chuỗi cần tìm. Nghĩa là, chúng ta muốn có thể chạy chương trình
bằng `cargo run`, theo sau là hai dấu gạch ngang để báo rằng các đối số tiếp theo
là dành cho chương trình của chúng ta chứ không phải cho `cargo`, một chuỗi cần
tìm, và đường dẫn tới file cần tìm trong đó, như sau:

```console
$ cargo run -- searchstring example-filename.txt
```

Hiện tại, chương trình được tạo bởi `cargo new` chưa thể xử lý các đối số mà ta
truyền vào. Một số thư viện có sẵn trên [crates.io](https://crates.io/) có thể
giúp viết chương trình nhận đối số dòng lệnh, nhưng vì bạn chỉ mới đang học khái
niệm này, hãy tự mình triển khai khả năng đó.

### Đọc giá trị của các đối số

Để `minigrep` có thể đọc giá trị của các đối số dòng lệnh mà ta truyền vào, chúng
ta cần hàm `std::env::args` được cung cấp trong thư viện chuẩn của Rust. Hàm này
trả về một iterator của các đối số dòng lệnh được truyền cho `minigrep`. Chúng ta
sẽ tìm hiểu đầy đủ về iterator trong [Chương 13](ch13-00-functional-features.md).
Hiện tại, bạn chỉ cần biết hai chi tiết về iterator: iterator sinh ra một chuỗi
các giá trị, và ta có thể gọi method `collect` trên một iterator để biến nó thành
một collection, chẳng hạn một vector, chứa tất cả các phần tử mà iterator sinh ra.

Đoạn code trong Listing 12-1 cho phép chương trình `minigrep` của bạn đọc bất kỳ
đối số dòng lệnh nào được truyền vào và sau đó gom các giá trị vào một vector.

Tên file: src/main.rs

```rust
use std::env;

fn main() {
    let args: Vec<String> = env::args().collect();
    dbg!(args);
}
```

[Listing 12-1](#listing-12-1): Gom các đối số dòng lệnh vào một vector và in chúng ra

Đầu tiên, chúng ta đưa module `std::env` vào scope bằng một câu lệnh `use` để có
thể dùng hàm `args` của nó. Lưu ý rằng hàm `std::env::args` được lồng trong hai
cấp module. Như đã thảo luận ở [Chương
7](ch07-04-bringing-paths-into-scope-with-the-use-keyword.md#creating-idiomatic-use-paths), trong trường hợp hàm mong muốn
được lồng trong nhiều hơn một module, chúng ta chọn đưa module cha vào scope thay
vì đưa chính hàm đó vào. Làm như vậy, ta có thể dễ dàng dùng các hàm khác từ
`std::env`. Cách này cũng ít mơ hồ hơn so với thêm `use std::env::args` rồi gọi
hàm chỉ bằng `args`, vì `args` rất dễ bị nhầm với một hàm được định nghĩa trong
module hiện tại.

### Hàm `args` và Unicode không hợp lệ

Lưu ý rằng `std::env::args` sẽ panic nếu có bất kỳ đối số nào chứa Unicode không
hợp lệ. Nếu chương trình của bạn cần nhận các đối số chứa Unicode không hợp lệ,
hãy dùng `std::env::args_os` thay thế. Hàm đó trả về một iterator sinh ra các giá
trị `OsString` thay vì giá trị `String`. Ở đây chúng ta chọn dùng `std::env::args`
cho đơn giản vì giá trị `OsString` khác nhau theo từng nền tảng và phức tạp hơn
khi làm việc so với giá trị `String`.

Ở dòng đầu tiên của `main`, chúng ta gọi `env::args`, và ngay lập tức dùng
`collect` để biến iterator thành một vector chứa tất cả các giá trị mà iterator
sinh ra. Ta có thể dùng hàm `collect` để tạo ra nhiều loại collection khác nhau,
vì vậy chúng ta chú thích tường minh type của `args` để chỉ rõ rằng ta muốn một
vector các chuỗi. Mặc dù bạn rất hiếm khi cần chú thích type trong Rust, `collect`
là một hàm mà bạn thường xuyên cần chú thích vì Rust không thể tự suy luận loại
collection bạn muốn.

Cuối cùng, chúng ta in vector ra bằng macro debug. Hãy thử chạy code, trước tiên
không có đối số nào, sau đó với hai đối số:

```console
$ cargo run
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.61s
     Running `target/debug/minigrep`
[src/main.rs:5:5] args = [
    "target/debug/minigrep",
]
```

```console
$ cargo run -- needle haystack
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 1.57s
     Running `target/debug/minigrep needle haystack`
[src/main.rs:5:5] args = [
    "target/debug/minigrep",
    "needle",
    "haystack",
]
```

Lưu ý rằng giá trị đầu tiên trong vector là `"target/debug/minigrep"`, chính là
tên file binary của chúng ta. Điều này khớp với hành vi của danh sách đối số
trong C, cho phép chương trình dùng tên mà nó được gọi trong quá trình thực thi.
Việc truy cập được tên chương trình thường rất tiện trong trường hợp bạn muốn in
nó ra trong các thông báo hoặc thay đổi hành vi của chương trình dựa trên alias
dòng lệnh nào đã được dùng để gọi chương trình. Nhưng với mục đích của chương
này, chúng ta sẽ bỏ qua nó và chỉ lưu lại hai đối số mà ta cần.

### Lưu giá trị đối số vào biến

Chương trình hiện đã có thể truy cập các giá trị được chỉ định làm đối số dòng
lệnh. Giờ chúng ta cần lưu giá trị của hai đối số vào biến để có thể dùng các giá
trị đó trong suốt phần còn lại của chương trình. Ta làm điều đó trong Listing
12-2.

Tên file: src/main.rs

```rust
use std::env;

fn main() {
    let args: Vec<String> = env::args().collect();

    let query = &args[1];
    let file_path = &args[2];

    println!("Searching for {query}");
    println!("In file {file_path}");
}
```

[Listing 12-2](#listing-12-2): Tạo biến để giữ đối số truy vấn (query) và đối số đường dẫn file

Như ta đã thấy khi in vector, tên chương trình chiếm giá trị đầu tiên trong vector
tại `args[0]`, vì vậy chúng ta bắt đầu lấy đối số từ chỉ số 1. Đối số đầu tiên
mà `minigrep` nhận là chuỗi cần tìm, nên ta đặt một reference tới đối số đầu tiên
vào biến `query`. Đối số thứ hai sẽ là đường dẫn file, nên ta đặt một reference
tới đối số thứ hai vào biến `file_path`.

Chúng ta tạm thời in giá trị của các biến này ra để chứng minh rằng code đang hoạt
động đúng như ý định. Hãy chạy lại chương trình này với các đối số `test` và
`sample.txt`:

```console
$ cargo run -- test sample.txt
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.0s
     Running `target/debug/minigrep test sample.txt`
Searching for test
In file sample.txt
```

Tuyệt, chương trình đã chạy! Giá trị của các đối số ta cần đang được lưu vào đúng
các biến. Sau này chúng ta sẽ thêm phần xử lý lỗi để đối phó với một số tình
huống có thể gây lỗi, chẳng hạn khi người dùng không cung cấp đối số nào; còn bây
giờ, ta sẽ bỏ qua tình huống đó và chuyển sang thêm khả năng đọc file.
