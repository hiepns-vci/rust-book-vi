<!-- source: https://doc.rust-lang.org/stable/book/ch16-01-threads.html -->

## Dùng thread để chạy code đồng thời

Trong hầu hết các hệ điều hành hiện nay, code của một chương trình đang thực thi
được chạy trong một *process* (tiến trình), và hệ điều hành sẽ quản lý nhiều
process cùng lúc. Bên trong một chương trình, bạn cũng có thể có các phần độc
lập chạy đồng thời. Các tính năng chạy những phần độc lập này được gọi là
*thread* (luồng). Ví dụ, một web server có thể có nhiều thread để có thể phản
hồi nhiều hơn một request cùng một lúc.

Chia nhỏ việc tính toán trong chương trình thành nhiều thread để chạy nhiều tác
vụ cùng lúc có thể cải thiện hiệu năng, nhưng nó cũng làm tăng độ phức tạp. Vì
các thread có thể chạy đồng thời, không có đảm bảo cố hữu nào về thứ tự mà các
phần code của bạn trên các thread khác nhau sẽ chạy. Điều này có thể dẫn tới
các vấn đề, chẳng hạn như:

- Race condition, trong đó các thread truy cập dữ liệu hoặc tài nguyên theo một
  thứ tự không nhất quán
- Deadlock, trong đó hai thread chờ đợi lẫn nhau, khiến cả hai thread đều không
  thể tiếp tục
- Những lỗi chỉ xảy ra trong một số tình huống nhất định, khó tái hiện và khó
  sửa một cách chắc chắn

Rust cố gắng giảm thiểu những tác động tiêu cực của việc dùng thread, nhưng lập
trình trong ngữ cảnh đa luồng vẫn đòi hỏi suy nghĩ cẩn thận và cần một cấu trúc
code khác với cấu trúc code trong các chương trình chạy trên một thread duy
nhất.

Các ngôn ngữ lập trình implement thread theo một vài cách khác nhau, và nhiều hệ
điều hành cung cấp một API mà ngôn ngữ lập trình có thể gọi để tạo thread mới.
Thư viện chuẩn của Rust dùng mô hình implement thread *1:1*, theo đó chương
trình dùng một thread của hệ điều hành cho mỗi thread của ngôn ngữ. Có những
crate implement các mô hình threading khác với những đánh đổi khác so với mô
hình 1:1. (Hệ thống async của Rust, mà chúng ta sẽ thấy ở chương tiếp theo, cũng
cung cấp một cách tiếp cận khác cho concurrency.)

### Tạo thread mới với `spawn`

Để tạo một thread mới, chúng ta gọi hàm `thread::spawn` và truyền cho nó một
closure (chúng ta đã nói về closure ở Chương 13) chứa code mà chúng ta muốn
chạy trong thread mới. Ví dụ trong Listing 16-1 in ra một số văn bản từ thread
chính và văn bản khác từ một thread mới.

Tên file: src/main.rs

```rust
use std::thread;
use std::time::Duration;

fn main() {
    thread::spawn(|| {
        for i in 1..10 {
            println!("hi number {i} from the spawned thread!");
            thread::sleep(Duration::from_millis(1));
        }
    });

    for i in 1..5 {
        println!("hi number {i} from the main thread!");
        thread::sleep(Duration::from_millis(1));
    }
}
```

