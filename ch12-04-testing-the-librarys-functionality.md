<!-- source: https://doc.rust-lang.org/stable/book/ch12-04-testing-the-librarys-functionality.html -->

## Thêm chức năng bằng Test-Driven Development

Giờ khi đã có logic tìm kiếm trong *src/lib.rs* tách biệt khỏi hàm `main`, việc
viết test cho chức năng cốt lõi của code trở nên dễ dàng hơn nhiều. Ta có thể gọi
trực tiếp các hàm với nhiều đối số khác nhau và kiểm tra giá trị trả về mà không
phải gọi binary từ dòng lệnh.

Trong phần này, chúng ta sẽ thêm logic tìm kiếm vào chương trình `minigrep` theo
quy trình phát triển hướng test (test-driven development - TDD) với các bước sau:

1. Viết một test thất bại và chạy nó để đảm bảo nó thất bại đúng vì lý do bạn
   mong đợi.
2. Viết hoặc sửa vừa đủ code để test mới pass.
3. Refactor đoạn code bạn vừa thêm hoặc thay đổi và đảm bảo các test vẫn tiếp tục
   pass.
4. Lặp lại từ bước 1!

Dù chỉ là một trong nhiều cách viết phần mềm, TDD có thể giúp định hướng thiết kế
code. Viết test trước khi viết code làm cho test pass giúp duy trì độ bao phủ test
(test coverage) cao trong suốt quá trình.

Chúng ta sẽ dùng test để dẫn dắt việc triển khai chức năng thực sự tìm kiếm chuỗi
truy vấn trong nội dung file và tạo ra danh sách các dòng khớp với truy vấn. Ta sẽ
thêm chức năng này trong một hàm tên `search`.

### Viết một test thất bại

