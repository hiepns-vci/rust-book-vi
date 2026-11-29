<!-- source: https://doc.rust-lang.org/stable/book/ch01-01-installation.html -->

## Cài đặt

Bước đầu tiên là cài đặt Rust. Chúng ta sẽ tải Rust thông qua `rustup`, một
công cụ dòng lệnh để quản lý các phiên bản Rust và các công cụ liên quan. Bạn sẽ cần
kết nối internet để tải về.

Lưu ý: Nếu vì lý do nào đó bạn không muốn dùng `rustup`, vui lòng xem
[trang Other Rust Installation Methods](https://forge.rust-lang.org/infra/other-installation-methods.html) để biết thêm các lựa chọn khác.

Các bước sau đây sẽ cài đặt phiên bản stable mới nhất của compiler Rust.
Những đảm bảo về tính ổn định của Rust bảo đảm rằng mọi ví dụ trong sách
compile được sẽ tiếp tục compile được với các phiên bản Rust mới hơn. Output có thể
khác đôi chút giữa các phiên bản vì Rust thường xuyên cải thiện thông báo lỗi và
cảnh báo. Nói cách khác, bất kỳ phiên bản Rust stable mới hơn nào bạn cài đặt bằng
các bước này đều sẽ hoạt động như mong đợi với nội dung của cuốn sách này.

### Ký hiệu dòng lệnh

Trong chương này và xuyên suốt cuốn sách, chúng tôi sẽ trình bày một số lệnh dùng trong
terminal. Những dòng bạn cần nhập vào terminal đều bắt đầu bằng `$`. Bạn
không cần gõ ký tự `$`; đó là dấu nhắc dòng lệnh được hiển thị để
đánh dấu điểm bắt đầu của mỗi lệnh. Những dòng không bắt đầu bằng `$` thường
hiển thị output của lệnh trước đó. Ngoài ra, các ví dụ dành riêng cho PowerShell
sẽ dùng `>` thay vì `$`.

### Cài đặt `rustup` trên Linux hoặc macOS

Nếu bạn đang dùng Linux hoặc macOS, hãy mở terminal và nhập lệnh sau:

```console
$ curl --proto '=https' --tlsv1.2 https://sh.rustup.rs -sSf | sh
```

Lệnh này tải về một script và bắt đầu cài đặt công cụ `rustup`,
công cụ sẽ cài đặt phiên bản stable mới nhất của Rust. Bạn có thể được yêu cầu
nhập mật khẩu. Nếu cài đặt thành công, dòng sau sẽ xuất hiện:

```text
Rust is installed now. Great!
```

Bạn cũng sẽ cần một *linker*, là một chương trình mà Rust dùng để ghép các
output đã compile thành một file. Rất có thể bạn đã có sẵn một linker. Nếu bạn gặp
lỗi linker, bạn nên cài đặt một compiler C, thứ thường đi kèm với một
linker. Một compiler C cũng hữu ích vì một số package Rust phổ biến phụ thuộc vào
code C và sẽ cần một compiler C.

Trên macOS, bạn có thể có được một compiler C bằng cách chạy:

```console
$ xcode-select --install
```

Người dùng Linux nói chung nên cài đặt GCC hoặc Clang, theo tài liệu của
bản phân phối (distribution) mình dùng. Ví dụ, nếu bạn dùng Ubuntu, bạn có thể cài đặt
package `build-essential`.

### Cài đặt `rustup` trên Windows

Trên Windows, hãy truy cập <https://www.rust-lang.org/tools/install> và làm theo hướng dẫn để cài đặt Rust. Tại một thời điểm trong quá trình
cài đặt, bạn sẽ được yêu cầu cài đặt Visual Studio. Nó cung cấp một
linker và các thư viện native cần thiết để compile chương trình. Nếu bạn cần thêm
trợ giúp với bước này, hãy xem
<https://rust-lang.github.io/rustup/installation/windows-msvc.html>.

Phần còn lại của cuốn sách này sử dụng các lệnh hoạt động được trên cả *cmd.exe* và PowerShell.
Nếu có những khác biệt cụ thể, chúng tôi sẽ giải thích nên dùng cái nào.

### Xử lý sự cố

Để kiểm tra xem bạn đã cài đặt Rust đúng cách chưa, hãy mở một shell và nhập
dòng này:

```console
$ rustc --version
```

Bạn sẽ thấy số phiên bản, commit hash và ngày commit của phiên bản stable
mới nhất đã được phát hành, theo định dạng sau:

```text
rustc x.y.z (abcabcabc yyyy-mm-dd)
```

Nếu bạn thấy thông tin này, bạn đã cài đặt Rust thành công! Nếu bạn không
thấy thông tin này, hãy kiểm tra xem Rust có nằm trong biến hệ thống `%PATH%` của bạn hay không
như sau.

Trong Windows CMD, dùng:

```console
> echo %PATH%
```

Trong PowerShell, dùng:

```powershell
> echo $env:Path
```

Trong Linux và macOS, dùng:

```console
$ echo $PATH
```

Nếu tất cả đều đúng mà Rust vẫn không hoạt động, có nhiều
nơi bạn có thể nhận được trợ giúp. Hãy tìm hiểu cách liên lạc với các Rustacean khác (một
biệt danh ngộ nghĩnh mà chúng tôi tự gọi mình) trên [trang cộng đồng](https://www.rust-lang.org/community).

### Cập nhật và gỡ cài đặt

Khi Rust đã được cài đặt qua `rustup`, việc cập nhật lên phiên bản mới phát hành rất
dễ dàng. Từ shell của bạn, chạy script cập nhật sau:

```console
$ rustup update
```

Để gỡ cài đặt Rust và `rustup`, chạy script gỡ cài đặt sau từ
shell của bạn:

```console
$ rustup self uninstall
```

### Đọc tài liệu cục bộ

Bản cài đặt Rust cũng bao gồm một bản sao cục bộ của tài liệu để
bạn có thể đọc offline. Chạy `rustup doc` để mở tài liệu cục bộ
trong trình duyệt của bạn.

Bất cứ khi nào một type hoặc hàm được thư viện chuẩn cung cấp mà bạn không
chắc nó làm gì hay cách dùng nó, hãy dùng tài liệu giao diện lập trình ứng dụng
(API) để tìm hiểu!

### Sử dụng trình soạn thảo văn bản và IDE

Cuốn sách này không đặt ra giả định nào về công cụ bạn dùng để viết code Rust.
Hầu như bất kỳ trình soạn thảo văn bản nào cũng làm được việc! Tuy nhiên, nhiều trình soạn thảo văn bản và
môi trường phát triển tích hợp (IDE) có hỗ trợ sẵn cho Rust. Bạn
luôn có thể tìm thấy một danh sách khá cập nhật về nhiều trình soạn thảo và IDE trên [trang
công cụ](https://www.rust-lang.org/tools) của website Rust.

### Làm việc offline với cuốn sách này

Trong một số ví dụ, chúng ta sẽ dùng các package Rust ngoài thư viện chuẩn. Để
thực hành những ví dụ đó, bạn sẽ cần có kết nối internet
hoặc đã tải trước các dependency đó. Để tải trước các
dependency, bạn có thể chạy các lệnh sau. (Chúng tôi sẽ giải thích chi tiết
`cargo` là gì và mỗi lệnh này làm gì ở phần sau.)

```console
$ cargo new get-dependencies
$ cd get-dependencies
$ cargo add rand@0.10.1 trpl@0.2.0
```

Thao tác này sẽ cache các bản tải về của những package này để bạn sẽ không cần
tải chúng lại sau này. Khi đã chạy lệnh này, bạn không cần giữ lại
thư mục `get-dependencies`. Nếu bạn đã chạy lệnh này, bạn có thể dùng
flag `--offline` với tất cả các lệnh `cargo` trong phần còn lại của cuốn sách để dùng các
phiên bản đã cache này thay vì cố gắng truy cập mạng.
