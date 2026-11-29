<!-- source: https://doc.rust-lang.org/stable/book/ch14-02-publishing-to-crates-io.html -->

## Publish một crate lên Crates.io

Chúng ta đã dùng các package từ [crates.io](https://crates.io/) làm dependency cho dự án của mình, nhưng bạn cũng có thể chia sẻ code của mình với người khác bằng cách publish các package của riêng bạn. Crate registry tại [crates.io](https://crates.io/) phân phối mã nguồn của các package của bạn, vì vậy nó chủ yếu lưu trữ code mã nguồn mở.

Rust và Cargo có những tính năng giúp package mà bạn publish dễ được mọi người tìm thấy và sử dụng hơn. Tiếp theo chúng ta sẽ nói về một số tính năng này rồi giải thích cách publish một package.

### Viết documentation comment hữu ích

Viết tài liệu chính xác cho các package sẽ giúp người dùng khác biết cách và lúc nào nên dùng chúng, vì vậy rất đáng để đầu tư thời gian viết tài liệu. Ở Chương 3, chúng ta đã thảo luận cách viết comment cho code Rust bằng hai dấu gạch chéo, `//`. Rust cũng có một loại comment đặc biệt dành cho tài liệu, được gọi một cách tiện lợi là *documentation comment*, sẽ sinh ra tài liệu HTML. HTML này hiển thị nội dung của documentation comment cho các item public API, dành cho những lập trình viên quan tâm tới việc biết cách *sử dụng* crate của bạn, chứ không phải crate của bạn được *implement* như thế nào.

Documentation comment dùng ba dấu gạch chéo, `///`, thay vì hai, và hỗ trợ cú pháp Markdown để định dạng văn bản. Hãy đặt documentation comment ngay trước item mà chúng mô tả. Listing 14-1 cho thấy documentation comment cho một hàm `add_one` trong một crate tên là `my_crate`.

Tên file: src/lib.rs

```rust
/// Adds one to the number given.
///
/// # Examples
///
/// ```
/// let arg = 5;
/// let answer = my_crate::add_one(arg);
///
/// assert_eq!(6, answer);
/// ```
pub fn add_one(x: i32) -> i32 {
    x + 1
}
```

[Listing 14-1](#listing-14-1): Một documentation comment cho một hàm

Ở đây, chúng ta đưa ra mô tả về việc hàm `add_one` làm gì, bắt đầu một phần với tiêu đề `Examples`, rồi cung cấp đoạn code minh họa cách dùng hàm `add_one`. Chúng ta có thể sinh tài liệu HTML từ documentation comment này bằng cách chạy `cargo doc`. Lệnh này chạy công cụ `rustdoc` được phân phối kèm Rust và đặt tài liệu HTML được sinh ra vào thư mục *target/doc*.

Để tiện lợi, chạy `cargo doc --open` sẽ build HTML cho tài liệu của crate hiện tại (cũng như tài liệu cho tất cả dependency của crate) và mở kết quả trong trình duyệt web. Hãy điều hướng tới hàm `add_one` và bạn sẽ thấy văn bản trong documentation comment được hiển thị như thế nào, như trong Hình 14-1.

![Tài liệu HTML đã render cho hàm `add_one` của `my_crate`](https://doc.rust-lang.org/stable/book/img/trpl14-01.png)

Hình 14-1: Tài liệu HTML cho hàm `add_one`

#### Các phần thường dùng

Chúng ta đã dùng tiêu đề Markdown `# Examples` trong Listing 14-1 để tạo một phần trong HTML với tiêu đề “Examples”. Dưới đây là một số phần khác mà tác giả crate thường dùng trong tài liệu của họ:

- **Panics**: Đây là những tình huống mà hàm đang được mô tả có thể panic. Những bên gọi hàm không muốn chương trình của họ panic nên đảm bảo rằng họ không gọi hàm trong những tình huống này.
- **Errors**: Nếu hàm trả về một `Result`, việc mô tả các loại lỗi có thể xảy ra và những điều kiện nào có thể khiến các lỗi đó được trả về sẽ hữu ích cho bên gọi, để họ có thể viết code xử lý các loại lỗi khác nhau theo những cách khác nhau.
- **Safety**: Nếu hàm là `unsafe` khi gọi (chúng ta thảo luận về unsafe ở Chương 20), nên có một phần giải thích tại sao hàm là unsafe và nêu rõ các bất biến (invariant) mà hàm mong đợi bên gọi phải duy trì.

Phần lớn documentation comment không cần tất cả các phần này, nhưng đây là một checklist tốt để nhắc bạn về những khía cạnh trong code mà người dùng sẽ quan tâm muốn biết.

#### Documentation comment đóng vai trò test

Thêm các code block ví dụ vào documentation comment có thể giúp minh họa cách dùng thư viện của bạn và còn có thêm một lợi ích: chạy `cargo test` sẽ chạy các ví dụ code trong tài liệu của bạn như những test! Không gì tốt hơn tài liệu có kèm ví dụ. Nhưng cũng không gì tệ hơn những ví dụ không chạy được vì code đã thay đổi kể từ khi tài liệu được viết. Nếu chạy `cargo test` với tài liệu cho hàm `add_one` từ Listing 14-1, chúng ta sẽ thấy một phần trong kết quả test trông như sau:

```text
   Doc-tests my_crate

running 1 test
test src/lib.rs - add_one (line 5) ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.27s
```

Giờ nếu chúng ta thay đổi hàm hoặc ví dụ sao cho `assert_eq!` trong ví dụ bị panic, rồi chạy lại `cargo test`, chúng ta sẽ thấy doc test phát hiện ra rằng ví dụ và code không còn đồng bộ với nhau!

#### Comment cho item chứa nó

Kiểu doc comment `//!` thêm tài liệu cho item *chứa* các comment, thay vì cho các item *đứng sau* comment. Chúng ta thường dùng các doc comment này bên trong file crate root (theo quy ước là *src/lib.rs*) hoặc bên trong một module để mô tả toàn bộ crate hoặc module đó.

Ví dụ, để thêm tài liệu mô tả mục đích của crate `my_crate` chứa hàm `add_one`, chúng ta thêm các documentation comment bắt đầu bằng `//!` vào đầu file *src/lib.rs*, như trong Listing 14-2.

Tên file: src/lib.rs

```rust
//! # My Crate
//!
//! `my_crate` is a collection of utilities to make performing certain
//! calculations more convenient.

/// Adds one to the number given.
// --snip--
```

[Listing 14-2](#listing-14-2): Tài liệu cho toàn bộ crate `my_crate`

Hãy để ý rằng không có đoạn code nào sau dòng cuối cùng bắt đầu bằng `//!`. Vì chúng ta bắt đầu các comment bằng `//!` thay vì `///`, chúng ta đang viết tài liệu cho item chứa comment này thay vì cho một item đứng sau comment. Trong trường hợp này, item đó là file *src/lib.rs*, chính là crate root. Những comment này mô tả toàn bộ crate.

Khi chạy `cargo doc --open`, những comment này sẽ hiển thị trên trang đầu của tài liệu cho `my_crate`, phía trên danh sách các item public trong crate, như trong Hình 14-2.

Documentation comment bên trong item đặc biệt hữu ích để mô tả crate và module. Hãy dùng chúng để giải thích mục đích tổng thể của phần chứa (container), giúp người dùng hiểu cách tổ chức của crate.

![Tài liệu HTML đã render với một comment cho toàn bộ crate](https://doc.rust-lang.org/stable/book/img/trpl14-02.png)

Hình 14-2: Tài liệu đã render cho `my_crate`, bao gồm comment mô tả toàn bộ crate

### Export một public API tiện dụng

Cấu trúc public API của bạn là một yếu tố quan trọng cần cân nhắc khi publish một crate. Những người dùng crate của bạn ít quen thuộc với cấu trúc đó hơn bạn và có thể gặp khó khăn khi tìm những phần họ muốn dùng nếu crate của bạn có một hệ thống phân cấp module lớn.

Ở Chương 7, chúng ta đã tìm hiểu cách làm cho các item trở thành public bằng từ khóa `pub`, và cách đưa các item vào một scope bằng từ khóa `use`. Tuy nhiên, cấu trúc hợp lý với bạn khi phát triển crate có thể không thật sự tiện lợi cho người dùng. Bạn có thể muốn tổ chức các struct theo một hệ thống phân cấp nhiều tầng, nhưng khi đó những người muốn dùng một type mà bạn đã định nghĩa sâu trong hệ thống phân cấp có thể gặp khó khăn để biết rằng type đó tồn tại. Họ cũng có thể thấy phiền khi phải gõ `use my_crate::some_module::another_module::UsefulType;` thay vì `use my_crate::UsefulType;`.

Tin tốt là nếu cấu trúc đó *không* tiện cho người khác dùng từ một thư viện khác, bạn không phải sắp xếp lại cách tổ chức nội bộ: thay vào đó, bạn có thể re-export các item để tạo một cấu trúc public khác với cấu trúc private của bạn bằng cách dùng `pub use`. *Re-export* lấy một item public ở một vị trí và làm cho nó public ở một vị trí khác, như thể nó được định nghĩa ở vị trí kia.

Ví dụ, giả sử chúng ta tạo một thư viện tên là `art` để mô hình hóa các khái niệm nghệ thuật. Trong thư viện này có hai module: module `kinds` chứa hai enum tên là `PrimaryColor` và `SecondaryColor`, và module `utils` chứa một hàm tên là `mix`, như trong Listing 14-3.

Tên file: src/lib.rs

```rust
//! # Art
//!
//! A library for modeling artistic concepts.

pub mod kinds {
    /// The primary colors according to the RYB color model.
    pub enum PrimaryColor {
        Red,
        Yellow,
        Blue,
    }

    /// The secondary colors according to the RYB color model.
    pub enum SecondaryColor {
        Orange,
        Green,
        Purple,
    }
}

pub mod utils {
    use crate::kinds::*;

    /// Combines two primary colors in equal amounts to create
    /// a secondary color.
    pub fn mix(c1: PrimaryColor, c2: PrimaryColor) -> SecondaryColor {
        // --snip--
    }
}
```

[Listing 14-3](#listing-14-3): Một thư viện `art` với các item được tổ chức thành các module `kinds` và `utils`

Hình 14-3 cho thấy trang đầu của tài liệu cho crate này do `cargo doc` sinh ra sẽ trông như thế nào.

![Tài liệu đã render cho crate `art` liệt kê các module `kinds` và `utils`](https://doc.rust-lang.org/stable/book/img/trpl14-03.png)

Hình 14-3: Trang đầu của tài liệu cho `art` liệt kê các module `kinds` và `utils`

Lưu ý rằng các type `PrimaryColor` và `SecondaryColor` không được liệt kê trên trang đầu, hàm `mix` cũng vậy. Chúng ta phải click vào `kinds` và `utils` để thấy chúng.

Một crate khác phụ thuộc vào thư viện này sẽ cần các câu lệnh `use` để đưa các item từ `art` vào scope, chỉ rõ cấu trúc module đang được định nghĩa hiện tại. Listing 14-4 cho thấy một ví dụ về một crate dùng các item `PrimaryColor` và `mix` từ crate `art`.

Tên file: src/main.rs

```rust
use art::kinds::PrimaryColor;
use art::utils::mix;

fn main() {
    let red = PrimaryColor::Red;
    let yellow = PrimaryColor::Yellow;
    mix(red, yellow);
}
```

[Listing 14-4](#listing-14-4): Một crate dùng các item của crate `art` với cấu trúc nội bộ của nó được export ra

Tác giả của đoạn code trong Listing 14-4, vốn dùng crate `art`, đã phải tìm hiểu ra rằng `PrimaryColor` nằm trong module `kinds` và `mix` nằm trong module `utils`. Cấu trúc module của crate `art` liên quan tới các lập trình viên đang phát triển crate `art` nhiều hơn là những người dùng nó. Cấu trúc nội bộ không chứa thông tin hữu ích nào cho người đang cố hiểu cách dùng crate `art`, mà ngược lại còn gây nhầm lẫn, vì các lập trình viên dùng nó phải tìm ra nên tìm ở đâu, và phải chỉ rõ tên module trong các câu lệnh `use`.

Để loại bỏ cách tổ chức nội bộ khỏi public API, chúng ta có thể sửa code của crate `art` trong Listing 14-3 để thêm các câu lệnh `pub use` nhằm re-export các item ở cấp cao nhất, như trong Listing 14-5.

Tên file: src/lib.rs

```rust
//! # Art
//!
//! A library for modeling artistic concepts.

pub use self::kinds::PrimaryColor;
pub use self::kinds::SecondaryColor;
pub use self::utils::mix;

pub mod kinds {
    // --snip--
}

pub mod utils {
    // --snip--
}
```

[Listing 14-5](#listing-14-5): Thêm các câu lệnh `pub use` để re-export các item

Tài liệu API mà `cargo doc` sinh ra cho crate này giờ sẽ liệt kê và liên kết các re-export trên trang đầu, như trong Hình 14-4, khiến các type `PrimaryColor` và `SecondaryColor` cùng hàm `mix` dễ tìm hơn.

![Tài liệu đã render cho crate `art` với các re-export trên trang đầu](https://doc.rust-lang.org/stable/book/img/trpl14-04.png)

Hình 14-4: Trang đầu của tài liệu cho `art` liệt kê các re-export

Người dùng crate `art` vẫn có thể thấy và dùng cấu trúc nội bộ từ Listing 14-3 như được minh họa trong Listing 14-4, hoặc họ có thể dùng cấu trúc tiện lợi hơn trong Listing 14-5, như trong Listing 14-6.

Tên file: src/main.rs

```rust
use art::PrimaryColor;
use art::mix;

fn main() {
    // --snip--
}
```

[Listing 14-6](#listing-14-6): Một chương trình dùng các item được re-export từ crate `art`

Trong những trường hợp có nhiều module lồng nhau, việc re-export các type ở cấp cao nhất bằng `pub use` có thể tạo ra khác biệt đáng kể trong trải nghiệm của những người dùng crate. Một cách dùng phổ biến khác của `pub use` là re-export các định nghĩa của một dependency trong crate hiện tại để biến các định nghĩa của crate đó thành một phần public API của crate của bạn.

Tạo một cấu trúc public API hữu ích là nghệ thuật nhiều hơn là khoa học, và bạn có thể thử đi thử lại để tìm ra API phù hợp nhất với người dùng của mình. Chọn `pub use` cho bạn sự linh hoạt trong cách tổ chức crate ở bên trong và tách rời cấu trúc nội bộ đó khỏi những gì bạn trình bày cho người dùng. Hãy xem code của một số crate mà bạn đã cài đặt để xem cấu trúc nội bộ của chúng có khác với public API hay không.

### Thiết lập tài khoản Crates.io

Trước khi có thể publish bất kỳ crate nào, bạn cần tạo một tài khoản trên [crates.io](https://crates.io/) và lấy một API token. Để làm vậy, hãy truy cập trang chủ tại [crates.io](https://crates.io/) và đăng nhập bằng tài khoản GitHub. (Tài khoản GitHub hiện là yêu cầu bắt buộc, nhưng trang web có thể hỗ trợ các cách tạo tài khoản khác trong tương lai.) Sau khi đăng nhập, hãy vào phần cài đặt tài khoản tại <https://crates.io/me/> và lấy API key của bạn. Sau đó, chạy lệnh `cargo login` và dán API key khi được hỏi, như sau:

```console
$ cargo login
abcdefghijklmnopqrstuvwxyz012345
```

Lệnh này sẽ cho Cargo biết API token của bạn và lưu nó cục bộ trong *~/.cargo/credentials.toml*. Lưu ý rằng token này là bí mật: đừng chia sẻ nó với bất kỳ ai khác. Nếu vì bất kỳ lý do gì bạn đã chia sẻ nó với ai đó, bạn nên thu hồi (revoke) nó và tạo một token mới trên [crates.io](https://crates.io/).

### Thêm metadata cho một crate mới

Giả sử bạn có một crate muốn publish. Trước khi publish, bạn sẽ cần thêm một số metadata vào phần `[package]` trong file *Cargo.toml* của crate.

Crate của bạn sẽ cần một cái tên duy nhất. Khi đang làm việc với crate ở máy cục bộ, bạn có thể đặt tên crate tùy thích. Tuy nhiên, tên crate trên [crates.io](https://crates.io/) được cấp theo nguyên tắc ai đến trước được phục vụ trước. Một khi tên crate đã bị dùng, không ai khác có thể publish một crate với tên đó. Trước khi thử publish một crate, hãy tìm kiếm cái tên mà bạn muốn dùng. Nếu tên đó đã được dùng, bạn sẽ cần tìm một tên khác và sửa field `name` trong file *Cargo.toml* dưới phần `[package]` để dùng tên mới cho việc publish, như sau:

Tên file: Cargo.toml

```toml
[package]
name = "guessing_game"
```

Ngay cả khi bạn đã chọn được một cái tên duy nhất, nếu chạy `cargo publish` để publish crate vào lúc này, bạn sẽ nhận được một cảnh báo rồi một lỗi:

```console
$ cargo publish
    Updating crates.io index
warning: manifest has no description, license, license-file, documentation, homepage or repository.
See https://doc.rust-lang.org/cargo/reference/manifest.html#package-metadata for more info.
--snip--
error: failed to publish to registry at https://crates.io

Caused by:
  the remote server responded with an error (status 400 Bad Request): missing or empty metadata fields: description, license. Please see https://doc.rust-lang.org/cargo/reference/manifest.html for more information on configuring these fields
```

Điều này dẫn tới lỗi vì bạn đang thiếu một số thông tin quan trọng: mô tả (description) và giấy phép (license) là bắt buộc để mọi người biết crate của bạn làm gì và họ được dùng nó theo những điều khoản nào. Trong *Cargo.toml*, hãy thêm một mô tả chỉ dài một hai câu, vì nó sẽ xuất hiện cùng crate của bạn trong kết quả tìm kiếm. Với field `license`, bạn cần đưa ra một *giá trị định danh giấy phép* (license identifier value). [Software Package Data Exchange (SPDX) của Linux Foundation](https://spdx.org/licenses/) liệt kê các định danh mà bạn có thể dùng cho giá trị này. Ví dụ, để chỉ ra rằng bạn cấp phép cho crate của mình theo MIT License, hãy thêm định danh `MIT`:

Tên file: Cargo.toml

```toml
[package]
name = "guessing_game"
license = "MIT"
```

Nếu bạn muốn dùng một giấy phép không có trong SPDX, bạn cần đặt nội dung của giấy phép đó vào một file, đưa file đó vào dự án, rồi dùng `license-file` để chỉ định tên của file đó thay vì dùng key `license`.

Hướng dẫn về việc giấy phép nào phù hợp cho dự án của bạn nằm ngoài phạm vi của cuốn sách này. Nhiều người trong cộng đồng Rust cấp phép cho dự án của họ giống như Rust, bằng cách dùng giấy phép kép `MIT OR Apache-2.0`. Cách làm này cho thấy bạn cũng có thể chỉ định nhiều định danh giấy phép, phân tách bằng `OR`, để dự án của bạn có nhiều giấy phép.

Với một cái tên duy nhất, phiên bản, mô tả và giấy phép đã được thêm vào, file *Cargo.toml* của một dự án sẵn sàng để publish có thể trông như sau:

Tên file: Cargo.toml

```toml
[package]
name = "guessing_game"
version = "0.1.0"
edition = "2024"
description = "A fun game where you guess what number the computer has chosen."
license = "MIT OR Apache-2.0"

[dependencies]
```

[Tài liệu của Cargo](https://doc.rust-lang.org/cargo/) mô tả các metadata khác mà bạn có thể chỉ định để đảm bảo người khác có thể khám phá và dùng crate của bạn dễ dàng hơn.

### Publish lên Crates.io

Giờ khi bạn đã tạo tài khoản, lưu API token, chọn tên cho crate và chỉ định các metadata bắt buộc, bạn đã sẵn sàng để publish! Việc publish một crate sẽ tải một phiên bản cụ thể lên [crates.io](https://crates.io/) để người khác sử dụng.

Hãy cẩn thận, vì một lần publish là *vĩnh viễn*. Phiên bản đó không bao giờ có thể bị ghi đè, và code không thể bị xóa trừ một số trường hợp nhất định. Một mục tiêu chính của Crates.io là hoạt động như một kho lưu trữ code vĩnh viễn, để các bản build của mọi dự án phụ thuộc vào các crate từ [crates.io](https://crates.io/) sẽ tiếp tục hoạt động. Cho phép xóa phiên bản sẽ khiến mục tiêu đó không thể thực hiện được. Tuy nhiên, không có giới hạn nào về số lượng phiên bản crate mà bạn có thể publish.

Chạy lại lệnh `cargo publish`. Lần này nó sẽ thành công:

```console
$ cargo publish
    Updating crates.io index
   Packaging guessing_game v0.1.0 (file:///projects/guessing_game)
    Packaged 6 files, 1.2KiB (895.0B compressed)
   Verifying guessing_game v0.1.0 (file:///projects/guessing_game)
   Compiling guessing_game v0.1.0
(file:///projects/guessing_game/target/package/guessing_game-0.1.0)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.19s
   Uploading guessing_game v0.1.0 (file:///projects/guessing_game)
    Uploaded guessing_game v0.1.0 to registry `crates-io`
note: waiting for `guessing_game v0.1.0` to be available at registry
`crates-io`.
You may press ctrl-c to skip waiting; the crate should be available shortly.
   Published guessing_game v0.1.0 at registry `crates-io`
```

Xin chúc mừng! Giờ bạn đã chia sẻ code của mình với cộng đồng Rust, và bất kỳ ai cũng có thể dễ dàng thêm crate của bạn làm dependency cho dự án của họ.

### Publish phiên bản mới của một crate đã có

Khi bạn đã thay đổi crate và sẵn sàng phát hành một phiên bản mới, bạn thay đổi giá trị `version` được chỉ định trong file *Cargo.toml* và publish lại. Hãy dùng [các quy tắc Semantic Versioning](https://semver.org/) để quyết định số phiên bản tiếp theo phù hợp, dựa trên loại thay đổi mà bạn đã thực hiện. Sau đó, chạy `cargo publish` để tải phiên bản mới lên.

### Đánh dấu ngừng dùng (deprecate) các phiên bản trên Crates.io

Mặc dù bạn không thể xóa các phiên bản trước đó của một crate, bạn có thể ngăn bất kỳ dự án nào trong tương lai thêm chúng làm dependency mới. Điều này hữu ích khi một phiên bản crate bị hỏng vì lý do này hay lý do khác. Trong những tình huống như vậy, Cargo hỗ trợ yank một phiên bản crate.

*Yank* một phiên bản sẽ ngăn các dự án mới phụ thuộc vào phiên bản đó, trong khi vẫn cho phép tất cả các dự án hiện có đang phụ thuộc vào nó tiếp tục hoạt động. Về bản chất, yank có nghĩa là mọi dự án đã có *Cargo.lock* sẽ không bị hỏng, và mọi file *Cargo.lock* được sinh ra trong tương lai sẽ không dùng phiên bản đã bị yank.

Để yank một phiên bản của crate, trong thư mục của crate mà bạn đã publish trước đó, hãy chạy `cargo yank` và chỉ định phiên bản mà bạn muốn yank. Ví dụ, nếu chúng ta đã publish một crate tên là `guessing_game` phiên bản 1.0.1 và muốn yank nó, chúng ta sẽ chạy lệnh sau trong thư mục dự án của `guessing_game`:

```console
$ cargo yank --vers 1.0.1
    Updating crates.io index
        Yank guessing_game@1.0.1
```

Bằng cách thêm `--undo` vào lệnh, bạn cũng có thể hoàn tác một lần yank và cho phép các dự án lại bắt đầu phụ thuộc vào một phiên bản:

```console
$ cargo yank --vers 1.0.1 --undo
    Updating crates.io index
      Unyank guessing_game@1.0.1
```

Yank *không* xóa bất kỳ đoạn code nào. Ví dụ, nó không thể xóa những thông tin bí mật (secret) đã vô tình bị tải lên. Nếu điều đó xảy ra, bạn phải reset những thông tin bí mật đó ngay lập tức.