Trong *src/lib.rs*, chúng ta sẽ thêm một module `tests` với một hàm test, giống như
đã làm ở [Chương 11](ch11-01-writing-tests.md#the-anatomy-of-a-test-function). Hàm
test chỉ định hành vi mà ta muốn hàm `search` có: nó sẽ nhận một truy vấn và văn
bản cần tìm, và chỉ trả về những dòng trong văn bản có chứa truy vấn. Listing 12-15
cho thấy test này.

Tên file: src/lib.rs

```rust
// --snip--

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn one_result() {
        let query = "duct";
        let contents = "\
Rust:
safe, fast, productive.
Pick three.";

        assert_eq!(vec!["safe, fast, productive."], search(query, contents));
    }
}
```

[Listing 12-15](#listing-12-15): Tạo một test thất bại cho hàm `search` với chức năng mà ta mong muốn có

Test này tìm chuỗi `"duct"`. Văn bản ta tìm kiếm có ba dòng, chỉ một trong số đó
chứa `"duct"` (lưu ý rằng dấu gạch chéo ngược sau dấu nháy kép mở đầu báo cho Rust
không đặt ký tự xuống dòng ở đầu nội dung của string literal này). Chúng ta khẳng
định (assert) rằng giá trị trả về từ hàm `search` chỉ chứa đúng dòng mà ta mong
đợi.

Nếu chạy test này, hiện tại nó sẽ thất bại vì macro `unimplemented!` panic với
thông báo “not implemented”. Theo đúng nguyên tắc TDD, chúng ta sẽ đi một bước nhỏ
là thêm vừa đủ code để test không panic khi gọi hàm, bằng cách định nghĩa hàm
`search` luôn trả về một vector rỗng, như trong Listing 12-16. Khi đó, test sẽ
compile được và thất bại vì một vector rỗng không khớp với một vector chứa dòng
`"safe, fast, productive."`.

Tên file: src/lib.rs

```rust
pub fn search<'a>(query: &str, contents: &'a str) -> Vec<&'a str> {
    vec![]
}
```

[Listing 12-16](#listing-12-16): Định nghĩa vừa đủ hàm `search` để việc gọi nó không gây panic

Bây giờ hãy bàn về lý do tại sao ta cần định nghĩa một lifetime tường minh `'a`
trong signature của `search` và dùng lifetime đó với đối số `contents` và giá trị
trả về. Hãy nhớ lại ở [Chương 10](ch10-03-lifetime-syntax.md) rằng các tham số
lifetime chỉ định lifetime của đối số nào được gắn với lifetime của giá trị trả về.
Trong trường hợp này, chúng ta chỉ ra rằng vector được trả về nên chứa các string
slice tham chiếu tới các slice của đối số `contents` (chứ không phải đối số
`query`).

Nói cách khác, chúng ta báo cho Rust rằng dữ liệu được hàm `search` trả về sẽ sống
lâu bằng dữ liệu được truyền vào hàm `search` qua đối số `contents`. Điều này rất
quan trọng! Dữ liệu được tham chiếu *bởi* một slice cần phải hợp lệ thì reference
mới hợp lệ; nếu compiler cho rằng chúng ta đang tạo string slice của `query` thay
vì của `contents`, nó sẽ thực hiện việc kiểm tra an toàn một cách không chính xác.

Nếu quên các chú thích lifetime và thử compile hàm này, ta sẽ nhận được lỗi sau:

```console
$ cargo build
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
error[E0106]: missing lifetime specifier
 --> src/lib.rs:1:51
  |
1 | pub fn search(query: &str, contents: &str) -> Vec<&str> {
  |                      ----            ----         ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `query` or `contents`
help: consider introducing a named lifetime parameter
  |
1 | pub fn search<'a>(query: &'a str, contents: &'a str) -> Vec<&'a str> {
  |              ++++         ++                 ++              ++

For more information about this error, try `rustc --explain E0106`.
error: could not compile `minigrep` (lib) due to 1 previous error
```

Rust không thể biết ta cần tham số nào trong hai tham số cho output, vì vậy ta cần
nói rõ cho nó biết. Lưu ý rằng phần văn bản trợ giúp gợi ý chỉ định cùng một tham
số lifetime cho tất cả các tham số và kiểu output, điều này là không đúng! Vì
`contents` là tham số chứa toàn bộ văn bản của chúng ta và ta muốn trả về những
phần khớp của văn bản đó, ta biết `contents` là tham số duy nhất nên được gắn với
giá trị trả về bằng cú pháp lifetime.

Các ngôn ngữ lập trình khác không yêu cầu bạn gắn đối số với giá trị trả về trong
signature, nhưng việc này sẽ dần trở nên dễ dàng hơn theo thời gian. Bạn có thể
muốn so sánh ví dụ này với các ví dụ trong phần [“Kiểm tra tính hợp lệ của
reference bằng lifetime”](ch10-03-lifetime-syntax.md#validating-references-with-lifetimes)
ở Chương 10.

### Viết code để test pass

Hiện tại, test của chúng ta đang thất bại vì ta luôn trả về một vector rỗng. Để sửa
điều đó và triển khai `search`, chương trình cần thực hiện các bước sau:

1. Duyệt qua từng dòng của nội dung.
2. Kiểm tra xem dòng đó có chứa chuỗi truy vấn hay không.
3. Nếu có, thêm nó vào danh sách các giá trị sẽ trả về.
4. Nếu không, không làm gì cả.
5. Trả về danh sách các kết quả khớp.

Hãy đi qua từng bước, bắt đầu với việc duyệt qua các dòng.

#### Duyệt qua các dòng bằng method `lines`

Rust có một method hữu ích để xử lý việc duyệt chuỗi theo từng dòng, được đặt tên
rất tiện là `lines`, hoạt động như trong Listing 12-17. Lưu ý rằng code này chưa
compile được.

Tên file: src/lib.rs

```rust
pub fn search<'a>(query: &str, contents: &'a str) -> Vec<&'a str> {
    for line in contents.lines() {
        // do something with line
    }
}
```

[Listing 12-17](#listing-12-17): Duyệt qua từng dòng trong `contents`

Method `lines` trả về một iterator. Chúng ta sẽ nói sâu về iterator ở [Chương
13](ch13-02-iterators.md). Nhưng hãy nhớ lại rằng bạn đã thấy cách dùng iterator
này trong [Listing 3-5](ch03-05-control-flow.md#looping-through-a-collection-with-for),
nơi ta dùng một vòng lặp `for` với một iterator để chạy một đoạn code trên từng
phần tử trong một collection.

#### Tìm truy vấn trong từng dòng

Tiếp theo, chúng ta sẽ kiểm tra xem dòng hiện tại có chứa chuỗi truy vấn hay không.
May mắn thay, chuỗi có một method hữu ích tên `contains` làm việc này cho ta! Hãy
thêm một lời gọi method `contains` vào hàm `search`, như trong Listing 12-18. Lưu ý
rằng code này vẫn chưa compile được.

Tên file: src/lib.rs

```rust
pub fn search<'a>(query: &str, contents: &'a str) -> Vec<&'a str> {
    for line in contents.lines() {
        if line.contains(query) {
            // do something with line
        }
    }
}
```

[Listing 12-18](#listing-12-18): Thêm chức năng để xem dòng có chứa chuỗi trong `query` hay không

Hiện tại, chúng ta đang xây dựng dần chức năng. Để code compile được, ta cần trả
về một giá trị từ thân hàm như đã chỉ ra trong signature của hàm.

#### Lưu các dòng khớp

Để hoàn thành hàm này, ta cần một cách để lưu các dòng khớp mà ta muốn trả về. Để
làm điều đó, ta có thể tạo một vector mutable trước vòng lặp `for` và gọi method
`push` để lưu một `line` vào vector. Sau vòng lặp `for`, ta trả về vector, như
trong Listing 12-19.

Tên file: src/lib.rs

```rust
pub fn search<'a>(query: &str, contents: &'a str) -> Vec<&'a str> {
    let mut results = Vec::new();

    for line in contents.lines() {
        if line.contains(query) {
            results.push(line);
        }
    }

    results
}
```

[Listing 12-19](#listing-12-19): Lưu các dòng khớp để có thể trả về chúng

Giờ hàm `search` sẽ chỉ trả về những dòng chứa `query`, và test của chúng ta sẽ
pass. Hãy chạy test:

```console
$ cargo test
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.22s
     Running unittests src/lib.rs (target/debug/deps/minigrep-9cd200e5fac0fc94)

running 1 test
test tests::one_result ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running unittests src/main.rs (target/debug/deps/minigrep-9cd200e5fac0fc94)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests minigrep

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Test đã pass, vậy là ta biết nó hoạt động!

Tại thời điểm này, chúng ta có thể cân nhắc các cơ hội để refactor phần triển khai
của hàm search trong khi vẫn giữ các test pass để duy trì cùng chức năng. Code
trong hàm search không quá tệ, nhưng nó chưa tận dụng một số tính năng hữu ích của
iterator. Chúng ta sẽ quay lại ví dụ này ở [Chương 13](ch13-02-iterators.md), nơi
ta sẽ khám phá iterator chi tiết và xem cách cải thiện nó.

Giờ toàn bộ chương trình sẽ hoạt động! Hãy thử nó, trước tiên với một từ sẽ trả về
đúng một dòng trong bài thơ của Emily Dickinson: *frog*.

```console
$ cargo run -- frog poem.txt
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.38s
     Running `target/debug/minigrep frog poem.txt`
How public, like a frog
```

Tuyệt! Giờ hãy thử một từ sẽ khớp với nhiều dòng, như *body*:

```console
$ cargo run -- body poem.txt
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.0s
     Running `target/debug/minigrep body poem.txt`
I'm nobody! Who are you?
Are you nobody, too?
How dreary to be somebody!
```

Và cuối cùng, hãy đảm bảo rằng ta không nhận được dòng nào khi tìm một từ không hề
xuất hiện trong bài thơ, chẳng hạn *monomorphization*:

```console
$ cargo run -- monomorphization poem.txt
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.0s
     Running `target/debug/minigrep monomorphization poem.txt`
```

Xuất sắc! Chúng ta đã xây dựng phiên bản mini của riêng mình cho một công cụ kinh
điển và học được rất nhiều về cách tổ chức ứng dụng. Ta cũng đã học một chút về
nhập xuất file, lifetime, testing, và parse dòng lệnh.

Để hoàn thiện dự án này, chúng ta sẽ trình bày ngắn gọn cách làm việc với biến môi
trường và cách in ra standard error, cả hai đều hữu ích khi bạn viết chương trình
dòng lệnh.
