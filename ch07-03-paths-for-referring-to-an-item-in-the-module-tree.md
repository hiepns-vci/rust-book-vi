<!-- source: https://doc.rust-lang.org/stable/book/ch07-03-paths-for-referring-to-an-item-in-the-module-tree.html -->

## Path để tham chiếu đến một item trong module tree

Để chỉ cho Rust nơi tìm một item trong module tree, chúng ta dùng một path (đường dẫn) giống như cách chúng ta dùng đường dẫn khi điều hướng trong hệ thống file. Để gọi một hàm, chúng ta cần biết path của nó.

Một path có thể có hai dạng:

- Một *absolute path* (đường dẫn tuyệt đối) là path đầy đủ bắt đầu từ một crate root; đối với code từ một crate bên ngoài, absolute path bắt đầu bằng tên crate, còn đối với code từ crate hiện tại, nó bắt đầu bằng từ `crate`.
- Một *relative path* (đường dẫn tương đối) bắt đầu từ module hiện tại và dùng `self`, `super`, hoặc một định danh trong module hiện tại.

Cả absolute path và relative path đều được theo sau bởi một hoặc nhiều định danh, phân tách nhau bằng dấu hai chấm kép (`::`).

Quay lại Listing 7-1, giả sử chúng ta muốn gọi hàm `add_to_waitlist`. Điều này cũng giống như hỏi: Path của hàm `add_to_waitlist` là gì? Listing 7-3 chứa Listing 7-1 với một số module và hàm đã bị bỏ đi.

Chúng ta sẽ trình bày hai cách gọi hàm `add_to_waitlist` từ một hàm mới, `eat_at_restaurant`, được định nghĩa trong crate root. Các path này là đúng, nhưng vẫn còn một vấn đề khác sẽ khiến ví dụ này không biên dịch được như hiện tại. Chúng tôi sẽ giải thích lý do ngay sau đây.

