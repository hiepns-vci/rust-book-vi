<!-- source: https://doc.rust-lang.org/stable/book/ch15-05-interior-mutability.html -->

## `RefCell<T>` và pattern Interior Mutability

*Interior mutability* (khả biến bên trong) là một design pattern trong Rust cho
phép bạn thay đổi dữ liệu ngay cả khi đang có các immutable reference tới dữ
liệu đó; thông thường, hành động này bị các quy tắc borrowing cấm. Để thay đổi
dữ liệu, pattern này dùng code `unsafe` bên trong một cấu trúc dữ liệu để "bẻ
cong" các quy tắc thông thường của Rust về việc thay đổi và borrowing. Code
unsafe báo cho compiler biết rằng chúng ta đang tự kiểm tra các quy tắc một cách
thủ công thay vì dựa vào compiler kiểm tra giúp; chúng ta sẽ bàn thêm về code
unsafe ở Chương 20.

Chúng ta chỉ có thể dùng các type áp dụng pattern interior mutability khi có
thể đảm bảo rằng các quy tắc borrowing sẽ được tuân thủ tại runtime, dù compiler
không thể đảm bảo điều đó. Code `unsafe` liên quan khi đó được bọc trong một API
an toàn, và type bên ngoài vẫn là immutable.

Hãy khám phá khái niệm này bằng cách xem xét type `RefCell<T>`, type tuân theo
pattern interior mutability.

### Áp đặt quy tắc borrowing tại runtime

Không giống `Rc<T>`, type `RefCell<T>` biểu diễn ownership đơn nhất đối với dữ
liệu mà nó chứa. Vậy điều gì khiến `RefCell<T>` khác với một type như `Box<T>`?
Hãy nhớ lại các quy tắc borrowing bạn đã học ở Chương 4:

- Tại bất kỳ thời điểm nào, bạn có thể có *hoặc* một mutable reference *hoặc*
  bất kỳ số lượng immutable reference nào (nhưng không phải cả hai).
- Reference phải luôn hợp lệ.

Với reference và `Box<T>`, các bất biến (invariant) của quy tắc borrowing được
áp đặt tại compile time. Với `RefCell<T>`, các bất biến này được áp đặt *tại
runtime*. Với reference, nếu bạn vi phạm các quy tắc này, bạn sẽ nhận lỗi
compiler. Với `RefCell<T>`, nếu bạn vi phạm các quy tắc này, chương trình sẽ
panic và thoát.

Ưu điểm của việc kiểm tra quy tắc borrowing tại compile time là lỗi sẽ được
phát hiện sớm hơn trong quá trình phát triển, và không ảnh hưởng tới hiệu năng
runtime vì toàn bộ phân tích đã được hoàn tất từ trước. Vì những lý do đó, kiểm
tra quy tắc borrowing tại compile time là lựa chọn tốt nhất trong đa số trường
hợp, và đó là lý do đây là mặc định của Rust.

Ưu điểm của việc kiểm tra quy tắc borrowing tại runtime thay vào đó là một số
tình huống an toàn bộ nhớ nhất định sẽ được cho phép, trong khi chúng sẽ bị các
kiểm tra tại compile time từ chối. Phân tích tĩnh, như Rust compiler, về bản
chất là bảo thủ. Một số tính chất của code là không thể phát hiện bằng cách
phân tích code: Ví dụ nổi tiếng nhất là Bài toán dừng (Halting Problem), vượt
ngoài phạm vi cuốn sách này nhưng là một chủ đề thú vị để tìm hiểu.

Vì một số phân tích là bất khả thi, nếu Rust compiler không thể chắc chắn code
tuân thủ các quy tắc ownership, nó có thể từ chối một chương trình đúng; theo
cách này, nó là bảo thủ. Nếu Rust chấp nhận một chương trình sai, người dùng sẽ
không thể tin tưởng vào các đảm bảo mà Rust đưa ra. Tuy nhiên, nếu Rust từ chối
một chương trình đúng, lập trình viên sẽ gặp bất tiện, nhưng không có gì thảm
khốc xảy ra. Type `RefCell<T>` hữu ích khi bạn chắc chắn code của mình tuân thủ
các quy tắc borrowing nhưng compiler không thể hiểu và đảm bảo điều đó.

