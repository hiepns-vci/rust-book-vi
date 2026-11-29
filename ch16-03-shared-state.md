<!-- source: https://doc.rust-lang.org/stable/book/ch16-03-shared-state.html -->

## Concurrency với trạng thái dùng chung (Shared-State Concurrency)

Truyền thông điệp (message passing) là một cách tốt để xử lý concurrency, nhưng đó không phải là cách duy nhất. Một phương pháp khác là cho nhiều thread cùng truy cập vào cùng một dữ liệu dùng chung. Hãy xem lại phần này trong khẩu hiệu từ tài liệu của ngôn ngữ Go: “Đừng giao tiếp bằng cách chia sẻ bộ nhớ.”

Giao tiếp bằng cách chia sẻ bộ nhớ sẽ trông như thế nào? Thêm nữa, vì sao những người ưa chuộng message passing lại khuyên không nên dùng chia sẻ bộ nhớ?

Theo một nghĩa nào đó, channel trong bất kỳ ngôn ngữ lập trình nào cũng tương tự như single ownership (sở hữu đơn), bởi vì một khi bạn đã chuyển một giá trị xuống channel, bạn không nên dùng giá trị đó nữa. Concurrency với bộ nhớ dùng chung thì giống như multiple ownership (đa sở hữu): nhiều thread có thể truy cập cùng một vị trí bộ nhớ vào cùng một thời điểm. Như bạn đã thấy ở Chương 15, nơi smart pointer giúp multiple ownership trở nên khả thi, multiple ownership có thể làm tăng độ phức tạp vì những owner khác nhau này cần được quản lý. Hệ thống type và các quy tắc ownership của Rust hỗ trợ rất nhiều trong việc quản lý điều này cho đúng. Để lấy ví dụ, hãy cùng xem mutex, một trong những concurrency primitive (cơ chế cơ bản cho concurrency) phổ biến hơn cả dành cho bộ nhớ dùng chung.

### Kiểm soát truy cập bằng Mutex

*Mutex* là viết tắt của *mutual exclusion* (loại trừ lẫn nhau), nghĩa là một mutex chỉ cho phép một thread truy cập một dữ liệu nào đó tại một thời điểm bất kỳ. Để truy cập dữ liệu trong một mutex, trước hết thread phải báo hiệu rằng nó muốn truy cập bằng cách yêu cầu giành lấy lock (khóa) của mutex. *Lock* là một cấu trúc dữ liệu thuộc mutex, theo dõi xem ai hiện đang có quyền truy cập độc quyền vào dữ liệu. Vì vậy, mutex được mô tả là *canh giữ* (guarding) dữ liệu mà nó nắm giữ thông qua hệ thống khóa.

Mutex nổi tiếng là khó dùng vì bạn phải nhớ hai quy tắc:

1. Bạn phải cố gắng giành lấy lock trước khi sử dụng dữ liệu.
2. Khi bạn đã dùng xong dữ liệu mà mutex canh giữ, bạn phải mở khóa dữ liệu để các thread khác có thể giành lấy lock.

Để có một phép ẩn dụ thực tế cho mutex, hãy tưởng tượng một buổi thảo luận bàn tròn tại một hội nghị chỉ có duy nhất một chiếc micro. Trước khi một diễn giả có thể nói, họ phải hỏi hoặc ra hiệu rằng họ muốn dùng micro. Khi nhận được micro, họ có thể nói bao lâu tùy ý và sau đó trao micro cho diễn giả tiếp theo xin được phát biểu. Nếu một diễn giả quên trao micro đi khi đã nói xong, không ai khác có thể nói được. Nếu việc quản lý chiếc micro dùng chung gặp trục trặc, buổi thảo luận sẽ không diễn ra như dự kiến!

Việc quản lý mutex cho đúng có thể cực kỳ khó, đó là lý do vì sao có rất nhiều người hào hứng với channel. Tuy nhiên, nhờ hệ thống type và các quy tắc ownership của Rust, bạn không thể khóa và mở khóa sai được.