[Listing 16-1](#listing-16-1): Tạo một thread mới để in ra một thứ trong khi thread chính in ra thứ khác

Lưu ý rằng khi thread chính của một chương trình Rust hoàn tất, tất cả các
thread được spawn đều bị tắt, bất kể chúng đã chạy xong hay chưa. Output của
chương trình này có thể hơi khác nhau mỗi lần chạy, nhưng nó sẽ trông tương tự
như sau:

```text
hi number 1 from the main thread!
hi number 1 from the spawned thread!
hi number 2 from the main thread!
hi number 2 from the spawned thread!
hi number 3 from the main thread!
hi number 3 from the spawned thread!
hi number 4 from the main thread!
hi number 4 from the spawned thread!
hi number 5 from the spawned thread!
```

Các lời gọi `thread::sleep` buộc một thread dừng thực thi trong một khoảng thời
gian ngắn, cho phép một thread khác chạy. Các thread có thể sẽ thay phiên nhau,
nhưng điều đó không được đảm bảo: Nó phụ thuộc vào cách hệ điều hành lập lịch
cho các thread. Trong lần chạy này, thread chính in trước, mặc dù câu lệnh in
từ thread được spawn xuất hiện trước trong code. Và mặc dù chúng ta bảo thread
được spawn in cho đến khi `i` bằng `9`, nó chỉ đến được `5` trước khi thread
chính tắt.

Nếu bạn chạy đoạn code này và chỉ thấy output từ thread chính, hoặc không thấy
sự xen kẽ nào, hãy thử tăng các số trong range để tạo thêm cơ hội cho hệ điều
hành chuyển đổi giữa các thread.

### Chờ tất cả các thread hoàn tất

Code trong Listing 16-1 không chỉ khiến thread được spawn dừng sớm trong hầu hết
các trường hợp do thread chính kết thúc, mà vì không có đảm bảo về thứ tự chạy
của các thread, chúng ta cũng không thể đảm bảo rằng thread được spawn sẽ được
chạy chút nào!

Chúng ta có thể khắc phục vấn đề thread được spawn không chạy hoặc kết thúc sớm
bằng cách lưu giá trị trả về của `thread::spawn` vào một biến. Kiểu trả về của
`thread::spawn` là `JoinHandle<T>`. Một `JoinHandle<T>` là một giá trị được sở
hữu (owned value) mà khi chúng ta gọi method `join` trên nó, nó sẽ chờ thread
của nó hoàn tất. Listing 16-2 cho thấy cách dùng `JoinHandle<T>` của thread mà
chúng ta đã tạo trong Listing 16-1 và cách gọi `join` để đảm bảo thread được
spawn hoàn tất trước khi `main` thoát.

Tên file: src/main.rs

```rust
use std::thread;
use std::time::Duration;

fn main() {
    let handle = thread::spawn(|| {
        for i in 1..10 {
            println!("hi number {i} from the spawned thread!");
            thread::sleep(Duration::from_millis(1));
        }
    });

    for i in 1..5 {
        println!("hi number {i} from the main thread!");
        thread::sleep(Duration::from_millis(1));
    }

    handle.join().unwrap();
}
```

[Listing 16-2](#listing-16-2): Lưu một `JoinHandle<T>` từ `thread::spawn` để đảm bảo thread được chạy đến khi hoàn tất

Gọi `join` trên handle sẽ chặn (block) thread đang chạy hiện tại cho đến khi
thread được biểu diễn bởi handle kết thúc. *Chặn* (blocking) một thread nghĩa là
thread đó bị ngăn không cho thực hiện công việc hoặc thoát. Vì chúng ta đã đặt
lời gọi `join` sau vòng lặp `for` của thread chính, chạy Listing 16-2 sẽ cho ra
output tương tự như sau:

```text
hi number 1 from the main thread!
hi number 2 from the main thread!
hi number 1 from the spawned thread!
hi number 3 from the main thread!
hi number 2 from the spawned thread!
hi number 4 from the main thread!
hi number 3 from the spawned thread!
hi number 4 from the spawned thread!
hi number 5 from the spawned thread!
hi number 6 from the spawned thread!
hi number 7 from the spawned thread!
hi number 8 from the spawned thread!
hi number 9 from the spawned thread!
```

Hai thread tiếp tục chạy xen kẽ, nhưng thread chính chờ do lời gọi
`handle.join()` và không kết thúc cho đến khi thread được spawn hoàn tất.

Nhưng hãy xem điều gì xảy ra nếu thay vào đó chúng ta chuyển `handle.join()` lên
trước vòng lặp `for` trong `main`, như thế này:

Tên file: src/main.rs

```rust
use std::thread;
use std::time::Duration;

fn main() {
    let handle = thread::spawn(|| {
        for i in 1..10 {
            println!("hi number {i} from the spawned thread!");
            thread::sleep(Duration::from_millis(1));
        }
    });

    handle.join().unwrap();

    for i in 1..5 {
        println!("hi number {i} from the main thread!");
        thread::sleep(Duration::from_millis(1));
    }
}
```

Thread chính sẽ chờ thread được spawn hoàn tất rồi mới chạy vòng lặp `for` của
nó, nên output sẽ không còn xen kẽ nữa, như sau:

```text
hi number 1 from the spawned thread!
hi number 2 from the spawned thread!
hi number 3 from the spawned thread!
hi number 4 from the spawned thread!
hi number 5 from the spawned thread!
hi number 6 from the spawned thread!
hi number 7 from the spawned thread!
hi number 8 from the spawned thread!
hi number 9 from the spawned thread!
hi number 1 from the main thread!
hi number 2 from the main thread!
hi number 3 from the main thread!
hi number 4 from the main thread!
```

Những chi tiết nhỏ, chẳng hạn như vị trí gọi `join`, có thể ảnh hưởng tới việc
các thread của bạn có chạy cùng lúc hay không.

### Dùng closure `move` với thread

Chúng ta sẽ thường dùng từ khóa `move` với các closure được truyền cho
`thread::spawn` vì khi đó closure sẽ lấy ownership của các giá trị mà nó dùng từ
môi trường, qua đó chuyển ownership của những giá trị này từ thread này sang
thread khác. Trong phần [“Capture reference hoặc move ownership”](ch13-01-closures.md#capturing-references-or-moving-ownership) ở Chương 13, chúng ta đã bàn về `move` trong bối cảnh closure. Giờ chúng ta sẽ
tập trung hơn vào sự tương tác giữa `move` và `thread::spawn`.

Hãy để ý trong Listing 16-1 rằng closure chúng ta truyền cho `thread::spawn`
không nhận đối số nào: Chúng ta không dùng dữ liệu nào từ thread chính trong
code của thread được spawn. Để dùng dữ liệu từ thread chính trong thread được
spawn, closure của thread được spawn phải capture các giá trị mà nó cần.
Listing 16-3 cho thấy một nỗ lực tạo một vector trong thread chính và dùng nó
trong thread được spawn. Tuy nhiên, điều này chưa hoạt động được, như bạn sẽ
thấy ngay sau đây.

Tên file: src/main.rs

```rust
use std::thread;

fn main() {
    let v = vec![1, 2, 3];

    let handle = thread::spawn(|| {
        println!("Here's a vector: {v:?}");
    });

    handle.join().unwrap();
}
```

[Listing 16-3](#listing-16-3): Cố gắng dùng một vector được tạo bởi thread chính trong một thread khác

Closure dùng `v`, nên nó sẽ capture `v` và biến `v` thành một phần của môi
trường của closure. Vì `thread::spawn` chạy closure này trong một thread mới,
lẽ ra chúng ta có thể truy cập `v` bên trong thread mới đó. Nhưng khi compile ví
dụ này, chúng ta nhận được lỗi sau:

```console
$ cargo run
   Compiling threads v0.1.0 (file:///projects/threads)
error[E0373]: closure may outlive the current function, but it borrows `v`, which is owned by the current function
 --> src/main.rs:6:32
  |
6 |     let handle = thread::spawn(|| {
  |                                ^^ may outlive borrowed value `v`
7 |         println!("Here's a vector: {v:?}");
  |                                     - `v` is borrowed here
  |
note: function requires argument type to outlive `'static`
 --> src/main.rs:6:18
  |
6 |       let handle = thread::spawn(|| {
  |  __________________^
7 | |         println!("Here's a vector: {v:?}");
8 | |     });
  | |______^
help: to force the closure to take ownership of `v` (and any other referenced variables), use the `move` keyword
  |
6 |     let handle = thread::spawn(move || {
  |                                ++++

For more information about this error, try `rustc --explain E0373`.
error: could not compile `threads` (bin "threads") due to 1 previous error
```

Rust *suy luận* (infer) cách capture `v`, và vì `println!` chỉ cần một
reference tới `v`, closure cố borrow `v`. Tuy nhiên, có một vấn đề: Rust không
thể biết thread được spawn sẽ chạy trong bao lâu, nên nó không biết liệu
reference tới `v` có luôn hợp lệ hay không.

Listing 16-4 đưa ra một tình huống mà khả năng cao sẽ có một reference tới `v`
không còn hợp lệ.

Tên file: src/main.rs

```rust
use std::thread;

fn main() {
    let v = vec![1, 2, 3];

    let handle = thread::spawn(|| {
        println!("Here's a vector: {v:?}");
    });

    drop(v); // oh no!

    handle.join().unwrap();
}
```

[Listing 16-4](#listing-16-4): Một thread với closure cố capture một reference tới `v` từ thread chính, trong khi thread chính drop `v`

Nếu Rust cho phép chúng ta chạy đoạn code này, có khả năng thread được spawn sẽ
bị đưa ngay vào background mà không chạy chút nào. Thread được spawn có một
reference tới `v` bên trong, nhưng thread chính lập tức drop `v`, bằng hàm
`drop` mà chúng ta đã bàn ở Chương 15. Sau đó, khi thread được spawn bắt đầu
thực thi, `v` không còn hợp lệ, nên reference tới nó cũng không hợp lệ. Ôi
không!

Để sửa lỗi compiler trong Listing 16-3, chúng ta có thể làm theo lời khuyên của
thông báo lỗi:

```text
help: to force the closure to take ownership of `v` (and any other referenced variables), use the `move` keyword
  |
6 |     let handle = thread::spawn(move || {
  |                                ++++
```

Bằng cách thêm từ khóa `move` trước closure, chúng ta buộc closure lấy
ownership của các giá trị mà nó đang dùng thay vì để Rust suy luận rằng nó nên
borrow các giá trị đó. Bản sửa đổi của Listing 16-3 được trình bày trong Listing
16-5 sẽ compile và chạy đúng như chúng ta mong muốn.

Tên file: src/main.rs

```rust
use std::thread;

fn main() {
    let v = vec![1, 2, 3];

    let handle = thread::spawn(move || {
        println!("Here's a vector: {v:?}");
    });

    handle.join().unwrap();
}
```

[Listing 16-5](#listing-16-5): Dùng từ khóa `move` để buộc một closure lấy ownership của các giá trị mà nó dùng

Chúng ta có thể bị cám dỗ thử làm điều tương tự để sửa code trong Listing 16-4,
nơi thread chính gọi `drop`, bằng cách dùng một closure `move`. Tuy nhiên, cách
sửa này sẽ không hoạt động vì điều mà Listing 16-4 đang cố làm bị cấm vì một lý
do khác. Nếu thêm `move` vào closure, chúng ta sẽ move `v` vào môi trường của
closure, và sẽ không thể gọi `drop` trên nó trong thread chính nữa. Thay vào đó,
chúng ta sẽ nhận lỗi compiler này:

```console
$ cargo run
   Compiling threads v0.1.0 (file:///projects/threads)
error[E0382]: use of moved value: `v`
  --> src/main.rs:10:10
   |
 4 |     let v = vec![1, 2, 3];
   |         - move occurs because `v` has type `Vec<i32>`, which does not implement the `Copy` trait
 5 |
 6 |     let handle = thread::spawn(move || {
   |                                ------- value moved into closure here
 7 |         println!("Here's a vector: {v:?}");
   |                                     - variable moved due to use in closure
...
10 |     drop(v); // oh no!
   |          ^ value used here after move
   |
help: consider cloning the value before moving it into the closure
   |
 6 ~     let value = v.clone();
 7 ~     let handle = thread::spawn(move || {
 8 ~         println!("Here's a vector: {value:?}");
   |

For more information about this error, try `rustc --explain E0382`.
error: could not compile `threads` (bin "threads") due to 1 previous error
```

Các quy tắc ownership của Rust lại cứu chúng ta một lần nữa! Chúng ta nhận lỗi
từ code trong Listing 16-3 vì Rust đang thận trọng và chỉ borrow `v` cho thread,
điều đó nghĩa là về mặt lý thuyết thread chính có thể làm mất hiệu lực reference
của thread được spawn. Bằng cách bảo Rust chuyển ownership của `v` sang thread
được spawn, chúng ta đảm bảo với Rust rằng thread chính sẽ không dùng `v` nữa.
Nếu thay đổi Listing 16-4 theo cùng cách, chúng ta sẽ vi phạm các quy tắc
ownership khi cố dùng `v` trong thread chính. Từ khóa `move` ghi đè hành vi mặc
định thận trọng là borrow của Rust; nó không cho phép chúng ta vi phạm các quy
tắc ownership.

Giờ chúng ta đã tìm hiểu thread là gì và các method được cung cấp bởi API
thread, hãy xem một số tình huống mà chúng ta có thể dùng thread.