Hàm `eat_at_restaurant` là một phần trong public API của library crate của chúng ta, vì vậy chúng ta đánh dấu nó bằng từ khóa `pub`. Trong phần [“Để lộ path bằng từ khóa `pub`”](ch07-03-paths-for-referring-to-an-item-in-the-module-tree.md#exposing-paths-with-the-pub-keyword), chúng ta sẽ đi vào chi tiết hơn về `pub`.

Tên file: src/lib.rs

```rust
mod front_of_house {
    mod hosting {
        fn add_to_waitlist() {}
    }
}

pub fn eat_at_restaurant() {
    // Absolute path
    crate::front_of_house::hosting::add_to_waitlist();

    // Relative path
    front_of_house::hosting::add_to_waitlist();
}
```

[Listing 7-3](#listing-7-3): Gọi hàm `add_to_waitlist` bằng absolute path và relative path

Lần đầu tiên gọi hàm `add_to_waitlist` trong `eat_at_restaurant`, chúng ta dùng một absolute path. Hàm `add_to_waitlist` được định nghĩa trong cùng crate với `eat_at_restaurant`, nghĩa là chúng ta có thể dùng từ khóa `crate` để bắt đầu một absolute path. Sau đó chúng ta đưa vào lần lượt từng module kế tiếp cho đến khi đến được `add_to_waitlist`. Bạn có thể hình dung một hệ thống file có cùng cấu trúc: Chúng ta sẽ chỉ định đường dẫn `/front_of_house/hosting/add_to_waitlist` để chạy chương trình `add_to_waitlist`; việc dùng tên `crate` để bắt đầu từ crate root cũng giống như dùng `/` để bắt đầu từ thư mục gốc của hệ thống file trong shell.

Lần thứ hai gọi `add_to_waitlist` trong `eat_at_restaurant`, chúng ta dùng một relative path. Path này bắt đầu bằng `front_of_house`, tên của module được định nghĩa ở cùng cấp trong module tree với `eat_at_restaurant`. Ở đây, cách tương đương trong hệ thống file sẽ là dùng đường dẫn `front_of_house/hosting/add_to_waitlist`. Bắt đầu bằng một tên module có nghĩa là path đó là tương đối.

Việc chọn dùng relative path hay absolute path là một quyết định bạn sẽ đưa ra dựa trên dự án của mình, và nó phụ thuộc vào việc bạn có nhiều khả năng sẽ di chuyển code định nghĩa item tách riêng khỏi hay cùng với code sử dụng item đó. Ví dụ, nếu chúng ta di chuyển module `front_of_house` và hàm `eat_at_restaurant` vào một module tên là `customer_experience`, chúng ta sẽ cần cập nhật absolute path đến `add_to_waitlist`, nhưng relative path vẫn còn hợp lệ. Tuy nhiên, nếu chúng ta di chuyển riêng hàm `eat_at_restaurant` vào một module tên là `dining`, absolute path đến lời gọi `add_to_waitlist` sẽ giữ nguyên, nhưng relative path sẽ cần được cập nhật. Nhìn chung, chúng tôi ưu tiên chỉ định absolute path vì nhiều khả năng chúng ta sẽ muốn di chuyển phần định nghĩa code và phần gọi item một cách độc lập với nhau.

Hãy thử biên dịch Listing 7-3 và tìm hiểu tại sao nó chưa biên dịch được! Các lỗi mà chúng ta nhận được được hiển thị trong Listing 7-4.

```console
$ cargo build
   Compiling restaurant v0.1.0 (file:///projects/restaurant)
error[E0603]: module `hosting` is private
 --> src/lib.rs:9:28
  |
9 |     crate::front_of_house::hosting::add_to_waitlist();
  |                            ^^^^^^^  --------------- function `add_to_waitlist` is not publicly re-exported
  |                            |
  |                            private module
  |
note: the module `hosting` is defined here
 --> src/lib.rs:2:5
  |
2 |     mod hosting {
  |     ^^^^^^^^^^^

error[E0603]: module `hosting` is private
  --> src/lib.rs:12:21
   |
12 |     front_of_house::hosting::add_to_waitlist();
   |                     ^^^^^^^  --------------- function `add_to_waitlist` is not publicly re-exported
   |                     |
   |                     private module
   |
note: the module `hosting` is defined here
  --> src/lib.rs:2:5
   |
 2 |     mod hosting {
   |     ^^^^^^^^^^^

For more information about this error, try `rustc --explain E0603`.
error: could not compile `restaurant` (lib) due to 2 previous errors
```

[Listing 7-4](#listing-7-4): Các lỗi compiler khi build code trong Listing 7-3

Các thông báo lỗi nói rằng module `hosting` là private. Nói cách khác, chúng ta đã có path đúng cho module `hosting` và hàm `add_to_waitlist`, nhưng Rust không cho phép chúng ta sử dụng chúng vì nó không có quyền truy cập vào các phần private. Trong Rust, tất cả các item (hàm, method, struct, enum, module và hằng số) theo mặc định đều là private đối với các module cha. Nếu bạn muốn biến một item như hàm hay struct thành private, bạn đặt nó vào một module.

Các item trong module cha không thể dùng các item private bên trong module con, nhưng các item trong module con có thể dùng các item trong các module tổ tiên của chúng. Đó là vì module con bao bọc và che giấu chi tiết triển khai của chúng, nhưng module con có thể thấy được ngữ cảnh mà chúng được định nghĩa trong đó. Để tiếp tục phép ẩn dụ của chúng ta, hãy nghĩ về các quy tắc riêng tư giống như văn phòng hậu trường của một nhà hàng: Những gì diễn ra trong đó là riêng tư đối với khách hàng của nhà hàng, nhưng các quản lý văn phòng có thể thấy và làm mọi thứ trong nhà hàng mà họ vận hành.

Rust chọn cho hệ thống module hoạt động theo cách này để việc che giấu chi tiết triển khai bên trong là mặc định. Bằng cách đó, bạn biết những phần nào của code bên trong có thể thay đổi mà không làm hỏng code bên ngoài. Tuy nhiên, Rust vẫn cho bạn lựa chọn để lộ các phần bên trong của code module con ra cho các module tổ tiên bên ngoài, bằng cách dùng từ khóa `pub` để biến một item thành public.

### Để lộ path bằng từ khóa `pub`

Hãy quay lại lỗi trong Listing 7-4, lỗi cho chúng ta biết module `hosting` là private. Chúng ta muốn hàm `eat_at_restaurant` trong module cha có quyền truy cập vào hàm `add_to_waitlist` trong module con, vì vậy chúng ta đánh dấu module `hosting` bằng từ khóa `pub`, như trong Listing 7-5.

Tên file: src/lib.rs

```rust
mod front_of_house {
    pub mod hosting {
        fn add_to_waitlist() {}
    }
}

// -- snip --
```

[Listing 7-5](#listing-7-5): Khai báo module `hosting` là `pub` để sử dụng nó từ `eat_at_restaurant`

Thật không may, code trong Listing 7-5 vẫn gây ra lỗi compiler, như trong Listing 7-6.

```console
$ cargo build
   Compiling restaurant v0.1.0 (file:///projects/restaurant)
error[E0603]: function `add_to_waitlist` is private
  --> src/lib.rs:10:37
   |
10 |     crate::front_of_house::hosting::add_to_waitlist();
   |                                     ^^^^^^^^^^^^^^^ private function
   |
note: the function `add_to_waitlist` is defined here
  --> src/lib.rs:3:9
   |
 3 |         fn add_to_waitlist() {}
   |         ^^^^^^^^^^^^^^^^^^^^

error[E0603]: function `add_to_waitlist` is private
  --> src/lib.rs:13:30
   |
13 |     front_of_house::hosting::add_to_waitlist();
   |                              ^^^^^^^^^^^^^^^ private function
   |
note: the function `add_to_waitlist` is defined here
  --> src/lib.rs:3:9
   |
 3 |         fn add_to_waitlist() {}
   |         ^^^^^^^^^^^^^^^^^^^^

For more information about this error, try `rustc --explain E0603`.
error: could not compile `restaurant` (lib) due to 2 previous errors
```

[Listing 7-6](#listing-7-6): Các lỗi compiler khi build code trong Listing 7-5

Chuyện gì đã xảy ra? Thêm từ khóa `pub` vào trước `mod hosting` biến module đó thành public. Với thay đổi này, nếu chúng ta truy cập được `front_of_house`, chúng ta có thể truy cập được `hosting`. Nhưng *nội dung* của `hosting` vẫn là private; việc biến module thành public không làm cho nội dung của nó thành public. Từ khóa `pub` trên một module chỉ cho phép code trong các module tổ tiên của nó tham chiếu đến nó, chứ không cho phép truy cập vào code bên trong nó. Vì module là các vật chứa (container), chúng ta không làm được gì nhiều nếu chỉ biến module thành public; chúng ta cần đi xa hơn và chọn biến một hoặc nhiều item bên trong module thành public nữa.

Các lỗi trong Listing 7-6 nói rằng hàm `add_to_waitlist` là private. Các quy tắc riêng tư áp dụng cho struct, enum, hàm và method cũng như cho module.

Hãy biến cả hàm `add_to_waitlist` thành public bằng cách thêm từ khóa `pub` trước định nghĩa của nó, như trong Listing 7-7.

Tên file: src/lib.rs

```rust
mod front_of_house {
    pub mod hosting {
        pub fn add_to_waitlist() {}
    }
}

// -- snip --
```

[Listing 7-7](#listing-7-7): Thêm từ khóa `pub` vào `mod hosting` và `fn add_to_waitlist` cho phép chúng ta gọi hàm từ `eat_at_restaurant`.

Bây giờ code sẽ biên dịch được! Để hiểu tại sao việc thêm từ khóa `pub` cho phép chúng ta dùng các path này trong `eat_at_restaurant` theo đúng các quy tắc riêng tư, hãy xem xét absolute path và relative path.

Trong absolute path, chúng ta bắt đầu bằng `crate`, gốc của module tree trong crate của chúng ta. Module `front_of_house` được định nghĩa trong crate root. Mặc dù `front_of_house` không phải là public, vì hàm `eat_at_restaurant` được định nghĩa trong cùng module với `front_of_house` (tức là `eat_at_restaurant` và `front_of_house` là anh em), chúng ta có thể tham chiếu đến `front_of_house` từ `eat_at_restaurant`. Tiếp theo là module `hosting` được đánh dấu `pub`. Chúng ta có thể truy cập module cha của `hosting`, nên chúng ta có thể truy cập `hosting`. Cuối cùng, hàm `add_to_waitlist` được đánh dấu `pub`, và chúng ta có thể truy cập module cha của nó, nên lời gọi hàm này hoạt động!

Trong relative path, logic giống như với absolute path ngoại trừ bước đầu tiên: Thay vì bắt đầu từ crate root, path bắt đầu từ `front_of_house`. Module `front_of_house` được định nghĩa trong cùng module với `eat_at_restaurant`, nên relative path bắt đầu từ module mà `eat_at_restaurant` được định nghĩa trong đó hoạt động. Sau đó, vì `hosting` và `add_to_waitlist` được đánh dấu `pub`, phần còn lại của path hoạt động, và lời gọi hàm này là hợp lệ!

Nếu bạn dự định chia sẻ library crate của mình để các dự án khác có thể dùng code của bạn, public API chính là bản hợp đồng giữa bạn và người dùng crate, quyết định cách họ có thể tương tác với code của bạn. Có nhiều điều cần cân nhắc xung quanh việc quản lý các thay đổi đối với public API để giúp mọi người dễ dàng phụ thuộc vào crate của bạn hơn. Những cân nhắc này nằm ngoài phạm vi của cuốn sách; nếu bạn quan tâm đến chủ đề này, hãy xem [the Rust API Guidelines](https://rust-lang.github.io/api-guidelines/).

#### Best practice cho package có cả binary và library

Chúng ta đã đề cập rằng một package có thể chứa cả crate root binary *src/main.rs* lẫn crate root library *src/lib.rs*, và theo mặc định cả hai crate sẽ mang tên của package. Thông thường, các package theo mô hình chứa cả library crate và binary crate này sẽ chỉ có vừa đủ code trong binary crate để khởi chạy một file thực thi gọi đến code được định nghĩa trong library crate. Điều này cho phép các dự án khác tận dụng được nhiều nhất chức năng mà package cung cấp, vì code của library crate có thể được chia sẻ.

Module tree nên được định nghĩa trong *src/lib.rs*. Sau đó, mọi item public đều có thể được dùng trong binary crate bằng cách bắt đầu path với tên của package. Binary crate trở thành một người dùng của library crate giống hệt như cách một crate hoàn toàn bên ngoài sử dụng library crate: Nó chỉ có thể dùng public API. Điều này giúp bạn thiết kế một API tốt; bạn không chỉ là tác giả, mà còn là một client!

Trong [Chương 12](ch12-00-an-io-project.md), chúng ta sẽ minh họa cách tổ chức này bằng một chương trình dòng lệnh chứa cả binary crate và library crate.

### Bắt đầu relative path bằng `super`

Chúng ta có thể xây dựng các relative path bắt đầu từ module cha, thay vì từ module hiện tại hoặc crate root, bằng cách dùng `super` ở đầu path. Điều này giống như bắt đầu một đường dẫn hệ thống file bằng cú pháp `..`, có nghĩa là đi lên thư mục cha. Dùng `super` cho phép chúng ta tham chiếu đến một item mà chúng ta biết là nằm trong module cha, điều này có thể giúp việc sắp xếp lại module tree dễ dàng hơn khi module có liên hệ chặt chẽ với module cha nhưng module cha có thể sẽ bị di chuyển đến chỗ khác trong module tree vào một ngày nào đó.

Hãy xem xét code trong Listing 7-8 mô phỏng tình huống trong đó một đầu bếp sửa một order bị sai và tự mình mang ra cho khách hàng. Hàm `fix_incorrect_order` được định nghĩa trong module `back_of_house` gọi hàm `deliver_order` được định nghĩa trong module cha bằng cách chỉ định path đến `deliver_order`, bắt đầu bằng `super`.

Tên file: src/lib.rs

```rust
fn deliver_order() {}

mod back_of_house {
    fn fix_incorrect_order() {
        cook_order();
        super::deliver_order();
    }

    fn cook_order() {}
}
```

[Listing 7-8](#listing-7-8): Gọi một hàm bằng relative path bắt đầu bằng `super`

Hàm `fix_incorrect_order` nằm trong module `back_of_house`, nên chúng ta có thể dùng `super` để đi đến module cha của `back_of_house`, trong trường hợp này là `crate`, tức gốc. Từ đó, chúng ta tìm `deliver_order` và tìm thấy nó. Thành công! Chúng tôi nghĩ rằng module `back_of_house` và hàm `deliver_order` nhiều khả năng sẽ giữ nguyên mối quan hệ với nhau và được di chuyển cùng nhau nếu chúng ta quyết định tổ chức lại module tree của crate. Vì vậy, chúng ta đã dùng `super` để có ít chỗ phải cập nhật code hơn trong tương lai nếu đoạn code này bị chuyển sang một module khác.

### Biến struct và enum thành public

Chúng ta cũng có thể dùng `pub` để chỉ định struct và enum là public, nhưng có một vài chi tiết bổ sung khi dùng `pub` với struct và enum. Nếu chúng ta dùng `pub` trước định nghĩa struct, chúng ta biến struct thành public, nhưng các field của struct vẫn là private. Chúng ta có thể biến từng field thành public hay không tuỳ từng trường hợp. Trong Listing 7-9, chúng ta đã định nghĩa một struct public `back_of_house::Breakfast` với field `toast` public nhưng field `seasonal_fruit` private. Điều này mô phỏng trường hợp trong một nhà hàng mà khách hàng có thể chọn loại bánh mì đi kèm bữa ăn, nhưng đầu bếp quyết định loại trái cây nào đi kèm bữa ăn dựa trên những gì đang vào mùa và còn trong kho. Loại trái cây có sẵn thay đổi nhanh chóng, nên khách hàng không thể chọn trái cây hay thậm chí không thể thấy họ sẽ nhận được loại trái cây nào.

Tên file: src/lib.rs

```rust
mod back_of_house {
    pub struct Breakfast {
        pub toast: String,
        seasonal_fruit: String,
    }

    impl Breakfast {
        pub fn summer(toast: &str) -> Breakfast {
            Breakfast {
                toast: String::from(toast),
                seasonal_fruit: String::from("peaches"),
            }
        }
    }
}

pub fn eat_at_restaurant() {
    // Order a breakfast in the summer with Rye toast.
    let mut meal = back_of_house::Breakfast::summer("Rye");
    // Change our mind about what bread we'd like.
    meal.toast = String::from("Wheat");
    println!("I'd like {} toast please", meal.toast);

    // The next line won't compile if we uncomment it; we're not allowed
    // to see or modify the seasonal fruit that comes with the meal.
    // meal.seasonal_fruit = String::from("blueberries");
}
```

[Listing 7-9](#listing-7-9): Một struct có một số field public và một số field private

Vì field `toast` trong struct `back_of_house::Breakfast` là public, nên trong `eat_at_restaurant` chúng ta có thể ghi và đọc field `toast` bằng cú pháp dấu chấm. Hãy để ý rằng chúng ta không thể dùng field `seasonal_fruit` trong `eat_at_restaurant`, vì `seasonal_fruit` là private. Hãy thử bỏ comment dòng sửa giá trị field `seasonal_fruit` để xem bạn nhận được lỗi gì!

Ngoài ra, hãy lưu ý rằng vì `back_of_house::Breakfast` có một field private, struct cần cung cấp một associated function public để tạo một instance của `Breakfast` (ở đây chúng ta đặt tên nó là `summer`). Nếu `Breakfast` không có một hàm như vậy, chúng ta không thể tạo instance của `Breakfast` trong `eat_at_restaurant`, vì chúng ta không thể gán giá trị cho field private `seasonal_fruit` trong `eat_at_restaurant`.

Ngược lại, nếu chúng ta biến một enum thành public, tất cả các variant của nó khi đó đều là public. Chúng ta chỉ cần `pub` trước từ khóa `enum`, như trong Listing 7-10.

Tên file: src/lib.rs

```rust
mod back_of_house {
    pub enum Appetizer {
        Soup,
        Salad,
    }
}

pub fn eat_at_restaurant() {
    let order1 = back_of_house::Appetizer::Soup;
    let order2 = back_of_house::Appetizer::Salad;
}
```

[Listing 7-10](#listing-7-10): Chỉ định một enum là public sẽ biến tất cả variant của nó thành public.

Vì chúng ta đã biến enum `Appetizer` thành public, chúng ta có thể dùng các variant `Soup` và `Salad` trong `eat_at_restaurant`.

Enum sẽ không mấy hữu ích trừ khi các variant của nó là public; sẽ rất phiền nếu phải chú thích tất cả các variant của enum bằng `pub` trong mọi trường hợp, nên mặc định các variant của enum là public. Struct thường vẫn hữu ích dù các field của nó không public, nên các field của struct tuân theo quy tắc chung là mọi thứ đều private theo mặc định trừ khi được chú thích bằng `pub`.

Còn một tình huống nữa liên quan đến `pub` mà chúng ta chưa đề cập, và đó là tính năng cuối cùng của hệ thống module: từ khóa `use`. Chúng ta sẽ tìm hiểu riêng `use` trước, và sau đó sẽ trình bày cách kết hợp `pub` và `use`.
