<!-- source: https://doc.rust-lang.org/stable/book/ch07-02-defining-modules-to-control-scope-and-privacy.html -->

## Kiểm soát scope và tính riêng tư bằng module

Trong phần này, chúng ta sẽ nói về module và các phần khác của hệ thống module, cụ thể là *path* (đường dẫn), cho phép bạn đặt tên cho các item; từ khóa `use` đưa một path vào scope; và từ khóa `pub` để biến các item thành public. Chúng ta cũng sẽ bàn về từ khóa `as`, các package bên ngoài, và toán tử glob.

### Tóm tắt nhanh về module (cheat sheet)

Trước khi đi vào chi tiết về module và path, ở đây chúng tôi cung cấp một bản tham khảo nhanh về cách module, path, từ khóa `use` và từ khóa `pub` hoạt động trong compiler, và cách hầu hết các lập trình viên tổ chức code của họ. Chúng ta sẽ lần lượt đi qua các ví dụ cho từng quy tắc này trong suốt chương, nhưng đây là một nơi tuyệt vời để quay lại tham khảo khi cần nhắc lại cách module hoạt động.

- **Bắt đầu từ crate root**: Khi biên dịch một crate, đầu tiên compiler sẽ tìm trong file crate root (thường là *src/lib.rs* đối với library crate và *src/main.rs* đối với binary crate) để lấy code cần biên dịch.
- **Khai báo module**: Trong file crate root, bạn có thể khai báo các module mới; giả sử bạn khai báo một module “garden” bằng `mod garden;`. Compiler sẽ tìm code của module ở những nơi sau:
  - Viết trực tiếp (inline), bên trong cặp dấu ngoặc nhọn thay cho dấu chấm phẩy theo sau `mod garden`
  - Trong file *src/garden.rs*
  - Trong file *src/garden/mod.rs*
- **Khai báo submodule**: Trong bất kỳ file nào khác ngoài crate root, bạn có thể khai báo các submodule (module con). Ví dụ, bạn có thể khai báo `mod vegetables;` trong *src/garden.rs*. Compiler sẽ tìm code của submodule bên trong thư mục được đặt tên theo module cha, ở những nơi sau:
  - Viết trực tiếp (inline), ngay sau `mod vegetables`, bên trong cặp dấu ngoặc nhọn thay vì dấu chấm phẩy
  - Trong file *src/garden/vegetables.rs*
  - Trong file *src/garden/vegetables/mod.rs*
- **Path đến code trong module**: Một khi module đã là một phần của crate, bạn có thể tham chiếu đến code trong module đó từ bất kỳ đâu khác trong cùng crate, miễn là các quy tắc về tính riêng tư cho phép, bằng cách dùng path đến code đó. Ví dụ, một type `Asparagus` trong module vegetables của garden sẽ được tìm thấy tại `crate::garden::vegetables::Asparagus`.
- **Private và public**: Theo mặc định, code bên trong một module là private (riêng tư) đối với các module cha của nó. Để biến một module thành public, hãy khai báo nó bằng `pub mod` thay vì `mod`. Để các item bên trong một module public cũng trở thành public, hãy dùng `pub` trước phần khai báo của chúng.
- **Từ khóa `use`**: Bên trong một scope, từ khóa `use` tạo ra các lối tắt đến các item để giảm việc lặp lại những path dài. Trong bất kỳ scope nào có thể tham chiếu đến `crate::garden::vegetables::Asparagus`, bạn có thể tạo một lối tắt bằng `use crate::garden::vegetables::Asparagus;`, và từ đó trở đi bạn chỉ cần viết `Asparagus` để sử dụng type đó trong scope.

Ở đây, chúng ta tạo một binary crate tên là `backyard` để minh họa các quy tắc này. Thư mục của crate, cũng tên là *backyard*, chứa các file và thư mục sau:

```text
backyard
├── Cargo.lock
├── Cargo.toml
└── src
    ├── garden
    │   └── vegetables.rs
    ├── garden.rs
    └── main.rs
```

File crate root trong trường hợp này là *src/main.rs*, và nó chứa:

Tên file: src/main.rs

```rust
use crate::garden::vegetables::Asparagus;

pub mod garden;

fn main() {
    let plant = Asparagus {};
    println!("I'm growing {plant:?}!");
}
```

Dòng `pub mod garden;` bảo compiler đưa vào code mà nó tìm thấy trong *src/garden.rs*, đó là:

Tên file: src/garden.rs

```rust
pub mod vegetables;
```

Ở đây, `pub mod vegetables;` có nghĩa là code trong *src/garden/vegetables.rs* cũng được đưa vào. Code đó là:

```rust
#[derive(Debug)]
pub struct Asparagus {}
```

Bây giờ hãy đi vào chi tiết các quy tắc này và minh họa chúng trong thực tế!

### Nhóm các đoạn code liên quan vào module

