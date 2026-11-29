<!-- source: https://doc.rust-lang.org/stable/book/ch11-02-running-tests.html -->

## Kiểm soát cách test được chạy

Cũng như `cargo run` compile code của bạn rồi chạy binary thu được, `cargo test`
compile code của bạn ở chế độ test và chạy binary test thu được. Hành vi mặc định của
binary do `cargo test` tạo ra là chạy song song tất cả các test và thu giữ (capture)
output được sinh ra trong quá trình chạy test, ngăn không cho output đó hiển thị và giúp
việc đọc output liên quan đến kết quả test dễ dàng hơn. Tuy nhiên, bạn có thể chỉ định
các tùy chọn dòng lệnh để thay đổi hành vi mặc định này.

Một số tùy chọn dòng lệnh được truyền cho `cargo test`, và một số được truyền cho binary
test thu được. Để tách biệt hai loại đối số này, bạn liệt kê các đối số dành cho
`cargo test`, tiếp theo là dấu phân cách `--`, rồi đến những đối số dành cho binary
test. Chạy `cargo test --help` sẽ hiển thị các tùy chọn bạn có thể dùng với
`cargo test`, còn chạy `cargo test -- --help` sẽ hiển thị các tùy chọn bạn có thể dùng
sau dấu phân cách. Các tùy chọn này cũng được mô tả trong [phần “Tests” của *The `rustc`
Book*](https://doc.rust-lang.org/rustc/tests/index.html).

### Chạy test song song hoặc tuần tự

Khi bạn chạy nhiều test, theo mặc định chúng chạy song song bằng các thread, nghĩa là
chúng chạy xong nhanh hơn và bạn nhận được phản hồi sớm hơn. Vì các test đang chạy cùng
lúc, bạn phải đảm bảo rằng các test của mình không phụ thuộc vào nhau hoặc vào bất kỳ
trạng thái dùng chung nào, kể cả môi trường dùng chung, chẳng hạn như thư mục làm việc
hiện tại hoặc các biến môi trường.

Ví dụ, giả sử mỗi test của bạn chạy một đoạn code tạo ra một file trên đĩa tên là
*test-output.txt* và ghi một số dữ liệu vào file đó. Sau đó, mỗi test đọc dữ liệu trong
file đó và khẳng định rằng file chứa một giá trị cụ thể, giá trị này khác nhau ở mỗi
test. Vì các test chạy cùng lúc, một test có thể ghi đè file trong khoảng thời gian giữa
lúc một test khác ghi file và lúc test đó đọc lại file. Khi đó test thứ hai sẽ fail, không phải vì code
sai mà vì các test đã can thiệp lẫn nhau khi chạy song song. Một giải pháp là đảm bảo
mỗi test ghi vào một file khác nhau; một giải pháp khác là chạy từng test một.

Nếu bạn không muốn chạy test song song hoặc muốn kiểm soát chi tiết hơn số lượng thread
được sử dụng, bạn có thể gửi cờ `--test-threads` cùng với số thread bạn muốn dùng cho
binary test. Hãy xem ví dụ sau:

```console
$ cargo test -- --test-threads=1
```

Chúng ta đặt số thread test là `1`, nói với chương trình rằng không được dùng bất kỳ cơ
chế song song nào. Chạy test bằng một thread sẽ mất nhiều thời gian hơn so với chạy song
song, nhưng các test sẽ không can thiệp lẫn nhau nếu chúng dùng chung trạng thái.

### Hiển thị output của hàm

Theo mặc định, nếu một test pass, thư viện test của Rust sẽ thu giữ mọi thứ được in ra
standard output. Ví dụ, nếu chúng ta gọi `println!` trong một test và test đó pass,
chúng ta sẽ không thấy output của `println!` trong terminal; chúng ta chỉ thấy dòng cho
biết test đã pass. Nếu một test fail, chúng ta sẽ thấy bất cứ thứ gì đã được in ra
standard output cùng với phần còn lại của thông điệp lỗi.

Ví dụ, Listing 11-10 có một hàm đơn giản (hơi ngớ ngẩn) in ra giá trị tham số của nó và
trả về 10, cùng với một test pass và một test fail.

Tên file: src/lib.rs

```rust
fn prints_and_returns_10(a: i32) -> i32 {
    println!("I got the value {a}");
    10
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn this_test_will_pass() {
        let value = prints_and_returns_10(4);
        assert_eq!(value, 10);
    }

    #[test]
    fn this_test_will_fail() {
        let value = prints_and_returns_10(8);
        assert_eq!(value, 5);
    }
}
```

[Listing 11-10](#listing-11-10): Các test cho một hàm gọi `println!`

Khi chạy các test này bằng `cargo test`, chúng ta sẽ thấy output sau:

```console
$ cargo test
   Compiling silly-function v0.1.0 (file:///projects/silly-function)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.58s
     Running unittests src/lib.rs (target/debug/deps/silly_function-160869f38cff9166)

running 2 tests
test tests::this_test_will_fail ... FAILED
test tests::this_test_will_pass ... ok

failures:

---- tests::this_test_will_fail stdout ----
I got the value 8

thread 'tests::this_test_will_fail' (6019863) panicked at src/lib.rs:19:9:
assertion `left == right` failed
  left: 10
 right: 5
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

failures:
    tests::this_test_will_fail

test result: FAILED. 1 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

Lưu ý rằng không có chỗ nào trong output này chúng ta thấy `I got the value 4`, dòng
được in ra khi test pass chạy. Output đó đã bị thu giữ. Output từ test bị fail,
`I got the value 8`, xuất hiện trong phần output tóm tắt test, phần này cũng cho thấy
nguyên nhân khiến test fail.

Nếu chúng ta cũng muốn thấy các giá trị được in ra của những test pass, chúng ta có thể
bảo Rust hiển thị cả output của các test thành công bằng `--show-output`:

```console
$ cargo test -- --show-output
```

Khi chạy lại các test trong Listing 11-10 với cờ `--show-output`, chúng ta thấy output
sau:

```console
$ cargo test -- --show-output
   Compiling silly-function v0.1.0 (file:///projects/silly-function)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.60s
     Running unittests src/lib.rs (target/debug/deps/silly_function-160869f38cff9166)

running 2 tests
test tests::this_test_will_fail ... FAILED
test tests::this_test_will_pass ... ok

successes:

---- tests::this_test_will_pass stdout ----
I got the value 4

successes:
    tests::this_test_will_pass

failures:

---- tests::this_test_will_fail stdout ----
I got the value 8

thread 'tests::this_test_will_fail' (6022313) panicked at src/lib.rs:19:9:
assertion `left == right` failed
  left: 10
 right: 5
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

failures:
    tests::this_test_will_fail

test result: FAILED. 1 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

### Chạy một tập con các test theo tên

Chạy toàn bộ bộ test đôi khi có thể mất nhiều thời gian. Nếu bạn đang làm việc với code
ở một khu vực cụ thể, có thể bạn chỉ muốn chạy những test liên quan đến đoạn code đó.
Bạn có thể chọn test nào sẽ chạy bằng cách truyền cho `cargo test` tên của một hoặc
nhiều test bạn muốn chạy làm đối số.

Để minh họa cách chạy một tập con các test, trước tiên chúng ta sẽ tạo ba test cho hàm
`add_two`, như trong Listing 11-11, rồi chọn test nào sẽ chạy.

Tên file: src/lib.rs

```rust
pub fn add_two(a: u64) -> u64 {
    a + 2
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn add_two_and_two() {
        let result = add_two(2);
        assert_eq!(result, 4);
    }

    #[test]
    fn add_three_and_two() {
        let result = add_two(3);
        assert_eq!(result, 5);
    }

    #[test]
    fn one_hundred() {
        let result = add_two(100);
        assert_eq!(result, 102);
    }
}
```

[Listing 11-11](#listing-11-11): Ba test với ba tên khác nhau

Nếu chúng ta chạy test mà không truyền đối số nào, như đã thấy trước đó, tất cả các test
sẽ chạy song song:

```console
$ cargo test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.62s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 3 tests
test tests::add_three_and_two ... ok
test tests::add_two_and_two ... ok
test tests::one_hundred ... ok

test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests adder

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

#### Chạy một test duy nhất

Chúng ta có thể truyền tên của bất kỳ hàm test nào cho `cargo test` để chỉ chạy test đó:

```console
$ cargo test one_hundred
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.69s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 1 test
test tests::one_hundred ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 2 filtered out; finished in 0.00s
```

Chỉ có test tên là `one_hundred` được chạy; hai test còn lại không khớp với tên đó.
Output của test cho chúng ta biết rằng còn những test khác không được chạy bằng cách
hiển thị `2 filtered out` ở cuối.

Chúng ta không thể chỉ định tên của nhiều test theo cách này; chỉ giá trị đầu tiên được
truyền cho `cargo test` mới được sử dụng. Nhưng có một cách để chạy nhiều test.

#### Lọc để chạy nhiều test

Chúng ta có thể chỉ định một phần của tên test, và bất kỳ test nào có tên khớp với giá
trị đó sẽ được chạy. Ví dụ, vì tên của hai trong số các test của chúng ta có chứa
`add`, chúng ta có thể chạy hai test đó bằng cách chạy `cargo test add`:

```console
$ cargo test add
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.61s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 2 tests
test tests::add_three_and_two ... ok
test tests::add_two_and_two ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out; finished in 0.00s
```

Lệnh này đã chạy tất cả các test có `add` trong tên và lọc bỏ test tên là `one_hundred`.
Cũng lưu ý rằng module chứa một test sẽ trở thành một phần trong tên của test đó, nên
chúng ta có thể chạy tất cả các test trong một module bằng cách lọc theo tên của
module.

### Bỏ qua test trừ khi được yêu cầu cụ thể

Đôi khi một vài test cụ thể có thể tốn rất nhiều thời gian để thực thi, nên bạn có thể
muốn loại trừ chúng trong phần lớn các lần chạy `cargo test`. Thay vì liệt kê làm đối số
tất cả các test bạn muốn chạy, bạn có thể chú thích các test tốn thời gian bằng
attribute `ignore` để loại trừ chúng, như sau:

Tên file: src/lib.rs

```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn it_works() {
        let result = add(2, 2);
        assert_eq!(result, 4);
    }

    #[test]
    #[ignore]
    fn expensive_test() {
        // code that takes an hour to run
    }
}
```

Sau `#[test]`, chúng ta thêm dòng `#[ignore]` vào test mà chúng ta muốn loại trừ. Giờ
khi chạy test, `it_works` được chạy, nhưng `expensive_test` thì không:

```console
$ cargo test
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.60s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 2 tests
test tests::expensive_test ... ignored
test tests::it_works ... ok

test result: ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests adder

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Hàm `expensive_test` được liệt kê là `ignored`. Nếu chúng ta muốn chỉ chạy những test
bị bỏ qua, chúng ta có thể dùng `cargo test -- --ignored`:

```console
$ cargo test -- --ignored
   Compiling adder v0.1.0 (file:///projects/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.61s
     Running unittests src/lib.rs (target/debug/deps/adder-92948b65e88960b4)

running 1 test
test tests::expensive_test ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out; finished in 0.00s

   Doc-tests adder

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Bằng cách kiểm soát test nào được chạy, bạn có thể đảm bảo kết quả `cargo test` của mình
được trả về nhanh chóng. Khi bạn tới thời điểm mà việc kiểm tra kết quả của các test
`ignored` là hợp lý và bạn có thời gian để chờ kết quả, bạn có thể chạy
`cargo test -- --ignored` thay thế. Nếu bạn muốn chạy tất cả các test dù chúng có bị bỏ
qua hay không, bạn có thể chạy `cargo test -- --include-ignored`.