#### API của `Mutex<T>`

Để làm ví dụ về cách dùng mutex, hãy bắt đầu bằng việc dùng một mutex trong ngữ cảnh đơn thread, như trong Listing 16-12.

Tên file: src/main.rs

```rust
use std::sync::Mutex;

fn main() {
    let m = Mutex::new(5);

    {
        let mut num = m.lock().unwrap();
        *num = 6;
    }

    println!("m = {m:?}");
}
```

[Listing 16-12](#listing-16-12): Khám phá API của `Mutex<T>` trong ngữ cảnh đơn thread cho đơn giản

Giống như với nhiều type khác, chúng ta tạo một `Mutex<T>` bằng associated function `new`. Để truy cập dữ liệu bên trong mutex, chúng ta dùng method `lock` để giành lấy lock. Lời gọi này sẽ chặn (block) thread hiện tại để nó không thể làm gì cho đến khi tới lượt chúng ta có được lock.

Lời gọi `lock` sẽ thất bại nếu một thread khác đang giữ lock bị panic. Trong trường hợp đó, sẽ không ai có thể lấy được lock nữa, nên chúng ta chọn `unwrap` và để thread này panic nếu rơi vào tình huống đó.

Sau khi đã giành được lock, chúng ta có thể coi giá trị trả về, trong trường hợp này được đặt tên là `num`, như một mutable reference tới dữ liệu bên trong. Hệ thống type đảm bảo rằng chúng ta giành được lock trước khi dùng giá trị trong `m`. Type của `m` là `Mutex<i32>`, không phải `i32`, nên chúng ta *bắt buộc* phải gọi `lock` để có thể dùng giá trị `i32`. Chúng ta không thể quên được; nếu không thì hệ thống type sẽ không cho chúng ta truy cập vào `i32` bên trong.

Lời gọi `lock` trả về một type gọi là `MutexGuard`, được bọc trong một `LockResult` mà chúng ta đã xử lý bằng lời gọi `unwrap`. Type `MutexGuard` implement `Deref` để trỏ tới dữ liệu bên trong của chúng ta; type này cũng có một implementation `Drop` tự động giải phóng lock khi một `MutexGuard` ra khỏi scope, điều xảy ra ở cuối scope bên trong. Nhờ vậy, chúng ta không có nguy cơ quên giải phóng lock và khiến mutex không thể được các thread khác sử dụng, vì việc giải phóng lock diễn ra tự động.

Sau khi drop lock, chúng ta có thể in giá trị của mutex và thấy rằng mình đã có thể đổi `i32` bên trong thành `6`.

#### Truy cập dùng chung vào `Mutex<T>`

Giờ hãy thử chia sẻ một giá trị giữa nhiều thread bằng `Mutex<T>`. Chúng ta sẽ khởi chạy 10 thread và cho mỗi thread tăng một giá trị bộ đếm lên 1, để bộ đếm đi từ 0 đến 10. Ví dụ trong Listing 16-13 sẽ gặp lỗi compiler, và chúng ta sẽ dùng lỗi đó để tìm hiểu thêm về cách dùng `Mutex<T>` và cách Rust giúp chúng ta dùng nó đúng.

Tên file: src/main.rs

```rust
use std::sync::Mutex;
use std::thread;

fn main() {
    let counter = Mutex::new(0);
    let mut handles = vec![];

    for _ in 0..10 {
        let handle = thread::spawn(move || {
            let mut num = counter.lock().unwrap();

            *num += 1;
        });
        handles.push(handle);
    }

    for handle in handles {
        handle.join().unwrap();
    }

    println!("Result: {}", *counter.lock().unwrap());
}
```

[Listing 16-13](#listing-16-13): Mười thread, mỗi thread tăng một bộ đếm được canh giữ bởi một `Mutex<T>`

Chúng ta tạo một biến `counter` để chứa một `i32` bên trong một `Mutex<T>`, như đã làm ở Listing 16-12. Tiếp theo, chúng ta tạo 10 thread bằng cách lặp qua một dãy số. Chúng ta dùng `thread::spawn` và đưa cho tất cả các thread cùng một closure: closure này move bộ đếm vào thread, giành lock trên `Mutex<T>` bằng cách gọi method `lock`, rồi cộng 1 vào giá trị trong mutex. Khi một thread chạy xong closure của nó, `num` sẽ ra khỏi scope và giải phóng lock để một thread khác có thể giành lấy.

Trong main thread, chúng ta thu thập tất cả các join handle. Sau đó, như đã làm ở Listing 16-2, chúng ta gọi `join` trên từng handle để đảm bảo tất cả các thread đều hoàn thành. Tại thời điểm đó, main thread sẽ giành lock và in ra kết quả của chương trình này.

Chúng tôi đã gợi ý rằng ví dụ này sẽ không compile được. Giờ hãy tìm hiểu vì sao!

```console
$ cargo run
   Compiling shared-state v0.1.0 (file:///projects/shared-state)
error[E0382]: borrow of moved value: `counter`
  --> src/main.rs:21:29
   |
 5 |     let counter = Mutex::new(0);
   |         ------- move occurs because `counter` has type `std::sync::Mutex<i32>`, which does not implement the `Copy` trait
...
 8 |     for _ in 0..10 {
   |     -------------- inside of this loop
 9 |         let handle = thread::spawn(move || {
   |                                    ------- value moved into closure here, in previous iteration of loop
...
21 |     println!("Result: {}", *counter.lock().unwrap());
   |                             ^^^^^^^ value borrowed here after move

For more information about this error, try `rustc --explain E0382`.
error: could not compile `shared-state` (bin "shared-state") due to 1 previous error
```

Thông báo lỗi cho biết giá trị `counter` đã bị move trong lần lặp trước của vòng lặp. Rust đang nói với chúng ta rằng không thể move ownership của lock `counter` vào nhiều thread. Hãy sửa lỗi compiler này bằng phương pháp multiple ownership mà chúng ta đã thảo luận ở Chương 15.

#### Multiple ownership với nhiều thread

Ở Chương 15, chúng ta đã trao một giá trị cho nhiều owner bằng cách dùng smart pointer `Rc<T>` để tạo một giá trị được đếm tham chiếu (reference-counted). Hãy làm điều tương tự ở đây và xem điều gì xảy ra. Chúng ta sẽ bọc `Mutex<T>` trong `Rc<T>` ở Listing 16-14 và clone `Rc<T>` trước khi chuyển ownership vào thread.

Tên file: src/main.rs

```rust
use std::rc::Rc;
use std::sync::Mutex;
use std::thread;

fn main() {
    let counter = Rc::new(Mutex::new(0));
    let mut handles = vec![];

    for _ in 0..10 {
        let counter = Rc::clone(&counter);
        let handle = thread::spawn(move || {
            let mut num = counter.lock().unwrap();

            *num += 1;
        });
        handles.push(handle);
    }

    for handle in handles {
        handle.join().unwrap();
    }

    println!("Result: {}", *counter.lock().unwrap());
}
```

[Listing 16-14](#listing-16-14): Thử dùng `Rc<T>` để cho phép nhiều thread sở hữu `Mutex<T>`

Một lần nữa, chúng ta compile và nhận được… những lỗi khác! Compiler đang dạy chúng ta rất nhiều:

```console
$ cargo run
   Compiling shared-state v0.1.0 (file:///projects/shared-state)
error[E0277]: `Rc<std::sync::Mutex<i32>>` cannot be sent between threads safely
  --> src/main.rs:11:36
   |
11 |           let handle = thread::spawn(move || {
   |                        ------------- ^------
   |                        |             |
   |  ______________________|_____________within this `{closure@src/main.rs:11:36: 11:43}`
   | |                      |
   | |                      required by a bound introduced by this call
12 | |             let mut num = counter.lock().unwrap();
13 | |
14 | |             *num += 1;
15 | |         });
   | |_________^ `Rc<std::sync::Mutex<i32>>` cannot be sent between threads safely
   |
   = help: within `{closure@src/main.rs:11:36: 11:43}`, the trait `Send` is not implemented for `Rc<std::sync::Mutex<i32>>`
note: required because it's used within this closure
  --> src/main.rs:11:36
   |
11 |         let handle = thread::spawn(move || {
   |                                    ^^^^^^^
note: required by a bound in `spawn`
  --> /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/std/src/thread/functions.rs:125:0

For more information about this error, try `rustc --explain E0277`.
error: could not compile `shared-state` (bin "shared-state") due to 1 previous error
```

Chà, thông báo lỗi đó thật dài dòng! Đây là phần quan trọng cần tập trung vào: `` `Rc<Mutex<i32>>` cannot be sent between threads safely ``. Compiler cũng cho chúng ta biết lý do: `` the trait `Send` is not implemented for `Rc<Mutex<i32>>` ``. Chúng ta sẽ nói về `Send` trong phần tiếp theo: Đó là một trong những trait đảm bảo rằng các type chúng ta dùng với thread được thiết kế để dùng trong các tình huống concurrent.

Đáng tiếc là `Rc<T>` không an toàn để chia sẻ giữa các thread. Khi `Rc<T>` quản lý bộ đếm tham chiếu, nó cộng thêm vào bộ đếm với mỗi lời gọi `clone` và trừ bớt khỏi bộ đếm khi mỗi bản clone bị drop. Nhưng nó không dùng bất kỳ concurrency primitive nào để đảm bảo rằng các thay đổi trên bộ đếm không bị một thread khác chen ngang. Điều này có thể dẫn tới đếm sai—những bug tinh vi mà đến lượt chúng có thể gây rò rỉ bộ nhớ hoặc khiến một giá trị bị drop trước khi chúng ta dùng xong. Thứ chúng ta cần là một type giống hệt `Rc<T>`, nhưng thay đổi bộ đếm tham chiếu theo cách an toàn với thread (thread-safe).

#### Đếm tham chiếu nguyên tử với `Arc<T>`

May mắn thay, `Arc<T>` *chính là* một type giống `Rc<T>` mà an toàn để dùng trong các tình huống concurrent. Chữ *a* là viết tắt của *atomic* (nguyên tử), nghĩa là nó là một type *được đếm tham chiếu một cách nguyên tử* (atomically reference-counted). Atomic là một loại concurrency primitive khác mà chúng ta sẽ không đi vào chi tiết ở đây: Hãy xem tài liệu thư viện chuẩn về [`std::sync::atomic`](https://doc.rust-lang.org/stable/std/sync/atomic/index.html) để biết thêm chi tiết. Ở thời điểm này, bạn chỉ cần biết rằng atomic hoạt động giống như các type nguyên thủy nhưng an toàn để chia sẻ giữa các thread.

Có thể bạn sẽ thắc mắc vì sao không phải tất cả các type nguyên thủy đều là atomic và vì sao các type của thư viện chuẩn không được implement để mặc định dùng `Arc<T>`. Lý do là sự an toàn với thread đi kèm một cái giá về hiệu năng mà bạn chỉ muốn trả khi thực sự cần. Nếu bạn chỉ thực hiện các thao tác trên giá trị bên trong một thread duy nhất, code của bạn có thể chạy nhanh hơn nếu nó không phải đảm bảo những cam kết mà atomic cung cấp.

Hãy quay lại ví dụ của chúng ta: `Arc<T>` và `Rc<T>` có cùng API, nên chúng ta sửa chương trình bằng cách đổi dòng `use`, lời gọi `new`, và lời gọi `clone`. Code trong Listing 16-15 cuối cùng sẽ compile và chạy được.

Tên file: src/main.rs

```rust
use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let counter = Arc::new(Mutex::new(0));
    let mut handles = vec![];

    for _ in 0..10 {
        let counter = Arc::clone(&counter);
        let handle = thread::spawn(move || {
            let mut num = counter.lock().unwrap();

            *num += 1;
        });
        handles.push(handle);
    }

    for handle in handles {
        handle.join().unwrap();
    }

    println!("Result: {}", *counter.lock().unwrap());
}
```

[Listing 16-15](#listing-16-15): Dùng `Arc<T>` để bọc `Mutex<T>` nhằm có thể chia sẻ ownership giữa nhiều thread

Code này sẽ in ra như sau:

```text
Result: 10
```

Chúng ta đã làm được! Chúng ta đã đếm từ 0 đến 10, điều có vẻ không mấy ấn tượng, nhưng nó đã dạy chúng ta rất nhiều về `Mutex<T>` và sự an toàn với thread. Bạn cũng có thể dùng cấu trúc của chương trình này để thực hiện những thao tác phức tạp hơn là chỉ tăng một bộ đếm. Với chiến lược này, bạn có thể chia một phép tính thành các phần độc lập, phân chia các phần đó cho các thread, rồi dùng một `Mutex<T>` để mỗi thread cập nhật kết quả cuối cùng với phần của nó.

Lưu ý rằng nếu bạn đang thực hiện các phép tính số đơn giản, có những type đơn giản hơn `Mutex<T>` được cung cấp bởi [module `std::sync::atomic` của thư viện chuẩn](https://doc.rust-lang.org/stable/std/sync/atomic/index.html). Những type này cung cấp truy cập an toàn, concurrent và nguyên tử tới các type nguyên thủy. Chúng tôi chọn dùng `Mutex<T>` với một type nguyên thủy cho ví dụ này để có thể tập trung vào cách `Mutex<T>` hoạt động.

### So sánh `RefCell<T>`/`Rc<T>` và `Mutex<T>`/`Arc<T>`

Có thể bạn đã để ý rằng `counter` là immutable nhưng chúng ta vẫn có thể lấy được một mutable reference tới giá trị bên trong nó; điều này có nghĩa là `Mutex<T>` cung cấp interior mutability (khả biến bên trong), giống như họ `Cell`. Theo cùng cách mà chúng ta đã dùng `RefCell<T>` ở Chương 15 để cho phép thay đổi nội dung bên trong một `Rc<T>`, chúng ta dùng `Mutex<T>` để thay đổi nội dung bên trong một `Arc<T>`.

Một chi tiết khác cần lưu ý là Rust không thể bảo vệ bạn khỏi mọi loại lỗi logic khi bạn dùng `Mutex<T>`. Hãy nhớ lại từ Chương 15 rằng việc dùng `Rc<T>` đi kèm nguy cơ tạo ra reference cycle (chu trình tham chiếu), trong đó hai giá trị `Rc<T>` tham chiếu lẫn nhau, gây rò rỉ bộ nhớ. Tương tự, `Mutex<T>` đi kèm nguy cơ tạo ra *deadlock*. Deadlock xảy ra khi một thao tác cần khóa hai tài nguyên và hai thread mỗi bên đã giành được một trong hai lock, khiến chúng chờ nhau mãi mãi. Nếu bạn quan tâm đến deadlock, hãy thử tạo một chương trình Rust có deadlock; sau đó, tìm hiểu các chiến lược giảm thiểu deadlock cho mutex trong bất kỳ ngôn ngữ nào và thử implement chúng trong Rust. Tài liệu API của thư viện chuẩn cho `Mutex<T>` và `MutexGuard` cung cấp những thông tin hữu ích.

Chúng ta sẽ kết thúc chương này bằng việc nói về các trait `Send` và `Sync` và cách chúng ta có thể dùng chúng với các type tự định nghĩa.