Tương tự `Rc<T>`, `RefCell<T>` chỉ dùng cho các tình huống đơn luồng và sẽ cho
bạn lỗi compile time nếu bạn cố dùng nó trong ngữ cảnh đa luồng. Chúng ta sẽ
nói về cách có được chức năng của `RefCell<T>` trong một chương trình đa luồng
ở Chương 16.

Dưới đây là tóm tắt các lý do để chọn `Box<T>`, `Rc<T>` hoặc `RefCell<T>`:

- `Rc<T>` cho phép nhiều owner của cùng một dữ liệu; `Box<T>` và `RefCell<T>`
  chỉ có một owner.
- `Box<T>` cho phép borrow immutable hoặc mutable được kiểm tra tại compile
  time; `Rc<T>` chỉ cho phép borrow immutable được kiểm tra tại compile time;
  `RefCell<T>` cho phép borrow immutable hoặc mutable được kiểm tra tại runtime.
- Vì `RefCell<T>` cho phép mutable borrow được kiểm tra tại runtime, bạn có thể
  thay đổi giá trị bên trong `RefCell<T>` ngay cả khi `RefCell<T>` là immutable.

Thay đổi giá trị bên trong một giá trị immutable chính là pattern interior
mutability. Hãy xem một tình huống mà interior mutability hữu ích và tìm hiểu
xem điều đó khả thi như thế nào.

### Sử dụng Interior Mutability

Một hệ quả của các quy tắc borrowing là khi bạn có một giá trị immutable, bạn
không thể borrow nó dưới dạng mutable. Ví dụ, đoạn code này sẽ không compile:

```rust
fn main() {
    let x = 5;
    let y = &mut x;
}
```

Nếu bạn cố compile đoạn code này, bạn sẽ nhận được lỗi sau:

```console
$ cargo run
   Compiling borrowing v0.1.0 (file:///projects/borrowing)
error[E0596]: cannot borrow `x` as mutable, as it is not declared as mutable
 --> src/main.rs:3:13
  |
3 |     let y = &mut x;
  |             ^^^^^^ cannot borrow as mutable
  |
help: consider changing this to be mutable
  |
2 |     let mut x = 5;
  |         +++

For more information about this error, try `rustc --explain E0596`.
error: could not compile `borrowing` (bin "borrowing") due to 1 previous error
```

Tuy nhiên, có những tình huống mà sẽ rất hữu ích nếu một giá trị có thể tự
thay đổi chính nó trong các method của nó nhưng lại trông như immutable đối với
code khác. Code bên ngoài các method của giá trị sẽ không thể thay đổi giá trị
đó. Dùng `RefCell<T>` là một cách để có được khả năng interior mutability,
nhưng `RefCell<T>` không lách hoàn toàn các quy tắc borrowing: Borrow checker
trong compiler cho phép interior mutability này, và các quy tắc borrowing được
kiểm tra tại runtime thay vào đó. Nếu bạn vi phạm các quy tắc, bạn sẽ nhận một
`panic!` thay vì một lỗi compiler.

Hãy cùng làm một ví dụ thực tế trong đó chúng ta có thể dùng `RefCell<T>` để
thay đổi một giá trị immutable và xem tại sao điều đó hữu ích.

#### Test với Mock Object

Đôi khi trong lúc test, lập trình viên sẽ dùng một type thay cho một type khác,
nhằm quan sát hành vi cụ thể và khẳng định (assert) rằng nó được implement
đúng. Type giữ chỗ này được gọi là *test double*. Hãy nghĩ về nó theo nghĩa
diễn viên đóng thế (stunt double) trong làm phim, khi một người bước vào và
thay thế diễn viên để thực hiện một cảnh đặc biệt khó. Test double đứng thay
cho các type khác khi chúng ta chạy test. *Mock object* là những loại test
double cụ thể ghi lại những gì xảy ra trong một test để bạn có thể assert rằng
các hành động đúng đã diễn ra.

