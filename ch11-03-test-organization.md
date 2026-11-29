<!-- source: https://doc.rust-lang.org/stable/book/ch11-03-test-organization.html -->

## Tổ chức test

Như đã đề cập ở đầu chương, testing là một lĩnh vực phức tạp, và những người khác nhau
dùng thuật ngữ cũng như cách tổ chức khác nhau. Cộng đồng Rust nghĩ về test theo hai
nhóm chính: unit test và integration test. *Unit test* nhỏ và tập trung hơn, mỗi lần
test riêng biệt một module, và có thể test các interface private. *Integration test*
hoàn toàn nằm bên ngoài thư viện của bạn và sử dụng code của bạn theo cùng cách mà bất
kỳ đoạn code bên ngoài nào khác sẽ dùng, chỉ thông qua interface public và có thể chạy
thử nhiều module trong mỗi test.

Viết cả hai loại test đều quan trọng để đảm bảo rằng các thành phần trong thư viện của
bạn làm đúng những gì bạn mong đợi, cả khi riêng lẻ lẫn khi kết hợp với nhau.

### Unit test

Mục đích của unit test là test từng đơn vị code một cách tách biệt khỏi phần code còn
lại để nhanh chóng xác định chính xác chỗ nào code đang hoạt động và chỗ nào không hoạt
động như mong đợi. Bạn sẽ đặt unit test trong thư mục *src*, trong từng file cùng với
đoạn code mà chúng test. Quy ước là tạo một module tên `tests` trong mỗi file để chứa
các hàm test và chú thích module đó bằng `cfg(test)`.

#### Module `tests` và `#[cfg(test)]`

Annotation `#[cfg(test)]` trên module `tests` cho Rust biết chỉ compile và chạy code
test khi bạn chạy `cargo test`, chứ không phải khi bạn chạy `cargo build`. Điều này
giúp tiết kiệm thời gian compile khi bạn chỉ muốn build thư viện và tiết kiệm dung lượng
cho artifact được compile ra vì các test không được đưa vào. Bạn sẽ thấy rằng vì
integration test nằm trong một thư mục khác, chúng không cần annotation `#[cfg(test)]`.
Tuy nhiên, vì unit test nằm trong cùng file với code, bạn sẽ dùng `#[cfg(test)]` để chỉ
định rằng chúng không nên được đưa vào kết quả compile.

Hãy nhớ lại rằng khi chúng ta tạo dự án `adder` mới trong phần đầu tiên của chương này,
Cargo đã sinh ra đoạn code này cho chúng ta:

Tên file: src/lib.rs

```rust
pub fn add(left: u64, right: u64) -> u64 {
    left + right
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn it_works() {
        let result = add(2, 2);
        assert_eq!(result, 4);
    }
}
```

Trên module `tests` được tự động sinh ra, attribute `cfg` là viết tắt của
*configuration* (cấu hình) và cho Rust biết rằng item theo sau chỉ nên được đưa vào khi
có một tùy chọn cấu hình nhất định. Trong trường hợp này, tùy chọn cấu hình là `test`,
được Rust cung cấp để compile và chạy test. Bằng cách dùng attribute `cfg`, Cargo chỉ
compile code test của chúng ta nếu chúng ta chủ động chạy test bằng `cargo test`. Điều
này bao gồm mọi hàm hỗ trợ (helper function) có thể nằm trong module này, ngoài các hàm
được chú thích bằng `#[test]`.

#### Test hàm private

Có một cuộc tranh luận trong cộng đồng testing về việc có nên test trực tiếp các hàm
private hay không, và các ngôn ngữ khác khiến việc test hàm private trở nên khó khăn
hoặc không thể. Bất kể bạn theo trường phái testing nào, các quy tắc về tính riêng tư
(privacy) của Rust vẫn cho phép bạn test hàm private. Hãy xem đoạn code trong Listing
11-12 với hàm private `internal_adder`.

