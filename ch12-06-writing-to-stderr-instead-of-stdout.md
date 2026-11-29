<!-- source: https://doc.rust-lang.org/stable/book/ch12-06-writing-to-stderr-instead-of-stdout.html -->

## Chuyển hướng lỗi sang Standard Error

Hiện tại, chúng ta đang ghi toàn bộ output ra terminal bằng macro `println!`. Trong
hầu hết các terminal, có hai loại output: *standard output* (`stdout`) dành cho
thông tin chung và *standard error* (`stderr`) dành cho thông báo lỗi. Sự phân biệt
này cho phép người dùng chọn chuyển hướng output thành công của một chương trình
vào một file nhưng vẫn in các thông báo lỗi ra màn hình.

Macro `println!` chỉ có khả năng in ra standard output, vì vậy ta phải dùng thứ gì
đó khác để in ra standard error.

### Kiểm tra lỗi đang được ghi vào đâu

Trước tiên, hãy quan sát xem nội dung được `minigrep` in ra hiện đang được ghi vào
standard output như thế nào, bao gồm cả các thông báo lỗi mà ta muốn ghi vào
standard error thay vào đó. Ta sẽ làm điều này bằng cách chuyển hướng luồng standard
output vào một file trong khi cố ý gây ra một lỗi. Ta sẽ không chuyển hướng luồng
standard error, vì vậy mọi nội dung được gửi tới standard error sẽ tiếp tục hiển thị
trên màn hình.

Các chương trình dòng lệnh được kỳ vọng sẽ gửi thông báo lỗi tới luồng standard
error để ta vẫn có thể thấy thông báo lỗi trên màn hình ngay cả khi chuyển hướng
luồng standard output vào một file. Chương trình của chúng ta hiện chưa hoạt động
đúng chuẩn như vậy: ta sắp thấy rằng nó lại lưu output thông báo lỗi vào file!

Để minh họa hành vi này, chúng ta sẽ chạy chương trình với `>` và đường dẫn file,
*output.txt*, mà ta muốn chuyển hướng luồng standard output tới. Ta sẽ không truyền
đối số nào, điều này sẽ gây ra lỗi:

```console
$ cargo run > output.txt
```

Cú pháp `>` báo cho shell ghi nội dung của standard output vào *output.txt* thay vì
ra màn hình. Ta đã không thấy thông báo lỗi mong đợi được in ra màn hình, nghĩa là
nó hẳn đã nằm trong file. Đây là nội dung của *output.txt*:

```text
Problem parsing arguments: not enough arguments
```

Đúng vậy, thông báo lỗi của chúng ta đang được in ra standard output. Sẽ hữu ích hơn
nhiều nếu các thông báo lỗi như thế này được in ra standard error, để chỉ dữ liệu
từ một lần chạy thành công mới nằm trong file. Chúng ta sẽ thay đổi điều đó.

### In lỗi ra Standard Error

Chúng ta sẽ dùng đoạn code trong Listing 12-24 để thay đổi cách in thông báo lỗi.
Nhờ việc refactor đã làm trước đó trong chương này, toàn bộ code in thông báo lỗi
đều nằm trong một hàm, `main`. Thư viện chuẩn cung cấp macro `eprintln!` in ra luồng
standard error, vì vậy hãy đổi hai chỗ đang gọi `println!` để in lỗi sang dùng
`eprintln!`.

Tên file: src/main.rs

```rust
fn main() {
    let args: Vec<String> = env::args().collect();

    let config = Config::build(&args).unwrap_or_else(|err| {
        eprintln!("Problem parsing arguments: {err}");
        process::exit(1);
    });

    if let Err(e) = run(config) {
        eprintln!("Application error: {e}");
        process::exit(1);
    }
}
```

[Listing 12-24](#listing-12-24): Ghi thông báo lỗi ra standard error thay vì standard output bằng `eprintln!`

Bây giờ hãy chạy lại chương trình theo cùng cách, không có đối số nào và chuyển
hướng standard output bằng `>`:

```console
$ cargo run > output.txt
Problem parsing arguments: not enough arguments
```

Giờ ta thấy lỗi trên màn hình và *output.txt* không chứa gì, đó chính là hành vi
mà ta mong đợi ở các chương trình dòng lệnh.

Hãy chạy lại chương trình với các đối số không gây lỗi nhưng vẫn chuyển hướng
standard output vào một file, như sau:

```console
$ cargo run -- to poem.txt > output.txt
```

Ta sẽ không thấy output nào trên terminal, và *output.txt* sẽ chứa kết quả của
chúng ta:

Tên file: output.txt

```text
Are you nobody, too?
How dreary to be somebody!
```

Điều này chứng minh rằng giờ chúng ta đang dùng standard output cho output thành
công và standard error cho output lỗi một cách phù hợp.

## Tóm tắt

Chương này đã ôn lại một số khái niệm chính mà bạn đã học cho đến giờ và trình bày
cách thực hiện các thao tác I/O phổ biến trong Rust. Bằng cách dùng đối số dòng
lệnh, file, biến môi trường, và macro `eprintln!` để in lỗi, giờ bạn đã sẵn sàng
viết các ứng dụng dòng lệnh. Kết hợp với các khái niệm ở những chương trước, code
của bạn sẽ được tổ chức tốt, lưu trữ dữ liệu hiệu quả trong các cấu trúc dữ liệu phù
hợp, xử lý lỗi gọn gàng, và được test kỹ lưỡng.

Tiếp theo, chúng ta sẽ khám phá một số tính năng của Rust chịu ảnh hưởng từ các ngôn
ngữ hàm (functional language): closure và iterator.
