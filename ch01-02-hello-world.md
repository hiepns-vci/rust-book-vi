<!-- source: https://doc.rust-lang.org/stable/book/ch01-02-hello-world.html -->

## Hello, World!

Giờ bạn đã cài đặt Rust, đã đến lúc viết chương trình Rust đầu tiên của bạn.
Theo truyền thống, khi học một ngôn ngữ mới, người ta sẽ viết một chương trình nhỏ
in ra dòng chữ `Hello, world!` lên màn hình, vì vậy chúng ta cũng sẽ làm như thế ở đây!

Lưu ý: Cuốn sách này giả định bạn đã quen thuộc ở mức cơ bản với dòng lệnh. Rust không
đặt ra yêu cầu cụ thể nào về việc bạn soạn thảo, dùng công cụ gì hay code của bạn nằm ở đâu, vì vậy
nếu bạn thích dùng IDE thay vì dòng lệnh, cứ thoải mái dùng
IDE yêu thích của mình. Nhiều IDE hiện nay đã hỗ trợ Rust ở một mức độ nào đó; hãy xem
tài liệu của IDE để biết chi tiết. Nhóm Rust đã tập trung vào việc mang lại sự hỗ trợ
IDE tuyệt vời thông qua `rust-analyzer`. Xem [Phụ lục D](appendix-04-useful-development-tools.md)
để biết thêm chi tiết.

### Thiết lập thư mục dự án

Bạn sẽ bắt đầu bằng việc tạo một thư mục để lưu code Rust. Với Rust, code của bạn nằm ở đâu
không quan trọng, nhưng với các bài tập và dự án trong cuốn sách này,
chúng tôi gợi ý tạo một thư mục *projects* trong thư mục home của bạn và giữ tất cả
các dự án của bạn ở đó.

Mở một terminal và nhập các lệnh sau để tạo thư mục *projects*
và một thư mục cho dự án “Hello, world!” bên trong thư mục *projects*.

Với Linux, macOS và PowerShell trên Windows, nhập như sau:

```console
$ mkdir ~/projects
$ cd ~/projects
$ mkdir hello_world
$ cd hello_world
```

Với Windows CMD, nhập như sau:

```cmd
> mkdir "%USERPROFILE%\projects"
> cd /d "%USERPROFILE%\projects"
> mkdir hello_world
> cd hello_world
```

### Những điều cơ bản về chương trình Rust

Tiếp theo, tạo một file nguồn mới và đặt tên là *main.rs*. File Rust luôn kết thúc bằng
phần mở rộng *.rs*. Nếu bạn dùng nhiều hơn một từ trong tên file,
quy ước là dùng dấu gạch dưới để phân tách chúng. Ví dụ, dùng
*hello\_world.rs* thay vì *helloworld.rs*.

Bây giờ hãy mở file *main.rs* bạn vừa tạo và nhập code trong Listing 1-1.

Tên file: main.rs

```rust
fn main() {
    println!("Hello, world!");
}
```