*Module* cho phép chúng ta tổ chức code bên trong một crate để dễ đọc và dễ tái sử dụng. Module cũng cho phép chúng ta kiểm soát *tính riêng tư* (privacy) của các item, vì code bên trong một module mặc định là private. Các item private là những chi tiết triển khai nội bộ, không dành cho bên ngoài sử dụng. Chúng ta có thể chọn biến các module và những item bên trong chúng thành public, điều này để lộ chúng ra, cho phép code bên ngoài sử dụng và phụ thuộc vào chúng.

Ví dụ, hãy viết một library crate cung cấp chức năng của một nhà hàng. Chúng ta sẽ định nghĩa signature (chữ ký) của các hàm nhưng để trống phần thân của chúng, để tập trung vào việc tổ chức code thay vì vào việc triển khai một nhà hàng.

Trong ngành nhà hàng, một số khu vực của nhà hàng được gọi là front of house (khu phục vụ phía trước) và những khu vực khác là back of house (khu hậu cần phía sau). *Front of house* là nơi có khách hàng; nó bao gồm nơi nhân viên đón tiếp xếp chỗ cho khách, nhân viên phục vụ nhận order và thanh toán, và bartender pha đồ uống. *Back of house* là nơi các bếp trưởng và đầu bếp làm việc trong bếp, nhân viên rửa bát dọn dẹp, và quản lý làm công việc hành chính.

Để cấu trúc crate theo cách này, chúng ta có thể tổ chức các hàm của nó thành các module lồng nhau. Hãy tạo một thư viện mới tên là `restaurant` bằng cách chạy `cargo new restaurant --lib`. Sau đó, nhập code trong Listing 7-1 vào *src/lib.rs* để định nghĩa một số module và signature của hàm; đoạn code này là phần front of house.

Tên file: src/lib.rs

```rust
mod front_of_house {
    mod hosting {
        fn add_to_waitlist() {}

        fn seat_at_table() {}
    }

    mod serving {
        fn take_order() {}

        fn serve_order() {}

        fn take_payment() {}
    }
}
```

[Listing 7-1](#listing-7-1): Một module `front_of_house` chứa các module khác, và các module đó lại chứa các hàm

Chúng ta định nghĩa một module bằng từ khóa `mod` theo sau là tên của module (trong trường hợp này là `front_of_house`). Phần thân của module được đặt bên trong cặp dấu ngoặc nhọn. Bên trong module, chúng ta có thể đặt các module khác, như trong trường hợp này với các module `hosting` và `serving`. Module cũng có thể chứa định nghĩa của các item khác, chẳng hạn như struct, enum, hằng số, trait, và như trong Listing 7-1, các hàm.

Bằng cách dùng module, chúng ta có thể nhóm các định nghĩa liên quan lại với nhau và đặt tên cho lý do chúng liên quan với nhau. Các lập trình viên sử dụng code này có thể điều hướng trong code dựa theo các nhóm thay vì phải đọc qua toàn bộ các định nghĩa, giúp họ dễ dàng tìm thấy các định nghĩa liên quan đến mình hơn. Các lập trình viên thêm chức năng mới vào code này sẽ biết nên đặt code ở đâu để giữ cho chương trình được tổ chức gọn gàng.

Trước đó, chúng ta đã đề cập rằng *src/main.rs* và *src/lib.rs* được gọi là *crate root*. Lý do cho tên gọi này là vì nội dung của một trong hai file này tạo thành một module tên là `crate` ở gốc của cấu trúc module của crate, được gọi là *module tree* (cây module).

Listing 7-2 cho thấy module tree của cấu trúc trong Listing 7-1.

```text
crate
 └── front_of_house
     ├── hosting
     │   ├── add_to_waitlist
     │   └── seat_at_table
     └── serving
         ├── take_order
         ├── serve_order
         └── take_payment
```

[Listing 7-2](#listing-7-2): Module tree của code trong Listing 7-1

Cây này cho thấy một số module lồng bên trong các module khác như thế nào; ví dụ, `hosting` lồng bên trong `front_of_house`. Cây cũng cho thấy một số module là *anh em* (siblings), nghĩa là chúng được định nghĩa trong cùng một module; `hosting` và `serving` là anh em được định nghĩa bên trong `front_of_house`. Nếu module A được chứa bên trong module B, chúng ta nói rằng module A là *con* (child) của module B và module B là *cha* (parent) của module A. Hãy để ý rằng toàn bộ module tree có gốc nằm dưới module ngầm định tên là `crate`.

Module tree có thể khiến bạn liên tưởng đến cây thư mục của hệ thống file trên máy tính; đây là một phép so sánh rất chính xác! Giống như các thư mục trong hệ thống file, bạn dùng module để tổ chức code của mình. Và giống như các file trong một thư mục, chúng ta cần một cách để tìm các module của mình.