Rust không có object theo cùng nghĩa như các ngôn ngữ khác có object, và Rust
không có chức năng mock object được tích hợp sẵn trong thư viện chuẩn như một
số ngôn ngữ khác. Tuy nhiên, bạn chắc chắn có thể tạo một struct phục vụ cùng
mục đích như một mock object.

Đây là tình huống mà chúng ta sẽ test: Chúng ta sẽ tạo một thư viện theo dõi
một giá trị so với một giá trị tối đa và gửi thông điệp dựa trên mức độ gần
của giá trị hiện tại so với giá trị tối đa. Thư viện này có thể được dùng để
theo dõi hạn mức (quota) số lượng lời gọi API mà một người dùng được phép thực
hiện, chẳng hạn.

Thư viện của chúng ta sẽ chỉ cung cấp chức năng theo dõi xem một giá trị gần
mức tối đa đến đâu và thông điệp nên là gì vào những thời điểm nào. Các ứng
dụng dùng thư viện của chúng ta sẽ được kỳ vọng cung cấp cơ chế gửi thông điệp:
Ứng dụng có thể hiển thị thông điệp trực tiếp cho người dùng, gửi email, gửi
tin nhắn văn bản, hoặc làm việc gì đó khác. Thư viện không cần biết chi tiết
đó. Tất cả những gì nó cần là một thứ implement một trait mà chúng ta sẽ cung
cấp, tên là `Messenger`. Listing 15-20 cho thấy code của thư viện.

Tên file: src/lib.rs

```rust
pub trait Messenger {
    fn send(&self, msg: &str);
}

pub struct LimitTracker<'a, T: Messenger> {
    messenger: &'a T,
    value: usize,
    max: usize,
}

impl<'a, T> LimitTracker<'a, T>
where
    T: Messenger,
{
    pub fn new(messenger: &'a T, max: usize) -> LimitTracker<'a, T> {
        LimitTracker {
            messenger,
            value: 0,
            max,
        }
    }

    pub fn set_value(&mut self, value: usize) {
        self.value = value;

        let percentage_of_max = self.value as f64 / self.max as f64;

        if percentage_of_max >= 1.0 {
            self.messenger.send("Error: You are over your quota!");
        } else if percentage_of_max >= 0.9 {
            self.messenger
                .send("Urgent warning: You've used up over 90% of your quota!");
        } else if percentage_of_max >= 0.75 {
            self.messenger
                .send("Warning: You've used up over 75% of your quota!");
        }
    }
}
```

