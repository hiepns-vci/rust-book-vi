<!-- source: https://doc.rust-lang.org/stable/book/ch11-01-writing-tests.html -->

## Cách viết test

*Test* là các hàm Rust dùng để xác minh rằng phần code không phải test đang hoạt động
theo cách được mong đợi. Thân của các hàm test thường thực hiện ba hành động sau:

- Thiết lập mọi dữ liệu hoặc trạng thái cần thiết.
- Chạy đoạn code mà bạn muốn test.
- Khẳng định (assert) rằng kết quả đúng như bạn mong đợi.

Hãy cùng xem các tính năng mà Rust cung cấp riêng cho việc viết test thực hiện những
hành động này, bao gồm attribute `test`, một vài macro, và attribute `should_panic`.

### Cấu trúc của hàm test

Ở dạng đơn giản nhất, một test trong Rust là một hàm được chú thích bằng attribute
`test`. Attribute là metadata về các đoạn code Rust; một ví dụ là attribute `derive`
mà chúng ta đã dùng với struct trong Chương 5. Để biến một hàm thành hàm test, hãy
thêm `#[test]` vào dòng trước `fn`. Khi bạn chạy test bằng lệnh `cargo test`, Rust
build ra một binary test runner chạy các hàm được chú thích và báo cáo xem từng hàm
test pass hay fail.

Mỗi khi chúng ta tạo một dự án thư viện mới bằng Cargo, một module test chứa sẵn một
hàm test sẽ được tự động sinh ra cho chúng ta. Module này cung cấp cho bạn một khuôn
mẫu để viết test, để bạn không phải tra cứu lại cấu trúc và cú pháp chính xác mỗi khi
bắt đầu một dự án mới. Bạn có thể thêm bao nhiêu hàm test và bao nhiêu module test tùy
thích!

Chúng ta sẽ khám phá một số khía cạnh về cách test hoạt động bằng cách thử nghiệm với
test mẫu trước khi thực sự test bất kỳ đoạn code nào. Sau đó, chúng ta sẽ viết một số
test thực tế gọi tới đoạn code chúng ta đã viết và khẳng định rằng hành vi của nó là
đúng.

Hãy tạo một dự án thư viện mới tên là `adder` dùng để cộng hai số:

```console
$ cargo new adder --lib
     Created library `adder` project
$ cd adder
```

Nội dung của file *src/lib.rs* trong thư viện `adder` của bạn sẽ trông giống như
Listing 11-1.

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