Tên file: src/lib.rs

```rust
pub fn add_two(a: u64) -> u64 {
    internal_adder(a, 2)
}

fn internal_adder(left: u64, right: u64) -> u64 {
    left + right
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn internal() {
        let result = internal_adder(2, 2);
        assert_eq!(result, 4);
    }
}
```

[Listing 11-12](#listing-11-12): Test một hàm private

Lưu ý rằng hàm `internal_adder` không được đánh dấu là `pub`. Test chỉ là code Rust, và
module `tests` cũng chỉ là một module khác. Như chúng ta đã bàn trong [“Đường dẫn để
tham chiếu tới một item trong cây
module”](ch07-03-paths-for-referring-to-an-item-in-the-module-tree.md), các item trong
module con có thể dùng các item trong module tổ tiên của chúng. Trong test này, chúng ta
đưa tất cả các item thuộc module cha của module `tests` vào scope bằng `use super::*`,
và sau đó test có thể gọi `internal_adder`. Nếu bạn không nghĩ rằng hàm private nên được
test, không có gì trong Rust bắt buộc bạn phải làm vậy.

### Integration test

Trong Rust, integration test hoàn toàn nằm bên ngoài thư viện của bạn. Chúng sử dụng
thư viện của bạn theo cùng cách mà bất kỳ đoạn code nào khác sẽ dùng, nghĩa là chúng
chỉ có thể gọi các hàm là một phần của API public trong thư viện của bạn. Mục đích của
chúng là test xem nhiều phần của thư viện có hoạt động cùng nhau một cách chính xác hay
không. Những đơn vị code hoạt động đúng khi đứng riêng lẻ vẫn có thể gặp vấn đề khi
được tích hợp với nhau, vì vậy độ bao phủ test (test coverage) của code đã tích hợp
cũng rất quan trọng. Để tạo integration test, trước tiên bạn cần một thư mục *tests*.

#### Thư mục *tests*

Chúng ta tạo một thư mục *tests* ở cấp cao nhất của thư mục dự án, bên cạnh *src*.
Cargo biết phải tìm các file integration test trong thư mục này. Sau đó chúng ta có thể
tạo bao nhiêu file test tùy thích, và Cargo sẽ compile mỗi file thành một crate riêng
biệt.

Hãy tạo một integration test. Với đoạn code trong Listing 11-12 vẫn nằm trong file
*src/lib.rs*, hãy tạo một thư mục *tests*, và tạo một file mới tên là
*tests/integration\_test.rs*. Cấu trúc thư mục của bạn sẽ trông như sau:

```text
adder
├── Cargo.lock
├── Cargo.toml
├── src
│   └── lib.rs
└── tests
    └── integration_test.rs
```

Nhập đoạn code trong Listing 11-13 vào file *tests/integration\_test.rs*.

Tên file: tests/integration\_test.rs

```rust
use adder::add_two;

#[test]
fn it_adds_two() {
    let result = add_two(2);
    assert_eq!(result, 4);
}
```

[Listing 11-13](#listing-11-13): Một integration test cho một hàm trong crate `adder`

Mỗi file trong thư mục *tests* là một crate riêng biệt, nên chúng ta cần đưa thư viện
của mình vào scope của từng crate test. Vì lý do đó, chúng ta thêm `use adder::add_two;`
ở đầu đoạn code, điều mà chúng ta không cần làm trong unit test.

Chúng ta không cần chú thích bất kỳ đoạn code nào trong *tests/integration\_test.rs*
bằng `#[cfg(test)]`. Cargo xử lý thư mục *tests* một cách đặc biệt và chỉ compile các
file trong thư mục này khi chúng ta chạy `cargo test`. Giờ hãy chạy `cargo test`:

```console
$ cargo test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.31s
     Running unittests src/lib.rs (target/debug/deps/adder-1082c4b063a8fbe6)

running 1 test
test tests::internal ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running tests/integration_test.rs (target/debug/deps/integration_test-1082c4b063a8fbe6)

running 1 test
test it_adds_two ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests adder

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Ba phần của output gồm unit test, integration test và doc test. Lưu ý rằng nếu bất kỳ
test nào trong một phần bị fail, các phần tiếp theo sẽ không được chạy. Ví dụ, nếu một
unit test fail, sẽ không có output nào cho integration test và doc test, vì những test
đó chỉ được chạy nếu tất cả unit test đều pass.

Phần đầu tiên dành cho unit test giống như những gì chúng ta đã thấy: một dòng cho mỗi
unit test (một test tên `internal` mà chúng ta đã thêm trong Listing 11-12) và sau đó là
một dòng tóm tắt cho các unit test.

Phần integration test bắt đầu bằng dòng `Running tests/integration_test.rs`. Tiếp theo
là một dòng cho mỗi hàm test trong integration test đó và một dòng tóm tắt kết quả của
integration test, ngay trước khi phần `Doc-tests adder` bắt đầu.

Mỗi file integration test có một phần riêng, nên nếu chúng ta thêm nhiều file hơn vào
thư mục *tests*, sẽ có thêm nhiều phần integration test.

Chúng ta vẫn có thể chạy một hàm integration test cụ thể bằng cách chỉ định tên hàm test
làm đối số cho `cargo test`. Để chạy tất cả các test trong một file integration test cụ
thể, hãy dùng đối số `--test` của `cargo test`, theo sau là tên của file:

```console
$ cargo test --test integration_test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.64s
     Running tests/integration_test.rs (target/debug/deps/integration_test-82e7799c1bc62298)

running 1 test
test it_adds_two ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Lệnh này chỉ chạy các test trong file *tests/integration\_test.rs*.

#### Submodule trong integration test

Khi bạn thêm nhiều integration test hơn, có thể bạn muốn tạo thêm file trong thư mục
*tests* để giúp tổ chức chúng; ví dụ, bạn có thể nhóm các hàm test theo chức năng mà
chúng đang test. Như đã đề cập trước đó, mỗi file trong thư mục *tests* được compile
thành một crate riêng biệt, điều này hữu ích để tạo ra các scope tách biệt nhằm mô
phỏng sát hơn cách người dùng cuối sẽ sử dụng crate của bạn. Tuy nhiên, điều này có
nghĩa là các file trong thư mục *tests* không có cùng hành vi như các file trong *src*,
như bạn đã học ở Chương 7 về cách tách code thành module và file.

Hành vi khác biệt của các file trong thư mục *tests* thể hiện rõ nhất khi bạn có một tập
các hàm hỗ trợ dùng trong nhiều file integration test, và bạn cố làm theo các bước trong
phần [“Tách module thành các file
khác nhau”](ch07-05-separating-modules-into-different-files.md) ở Chương 7 để tách
chúng ra một module chung. Ví dụ, nếu chúng ta tạo *tests/common.rs* và đặt một hàm tên
`setup` trong đó, chúng ta có thể thêm vào `setup` một số đoạn code mà chúng ta muốn gọi
từ nhiều hàm test trong nhiều file test:

Tên file: tests/common.rs

```rust
pub fn setup() {
    // setup code specific to your library's tests would go here
}
```

Khi chạy lại các test, chúng ta sẽ thấy một phần mới trong output test dành cho file
*common.rs*, mặc dù file này không chứa bất kỳ hàm test nào và chúng ta cũng không gọi
hàm `setup` từ bất kỳ đâu:

```console
$ cargo test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.89s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 1 test
test tests::internal ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running tests/common.rs (target/debug/deps/common-92948b65e88960b4)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running tests/integration_test.rs (target/debug/deps/integration_test-92948b65e88960b4)

running 1 test
test it_adds_two ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests adder

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Việc `common` xuất hiện trong kết quả test với dòng `running 0 tests` hiển thị cho nó
không phải là điều chúng ta muốn. Chúng ta chỉ muốn chia sẻ một số đoạn code với các
file integration test khác. Để tránh việc `common` xuất hiện trong output test, thay vì
tạo *tests/common.rs*, chúng ta sẽ tạo *tests/common/mod.rs*. Thư mục dự án giờ trông
như sau:

```text
├── Cargo.lock
├── Cargo.toml
├── src
│   └── lib.rs
└── tests
    ├── common
    │   └── mod.rs
    └── integration_test.rs
```

Đây là quy ước đặt tên cũ hơn mà Rust cũng hiểu, như chúng ta đã đề cập trong [“Đường
dẫn file thay thế”](ch07-05-separating-modules-into-different-files.md#alternate-file-paths)
ở Chương 7. Đặt tên file theo cách này cho Rust biết không được coi module `common` là
một file integration test. Khi chúng ta chuyển code của hàm `setup` vào
*tests/common/mod.rs* và xóa file *tests/common.rs*, phần đó trong output test sẽ không
còn xuất hiện nữa. Các file trong thư mục con của thư mục *tests* không được compile
thành các crate riêng biệt và cũng không có phần riêng trong output test.

Sau khi đã tạo *tests/common/mod.rs*, chúng ta có thể dùng nó như một module từ bất kỳ
file integration test nào. Đây là một ví dụ gọi hàm `setup` từ test `it_adds_two` trong
*tests/integration\_test.rs*:

Tên file: tests/integration\_test.rs

```rust
use adder::add_two;

mod common;

#[test]
fn it_adds_two() {
    common::setup();

    let result = add_two(2);
    assert_eq!(result, 4);
}
```

Lưu ý rằng khai báo `mod common;` giống với khai báo module mà chúng ta đã minh họa
trong Listing 7-21. Sau đó, trong hàm test, chúng ta có thể gọi hàm `common::setup()`.

#### Integration test cho binary crate

Nếu dự án của chúng ta là một binary crate chỉ chứa file *src/main.rs* và không có file
*src/lib.rs*, chúng ta không thể tạo integration test trong thư mục *tests* và đưa các
hàm được định nghĩa trong file *src/main.rs* vào scope bằng câu lệnh `use`. Chỉ library
crate mới công khai các hàm mà crate khác có thể dùng; binary crate được thiết kế để tự
chạy độc lập.

Đây là một trong những lý do mà các dự án Rust cung cấp binary có một file *src/main.rs*
đơn giản gọi tới logic nằm trong file *src/lib.rs*. Với cấu trúc đó, integration test
*có thể* test library crate bằng `use` để sử dụng được các chức năng quan trọng. Nếu
các chức năng quan trọng hoạt động, lượng code nhỏ trong file *src/main.rs* cũng sẽ
hoạt động, và lượng code nhỏ đó không cần phải test.

## Tóm tắt

Các tính năng testing của Rust cung cấp một cách để chỉ định code nên hoạt động như thế
nào nhằm đảm bảo nó tiếp tục hoạt động như bạn mong đợi, ngay cả khi bạn thực hiện thay
đổi. Unit test chạy thử các phần khác nhau của một thư viện một cách riêng biệt và có
thể test các chi tiết implementation private. Integration test kiểm tra xem nhiều phần
của thư viện có hoạt động cùng nhau một cách chính xác hay không, và chúng dùng API
public của thư viện để test code theo cùng cách mà code bên ngoài sẽ sử dụng nó. Mặc dù
hệ thống type và các quy tắc ownership của Rust giúp ngăn chặn một số loại bug, test vẫn
quan trọng để giảm thiểu các bug logic liên quan tới cách code của bạn được kỳ vọng sẽ
hoạt động.

Hãy kết hợp những kiến thức bạn đã học trong chương này và các chương trước để thực hiện
một dự án!