[Listing 15-20](#listing-15-20): Một thư viện theo dõi xem một giá trị gần giá trị tối đa đến đâu và cảnh báo khi giá trị đạt tới những mức nhất định

Một phần quan trọng của đoạn code này là trait `Messenger` có một method tên là
`send` nhận một immutable reference tới `self` và nội dung của thông điệp.
Trait này là interface mà mock object của chúng ta cần implement để mock có thể
được dùng theo cùng cách như một object thật. Phần quan trọng còn lại là chúng
ta muốn test hành vi của method `set_value` trên `LimitTracker`. Chúng ta có thể
thay đổi giá trị truyền vào cho tham số `value`, nhưng `set_value` không trả về
gì để chúng ta assert. Chúng ta muốn có thể nói rằng nếu tạo một `LimitTracker`
với một thứ implement trait `Messenger` và một giá trị cụ thể cho `max`, thì
messenger sẽ được yêu cầu gửi các thông điệp phù hợp khi chúng ta truyền các số
khác nhau cho `value`.

Chúng ta cần một mock object mà thay vì gửi email hay tin nhắn văn bản khi gọi
`send`, nó sẽ chỉ ghi lại các thông điệp mà nó được yêu cầu gửi. Chúng ta có
thể tạo một instance mới của mock object, tạo một `LimitTracker` dùng mock
object đó, gọi method `set_value` trên `LimitTracker`, rồi kiểm tra rằng mock
object có các thông điệp mà chúng ta mong đợi. Listing 15-21 cho thấy một nỗ
lực implement mock object để làm đúng điều đó, nhưng borrow checker sẽ không
cho phép.

Tên file: src/lib.rs

```rust
#[cfg(test)]
mod tests {
    use super::*;

    struct MockMessenger {
        sent_messages: Vec<String>,
    }

    impl MockMessenger {
        fn new() -> MockMessenger {
            MockMessenger {
                sent_messages: vec![],
            }
        }
    }

    impl Messenger for MockMessenger {
        fn send(&self, message: &str) {
            self.sent_messages.push(String::from(message));
        }
    }

    #[test]
    fn it_sends_an_over_75_percent_warning_message() {
        let mock_messenger = MockMessenger::new();
        let mut limit_tracker = LimitTracker::new(&mock_messenger, 100);

        limit_tracker.set_value(80);

        assert_eq!(mock_messenger.sent_messages.len(), 1);
    }
}
```

[Listing 15-21](#listing-15-21): Một nỗ lực implement `MockMessenger` không được borrow checker cho phép

Đoạn code test này định nghĩa một struct `MockMessenger` có một field
`sent_messages` là một `Vec` các giá trị `String` để ghi lại các thông điệp mà
nó được yêu cầu gửi. Chúng ta cũng định nghĩa một associated function `new` để
tiện tạo các giá trị `MockMessenger` mới bắt đầu với một danh sách thông điệp
rỗng. Sau đó chúng ta implement trait `Messenger` cho `MockMessenger` để có thể
đưa một `MockMessenger` cho một `LimitTracker`. Trong định nghĩa của method
`send`, chúng ta lấy thông điệp được truyền vào làm tham số và lưu nó vào danh
sách `sent_messages` của `MockMessenger`.

Trong test, chúng ta kiểm tra điều gì xảy ra khi `LimitTracker` được yêu cầu
đặt `value` thành một giá trị lớn hơn 75 phần trăm của giá trị `max`. Đầu tiên,
chúng ta tạo một `MockMessenger` mới, bắt đầu với một danh sách thông điệp
rỗng. Sau đó, chúng ta tạo một `LimitTracker` mới và đưa cho nó một reference
tới `MockMessenger` mới cùng giá trị `max` là `100`. Chúng ta gọi method
`set_value` trên `LimitTracker` với giá trị `80`, lớn hơn 75 phần trăm của 100.
Sau đó, chúng ta assert rằng danh sách thông điệp mà `MockMessenger` đang theo
dõi giờ phải có một thông điệp trong đó.

Tuy nhiên, có một vấn đề với test này, như sau:

```console
$ cargo test
   Compiling limit-tracker v0.1.0 (file:///projects/limit-tracker)
error[E0596]: cannot borrow `self.sent_messages` as mutable, as it is behind a `&` reference
  --> src/lib.rs:58:13
   |
58 |             self.sent_messages.push(String::from(message));
   |             ^^^^^^^^^^^^^^^^^^ `self` is a `&` reference, so it cannot be borrowed as mutable
   |
help: consider changing this to be a mutable reference in the `impl` method and the `trait` definition
   |
 2 ~     fn send(&mut self, msg: &str);
 3 | }
...
56 |     impl Messenger for MockMessenger {
57 ~         fn send(&mut self, message: &str) {
   |

For more information about this error, try `rustc --explain E0596`.
error: could not compile `limit-tracker` (lib test) due to 1 previous error
```

Chúng ta không thể sửa `MockMessenger` để ghi lại các thông điệp, vì method
`send` nhận một immutable reference tới `self`. Chúng ta cũng không thể làm
theo gợi ý trong thông báo lỗi là dùng `&mut self` ở cả method trong `impl` lẫn
định nghĩa trait. Chúng ta không muốn thay đổi trait `Messenger` chỉ vì mục
đích test. Thay vào đó, chúng ta cần tìm cách làm cho code test hoạt động đúng
với thiết kế hiện có.

Đây là tình huống mà interior mutability có thể giúp ích! Chúng ta sẽ lưu
`sent_messages` bên trong một `RefCell<T>`, và khi đó method `send` sẽ có thể
sửa `sent_messages` để lưu các thông điệp chúng ta đã thấy. Listing 15-22 cho
thấy điều đó trông như thế nào.

Tên file: src/lib.rs

```rust
#[cfg(test)]
mod tests {
    use super::*;
    use std::cell::RefCell;

    struct MockMessenger {
        sent_messages: RefCell<Vec<String>>,
    }

    impl MockMessenger {
        fn new() -> MockMessenger {
            MockMessenger {
                sent_messages: RefCell::new(vec![]),
            }
        }
    }

    impl Messenger for MockMessenger {
        fn send(&self, message: &str) {
            self.sent_messages.borrow_mut().push(String::from(message));
        }
    }

    #[test]
    fn it_sends_an_over_75_percent_warning_message() {
        // --snip--

        assert_eq!(mock_messenger.sent_messages.borrow().len(), 1);
    }
}
```

[Listing 15-22](#listing-15-22): Dùng `RefCell<T>` để thay đổi một giá trị bên trong trong khi giá trị bên ngoài được coi là immutable

Field `sent_messages` giờ có type `RefCell<Vec<String>>` thay vì
`Vec<String>`. Trong hàm `new`, chúng ta tạo một instance `RefCell<Vec<String>>`
mới bao quanh vector rỗng.

Với implementation của method `send`, tham số đầu tiên vẫn là một immutable
borrow của `self`, khớp với định nghĩa trait. Chúng ta gọi `borrow_mut` trên
`RefCell<Vec<String>>` trong `self.sent_messages` để lấy một mutable reference
tới giá trị bên trong `RefCell<Vec<String>>`, tức là vector. Sau đó, chúng ta có
thể gọi `push` trên mutable reference tới vector để ghi lại các thông điệp được
gửi trong quá trình test.

Thay đổi cuối cùng chúng ta phải làm là ở phần assertion: Để xem có bao nhiêu
phần tử trong vector bên trong, chúng ta gọi `borrow` trên
`RefCell<Vec<String>>` để lấy một immutable reference tới vector.

Giờ bạn đã thấy cách dùng `RefCell<T>`, hãy đi sâu vào cách nó hoạt động!

#### Theo dõi borrow tại runtime

Khi tạo immutable reference và mutable reference, chúng ta lần lượt dùng cú
pháp `&` và `&mut`. Với `RefCell<T>`, chúng ta dùng các method `borrow` và
`borrow_mut`, là một phần của API an toàn thuộc về `RefCell<T>`. Method
`borrow` trả về smart pointer type `Ref<T>`, và `borrow_mut` trả về smart
pointer type `RefMut<T>`. Cả hai type đều implement `Deref`, nên chúng ta có thể
đối xử với chúng như các reference thông thường.

`RefCell<T>` theo dõi xem có bao nhiêu smart pointer `Ref<T>` và `RefMut<T>`
đang hoạt động. Mỗi lần chúng ta gọi `borrow`, `RefCell<T>` tăng bộ đếm số
immutable borrow đang hoạt động. Khi một giá trị `Ref<T>` ra khỏi scope, bộ đếm
immutable borrow giảm đi 1. Giống hệt như các quy tắc borrowing tại compile
time, `RefCell<T>` cho phép chúng ta có nhiều immutable borrow hoặc một mutable
borrow tại bất kỳ thời điểm nào.

Nếu chúng ta cố vi phạm các quy tắc này, thay vì nhận lỗi compiler như với
reference, implementation của `RefCell<T>` sẽ panic tại runtime. Listing 15-23
cho thấy một bản sửa đổi implementation của `send` trong Listing 15-22. Chúng
ta cố tình tạo hai mutable borrow cùng hoạt động trong cùng một scope để minh
họa rằng `RefCell<T>` ngăn chúng ta làm điều này tại runtime.

Tên file: src/lib.rs

```rust
    impl Messenger for MockMessenger {
        fn send(&self, message: &str) {
            let mut one_borrow = self.sent_messages.borrow_mut();
            let mut two_borrow = self.sent_messages.borrow_mut();

            one_borrow.push(String::from(message));
            two_borrow.push(String::from(message));
        }
    }
```

[Listing 15-23](#listing-15-23): Tạo hai mutable reference trong cùng một scope để thấy rằng `RefCell<T>` sẽ panic

Chúng ta tạo một biến `one_borrow` cho smart pointer `RefMut<T>` được trả về từ
`borrow_mut`. Sau đó, chúng ta tạo một mutable borrow khác theo cùng cách trong
biến `two_borrow`. Điều này tạo ra hai mutable reference trong cùng một scope,
điều không được phép. Khi chạy test cho thư viện, code trong Listing 15-23 sẽ
compile mà không có lỗi nào, nhưng test sẽ thất bại:

```console
$ cargo test
   Compiling limit-tracker v0.1.0 (file:///projects/limit-tracker)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.91s
     Running unittests src/lib.rs (target/debug/deps/limit_tracker-e599811fa246dbde)

running 1 test
test tests::it_sends_an_over_75_percent_warning_message ... FAILED

failures:

---- tests::it_sends_an_over_75_percent_warning_message stdout ----

thread 'tests::it_sends_an_over_75_percent_warning_message' (6028024) panicked at src/lib.rs:60:53:
RefCell already borrowed
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

failures:
    tests::it_sends_an_over_75_percent_warning_message

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

Hãy để ý rằng code đã panic với thông điệp `already borrowed: BorrowMutError`. Đây là cách `RefCell<T>` xử lý các vi phạm quy tắc
borrowing tại runtime.

Việc chọn bắt lỗi borrowing tại runtime thay vì compile time, như chúng ta đã
làm ở đây, có nghĩa là bạn có thể sẽ phát hiện lỗi trong code muộn hơn trong
quá trình phát triển: có thể mãi đến khi code đã được triển khai lên
production. Ngoài ra, code của bạn sẽ chịu một chút thiệt hại về hiệu năng
runtime do phải theo dõi các borrow tại runtime thay vì compile time. Tuy
nhiên, dùng `RefCell<T>` giúp có thể viết một mock object có khả năng tự sửa
đổi chính nó để ghi lại các thông điệp nó đã thấy trong khi bạn dùng nó ở một
ngữ cảnh chỉ cho phép các giá trị immutable. Bạn có thể dùng `RefCell<T>` bất
chấp những đánh đổi của nó để có được nhiều chức năng hơn so với những gì
reference thông thường cung cấp.

### Cho phép nhiều owner của dữ liệu mutable

Một cách phổ biến để dùng `RefCell<T>` là kết hợp với `Rc<T>`. Hãy nhớ lại rằng
`Rc<T>` cho phép bạn có nhiều owner của một dữ liệu nào đó, nhưng nó chỉ cho
quyền truy cập immutable tới dữ liệu đó. Nếu bạn có một `Rc<T>` chứa một
`RefCell<T>`, bạn có thể có được một giá trị vừa có nhiều owner *vừa* có thể
thay đổi được!

Ví dụ, hãy nhớ lại ví dụ cons list trong Listing 15-18, nơi chúng ta dùng
`Rc<T>` để cho phép nhiều list cùng chia sẻ ownership của một list khác. Vì
`Rc<T>` chỉ chứa các giá trị immutable, chúng ta không thể thay đổi bất kỳ giá
trị nào trong list một khi đã tạo chúng. Hãy thêm `RefCell<T>` vào để có khả
năng thay đổi các giá trị trong list. Listing 15-24 cho thấy rằng bằng cách dùng
một `RefCell<T>` trong định nghĩa `Cons`, chúng ta có thể sửa giá trị được lưu
trong tất cả các list.

Tên file: src/main.rs

```rust
#[derive(Debug)]
enum List {
    Cons(Rc<RefCell<i32>>, Rc<List>),
    Nil,
}

use crate::List::{Cons, Nil};
use std::cell::RefCell;
use std::rc::Rc;

fn main() {
    let value = Rc::new(RefCell::new(5));

    let a = Rc::new(Cons(Rc::clone(&value), Rc::new(Nil)));

    let b = Cons(Rc::new(RefCell::new(3)), Rc::clone(&a));
    let c = Cons(Rc::new(RefCell::new(4)), Rc::clone(&a));

    *value.borrow_mut() += 10;

    println!("a after = {a:?}");
    println!("b after = {b:?}");
    println!("c after = {c:?}");
}
```

[Listing 15-24](#listing-15-24): Dùng `Rc<RefCell<i32>>` để tạo một `List` mà chúng ta có thể thay đổi

Chúng ta tạo một giá trị là instance của `Rc<RefCell<i32>>` và lưu nó vào một
biến tên là `value` để có thể truy cập trực tiếp sau này. Sau đó, chúng ta tạo
một `List` trong `a` với một variant `Cons` chứa `value`. Chúng ta cần clone
`value` để cả `a` và `value` đều có ownership của giá trị `5` bên trong, thay vì
chuyển ownership từ `value` sang `a` hoặc để `a` borrow từ `value`.

Chúng ta bọc list `a` trong một `Rc<T>` để khi tạo list `b` và `c`, cả hai đều
có thể tham chiếu tới `a`, giống như những gì chúng ta đã làm trong Listing
15-18.

Sau khi đã tạo các list trong `a`, `b` và `c`, chúng ta muốn cộng 10 vào giá
trị trong `value`. Chúng ta làm điều này bằng cách gọi `borrow_mut` trên
`value`, việc này dùng tính năng tự động dereference mà chúng ta đã bàn trong
phần [“Toán tử `->` ở đâu?”](ch05-03-method-syntax.md#wheres-the---operator) ở
Chương 5 để dereference `Rc<T>` thành giá trị `RefCell<T>` bên trong. Method
`borrow_mut` trả về một smart pointer `RefMut<T>`, và chúng ta dùng toán tử
dereference trên nó để thay đổi giá trị bên trong.

Khi in `a`, `b` và `c`, chúng ta có thể thấy rằng tất cả đều có giá trị đã được
sửa là `15` thay vì `5`:

```console
$ cargo run
   Compiling cons-list v0.1.0 (file:///projects/cons-list)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.63s
     Running `target/debug/cons-list`
a after = Cons(RefCell { value: 15 }, Nil)
b after = Cons(RefCell { value: 3 }, Cons(RefCell { value: 15 }, Nil))
c after = Cons(RefCell { value: 4 }, Cons(RefCell { value: 15 }, Nil))
```

Kỹ thuật này khá hay! Bằng cách dùng `RefCell<T>`, chúng ta có một giá trị
`List` bề ngoài là immutable. Nhưng chúng ta có thể dùng các method trên
`RefCell<T>` cung cấp quyền truy cập vào interior mutability của nó để có thể
sửa dữ liệu khi cần. Các kiểm tra quy tắc borrowing tại runtime bảo vệ chúng ta
khỏi data race, và đôi khi đánh đổi một chút tốc độ để có được sự linh hoạt này
trong cấu trúc dữ liệu là xứng đáng. Lưu ý rằng `RefCell<T>` không hoạt động với
code đa luồng! `Mutex<T>` là phiên bản thread-safe của `RefCell<T>`, và chúng ta
sẽ bàn về `Mutex<T>` ở Chương 16.
