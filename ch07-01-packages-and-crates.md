<!-- source: https://doc.rust-lang.org/stable/book/ch07-01-packages-and-crates.html -->

## Package và Crate

Những phần đầu tiên của hệ thống module mà chúng ta sẽ tìm hiểu là package và crate.

Một *crate* là lượng code nhỏ nhất mà compiler Rust xem xét tại một thời điểm. Ngay cả khi bạn chạy `rustc` thay vì `cargo` và truyền vào một file mã nguồn duy nhất (như chúng ta đã làm từ hồi [“Cơ bản về chương trình Rust”](ch01-02-hello-world.md#rust-program-basics) trong Chương 1), compiler vẫn coi file đó là một crate. Crate có thể chứa các module, và các module có thể được định nghĩa trong những file khác được biên dịch cùng với crate, như chúng ta sẽ thấy trong các phần tiếp theo.

Một crate có thể tồn tại ở một trong hai dạng: binary crate hoặc library crate. *Binary crate* là các chương trình mà bạn có thể biên dịch thành file thực thi để chạy, chẳng hạn như một chương trình dòng lệnh hoặc một server. Mỗi binary crate phải có một hàm tên là `main` định nghĩa những gì xảy ra khi file thực thi chạy. Tất cả các crate mà chúng ta tạo cho đến giờ đều là binary crate.

*Library crate* không có hàm `main`, và chúng không được biên dịch thành file thực thi. Thay vào đó, chúng định nghĩa các chức năng nhằm được chia sẻ giữa nhiều dự án. Ví dụ, crate `rand` mà chúng ta đã dùng ở [Chương 2](ch02-00-guessing-game-tutorial.md#generating-a-random-number) cung cấp chức năng sinh số ngẫu nhiên. Phần lớn thời gian khi các Rustacean nói “crate”, họ muốn nói đến library crate, và họ dùng từ “crate” thay thế qua lại với khái niệm lập trình chung là “thư viện” (library).

*Crate root* là một file mã nguồn mà compiler Rust bắt đầu từ đó và tạo thành module gốc (root module) của crate của bạn (chúng ta sẽ giải thích module chi tiết trong [“Kiểm soát scope và tính riêng tư bằng module”](ch07-02-defining-modules-to-control-scope-and-privacy.md)).

Một *package* là một gói gồm một hoặc nhiều crate cung cấp một tập hợp chức năng. Một package chứa file *Cargo.toml* mô tả cách build các crate đó. Bản thân Cargo thực ra là một package chứa binary crate cho công cụ dòng lệnh mà bạn vẫn dùng để build code của mình. Package Cargo cũng chứa một library crate mà binary crate kia phụ thuộc vào. Các dự án khác có thể phụ thuộc vào library crate của Cargo để dùng cùng logic mà công cụ dòng lệnh Cargo sử dụng.

Một package có thể chứa bao nhiêu binary crate tuỳ ý, nhưng tối đa chỉ một library crate. Một package phải chứa ít nhất một crate, dù đó là library crate hay binary crate.

Hãy cùng xem điều gì xảy ra khi chúng ta tạo một package. Đầu tiên, chúng ta nhập lệnh `cargo new my-project`:

```console
$ cargo new my-project
     Created binary (application) `my-project` package
$ ls my-project
Cargo.toml
src
$ ls my-project/src
main.rs
```

Sau khi chạy `cargo new my-project`, chúng ta dùng `ls` để xem Cargo tạo ra những gì. Trong thư mục *my-project*, có một file *Cargo.toml*, tạo cho chúng ta một package. Cũng có một thư mục *src* chứa *main.rs*. Hãy mở *Cargo.toml* trong trình soạn thảo văn bản và để ý rằng không hề có nhắc đến *src/main.rs*. Cargo tuân theo một quy ước rằng *src/main.rs* là crate root của một binary crate có cùng tên với package. Tương tự, Cargo biết rằng nếu thư mục package chứa *src/lib.rs*, thì package đó chứa một library crate có cùng tên với package, và *src/lib.rs* là crate root của nó. Cargo truyền các file crate root cho `rustc` để build thư viện hoặc binary.

Ở đây, chúng ta có một package chỉ chứa *src/main.rs*, nghĩa là nó chỉ chứa một binary crate tên là `my-project`. Nếu một package chứa cả *src/main.rs* và *src/lib.rs*, thì nó có hai crate: một binary và một library, cả hai đều có cùng tên với package. Một package có thể có nhiều binary crate bằng cách đặt các file vào thư mục *src/bin*: Mỗi file sẽ là một binary crate riêng biệt.
