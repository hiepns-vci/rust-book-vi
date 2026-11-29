<!-- source: https://doc.rust-lang.org/stable/book/ch07-04-bringing-paths-into-scope-with-the-use-keyword.html -->

## Đưa path vào scope bằng từ khóa `use`

Việc phải viết ra đầy đủ path để gọi hàm có thể khiến bạn cảm thấy bất tiện và lặp đi lặp lại. Trong Listing 7-7, dù chúng ta chọn absolute path hay relative path đến hàm `add_to_waitlist`, mỗi lần muốn gọi `add_to_waitlist` chúng ta đều phải chỉ định cả `front_of_house` và `hosting`. May mắn thay, có một cách để đơn giản hoá quá trình này: Chúng ta có thể tạo một lối tắt đến một path bằng từ khóa `use` một lần, rồi dùng tên ngắn hơn ở mọi chỗ khác trong scope.

Trong Listing 7-11, chúng ta đưa module `crate::front_of_house::hosting` vào scope của hàm `eat_at_restaurant`, để chỉ cần chỉ định `hosting::add_to_waitlist` là có thể gọi hàm `add_to_waitlist` trong `eat_at_restaurant`.

Tên file: src/lib.rs

```rust
mod front_of_house {
    pub mod hosting {
        pub fn add_to_waitlist() {}
    }
}

use crate::front_of_house::hosting;

pub fn eat_at_restaurant() {
    hosting::add_to_waitlist();
}
```