[Listing 11-1](#listing-11-1): Đoạn code được `cargo new` tự động sinh ra

File bắt đầu với một hàm ví dụ `add` để chúng ta có cái gì đó để test.

Lúc này, hãy chỉ tập trung vào hàm `it_works`. Lưu ý annotation `#[test]`: Attribute
này cho biết đây là một hàm test, để test runner biết phải coi hàm này là một test.
Chúng ta cũng có thể có các hàm không phải test trong module `tests` để giúp thiết lập
các kịch bản chung hoặc thực hiện các thao tác chung, vì vậy chúng ta luôn cần chỉ rõ
hàm nào là test.

Thân hàm ví dụ dùng macro `assert_eq!` để khẳng định rằng `result`, chứa kết quả của
việc gọi `add` với 2 và 2, bằng 4. Phép khẳng định này đóng vai trò là ví dụ về định
dạng của một test điển hình. Hãy chạy nó để thấy rằng test này pass.

Lệnh `cargo test` chạy mọi test trong dự án của chúng ta, như trong Listing 11-2.

```console
$ cargo test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.57s
     Running unittests src/lib.rs (target/debug/deps/adder-01ad14159ff659ab)

running 1 test
test tests::it_works ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests adder

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

[Listing 11-2](#listing-11-2): Output khi chạy test được tự động sinh ra

Cargo đã compile và chạy test. Chúng ta thấy dòng `running 1 test`. Dòng tiếp theo cho
thấy tên của hàm test được sinh ra, gọi là `tests::it_works`, và kết quả của việc chạy
test đó là `ok`. Phần tóm tắt tổng thể `test result: ok.` có nghĩa là mọi test đều
pass, và phần ghi `1 passed; 0 failed` là tổng số test đã pass hoặc fail.

Có thể đánh dấu một test là bị bỏ qua (ignored) để nó không chạy trong một lần cụ thể
nào đó; chúng ta sẽ đề cập điều đó trong phần [“Bỏ qua test trừ khi được yêu cầu
cụ thể”](ch11-02-running-tests.md#ignoring-tests-unless-specifically-requested) ở phần
sau của chương này. Vì chúng ta chưa làm điều đó ở đây, phần tóm tắt hiển thị `0 ignored`.
Chúng ta cũng có thể truyền một đối số cho lệnh `cargo test` để chỉ chạy những test có
tên khớp với một chuỗi; việc này được gọi là *lọc* (filtering), và chúng ta sẽ đề cập
nó trong phần [“Chạy một tập con các test theo
tên”](ch11-02-running-tests.md#running-a-subset-of-tests-by-name). Ở đây, chúng ta chưa
lọc các test được chạy, nên cuối phần tóm tắt hiển thị `0 filtered out`.

Thống kê `0 measured` dành cho benchmark test, loại test đo hiệu năng. Tại thời điểm
viết sách này, benchmark test chỉ có sẵn trong Rust nightly. Hãy xem
[tài liệu về benchmark test](https://doc.rust-lang.org/stable/unstable-book/library-features/test.html) để tìm hiểu
thêm.

Phần tiếp theo của output test bắt đầu từ `Doc-tests adder` dành cho kết quả của các
documentation test. Hiện chúng ta chưa có documentation test nào, nhưng Rust có thể
compile mọi ví dụ code xuất hiện trong tài liệu API của chúng ta. Tính năng này giúp
tài liệu và code của bạn luôn đồng bộ với nhau! Chúng ta sẽ bàn về cách viết
documentation test trong phần [“Documentation comment dùng làm
test”](ch14-02-publishing-to-crates-io.md#documentation-comments-as-tests) ở Chương 14.
Còn bây giờ, chúng ta sẽ bỏ qua output `Doc-tests`.

Hãy bắt đầu tùy chỉnh test theo nhu cầu của chúng ta. Trước tiên, đổi tên hàm
`it_works` thành một tên khác, chẳng hạn `exploration`, như sau:

Tên file: src/lib.rs

```rust
pub fn add(left: u64, right: u64) -> u64 {
    left + right
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn exploration() {
        let result = add(2, 2);
        assert_eq!(result, 4);
    }
}
```

Sau đó, chạy lại `cargo test`. Output giờ hiển thị `exploration` thay vì `it_works`:

```console
$ cargo test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.59s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 1 test
test tests::exploration ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests adder

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Giờ chúng ta sẽ thêm một test khác, nhưng lần này chúng ta sẽ tạo một test bị fail!
Test fail khi có thứ gì đó trong hàm test bị panic. Mỗi test được chạy trong một thread
mới, và khi thread chính thấy một thread test đã chết, test đó được đánh dấu là fail.
Trong Chương 9, chúng ta đã nói rằng cách đơn giản nhất để gây panic là gọi macro
`panic!`. Hãy nhập test mới dưới dạng một hàm tên là `another`, để file *src/lib.rs*
của bạn trông giống như Listing 11-3.

Tên file: src/lib.rs

```rust
pub fn add(left: u64, right: u64) -> u64 {
    left + right
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn exploration() {
        let result = add(2, 2);
        assert_eq!(result, 4);
    }

    #[test]
    fn another() {
        panic!("Make this test fail");
    }
}
```

[Listing 11-3](#listing-11-3): Thêm một test thứ hai sẽ fail vì chúng ta gọi macro `panic!`

Chạy lại các test bằng `cargo test`. Output sẽ trông giống như Listing 11-4, cho thấy
test `exploration` của chúng ta pass còn `another` thì fail.

```console
$ cargo test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.72s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 2 tests
test tests::another ... FAILED
test tests::exploration ... ok

failures:

---- tests::another stdout ----

thread 'tests::another' (6019162) panicked at src/lib.rs:17:9:
Make this test fail
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

failures:
    tests::another

test result: FAILED. 1 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

[Listing 11-4](#listing-11-4): Kết quả test khi một test pass và một test fail

Thay vì `ok`, dòng `test tests::another` hiển thị `FAILED`. Hai phần mới xuất hiện giữa
các kết quả riêng lẻ và phần tóm tắt: Phần thứ nhất hiển thị lý do chi tiết cho từng
test bị fail. Trong trường hợp này, chúng ta nhận được chi tiết rằng `tests::another`
đã fail vì nó panic với thông điệp `Make this test fail` ở dòng 17 trong file
*src/lib.rs*. Phần tiếp theo chỉ liệt kê tên của tất cả các test bị fail, điều này hữu
ích khi có rất nhiều test và rất nhiều output chi tiết về test bị fail. Chúng ta có thể
dùng tên của một test bị fail để chỉ chạy riêng test đó nhằm debug dễ dàng hơn; chúng
ta sẽ nói thêm về các cách chạy test trong phần [“Kiểm soát cách test được
chạy”](ch11-02-running-tests.md#controlling-how-tests-are-run).

Dòng tóm tắt hiển thị ở cuối: Nhìn chung, kết quả test của chúng ta là `FAILED`. Chúng
ta có một test pass và một test fail.

Giờ bạn đã thấy kết quả test trông như thế nào trong các kịch bản khác nhau, hãy cùng
xem một số macro khác ngoài `panic!` hữu ích trong test.

### Kiểm tra kết quả với `assert!`

Macro `assert!`, được cung cấp bởi thư viện chuẩn, rất hữu ích khi bạn muốn đảm bảo
rằng một điều kiện nào đó trong test được đánh giá là `true`. Chúng ta truyền cho macro
`assert!` một đối số được đánh giá thành một giá trị Boolean. Nếu giá trị là `true`,
không có gì xảy ra và test pass. Nếu giá trị là `false`, macro `assert!` gọi `panic!`
để khiến test fail. Việc dùng macro `assert!` giúp chúng ta kiểm tra rằng code của mình
đang hoạt động theo cách chúng ta muốn.

Trong Chương 5, Listing 5-15, chúng ta đã dùng struct `Rectangle` và method
`can_hold`, được nhắc lại ở đây trong Listing 11-5. Hãy đặt đoạn code này vào file
*src/lib.rs*, rồi viết một số test cho nó bằng macro `assert!`.

Tên file: src/lib.rs

```rust
#[derive(Debug)]
struct Rectangle {
    width: u32,
    height: u32,
}

impl Rectangle {
    fn can_hold(&self, other: &Rectangle) -> bool {
        self.width > other.width && self.height > other.height
    }
}
```

[Listing 11-5](#listing-11-5): Struct `Rectangle` và method `can_hold` của nó từ Chương 5

Method `can_hold` trả về một Boolean, nghĩa là nó là trường hợp sử dụng hoàn hảo cho
macro `assert!`. Trong Listing 11-6, chúng ta viết một test chạy thử method `can_hold`
bằng cách tạo một instance `Rectangle` có chiều rộng 8 và chiều cao 7, rồi khẳng định
rằng nó có thể chứa một instance `Rectangle` khác có chiều rộng 5 và chiều cao 1.

Tên file: src/lib.rs

```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn larger_can_hold_smaller() {
        let larger = Rectangle {
            width: 8,
            height: 7,
        };
        let smaller = Rectangle {
            width: 5,
            height: 1,
        };

        assert!(larger.can_hold(&smaller));
    }
}
```

[Listing 11-6](#listing-11-6): Một test cho `can_hold` kiểm tra xem một hình chữ nhật lớn hơn có thực sự chứa được một hình chữ nhật nhỏ hơn hay không

Lưu ý dòng `use super::*;` bên trong module `tests`. Module `tests` là một module bình
thường, tuân theo các quy tắc về khả năng hiển thị (visibility) thông thường mà chúng
ta đã đề cập trong Chương 7 ở phần [“Đường dẫn để tham chiếu tới một item trong cây
module”](ch07-03-paths-for-referring-to-an-item-in-the-module-tree.md). Vì module
`tests` là một module bên trong, chúng ta cần đưa đoạn code đang được test trong module
bên ngoài vào scope của module bên trong. Ở đây chúng ta dùng một glob, nên bất cứ thứ
gì chúng ta định nghĩa trong module bên ngoài đều khả dụng cho module `tests` này.

Chúng ta đã đặt tên test là `larger_can_hold_smaller`, và đã tạo hai instance
`Rectangle` cần thiết. Sau đó, chúng ta gọi macro `assert!` và truyền cho nó kết quả
của việc gọi `larger.can_hold(&smaller)`. Biểu thức này được kỳ vọng sẽ trả về `true`,
nên test của chúng ta sẽ pass. Hãy cùng kiểm chứng!

```console
$ cargo test
   Compiling rectangle v0.1.0 (file:///projects/rectangle)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.66s
     Running unittests src/lib.rs (target/debug/deps/rectangle-6584c4561e48942e)

running 1 test
test tests::larger_can_hold_smaller ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests rectangle

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Nó pass thật! Hãy thêm một test khác, lần này khẳng định rằng một hình chữ nhật nhỏ hơn
không thể chứa một hình chữ nhật lớn hơn:

Tên file: src/lib.rs

```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn larger_can_hold_smaller() {
        // --snip--
    }

    #[test]
    fn smaller_cannot_hold_larger() {
        let larger = Rectangle {
            width: 8,
            height: 7,
        };
        let smaller = Rectangle {
            width: 5,
            height: 1,
        };

        assert!(!smaller.can_hold(&larger));
    }
}
```

Vì kết quả đúng của hàm `can_hold` trong trường hợp này là `false`, chúng ta cần phủ
định kết quả đó trước khi truyền nó cho macro `assert!`. Nhờ vậy, test của chúng ta sẽ
pass nếu `can_hold` trả về `false`:

```console
$ cargo test
   Compiling rectangle v0.1.0 (file:///projects/rectangle)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.66s
     Running unittests src/lib.rs (target/debug/deps/rectangle-6584c4561e48942e)

running 2 tests
test tests::larger_can_hold_smaller ... ok
test tests::smaller_cannot_hold_larger ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests rectangle

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Hai test đều pass! Giờ hãy xem điều gì xảy ra với kết quả test khi chúng ta đưa một bug
vào code. Chúng ta sẽ thay đổi implementation của method `can_hold` bằng cách thay dấu
lớn hơn (`>`) bằng dấu nhỏ hơn (`<`) khi nó so sánh chiều rộng:

```rust
// --snip--
impl Rectangle {
    fn can_hold(&self, other: &Rectangle) -> bool {
        self.width < other.width && self.height > other.height
    }
}
```

Chạy test lúc này cho ra kết quả sau:

```console
$ cargo test
   Compiling rectangle v0.1.0 (file:///projects/rectangle)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.66s
     Running unittests src/lib.rs (target/debug/deps/rectangle-6584c4561e48942e)

running 2 tests
test tests::larger_can_hold_smaller ... FAILED
test tests::smaller_cannot_hold_larger ... ok

failures:

---- tests::larger_can_hold_smaller stdout ----

thread 'tests::larger_can_hold_smaller' (6020788) panicked at src/lib.rs:28:9:
assertion failed: larger.can_hold(&smaller)
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

failures:
    tests::larger_can_hold_smaller

test result: FAILED. 1 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

Test của chúng ta đã bắt được bug! Vì `larger.width` là `8` còn `smaller.width` là `5`,
phép so sánh chiều rộng trong `can_hold` giờ trả về `false`: 8 không nhỏ hơn 5.

### Kiểm tra sự bằng nhau với `assert_eq!` và `assert_ne!`

Một cách phổ biến để xác minh chức năng là test sự bằng nhau giữa kết quả của đoạn code
đang được test và giá trị mà bạn mong đợi đoạn code trả về. Bạn có thể làm điều này
bằng cách dùng macro `assert!` và truyền cho nó một biểu thức dùng toán tử `==`. Tuy
nhiên, đây là loại test phổ biến đến mức thư viện chuẩn cung cấp một cặp macro—
`assert_eq!` và `assert_ne!`—để thực hiện loại test này thuận tiện hơn. Các macro này
lần lượt so sánh hai đối số xem chúng bằng nhau hay khác nhau. Chúng cũng sẽ in ra hai
giá trị nếu phép khẳng định fail, giúp dễ dàng thấy được *vì sao* test fail; ngược lại,
macro `assert!` chỉ cho biết rằng nó nhận được giá trị `false` cho biểu thức `==`, mà
không in ra các giá trị dẫn đến giá trị `false` đó.

Trong Listing 11-7, chúng ta viết một hàm tên là `add_two` cộng `2` vào tham số của nó,
rồi test hàm này bằng macro `assert_eq!`.

Tên file: src/lib.rs

```rust
pub fn add_two(a: u64) -> u64 {
    a + 2
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn it_adds_two() {
        let result = add_two(2);
        assert_eq!(result, 4);
    }
}
```

[Listing 11-7](#listing-11-7): Test hàm `add_two` bằng macro `assert_eq!`

Hãy kiểm tra xem nó có pass không!

```console
$ cargo test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.58s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 1 test
test tests::it_adds_two ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests adder

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Chúng ta tạo một biến tên là `result` chứa kết quả của việc gọi `add_two(2)`. Sau đó,
chúng ta truyền `result` và `4` làm đối số cho macro `assert_eq!`. Dòng output cho test
này là `test tests::it_adds_two ... ok`, và chữ `ok` cho biết test của chúng ta đã
pass!

Hãy đưa một bug vào code để xem `assert_eq!` trông như thế nào khi nó fail. Thay đổi
implementation của hàm `add_two` để nó cộng `3` thay vì 2:

```rust
pub fn add_two(a: u64) -> u64 {
    a + 3
}
```

Chạy lại các test:

```console
$ cargo test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.61s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 1 test
test tests::it_adds_two ... FAILED

failures:

---- tests::it_adds_two stdout ----

thread 'tests::it_adds_two' (6020955) panicked at src/lib.rs:12:9:
assertion `left == right` failed
  left: 5
 right: 4
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

failures:
    tests::it_adds_two

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

Test của chúng ta đã bắt được bug! Test `tests::it_adds_two` fail, và thông điệp cho
chúng ta biết rằng phép khẳng định bị fail là `left == right` cũng như giá trị của
`left` và `right` là gì. Thông điệp này giúp chúng ta bắt đầu debug: Đối số `left`,
nơi chứa kết quả của việc gọi `add_two(2)`, là `5`, nhưng đối số `right` lại là `4`.
Bạn có thể hình dung điều này sẽ đặc biệt hữu ích khi chúng ta có rất nhiều test đang
chạy.

Lưu ý rằng trong một số ngôn ngữ và test framework, tham số của các hàm khẳng định sự
bằng nhau được gọi là `expected` và `actual`, và thứ tự chúng ta chỉ định các đối số là
quan trọng. Tuy nhiên, trong Rust, chúng được gọi là `left` và `right`, và thứ tự chúng
ta chỉ định giá trị mong đợi và giá trị mà code tạo ra không quan trọng. Chúng ta có
thể viết phép khẳng định trong test này là `assert_eq!(4, result)`, và nó sẽ cho ra
cùng thông điệp lỗi hiển thị `` assertion `left == right` failed ``.

Macro `assert_ne!` sẽ pass nếu hai giá trị chúng ta đưa cho nó không bằng nhau và sẽ
fail nếu chúng bằng nhau. Macro này hữu ích nhất cho những trường hợp khi chúng ta
không chắc một giá trị *sẽ* là gì, nhưng biết chắc giá trị đó *không nên* là gì. Ví dụ,
nếu chúng ta đang test một hàm được đảm bảo sẽ thay đổi đầu vào của nó theo cách nào
đó, nhưng cách mà đầu vào bị thay đổi lại phụ thuộc vào ngày trong tuần mà chúng ta
chạy test, thì điều tốt nhất nên khẳng định có lẽ là output của hàm không bằng với đầu
vào.

Bên dưới bề mặt, macro `assert_eq!` và `assert_ne!` lần lượt dùng toán tử `==` và
`!=`. Khi phép khẳng định fail, các macro này in đối số của chúng bằng định dạng debug,
nghĩa là các giá trị được so sánh phải implement trait `PartialEq` và `Debug`. Mọi type
nguyên thủy và hầu hết các type của thư viện chuẩn đều implement các trait này. Với
struct và enum do bạn tự định nghĩa, bạn sẽ cần implement `PartialEq` để khẳng định sự
bằng nhau của các type đó. Bạn cũng sẽ cần implement `Debug` để in ra các giá trị khi
phép khẳng định fail. Vì cả hai trait đều là derivable trait (trait có thể derive),
như đã đề cập trong Listing 5-12 ở Chương 5, việc này thường đơn giản là thêm annotation
`#[derive(PartialEq, Debug)]` vào định nghĩa struct hoặc enum của bạn. Hãy xem Phụ lục
C, [“Derivable Traits,”](appendix-03-derivable-traits.md) để biết thêm chi tiết về các
trait này và những derivable trait khác.

### Thêm thông điệp lỗi tùy chỉnh

Bạn cũng có thể thêm một thông điệp tùy chỉnh để in ra cùng với thông điệp lỗi, dưới
dạng các đối số tùy chọn cho các macro `assert!`, `assert_eq!` và `assert_ne!`. Mọi
đối số được chỉ định sau các đối số bắt buộc sẽ được chuyển tiếp cho macro `format!`
(đã bàn trong phần [“Nối chuỗi bằng `+` hoặc
`format!`”](ch08-02-strings.md#concatenating-with--or-format) ở Chương 8), nên bạn có
thể truyền một format string chứa các placeholder `{}` cùng các giá trị để điền vào
những placeholder đó. Thông điệp tùy chỉnh rất hữu ích để ghi lại ý nghĩa của một phép
khẳng định; khi một test fail, bạn sẽ hiểu rõ hơn vấn đề của code là gì.

Ví dụ, giả sử chúng ta có một hàm chào mọi người theo tên và muốn test rằng tên mà
chúng ta truyền vào hàm xuất hiện trong output:

Tên file: src/lib.rs

```rust
pub fn greeting(name: &str) -> String {
    format!("Hello {name}!")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn greeting_contains_name() {
        let result = greeting("Carol");
        assert!(result.contains("Carol"));
    }
}
```

Yêu cầu cho chương trình này vẫn chưa được thống nhất, và chúng ta khá chắc rằng đoạn
chữ `Hello` ở đầu lời chào sẽ thay đổi. Chúng ta quyết định không muốn phải cập nhật
test khi yêu cầu thay đổi, nên thay vì kiểm tra sự bằng nhau chính xác với giá trị được
trả về từ hàm `greeting`, chúng ta sẽ chỉ khẳng định rằng output có chứa nội dung của
tham số đầu vào.

Giờ hãy đưa một bug vào đoạn code này bằng cách thay đổi `greeting` để loại bỏ `name`,
nhằm xem một test fail mặc định trông như thế nào:

```rust
pub fn greeting(name: &str) -> String {
    String::from("Hello!")
}
```

Chạy test này cho ra kết quả sau:

```console
$ cargo test
   Compiling greeter v0.1.0 (file:///projects/greeter)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.91s
     Running unittests src/lib.rs (target/debug/deps/greeter-170b942eb5bf5e3a)

running 1 test
test tests::greeting_contains_name ... FAILED

failures:

---- tests::greeting_contains_name stdout ----

thread 'tests::greeting_contains_name' (6021143) panicked at src/lib.rs:12:9:
assertion failed: result.contains("Carol")
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

failures:
    tests::greeting_contains_name

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

Kết quả này chỉ cho biết rằng phép khẳng định đã fail và nó nằm ở dòng nào. Một thông
điệp lỗi hữu ích hơn sẽ in ra giá trị từ hàm `greeting`. Hãy thêm một thông điệp lỗi
tùy chỉnh gồm một format string với một placeholder được điền bằng giá trị thực tế mà
chúng ta nhận được từ hàm `greeting`:

```rust
    #[test]
    fn greeting_contains_name() {
        let result = greeting("Carol");
        assert!(
            result.contains("Carol"),
            "Greeting did not contain name, value was `{result}`"
        );
    }
```

Giờ khi chạy test, chúng ta sẽ nhận được một thông báo lỗi nhiều thông tin hơn:

```console
$ cargo test
   Compiling greeter v0.1.0 (file:///projects/greeter)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.93s
     Running unittests src/lib.rs (target/debug/deps/greeter-170b942eb5bf5e3a)

running 1 test
test tests::greeting_contains_name ... FAILED

failures:

---- tests::greeting_contains_name stdout ----

thread 'tests::greeting_contains_name' (6021333) panicked at src/lib.rs:12:9:
Greeting did not contain name, value was `Hello!`
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

failures:
    tests::greeting_contains_name

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

Chúng ta có thể thấy giá trị thực sự nhận được trong output của test, điều này sẽ giúp
chúng ta debug xem điều gì đã xảy ra thay vì điều mà chúng ta mong đợi sẽ xảy ra.

### Kiểm tra panic với `should_panic`

Ngoài việc kiểm tra giá trị trả về, điều quan trọng là kiểm tra xem code của chúng ta
có xử lý các tình huống lỗi như mong đợi hay không. Ví dụ, hãy xem type `Guess` mà
chúng ta đã tạo trong Chương 9, Listing 9-13. Những đoạn code khác sử dụng `Guess` dựa
vào sự đảm bảo rằng các instance `Guess` sẽ chỉ chứa giá trị nằm trong khoảng từ 1
đến 100. Chúng ta có thể viết một test đảm bảo rằng việc cố tạo một instance `Guess` với
giá trị nằm ngoài khoảng đó sẽ gây panic.

Chúng ta làm điều này bằng cách thêm attribute `should_panic` vào hàm test. Test pass
nếu đoạn code bên trong hàm bị panic; test fail nếu đoạn code bên trong hàm không
panic.

Listing 11-8 cho thấy một test kiểm tra rằng các tình huống lỗi của `Guess::new` xảy ra
khi chúng ta mong đợi.

Tên file: src/lib.rs

```rust
pub struct Guess {
    value: i32,
}

impl Guess {
    pub fn new(value: i32) -> Guess {
        if value < 1 || value > 100 {
            panic!("Guess value must be between 1 and 100, got {value}.");
        }

        Guess { value }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    #[should_panic]
    fn greater_than_100() {
        Guess::new(200);
    }
}
```

[Listing 11-8](#listing-11-8): Test rằng một điều kiện sẽ gây ra `panic!`

Chúng ta đặt attribute `#[should_panic]` sau attribute `#[test]` và trước hàm test mà
nó áp dụng. Hãy xem kết quả khi test này pass:

```console
$ cargo test
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.58s
     Running unittests src/lib.rs (target/debug/deps/guessing_game-57d70c3acb738f4d)

running 1 test
test tests::greater_than_100 - should panic ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests guessing_game

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Trông ổn đấy! Giờ hãy đưa một bug vào code bằng cách bỏ điều kiện khiến hàm `new` panic
nếu giá trị lớn hơn 100:

```rust
// --snip--
impl Guess {
    pub fn new(value: i32) -> Guess {
        if value < 1 {
            panic!("Guess value must be between 1 and 100, got {value}.");
        }

        Guess { value }
    }
}
```

Khi chạy test trong Listing 11-8, nó sẽ fail:

```console
$ cargo test
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.62s
     Running unittests src/lib.rs (target/debug/deps/guessing_game-57d70c3acb738f4d)

running 1 test
test tests::greater_than_100 - should panic ... FAILED

failures:

---- tests::greater_than_100 stdout ----
note: test did not panic as expected at src/lib.rs:21:8

failures:
    tests::greater_than_100

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

Trong trường hợp này chúng ta không nhận được thông điệp hữu ích lắm, nhưng khi nhìn
vào hàm test, chúng ta thấy nó được chú thích bằng `#[should_panic]`. Lỗi mà chúng ta
nhận được có nghĩa là đoạn code trong hàm test đã không gây ra panic.

Các test dùng `should_panic` có thể thiếu chính xác. Một test `should_panic` vẫn sẽ
pass ngay cả khi test panic vì một lý do khác với lý do chúng ta mong đợi. Để làm cho
các test `should_panic` chính xác hơn, chúng ta có thể thêm một tham số tùy chọn
`expected` vào attribute `should_panic`. Test harness sẽ đảm bảo rằng thông điệp lỗi có
chứa đoạn văn bản được cung cấp. Ví dụ, hãy xem đoạn code đã sửa đổi cho `Guess` trong
Listing 11-9, trong đó hàm `new` panic với các thông điệp khác nhau tùy thuộc vào việc
giá trị quá nhỏ hay quá lớn.

Tên file: src/lib.rs

```rust
// --snip--

impl Guess {
    pub fn new(value: i32) -> Guess {
        if value < 1 {
            panic!(
                "Guess value must be greater than or equal to 1, got {value}."
            );
        } else if value > 100 {
            panic!(
                "Guess value must be less than or equal to 100, got {value}."
            );
        }

        Guess { value }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    #[should_panic(expected = "less than or equal to 100")]
    fn greater_than_100() {
        Guess::new(200);
    }
}
```

[Listing 11-9](#listing-11-9): Test một `panic!` với thông điệp panic chứa một chuỗi con được chỉ định

Test này sẽ pass vì giá trị chúng ta đặt trong tham số `expected` của attribute
`should_panic` là một chuỗi con của thông điệp mà hàm `Guess::new` dùng khi panic.
Chúng ta cũng có thể chỉ định toàn bộ thông điệp panic mà chúng ta mong đợi, trong
trường hợp này sẽ là `Guess value must be less than or equal to 100, got 200`. Việc bạn
chọn chỉ định những gì phụ thuộc vào việc bao nhiêu phần của thông điệp panic là duy
nhất hay động, và bạn muốn test của mình chính xác tới mức nào. Trong trường hợp này,
một chuỗi con của thông điệp panic là đủ để đảm bảo rằng đoạn code trong hàm test thực
thi nhánh `else if value > 100`.

Để xem điều gì xảy ra khi một test `should_panic` có thông điệp `expected` bị fail, hãy
một lần nữa đưa một bug vào code bằng cách hoán đổi thân của khối `if value < 1` và khối
`else if value > 100`:

```rust
        if value < 1 {
            panic!(
                "Guess value must be less than or equal to 100, got {value}."
            );
        } else if value > 100 {
            panic!(
                "Guess value must be greater than or equal to 1, got {value}."
            );
        }
```

Lần này khi chạy test `should_panic`, nó sẽ fail:

```console
$ cargo test
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.66s
     Running unittests src/lib.rs (target/debug/deps/guessing_game-57d70c3acb738f4d)

running 1 test
test tests::greater_than_100 - should panic ... FAILED

failures:

---- tests::greater_than_100 stdout ----

thread 'tests::greater_than_100' (6021675) panicked at src/lib.rs:12:13:
Guess value must be greater than or equal to 1, got 200.
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
note: panic did not contain expected string
      panic message: "Guess value must be greater than or equal to 1, got 200."
 expected substring: "less than or equal to 100"

failures:
    tests::greater_than_100

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

Thông điệp lỗi cho biết test này quả thật đã panic như chúng ta mong đợi, nhưng thông
điệp panic không chứa chuỗi được mong đợi là `less than or equal to 100`. Thông điệp
panic mà chúng ta thực sự nhận được trong trường hợp này là
`Guess value must be greater than or equal to 1, got 200`. Giờ chúng ta có thể bắt đầu
tìm xem bug của mình nằm ở đâu!

### Sử dụng `Result<T, E>` trong test

Tất cả các test của chúng ta cho đến giờ đều panic khi fail. Chúng ta cũng có thể viết
test sử dụng `Result<T, E>`! Đây là test từ Listing 11-1, được viết lại để dùng
`Result<T, E>` và trả về một `Err` thay vì panic:

```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn it_works() -> Result<(), String> {
        let result = add(2, 2);

        if result == 4 {
            Ok(())
        } else {
            Err(String::from("two plus two does not equal four"))
        }
    }
}
```

Hàm `it_works` giờ có kiểu trả về `Result<(), String>`. Trong thân hàm, thay vì gọi
macro `assert_eq!`, chúng ta trả về `Ok(())` khi test pass và một `Err` chứa một
`String` bên trong khi test fail.

Viết test sao cho chúng trả về `Result<T, E>` cho phép bạn dùng toán tử dấu chấm hỏi
trong thân test, đây có thể là một cách tiện lợi để viết các test sẽ fail nếu bất kỳ
thao tác nào bên trong chúng trả về một variant `Err`.

Bạn không thể dùng annotation `#[should_panic]` trên các test sử dụng `Result<T, E>`.
Để khẳng định rằng một thao tác trả về một variant `Err`, *đừng* dùng toán tử dấu chấm
hỏi trên giá trị `Result<T, E>`. Thay vào đó, hãy dùng `assert!(value.is_err())`.

Giờ bạn đã biết một vài cách viết test, hãy cùng xem điều gì đang diễn ra khi chúng ta
chạy test và khám phá các tùy chọn khác nhau mà chúng ta có thể dùng với `cargo test`.
