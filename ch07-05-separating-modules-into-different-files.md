<!-- source: https://doc.rust-lang.org/stable/book/ch07-05-separating-modules-into-different-files.html -->

## Tách module ra các file khác nhau

Cho đến giờ, tất cả các ví dụ trong chương này đều định nghĩa nhiều module trong một file. Khi các module trở nên lớn, bạn có thể muốn di chuyển phần định nghĩa của chúng sang một file riêng để code dễ điều hướng hơn.

Ví dụ, hãy bắt đầu từ code trong Listing 7-17 có nhiều module về nhà hàng. Chúng ta sẽ tách các module ra thành các file thay vì để tất cả module được định nghĩa trong file crate root. Trong trường hợp này, file crate root là *src/lib.rs*, nhưng quy trình này cũng áp dụng được với các binary crate có file crate root là *src/main.rs*.

Đầu tiên, chúng ta sẽ tách module `front_of_house` ra file riêng của nó. Hãy xoá code bên trong cặp dấu ngoặc nhọn của module `front_of_house`, chỉ để lại phần khai báo `mod front_of_house;`, để *src/lib.rs* chứa code như trong Listing 7-21. Lưu ý rằng code này sẽ không biên dịch được cho đến khi chúng ta tạo file *src/front\_of\_house.rs* trong Listing 7-22.

Tên file: src/lib.rs

```rust
mod front_of_house;

pub use crate::front_of_house::hosting;

pub fn eat_at_restaurant() {
    hosting::add_to_waitlist();
}
```

[Listing 7-21](#listing-7-21): Khai báo module `front_of_house` mà phần thân sẽ nằm trong *src/front\_of\_house.rs*

Tiếp theo, đặt đoạn code vốn nằm trong cặp dấu ngoặc nhọn vào một file mới tên là *src/front\_of\_house.rs*, như trong Listing 7-22. Compiler biết phải tìm trong file này vì nó đã gặp phần khai báo module trong crate root với tên `front_of_house`.

Tên file: src/front\_of\_house.rs

```rust
pub mod hosting {
    pub fn add_to_waitlist() {}
}
```

[Listing 7-22](#listing-7-22): Các định nghĩa bên trong module `front_of_house` trong *src/front\_of\_house.rs*

Lưu ý rằng bạn chỉ cần nạp một file bằng khai báo `mod` *một lần* trong module tree. Một khi compiler biết file đó là một phần của dự án (và biết code nằm ở đâu trong module tree nhờ vị trí bạn đặt câu lệnh `mod`), các file khác trong dự án nên tham chiếu đến code của file đã nạp bằng một path đến nơi nó được khai báo, như đã trình bày trong phần [“Path để tham chiếu đến một item trong module tree”](ch07-03-paths-for-referring-to-an-item-in-the-module-tree.md). Nói cách khác, `mod` *không phải* là một thao tác “include” mà bạn có thể đã thấy trong các ngôn ngữ lập trình khác.

Tiếp theo, chúng ta sẽ tách module `hosting` ra file riêng của nó. Quá trình này hơi khác một chút vì `hosting` là module con của `front_of_house`, chứ không phải của module gốc. Chúng ta sẽ đặt file của `hosting` vào một thư mục mới được đặt tên theo các tổ tiên của nó trong module tree, trong trường hợp này là *src/front\_of\_house*.

Để bắt đầu di chuyển `hosting`, chúng ta sửa *src/front\_of\_house.rs* để chỉ chứa phần khai báo của module `hosting`:

Tên file: src/front\_of\_house.rs

```rust
pub mod hosting;
```

Sau đó, chúng ta tạo thư mục *src/front\_of\_house* và một file *hosting.rs* để chứa các định nghĩa được viết trong module `hosting`:

Tên file: src/front\_of\_house/hosting.rs

```rust
pub fn add_to_waitlist() {}
```

Nếu thay vào đó chúng ta đặt *hosting.rs* trong thư mục *src*, compiler sẽ cho rằng code của *hosting.rs* nằm trong một module `hosting` được khai báo trong crate root, chứ không phải được khai báo là con của module `front_of_house`. Các quy tắc của compiler về việc kiểm tra file nào cho code của module nào có nghĩa là các thư mục và file sẽ khớp sát hơn với module tree.

### Các đường dẫn file thay thế

Cho đến giờ chúng ta đã đề cập đến các đường dẫn file idiomatic nhất mà compiler Rust sử dụng, nhưng Rust cũng hỗ trợ một kiểu đường dẫn file cũ hơn. Với một module tên là `front_of_house` được khai báo trong crate root, compiler sẽ tìm code của module ở:

- *src/front\_of\_house.rs* (cách chúng ta đã đề cập)
- *src/front\_of\_house/mod.rs* (kiểu cũ hơn, đường dẫn vẫn được hỗ trợ)

Với một module tên là `hosting` là submodule của `front_of_house`, compiler sẽ tìm code của module ở:

- *src/front\_of\_house/hosting.rs* (cách chúng ta đã đề cập)
- *src/front\_of\_house/hosting/mod.rs* (kiểu cũ hơn, đường dẫn vẫn được hỗ trợ)

Nếu bạn dùng cả hai kiểu cho cùng một module, bạn sẽ gặp lỗi compiler. Việc dùng lẫn cả hai kiểu cho các module khác nhau trong cùng một dự án là được phép, nhưng có thể gây bối rối cho những người điều hướng trong dự án của bạn.

Nhược điểm chính của kiểu dùng các file tên *mod.rs* là dự án của bạn có thể kết thúc với rất nhiều file tên *mod.rs*, điều này có thể gây rối khi bạn mở chúng cùng lúc trong trình soạn thảo.

Chúng ta đã di chuyển code của mỗi module sang một file riêng, và module tree vẫn giữ nguyên. Các lời gọi hàm trong `eat_at_restaurant` sẽ hoạt động mà không cần sửa đổi gì, mặc dù các định nghĩa nằm ở các file khác nhau. Kỹ thuật này cho phép bạn di chuyển module sang file mới khi chúng lớn dần lên.

Lưu ý rằng câu lệnh `pub use crate::front_of_house::hosting` trong *src/lib.rs* cũng không thay đổi, và `use` cũng không hề ảnh hưởng đến việc những file nào được biên dịch như một phần của crate. Từ khóa `mod` khai báo module, và Rust tìm trong file có cùng tên với module để lấy code thuộc về module đó.

## Tóm tắt

Rust cho phép bạn chia một package thành nhiều crate và một crate thành các module, để bạn có thể tham chiếu đến các item được định nghĩa trong một module từ một module khác. Bạn có thể làm điều này bằng cách chỉ định absolute path hoặc relative path. Các path này có thể được đưa vào scope bằng câu lệnh `use` để bạn có thể dùng path ngắn hơn khi sử dụng item nhiều lần trong scope đó. Code của module mặc định là private, nhưng bạn có thể biến các định nghĩa thành public bằng cách thêm từ khóa `pub`.

Trong chương tiếp theo, chúng ta sẽ xem xét một số cấu trúc dữ liệu collection trong thư viện chuẩn mà bạn có thể dùng trong code được tổ chức gọn gàng của mình.
