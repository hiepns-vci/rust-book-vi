<!-- source: https://doc.rust-lang.org/stable/book/ch17-02-concurrency-with-async.html -->

## Áp dụng Concurrency với Async

Trong phần này, chúng ta sẽ áp dụng async cho một số thử thách concurrency giống như những gì đã giải quyết bằng thread ở Chương 16. Vì chúng ta đã nói về nhiều ý tưởng then chốt ở đó, trong phần này chúng ta sẽ tập trung vào những điểm khác biệt giữa thread và future.

Trong nhiều trường hợp, các API để làm việc với concurrency bằng async rất giống với các API dùng thread. Trong các trường hợp khác, chúng lại khá khác nhau. Ngay cả khi các API *trông* giống nhau giữa thread và async, chúng thường có hành vi khác nhau—và gần như luôn có đặc tính hiệu năng khác nhau.

### Tạo một Task mới với `spawn_task`

Thao tác đầu tiên chúng ta giải quyết trong phần [“Tạo một Thread mới với `spawn`”](ch16-01-threads.md#creating-a-new-thread-with-spawn) ở Chương 16 là đếm tăng dần trên hai thread riêng biệt. Hãy làm điều tương tự bằng async. Crate `trpl` cung cấp một hàm `spawn_task` trông rất giống API `thread::spawn`, và một hàm `sleep` là phiên bản async của API `thread::sleep`. Chúng ta có thể dùng chúng cùng nhau để implement ví dụ đếm, như trong Listing 17-6.

Tên file: src/main.rs

```rust
use std::time::Duration;

fn main() {
    trpl::block_on(async {
        trpl::spawn_task(async {
            for i in 1..10 {
                println!("hi number {i} from the first task!");
                trpl::sleep(Duration::from_millis(500)).await;
            }
        });

        for i in 1..5 {
            println!("hi number {i} from the second task!");
            trpl::sleep(Duration::from_millis(500)).await;
        }
    });
}
```

[Listing 17-6](#listing-17-6): Tạo một task mới để in một thứ trong khi task chính in thứ khác

Làm điểm khởi đầu, chúng ta thiết lập hàm `main` với `trpl::block_on` để hàm cấp cao nhất của chúng ta có thể là async.

Lưu ý: Từ thời điểm này trở đi trong chương, mọi ví dụ sẽ bao gồm chính xác cùng đoạn code bọc này với `trpl::block_on` trong `main`, nên chúng ta thường sẽ bỏ qua nó giống như cách chúng ta làm với `main`. Hãy nhớ thêm nó vào code của bạn!

Sau đó chúng ta viết hai vòng lặp bên trong block đó, mỗi vòng lặp chứa một lời gọi `trpl::sleep`, chờ nửa giây (500 mili giây) trước khi gửi thông điệp tiếp theo. Chúng ta đặt một vòng lặp trong thân của một `trpl::spawn_task` và vòng lặp kia trong một vòng lặp `for` ở cấp cao nhất. Chúng ta cũng thêm một `await` sau các lời gọi `sleep`.

Code này hoạt động tương tự như implementation dựa trên thread—kể cả việc bạn có thể thấy các thông điệp xuất hiện theo thứ tự khác trong terminal của mình khi chạy:

```text
hi number 1 from the second task!
hi number 1 from the first task!
hi number 2 from the first task!
hi number 2 from the second task!
hi number 3 from the first task!
hi number 3 from the second task!
hi number 4 from the first task!
hi number 4 from the second task!
hi number 5 from the first task!
```

Phiên bản này dừng ngay khi vòng lặp `for` trong thân của async block chính hoàn thành, vì task được tạo bởi `spawn_task` bị tắt khi hàm `main` kết thúc. Nếu bạn muốn nó chạy đến khi task hoàn tất, bạn sẽ cần dùng một join handle để chờ task đầu tiên hoàn thành. Với thread, chúng ta đã dùng method `join` để “chặn” cho đến khi thread chạy xong. Trong Listing 17-7, chúng ta có thể dùng `await` để làm điều tương tự, vì bản thân task handle là một future. Type `Output` của nó là một `Result`, nên chúng ta cũng unwrap nó sau khi await.

Tên file: src/main.rs

```rust
        let handle = trpl::spawn_task(async {
            for i in 1..10 {
                println!("hi number {i} from the first task!");
                trpl::sleep(Duration::from_millis(500)).await;
            }
        });

        for i in 1..5 {
            println!("hi number {i} from the second task!");
            trpl::sleep(Duration::from_millis(500)).await;
        }

        handle.await.unwrap();
```

[Listing 17-7](#listing-17-7): Dùng `await` với một join handle để chạy một task đến khi hoàn thành

Phiên bản cập nhật này chạy cho đến khi *cả hai* vòng lặp hoàn thành:

```text
hi number 1 from the second task!
hi number 1 from the first task!
hi number 2 from the first task!
hi number 2 from the second task!
hi number 3 from the first task!
hi number 3 from the second task!
hi number 4 from the first task!
hi number 4 from the second task!
hi number 5 from the first task!
hi number 6 from the first task!
hi number 7 from the first task!
hi number 8 from the first task!
hi number 9 from the first task!
```

Cho đến giờ, có vẻ như async và thread cho chúng ta kết quả tương tự, chỉ khác cú pháp: dùng `await` thay vì gọi `join` trên join handle, và await các lời gọi `sleep`.

Khác biệt lớn hơn là chúng ta không cần tạo thêm một thread của hệ điều hành để làm việc này. Thực ra, chúng ta thậm chí không cần tạo một task ở đây. Vì async block được biên dịch thành các future ẩn danh, chúng ta có thể đặt mỗi vòng lặp vào một async block và để runtime chạy cả hai đến khi hoàn thành bằng hàm `trpl::join`.

Trong phần [“Chờ tất cả các Thread hoàn thành”](ch16-01-threads.md#waiting-for-all-threads-to-finish) ở Chương 16, chúng ta đã chỉ ra cách dùng method `join` trên type `JoinHandle` được trả về khi bạn gọi `std::thread::spawn`. Hàm `trpl::join` cũng tương tự, nhưng dành cho future. Khi bạn đưa cho nó hai future, nó tạo ra một future mới duy nhất có output là một tuple chứa output của từng future bạn đã truyền vào, một khi *cả hai* đều hoàn thành. Do đó, trong Listing 17-8, chúng ta dùng `trpl::join` để chờ cả `fut1` và `fut2` hoàn thành. Chúng ta *không* await `fut1` và `fut2` mà thay vào đó await future mới do `trpl::join` tạo ra. Chúng ta bỏ qua output, vì nó chỉ là một tuple chứa hai giá trị unit.

Tên file: src/main.rs

```rust
        let fut1 = async {
            for i in 1..10 {
                println!("hi number {i} from the first task!");
                trpl::sleep(Duration::from_millis(500)).await;
            }
        };

        let fut2 = async {
            for i in 1..5 {
                println!("hi number {i} from the second task!");
                trpl::sleep(Duration::from_millis(500)).await;
            }
        };

        trpl::join(fut1, fut2).await;
```

[Listing 17-8](#listing-17-8): Dùng `trpl::join` để await hai future ẩn danh

Khi chạy code này, chúng ta thấy cả hai future đều chạy đến khi hoàn thành:

```text
hi number 1 from the first task!
hi number 1 from the second task!
hi number 2 from the first task!
hi number 2 from the second task!
hi number 3 from the first task!
hi number 3 from the second task!
hi number 4 from the first task!
hi number 4 from the second task!
hi number 5 from the first task!
hi number 6 from the first task!
hi number 7 from the first task!
hi number 8 from the first task!
hi number 9 from the first task!
```

Giờ thì bạn sẽ thấy chính xác cùng một thứ tự mỗi lần chạy, điều rất khác so với những gì chúng ta thấy với thread và với `trpl::spawn_task` ở Listing 17-7. Đó là vì hàm `trpl::join` là *công bằng* (fair), nghĩa là nó kiểm tra mỗi future thường xuyên như nhau, luân phiên giữa chúng, và không bao giờ để một future chạy vượt lên trước nếu future kia đã sẵn sàng. Với thread, hệ điều hành quyết định thread nào được kiểm tra và cho nó chạy trong bao lâu. Với Rust async, runtime quyết định task nào được kiểm tra. (Trong thực tế, các chi tiết trở nên phức tạp vì một async runtime có thể dùng thread của hệ điều hành ở bên dưới như một phần trong cách nó quản lý concurrency, nên việc đảm bảo sự công bằng có thể tốn nhiều công sức hơn đối với runtime—nhưng vẫn khả thi!) Runtime không bắt buộc phải đảm bảo sự công bằng cho bất kỳ thao tác nào, và chúng thường cung cấp các API khác nhau để bạn chọn có muốn sự công bằng hay không.

Hãy thử một vài biến thể sau trong việc await các future và xem chúng làm gì:

- Bỏ async block bao quanh một hoặc cả hai vòng lặp.
- Await mỗi async block ngay sau khi định nghĩa nó.
- Chỉ bọc vòng lặp đầu tiên trong một async block, và await future thu được sau thân của vòng lặp thứ hai.

Để có thêm thử thách, hãy xem bạn có thể đoán ra output trong mỗi trường hợp *trước khi* chạy code không!

### Gửi dữ liệu giữa hai Task bằng Message Passing

Việc chia sẻ dữ liệu giữa các future cũng sẽ quen thuộc: chúng ta sẽ lại dùng message passing, nhưng lần này với các phiên bản async của các type và hàm. Chúng ta sẽ đi một con đường hơi khác so với phần [“Truyền dữ liệu giữa các Thread bằng Message Passing”](ch16-02-message-passing.md) ở Chương 16 để minh họa một số khác biệt then chốt giữa concurrency dựa trên thread và concurrency dựa trên future. Trong Listing 17-9, chúng ta sẽ bắt đầu chỉ với một async block duy nhất—*không* tạo một task riêng như cách chúng ta đã tạo một thread riêng.

Tên file: src/main.rs

```rust
        let (tx, mut rx) = trpl::channel();

        let val = String::from("hi");
        tx.send(val).unwrap();

        let received = rx.recv().await.unwrap();
        println!("received '{received}'");
```

[Listing 17-9](#listing-17-9): Tạo một async channel và gán hai nửa của nó cho `tx` và `rx`

Ở đây, chúng ta dùng `trpl::channel`, một phiên bản async của API channel nhiều producer, một consumer mà chúng ta đã dùng với thread ở Chương 16. Phiên bản async của API chỉ hơi khác so với phiên bản dựa trên thread: nó dùng một receiver `rx` mutable thay vì immutable, và method `recv` của nó tạo ra một future mà chúng ta cần await thay vì trả về giá trị trực tiếp. Giờ chúng ta có thể gửi thông điệp từ sender tới receiver. Hãy để ý rằng chúng ta không phải tạo một thread riêng hay thậm chí một task; chúng ta chỉ cần await lời gọi `rx.recv`.

Method đồng bộ `Receiver::recv` trong `std::mpsc::channel` chặn cho đến khi nhận được một thông điệp. Method `trpl::Receiver::recv` thì không, vì nó là async. Thay vì chặn, nó trao quyền điều khiển lại cho runtime cho đến khi nhận được một thông điệp hoặc phía gửi của channel bị đóng. Ngược lại, chúng ta không await lời gọi `send`, vì nó không chặn. Nó không cần chặn, vì channel mà chúng ta gửi vào là không giới hạn (unbounded).

Lưu ý: Vì tất cả code async này chạy trong một async block trong một lời gọi `trpl::block_on`, mọi thứ bên trong nó có thể tránh việc chặn. Tuy nhiên, code *bên ngoài* nó sẽ chặn chờ hàm `block_on` trả về. Đó chính là mục đích của hàm `trpl::block_on`: nó cho phép bạn *chọn* nơi chặn trên một tập code async nào đó, và do đó là nơi chuyển đổi giữa code sync và async.

Hãy để ý hai điều về ví dụ này. Thứ nhất, thông điệp sẽ đến ngay lập tức. Thứ hai, mặc dù chúng ta dùng một future ở đây, vẫn chưa có concurrency nào. Mọi thứ trong listing diễn ra tuần tự, giống như khi không có future nào liên quan.

Hãy giải quyết phần thứ nhất bằng cách gửi một chuỗi thông điệp và sleep giữa chúng, như trong Listing 17-10.

Tên file: src/main.rs

```rust
        let (tx, mut rx) = trpl::channel();

        let vals = vec![
            String::from("hi"),
            String::from("from"),
            String::from("the"),
            String::from("future"),
        ];

        for val in vals {
            tx.send(val).unwrap();
            trpl::sleep(Duration::from_millis(500)).await;
        }

        while let Some(value) = rx.recv().await {
            println!("received '{value}'");
        }
```

[Listing 17-10](#listing-17-10): Gửi và nhận nhiều thông điệp qua async channel và sleep với một `await` giữa mỗi thông điệp

Ngoài việc gửi thông điệp, chúng ta cần nhận chúng. Trong trường hợp này, vì biết có bao nhiêu thông điệp sẽ đến, chúng ta có thể làm thủ công bằng cách gọi `rx.recv().await` bốn lần. Tuy nhiên, trong thế giới thực, chúng ta thường sẽ chờ một số lượng thông điệp *không biết trước*, nên chúng ta cần tiếp tục chờ cho đến khi xác định được rằng không còn thông điệp nào nữa.

Trong Listing 16-10, chúng ta đã dùng vòng lặp `for` để xử lý tất cả các phần tử nhận được từ một channel đồng bộ. Tuy nhiên, Rust chưa có cách dùng vòng lặp `for` với một chuỗi phần tử *được tạo ra bất đồng bộ*, nên chúng ta cần dùng một vòng lặp mà ta chưa gặp trước đây: vòng lặp điều kiện `while let`. Đây là phiên bản vòng lặp của cấu trúc `if let` mà chúng ta đã thấy trong phần [“Luồng điều khiển ngắn gọn với `if let` và `let...else`”](ch06-03-if-let.md) ở Chương 6. Vòng lặp sẽ tiếp tục thực thi chừng nào pattern mà nó chỉ định còn khớp với giá trị.

Lời gọi `rx.recv` tạo ra một future, và chúng ta await nó. Runtime sẽ tạm dừng future cho đến khi nó sẵn sàng. Khi một thông điệp đến, future sẽ resolve thành `Some(message)`, bao nhiêu lần cũng được tùy theo số thông điệp đến. Khi channel đóng, bất kể đã có *bất kỳ* thông điệp nào đến hay chưa, future sẽ thay vào đó resolve thành `None` để cho biết rằng không còn giá trị nào nữa và do đó chúng ta nên ngừng polling—tức là ngừng await.

Vòng lặp `while let` gom tất cả những điều này lại với nhau. Nếu kết quả của việc gọi `rx.recv().await` là `Some(message)`, chúng ta có quyền truy cập vào thông điệp và có thể dùng nó trong thân vòng lặp, giống như với `if let`. Nếu kết quả là `None`, vòng lặp kết thúc. Mỗi lần vòng lặp hoàn thành, nó lại gặp await point, nên runtime lại tạm dừng nó cho đến khi một thông điệp khác đến.

Code giờ đã gửi và nhận thành công tất cả các thông điệp. Đáng tiếc là vẫn còn một vài vấn đề. Thứ nhất, các thông điệp không đến cách nhau nửa giây. Chúng đến cùng một lúc, 2 giây (2.000 mili giây) sau khi chúng ta khởi động chương trình. Thứ hai, chương trình này cũng không bao giờ thoát! Thay vào đó, nó chờ mãi mãi các thông điệp mới. Bạn sẽ cần tắt nó bằng `ctrl`-`C`.

#### Code bên trong một Async Block thực thi tuyến tính

Hãy bắt đầu bằng việc xem xét vì sao các thông điệp đến cùng lúc sau toàn bộ khoảng trễ, thay vì đến với khoảng trễ giữa mỗi thông điệp. Bên trong một async block nhất định, thứ tự các từ khóa `await` xuất hiện trong code cũng là thứ tự chúng được thực thi khi chương trình chạy.

Chỉ có một async block trong Listing 17-10, nên mọi thứ trong đó chạy tuyến tính. Vẫn chưa có concurrency. Tất cả các lời gọi `tx.send` diễn ra, xen kẽ với tất cả các lời gọi `trpl::sleep` và các await point đi kèm. Chỉ sau đó vòng lặp `while let` mới được đi qua bất kỳ await point nào trên các lời gọi `recv`.

Để có được hành vi mong muốn, trong đó khoảng trễ sleep xảy ra giữa mỗi thông điệp, chúng ta cần đặt các thao tác `tx` và `rx` vào các async block riêng của chúng, như trong Listing 17-11. Khi đó runtime có thể thực thi từng cái riêng biệt bằng `trpl::join`, giống như trong Listing 17-8. Một lần nữa, chúng ta await kết quả của việc gọi `trpl::join`, chứ không phải các future riêng lẻ. Nếu await các future riêng lẻ theo thứ tự, chúng ta sẽ lại quay về một luồng tuần tự—chính xác điều mà chúng ta đang cố *không* làm.

Tên file: src/main.rs

```rust
        let tx_fut = async {
            let vals = vec![
                String::from("hi"),
                String::from("from"),
                String::from("the"),
                String::from("future"),
            ];

            for val in vals {
                tx.send(val).unwrap();
                trpl::sleep(Duration::from_millis(500)).await;
            }
        };

        let rx_fut = async {
            while let Some(value) = rx.recv().await {
                println!("received '{value}'");
            }
        };

        trpl::join(tx_fut, rx_fut).await;
```

[Listing 17-11](#listing-17-11): Tách `send` và `recv` vào các block `async` riêng và await các future cho những block đó

Với code đã cập nhật ở Listing 17-11, các thông điệp được in ra cách nhau 500 mili giây, thay vì ồ ạt cùng lúc sau 2 giây.

#### Move ownership vào một Async Block

Tuy nhiên, chương trình vẫn không bao giờ thoát, vì cách mà vòng lặp `while let` tương tác với `trpl::join`:

- Future được trả về từ `trpl::join` chỉ hoàn thành khi *cả hai* future được truyền vào đã hoàn thành.
- Future `tx_fut` hoàn thành khi nó sleep xong sau khi gửi thông điệp cuối cùng trong `vals`.
- Future `rx_fut` sẽ không hoàn thành cho đến khi vòng lặp `while let` kết thúc.
- Vòng lặp `while let` sẽ không kết thúc cho đến khi việc await `rx.recv` tạo ra `None`.
- Việc await `rx.recv` sẽ chỉ trả về `None` khi đầu kia của channel đã đóng.
- Channel sẽ chỉ đóng nếu chúng ta gọi `rx.close` hoặc khi phía sender, `tx`, bị drop.
- Chúng ta không gọi `rx.close` ở đâu cả, và `tx` sẽ không bị drop cho đến khi async block ngoài cùng được truyền cho `trpl::block_on` kết thúc.
- Block đó không thể kết thúc vì nó đang bị chặn chờ `trpl::join` hoàn thành, điều này đưa chúng ta trở lại đầu danh sách này.

Hiện tại, async block nơi chúng ta gửi thông điệp chỉ *borrow* `tx` vì việc gửi một thông điệp không cần ownership, nhưng nếu chúng ta có thể *move* `tx` vào async block đó, nó sẽ bị drop khi block đó kết thúc. Trong phần [“Capture reference hoặc move ownership”](ch13-01-closures.md#capturing-references-or-moving-ownership) ở Chương 13, bạn đã học cách dùng từ khóa `move` với closure, và, như đã thảo luận trong phần [“Dùng closure `move` với Thread”](ch16-01-threads.md#using-move-closures-with-threads) ở Chương 16, chúng ta thường cần move dữ liệu vào closure khi làm việc với thread. Những động lực cơ bản tương tự cũng áp dụng cho async block, nên từ khóa `move` hoạt động với async block giống như với closure.

Trong Listing 17-12, chúng ta đổi block dùng để gửi thông điệp từ `async` thành `async move`.

Tên file: src/main.rs

```rust
        let (tx, mut rx) = trpl::channel();

        let tx_fut = async move {
            // --snip--
```

[Listing 17-12](#listing-17-12): Một bản sửa của code từ Listing 17-11 tắt đúng cách khi hoàn thành

Khi chạy phiên bản code *này*, nó tắt một cách êm đẹp sau khi thông điệp cuối cùng được gửi và nhận. Tiếp theo, hãy xem cần thay đổi gì để gửi dữ liệu từ nhiều hơn một future.

#### Join nhiều Future với macro `join!`

Async channel này cũng là một channel nhiều producer, nên chúng ta có thể gọi `clone` trên `tx` nếu muốn gửi thông điệp từ nhiều future, như trong Listing 17-13.

Tên file: src/main.rs

```rust
        let (tx, mut rx) = trpl::channel();

        let tx1 = tx.clone();
        let tx1_fut = async move {
            let vals = vec![
                String::from("hi"),
                String::from("from"),
                String::from("the"),
                String::from("future"),
            ];

            for val in vals {
                tx1.send(val).unwrap();
                trpl::sleep(Duration::from_millis(500)).await;
            }
        };

        let rx_fut = async {
            while let Some(value) = rx.recv().await {
                println!("received '{value}'");
            }
        };

        let tx_fut = async move {
            let vals = vec![
                String::from("more"),
                String::from("messages"),
                String::from("for"),
                String::from("you"),
            ];

            for val in vals {
                tx.send(val).unwrap();
                trpl::sleep(Duration::from_millis(1500)).await;
            }
        };

        trpl::join!(tx1_fut, tx_fut, rx_fut);
```

[Listing 17-13](#listing-17-13): Dùng nhiều producer với các async block

Đầu tiên, chúng ta clone `tx`, tạo ra `tx1` bên ngoài async block đầu tiên. Chúng ta move `tx1` vào block đó giống như đã làm trước đây với `tx`. Sau đó, chúng ta move `tx` gốc vào một async block *mới*, nơi chúng ta gửi thêm thông điệp với độ trễ hơi chậm hơn. Chúng ta tình cờ đặt async block mới này sau async block nhận thông điệp, nhưng nó cũng có thể đặt trước mà không sao. Điều then chốt là thứ tự mà các future được await, chứ không phải thứ tự chúng được tạo ra.

Cả hai async block để gửi thông điệp đều cần là block `async move` để cả `tx` và `tx1` đều bị drop khi các block đó hoàn thành. Nếu không, chúng ta sẽ lại rơi vào chính vòng lặp vô hạn mà chúng ta gặp lúc đầu.

Cuối cùng, chúng ta chuyển từ `trpl::join` sang `trpl::join!` để xử lý future bổ sung: macro `join!` await một số lượng tùy ý các future khi chúng ta biết số lượng future tại compile time. Chúng ta sẽ thảo luận việc await một collection gồm số lượng future không biết trước ở phần sau của chương này.

Giờ chúng ta thấy tất cả các thông điệp từ cả hai future gửi, và vì các future gửi dùng độ trễ hơi khác nhau sau khi gửi, các thông điệp cũng được nhận theo những khoảng thời gian khác nhau đó:

```text
received 'hi'
received 'more'
received 'from'
received 'the'
received 'messages'
received 'future'
received 'for'
received 'you'
```

Chúng ta đã khám phá cách dùng message passing để gửi dữ liệu giữa các future, cách code bên trong một async block chạy tuần tự, cách move ownership vào một async block, và cách join nhiều future. Tiếp theo, hãy thảo luận cách và lý do để báo cho runtime rằng nó có thể chuyển sang một task khác.