[Listing 1-1](#listing-1-1): Một chương trình in ra `Hello, world!`

Lưu file và quay lại cửa sổ terminal của bạn trong thư mục
*~/projects/hello\_world*. Trên Linux hoặc macOS, nhập các lệnh
sau để compile và chạy file:

```console
$ rustc main.rs
$ ./main
Hello, world!
```

Trên Windows, nhập lệnh `.\main` thay vì `./main`:

```powershell
> rustc main.rs
> .\main
Hello, world!
```

Bất kể hệ điều hành của bạn là gì, chuỗi `Hello, world!` sẽ được in ra
terminal. Nếu bạn không thấy output này, hãy quay lại tham khảo phần
[“Xử lý sự cố”](ch01-01-installation.md#troubleshooting) của mục
Cài đặt để biết cách nhận trợ giúp.

Nếu `Hello, world!` đã được in ra, xin chúc mừng! Bạn đã chính thức viết một chương trình
Rust. Điều đó biến bạn thành một lập trình viên Rust—chào mừng bạn!

### Giải phẫu một chương trình Rust

Hãy cùng xem lại chi tiết chương trình “Hello, world!” này. Đây là mảnh ghép đầu tiên của
câu đố:

```rust
fn main() {

}
```

Những dòng này định nghĩa một hàm có tên `main`. Hàm `main` rất đặc biệt: Nó
luôn là đoạn code đầu tiên chạy trong mọi chương trình Rust thực thi được. Ở đây, dòng
đầu tiên khai báo một hàm tên `main` không có tham số và không trả về
gì cả. Nếu có tham số, chúng sẽ được đặt bên trong cặp ngoặc tròn (`()`).

Thân hàm được bao bọc trong `{}`. Rust yêu cầu dấu ngoặc nhọn bao quanh mọi
thân hàm. Một phong cách tốt là đặt dấu ngoặc nhọn mở trên cùng
dòng với khai báo hàm, thêm một khoảng trắng ở giữa.

Lưu ý: Nếu bạn muốn tuân theo một phong cách chuẩn xuyên suốt các dự án Rust, bạn có thể
dùng một công cụ định dạng tự động tên là `rustfmt` để định dạng code của bạn theo một
phong cách nhất định (tìm hiểu thêm về `rustfmt` trong
[Phụ lục D](appendix-04-useful-development-tools.md)). Nhóm Rust đã đưa công cụ này
vào bản phân phối Rust chuẩn, giống như `rustc`, nên nó hẳn đã được
cài đặt sẵn trên máy tính của bạn!

Thân của hàm `main` chứa đoạn code sau:

```rust
println!("Hello, world!");
```

Dòng này làm toàn bộ công việc trong chương trình nhỏ này: Nó in văn bản ra
màn hình. Có ba chi tiết quan trọng cần chú ý ở đây.

Thứ nhất, `println!` gọi một macro của Rust. Nếu thay vào đó nó gọi một hàm, nó
sẽ được viết là `println` (không có `!`). Macro trong Rust là một cách để viết
code sinh ra code nhằm mở rộng cú pháp Rust, và chúng ta sẽ thảo luận về chúng
chi tiết hơn trong [Chương 20](ch20-05-macros.md). Hiện tại, bạn chỉ cần
biết rằng việc dùng `!` nghĩa là bạn đang gọi một macro thay vì một hàm
thông thường, và macro không phải lúc nào cũng tuân theo những quy tắc giống như hàm.

Thứ hai, bạn thấy chuỗi `"Hello, world!"`. Chúng ta truyền chuỗi này làm đối số
cho `println!`, và chuỗi được in ra màn hình.

Thứ ba, chúng ta kết thúc dòng bằng một dấu chấm phẩy (`;`), cho biết rằng
biểu thức này đã kết thúc và biểu thức tiếp theo sẵn sàng bắt đầu. Phần lớn các dòng code Rust
kết thúc bằng dấu chấm phẩy.

### Compile và thực thi

Bạn vừa chạy một chương trình mới tạo, vậy hãy cùng xem xét từng bước trong
quá trình đó.

Trước khi chạy một chương trình Rust, bạn phải compile nó với compiler Rust bằng cách
nhập lệnh `rustc` và truyền cho nó tên file nguồn của bạn, như
sau:

```console
$ rustc main.rs
```

Nếu bạn có nền tảng C hoặc C++, bạn sẽ nhận thấy điều này tương tự với `gcc`
hoặc `clang`. Sau khi compile thành công, Rust xuất ra một file binary thực thi được.

Trên Linux, macOS và PowerShell trên Windows, bạn có thể thấy file thực thi bằng cách
nhập lệnh `ls` trong shell của bạn:

```console
$ ls
main  main.rs
```

Trên Linux và macOS, bạn sẽ thấy hai file. Với PowerShell trên Windows, bạn sẽ
thấy ba file giống như khi dùng CMD. Với CMD trên Windows, bạn
sẽ nhập như sau:

```cmd
> dir /B %= the /B option says to only show the file names =%
main.exe
main.pdb
main.rs
```

Kết quả này hiển thị file mã nguồn có phần mở rộng *.rs*, file thực thi
(*main.exe* trên Windows, nhưng là *main* trên tất cả các nền tảng khác), và, khi dùng
Windows, một file chứa thông tin debug với phần mở rộng *.pdb*.
Từ đây, bạn chạy file *main* hoặc *main.exe*, như sau:

```console
$ ./main # or .\main on Windows
```

Nếu *main.rs* của bạn là chương trình “Hello, world!”, dòng này sẽ in `Hello, world!` ra terminal của bạn.

Nếu bạn quen thuộc hơn với một ngôn ngữ động, chẳng hạn như Ruby, Python hoặc
JavaScript, có thể bạn chưa quen với việc compile và chạy một chương trình như
hai bước riêng biệt. Rust là một ngôn ngữ *biên dịch trước* (ahead-of-time compiled), nghĩa là bạn có thể
compile một chương trình và đưa file thực thi cho người khác, và họ có thể chạy nó
ngay cả khi không cài đặt Rust. Nếu bạn đưa cho ai đó một file *.rb*, *.py* hoặc
*.js*, họ cần cài đặt một implementation của Ruby, Python hoặc JavaScript
(tương ứng). Nhưng trong những ngôn ngữ đó, bạn chỉ cần một lệnh để
compile và chạy chương trình. Mọi thứ trong thiết kế ngôn ngữ đều là sự đánh đổi.

Chỉ compile bằng `rustc` thì ổn với các chương trình đơn giản, nhưng khi dự án của bạn
lớn dần, bạn sẽ muốn quản lý tất cả các tuỳ chọn và giúp việc chia sẻ
code trở nên dễ dàng. Tiếp theo, chúng tôi sẽ giới thiệu với bạn công cụ Cargo, thứ sẽ giúp bạn viết
các chương trình Rust trong thực tế.