[Listing 7-11](#listing-7-11): Đưa một module vào scope bằng `use`

Thêm `use` và một path vào một scope cũng tương tự như tạo một symbolic link trong hệ thống file. Bằng cách thêm `use crate::front_of_house::hosting` vào crate root, `hosting` giờ đây là một tên hợp lệ trong scope đó, giống như thể module `hosting` đã được định nghĩa trong crate root. Các path được đưa vào scope bằng `use` cũng được kiểm tra tính riêng tư, giống như mọi path khác.

Lưu ý rằng `use` chỉ tạo lối tắt cho đúng scope cụ thể nơi câu lệnh `use` xuất hiện. Listing 7-12 di chuyển hàm `eat_at_restaurant` vào một module con mới tên là `customer`, khi đó đây là một scope khác với câu lệnh `use`, nên phần thân hàm sẽ không biên dịch được.

Tên file: src/lib.rs

```rust
mod front_of_house {
    pub mod hosting {
        pub fn add_to_waitlist() {}
    }
}

use crate::front_of_house::hosting;

mod customer {
    pub fn eat_at_restaurant() {
        hosting::add_to_waitlist();
    }
}
```

[Listing 7-12](#listing-7-12): Một câu lệnh `use` chỉ áp dụng trong scope mà nó nằm trong đó.

Lỗi compiler cho thấy lối tắt không còn áp dụng bên trong module `customer` nữa:

```console
$ cargo build
   Compiling restaurant v0.1.0 (file:///projects/restaurant)
error[E0433]: cannot find module or crate `hosting` in this scope
  --> src/lib.rs:11:9
   |
11 |         hosting::add_to_waitlist();
   |         ^^^^^^^ use of unresolved module or unlinked crate `hosting`
   |
   = help: if you wanted to use a crate named `hosting`, use `cargo add hosting` to add it to your `Cargo.toml`
help: consider importing this module through its public re-export
   |
10 +     use crate::hosting;
   |

warning: unused import: `crate::front_of_house::hosting`
 --> src/lib.rs:7:5
  |
7 | use crate::front_of_house::hosting;
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
  = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

For more information about this error, try `rustc --explain E0433`.
warning: `restaurant` (lib) generated 1 warning
error: could not compile `restaurant` (lib) due to 1 previous error; 1 warning emitted
```

Hãy để ý rằng còn có một cảnh báo cho biết `use` không còn được sử dụng trong scope của nó nữa! Để khắc phục vấn đề này, hãy di chuyển cả `use` vào bên trong module `customer`, hoặc tham chiếu đến lối tắt trong module cha bằng `super::hosting` từ bên trong module con `customer`.

### Tạo các path `use` theo phong cách idiomatic

Trong Listing 7-11, có thể bạn đã thắc mắc tại sao chúng ta chỉ định `use crate::front_of_house::hosting` rồi gọi `hosting::add_to_waitlist` trong `eat_at_restaurant`, thay vì chỉ định path của `use` đi thẳng đến hàm `add_to_waitlist` để đạt được cùng kết quả, như trong Listing 7-13.

Tên file: src/lib.rs

```rust
mod front_of_house {
    pub mod hosting {
        pub fn add_to_waitlist() {}
    }
}

use crate::front_of_house::hosting::add_to_waitlist;

pub fn eat_at_restaurant() {
    add_to_waitlist();
}
```

[Listing 7-13](#listing-7-13): Đưa hàm `add_to_waitlist` vào scope bằng `use`, cách này không theo phong cách idiomatic

Mặc dù cả Listing 7-11 và Listing 7-13 đều thực hiện cùng một việc, Listing 7-11 mới là cách idiomatic (đúng phong cách quen thuộc của Rust) để đưa một hàm vào scope bằng `use`. Đưa module cha của hàm vào scope bằng `use` nghĩa là chúng ta phải chỉ định module cha khi gọi hàm. Việc chỉ định module cha khi gọi hàm làm rõ rằng hàm đó không được định nghĩa cục bộ, đồng thời vẫn giảm thiểu việc lặp lại path đầy đủ. Code trong Listing 7-13 không rõ ràng về việc `add_to_waitlist` được định nghĩa ở đâu.

Mặt khác, khi đưa struct, enum và các item khác vào bằng `use`, cách idiomatic là chỉ định path đầy đủ. Listing 7-14 cho thấy cách idiomatic để đưa struct `HashMap` của thư viện chuẩn vào scope của một binary crate.

Tên file: src/main.rs

```rust
use std::collections::HashMap;

fn main() {
    let mut map = HashMap::new();
    map.insert(1, 2);
}
```

[Listing 7-14](#listing-7-14): Đưa `HashMap` vào scope theo cách idiomatic

Không có lý do gì đặc biệt mạnh mẽ đằng sau quy ước này: Nó chỉ là quy ước đã hình thành, và mọi người đã quen đọc và viết code Rust theo cách này.

Ngoại lệ của quy ước này là khi chúng ta đưa hai item có cùng tên vào scope bằng các câu lệnh `use`, vì Rust không cho phép điều đó. Listing 7-15 cho thấy cách đưa hai type `Result` có cùng tên nhưng khác module cha vào scope, và cách tham chiếu đến chúng.

Tên file: src/lib.rs

```rust
use std::fmt;
use std::io;

fn function1() -> fmt::Result {
    // --snip--
}

fn function2() -> io::Result<()> {
    // --snip--
}
```

[Listing 7-15](#listing-7-15): Đưa hai type có cùng tên vào cùng một scope đòi hỏi phải dùng module cha của chúng.

Như bạn thấy, việc dùng module cha giúp phân biệt hai type `Result`. Nếu thay vào đó chúng ta chỉ định `use std::fmt::Result` và `use std::io::Result`, chúng ta sẽ có hai type `Result` trong cùng scope, và Rust sẽ không biết chúng ta muốn nói đến cái nào khi dùng `Result`.

### Đặt tên mới bằng từ khóa `as`

Còn một giải pháp khác cho vấn đề đưa hai type cùng tên vào cùng một scope bằng `use`: Sau path, chúng ta có thể chỉ định `as` và một tên cục bộ mới, hay *alias* (bí danh), cho type đó. Listing 7-16 cho thấy một cách khác để viết code trong Listing 7-15 bằng cách đổi tên một trong hai type `Result` bằng `as`.

Tên file: src/lib.rs

```rust
use std::fmt::Result;
use std::io::Result as IoResult;

fn function1() -> Result {
    // --snip--
}

fn function2() -> IoResult<()> {
    // --snip--
}
```

[Listing 7-16](#listing-7-16): Đổi tên một type khi nó được đưa vào scope bằng từ khóa `as`

Trong câu lệnh `use` thứ hai, chúng ta chọn tên mới `IoResult` cho type `std::io::Result`, tên này sẽ không xung đột với `Result` từ `std::fmt` mà chúng ta cũng đã đưa vào scope. Cả Listing 7-15 và Listing 7-16 đều được coi là idiomatic, nên việc lựa chọn là tuỳ bạn!

### Re-export tên bằng `pub use`

Khi chúng ta đưa một tên vào scope bằng từ khóa `use`, tên đó là private đối với scope mà chúng ta import nó vào. Để cho phép code bên ngoài scope đó tham chiếu đến tên đó như thể nó đã được định nghĩa trong scope đó, chúng ta có thể kết hợp `pub` và `use`. Kỹ thuật này được gọi là *re-exporting* (xuất lại) vì chúng ta đưa một item vào scope nhưng đồng thời cũng làm cho item đó sẵn có để người khác đưa vào scope của họ.

Listing 7-17 cho thấy code trong Listing 7-11 với `use` trong module gốc được đổi thành `pub use`.

Tên file: src/lib.rs

```rust
mod front_of_house {
    pub mod hosting {
        pub fn add_to_waitlist() {}
    }
}

pub use crate::front_of_house::hosting;

pub fn eat_at_restaurant() {
    hosting::add_to_waitlist();
}
```

[Listing 7-17](#listing-7-17): Làm cho một tên sẵn có để bất kỳ code nào cũng có thể dùng từ một scope mới bằng `pub use`

Trước thay đổi này, code bên ngoài sẽ phải gọi hàm `add_to_waitlist` bằng path `restaurant::front_of_house::hosting::add_to_waitlist()`, và điều đó cũng sẽ đòi hỏi module `front_of_house` phải được đánh dấu là `pub`. Giờ đây khi `pub use` này đã re-export module `hosting` từ module gốc, code bên ngoài có thể dùng path `restaurant::hosting::add_to_waitlist()` thay thế.

Re-export hữu ích khi cấu trúc bên trong code của bạn khác với cách mà các lập trình viên gọi code của bạn suy nghĩ về miền nghiệp vụ. Ví dụ, trong phép ẩn dụ nhà hàng này, những người điều hành nhà hàng nghĩ theo “front of house” và “back of house”. Nhưng khách hàng đến nhà hàng có lẽ sẽ không nghĩ về các khu vực của nhà hàng theo những thuật ngữ đó. Với `pub use`, chúng ta có thể viết code theo một cấu trúc nhưng để lộ ra một cấu trúc khác. Làm như vậy giúp thư viện của chúng ta được tổ chức tốt cho cả các lập trình viên làm việc trên thư viện lẫn các lập trình viên gọi thư viện. Chúng ta sẽ xem thêm một ví dụ khác về `pub use` và cách nó ảnh hưởng đến tài liệu của crate trong [“Export một public API tiện lợi”](ch14-02-publishing-to-crates-io.md#exporting-a-convenient-public-api) ở Chương 14.

### Sử dụng package bên ngoài

Trong Chương 2, chúng ta đã lập trình một dự án trò chơi đoán số có dùng một package bên ngoài tên là `rand` để lấy số ngẫu nhiên. Để dùng `rand` trong dự án, chúng ta đã thêm dòng này vào *Cargo.toml*:

Tên file: Cargo.toml

```toml
rand = "0.10.1"
```

Thêm `rand` làm dependency trong *Cargo.toml* bảo Cargo tải package `rand` cùng mọi dependency của nó từ [crates.io](https://crates.io/) và làm cho `rand` sẵn có cho dự án của chúng ta.

Sau đó, để đưa các định nghĩa của `rand` vào scope của package, chúng ta đã thêm một dòng `use` bắt đầu bằng tên của crate, `rand`, và liệt kê các item muốn đưa vào scope. Hãy nhớ lại rằng trong [“Sinh một số ngẫu nhiên”](ch02-00-guessing-game-tutorial.md#generating-a-random-number) ở Chương 2, chúng ta đã đưa các item trong module `rand::prelude` vào scope và gọi hàm `rand::rng`:

```rust
use rand::prelude::*;

fn main() {
    let secret_number = rand::rng().random_range(1..=100);
}
```

Các thành viên của cộng đồng Rust đã cung cấp rất nhiều package tại [crates.io](https://crates.io/), và việc kéo bất kỳ package nào trong số đó vào package của bạn đều gồm các bước giống nhau: liệt kê chúng trong file *Cargo.toml* của package và dùng `use` để đưa các item từ crate của chúng vào scope.

Lưu ý rằng thư viện chuẩn `std` cũng là một crate nằm bên ngoài package của chúng ta. Vì thư viện chuẩn được phân phối kèm với ngôn ngữ Rust, chúng ta không cần sửa *Cargo.toml* để đưa `std` vào. Nhưng chúng ta vẫn cần tham chiếu đến nó bằng `use` để đưa các item từ đó vào scope của package. Ví dụ, với `HashMap` chúng ta sẽ dùng dòng này:

```rust
use std::collections::HashMap;
```

Đây là một absolute path bắt đầu bằng `std`, tên của crate thư viện chuẩn.

### Dùng nested path để làm gọn danh sách `use`

Nếu chúng ta dùng nhiều item được định nghĩa trong cùng một crate hoặc cùng một module, việc liệt kê mỗi item trên một dòng riêng có thể chiếm rất nhiều không gian theo chiều dọc trong file. Ví dụ, hai câu lệnh `use` mà chúng ta có trong trò chơi đoán số ở Listing 2-4 đưa các item từ `std` vào scope:

Tên file: src/main.rs

```rust
// --snip--
use std::cmp::Ordering;
use std::io;
// --snip--
```

Thay vào đó, chúng ta có thể dùng nested path (path lồng nhau) để đưa cùng các item đó vào scope chỉ trong một dòng. Chúng ta làm điều này bằng cách chỉ định phần chung của path, theo sau là hai dấu hai chấm, rồi đến cặp dấu ngoặc nhọn bao quanh danh sách các phần khác nhau của các path, như trong Listing 7-18.

Tên file: src/main.rs

```rust
// --snip--
use std::{cmp::Ordering, io};
// --snip--
```

[Listing 7-18](#listing-7-18): Chỉ định một nested path để đưa nhiều item có cùng tiền tố vào scope

Trong các chương trình lớn hơn, việc đưa nhiều item từ cùng một crate hoặc module vào scope bằng nested path có thể giảm đáng kể số lượng câu lệnh `use` riêng lẻ cần thiết!

Chúng ta có thể dùng nested path ở bất kỳ cấp nào trong một path, điều này hữu ích khi kết hợp hai câu lệnh `use` có chung một subpath (path con). Ví dụ, Listing 7-19 cho thấy hai câu lệnh `use`: một câu đưa `std::io` vào scope và một câu đưa `std::io::Write` vào scope.

Tên file: src/lib.rs

```rust
use std::io;
use std::io::Write;
```

[Listing 7-19](#listing-7-19): Hai câu lệnh `use` trong đó một câu là subpath của câu kia

Phần chung của hai path này là `std::io`, và đó chính là toàn bộ path thứ nhất. Để gộp hai path này thành một câu lệnh `use`, chúng ta có thể dùng `self` trong nested path, như trong Listing 7-20.

Tên file: src/lib.rs

```rust
use std::io::{self, Write};
```

[Listing 7-20](#listing-7-20): Kết hợp các path trong Listing 7-19 thành một câu lệnh `use`

Dòng này đưa cả `std::io` và `std::io::Write` vào scope.

### Import item bằng toán tử glob

Nếu chúng ta muốn đưa *tất cả* các item public được định nghĩa trong một path vào scope, chúng ta có thể chỉ định path đó theo sau là toán tử glob `*`:

```rust
use std::collections::*;
```

Câu lệnh `use` này đưa tất cả các item public được định nghĩa trong `std::collections` vào scope hiện tại. Hãy cẩn thận khi dùng toán tử glob! Glob có thể khiến bạn khó nhận biết những tên nào đang nằm trong scope và một tên được dùng trong chương trình đã được định nghĩa ở đâu. Ngoài ra, nếu dependency thay đổi các định nghĩa của nó, những gì bạn đã import cũng thay đổi theo, điều này có thể dẫn đến lỗi compiler khi bạn nâng cấp dependency, chẳng hạn nếu dependency thêm một định nghĩa có cùng tên với một định nghĩa của bạn trong cùng scope.

Toán tử glob thường được dùng khi viết test để đưa mọi thứ cần kiểm thử vào module `tests`; chúng ta sẽ nói về điều đó trong [“Cách viết test”](ch11-01-writing-tests.md#how-to-write-tests) ở Chương 11. Toán tử glob đôi khi cũng được dùng như một phần của prelude pattern: Hãy xem [tài liệu thư viện chuẩn](https://doc.rust-lang.org/stable/std/prelude/index.html#other-preludes) để biết thêm thông tin về pattern đó.
