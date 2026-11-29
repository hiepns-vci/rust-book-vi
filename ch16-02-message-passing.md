<!-- source: https://doc.rust-lang.org/stable/book/ch16-02-message-passing.html -->

## Truyền dữ liệu giữa các thread bằng Message Passing

Một cách tiếp cận ngày càng phổ biến để đảm bảo concurrency an toàn là message
passing (truyền thông điệp), trong đó các thread hoặc actor giao tiếp với nhau
bằng cách gửi cho nhau các thông điệp chứa dữ liệu. Đây là ý tưởng được gói gọn
trong một khẩu hiệu từ [tài liệu của ngôn ngữ Go](https://golang.org/doc/effective_go.html#concurrency):
“Đừng giao tiếp bằng cách chia sẻ bộ nhớ; thay vào đó, hãy chia sẻ bộ nhớ bằng
cách giao tiếp.”

Để hiện thực concurrency kiểu gửi thông điệp, thư viện chuẩn của Rust cung cấp
một implementation của channel. Một *channel* là một khái niệm lập trình chung,
qua đó dữ liệu được gửi từ một thread sang một thread khác.

Bạn có thể hình dung một channel trong lập trình giống như một kênh nước có
hướng, chẳng hạn như một con suối hay một dòng sông. Nếu bạn thả một thứ gì đó
như một chú vịt cao su xuống sông, nó sẽ trôi xuôi dòng tới cuối đường nước.

Một channel có hai nửa: một transmitter (bên gửi) và một receiver (bên nhận).
Nửa transmitter là vị trí ở thượng nguồn nơi bạn thả chú vịt cao su xuống
sông, và nửa receiver là nơi chú vịt cao su trôi đến ở hạ nguồn. Một phần code
của bạn gọi các method trên transmitter với dữ liệu bạn muốn gửi, và một phần
khác kiểm tra đầu nhận để xem có thông điệp đến hay không. Một channel được gọi
là *đã đóng* (closed) nếu nửa transmitter hoặc nửa receiver bị drop.

Ở đây, chúng ta sẽ từng bước xây dựng một chương trình có một thread tạo ra các
giá trị và gửi chúng xuống một channel, và một thread khác nhận các giá trị đó
rồi in chúng ra. Chúng ta sẽ gửi các giá trị đơn giản giữa các thread bằng một
channel để minh họa tính năng này. Một khi đã quen với kỹ thuật này, bạn có thể
dùng channel cho bất kỳ thread nào cần giao tiếp với nhau, chẳng hạn như một hệ
thống chat hoặc một hệ thống trong đó nhiều thread thực hiện từng phần của một
phép tính và gửi các phần đó tới một thread tổng hợp kết quả.

Đầu tiên, trong Listing 16-6, chúng ta sẽ tạo một channel nhưng chưa làm gì với
nó. Lưu ý rằng đoạn code này sẽ chưa compile được vì Rust không thể biết chúng
ta muốn gửi loại giá trị nào qua channel.

Tên file: src/main.rs

```rust
use std::sync::mpsc;

fn main() {
    let (tx, rx) = mpsc::channel();
}
```

[Listing 16-6](#listing-16-6): Tạo một channel và gán hai nửa của nó cho `tx` và `rx`

Chúng ta tạo một channel mới bằng hàm `mpsc::channel`; `mpsc` là viết tắt của
*multiple producer, single consumer* (nhiều bên sản xuất, một bên tiêu thụ). Nói
ngắn gọn, cách thư viện chuẩn của Rust implement channel có nghĩa là một channel
có thể có nhiều đầu *gửi* tạo ra giá trị nhưng chỉ có một đầu *nhận* tiêu thụ
các giá trị đó. Hãy tưởng tượng nhiều con suối cùng đổ vào một dòng sông lớn:
Mọi thứ được thả xuống bất kỳ con suối nào cuối cùng cũng sẽ trôi về một dòng
sông. Tạm thời chúng ta sẽ bắt đầu với một producer duy nhất, nhưng sẽ thêm
nhiều producer khi đã làm cho ví dụ này chạy được.

Hàm `mpsc::channel` trả về một tuple, trong đó phần tử đầu tiên là đầu gửi—
transmitter—và phần tử thứ hai là đầu nhận—receiver. Các chữ viết tắt `tx` và
`rx` theo truyền thống được dùng trong nhiều lĩnh vực để chỉ lần lượt
*transmitter* và *receiver*, nên chúng ta đặt tên biến như vậy để biểu thị từng
đầu. Chúng ta đang dùng một câu lệnh `let` với một pattern destructure tuple;
chúng ta sẽ bàn về việc dùng pattern trong câu lệnh `let` và destructuring ở
Chương 19. Tạm thời, hãy biết rằng dùng câu lệnh `let` theo cách này là một cách
tiện lợi để tách các phần của tuple được trả về bởi `mpsc::channel`.

Hãy chuyển đầu gửi vào một thread được spawn và cho nó gửi một string để thread
được spawn giao tiếp với thread chính, như trong Listing 16-7. Việc này giống
như thả một chú vịt cao su xuống sông ở thượng nguồn hoặc gửi một tin nhắn chat
từ thread này sang thread khác.

Tên file: src/main.rs

```rust
use std::sync::mpsc;
use std::thread;

fn main() {
    let (tx, rx) = mpsc::channel();

    thread::spawn(move || {
        let val = String::from("hi");
        tx.send(val).unwrap();
    });
}
```

[Listing 16-7](#listing-16-7): Chuyển `tx` sang một thread được spawn và gửi `"hi"`

Một lần nữa, chúng ta dùng `thread::spawn` để tạo một thread mới rồi dùng `move`
để move `tx` vào closure, nhờ đó thread được spawn sở hữu `tx`. Thread được
spawn cần sở hữu transmitter để có thể gửi thông điệp qua channel.

Transmitter có một method `send` nhận giá trị mà chúng ta muốn gửi. Method
`send` trả về một type `Result<T, E>`, nên nếu receiver đã bị drop và không còn
nơi nào để gửi giá trị, thao tác gửi sẽ trả về một lỗi. Trong ví dụ này, chúng
ta gọi `unwrap` để panic khi có lỗi. Nhưng trong một ứng dụng thực tế, chúng ta
sẽ xử lý lỗi một cách đúng đắn: Hãy quay lại Chương 9 để ôn lại các chiến lược
xử lý lỗi đúng cách.

Trong Listing 16-8, chúng ta sẽ lấy giá trị từ receiver trong thread chính. Việc
này giống như vớt chú vịt cao su lên khỏi mặt nước ở cuối dòng sông hoặc nhận
một tin nhắn chat.

Tên file: src/main.rs

```rust
use std::sync::mpsc;
use std::thread;

fn main() {
    let (tx, rx) = mpsc::channel();

    thread::spawn(move || {
        let val = String::from("hi");
        tx.send(val).unwrap();
    });

    let received = rx.recv().unwrap();
    println!("Got: {received}");
}
```

[Listing 16-8](#listing-16-8): Nhận giá trị `"hi"` trong thread chính và in nó ra

Receiver có hai method hữu ích: `recv` và `try_recv`. Chúng ta đang dùng
`recv`, viết tắt của *receive*, method này sẽ chặn việc thực thi của thread
chính và chờ cho đến khi có một giá trị được gửi xuống channel. Một khi giá trị
được gửi, `recv` sẽ trả nó về trong một `Result<T, E>`. Khi transmitter đóng,
`recv` sẽ trả về một lỗi để báo hiệu rằng sẽ không còn giá trị nào được gửi tới
nữa.

Method `try_recv` không chặn, mà thay vào đó sẽ trả về một `Result<T, E>` ngay
lập tức: một giá trị `Ok` chứa một thông điệp nếu có sẵn và một giá trị `Err`
nếu lần này không có thông điệp nào. Dùng `try_recv` hữu ích nếu thread này có
việc khác phải làm trong khi chờ thông điệp: Chúng ta có thể viết một vòng lặp
cứ thỉnh thoảng lại gọi `try_recv`, xử lý thông điệp nếu có, và nếu không thì
làm việc khác một lúc rồi mới kiểm tra lại.

Chúng ta đã dùng `recv` trong ví dụ này cho đơn giản; thread chính không có việc
gì khác để làm ngoài chờ thông điệp, nên việc chặn thread chính là phù hợp.

Khi chạy code trong Listing 16-8, chúng ta sẽ thấy giá trị được in ra từ thread
chính:

```text
Got: hi
```

Hoàn hảo!

### Chuyển ownership qua channel

Các quy tắc ownership đóng vai trò thiết yếu trong việc gửi thông điệp vì chúng
giúp bạn viết code concurrent an toàn. Ngăn chặn lỗi trong lập trình đồng thời
chính là lợi ích của việc suy nghĩ về ownership xuyên suốt các chương trình
Rust. Hãy làm một thí nghiệm để cho thấy channel và ownership phối hợp với nhau
như thế nào để ngăn chặn vấn đề: Chúng ta sẽ cố dùng giá trị `val` trong thread
được spawn *sau khi* đã gửi nó xuống channel. Hãy thử compile code trong Listing
16-9 để thấy tại sao code này không được phép.

Tên file: src/main.rs

```rust
use std::sync::mpsc;
use std::thread;

fn main() {
    let (tx, rx) = mpsc::channel();

    thread::spawn(move || {
        let val = String::from("hi");
        tx.send(val).unwrap();
        println!("val is {val}");
    });

    let received = rx.recv().unwrap();
    println!("Got: {received}");
}
```

[Listing 16-9](#listing-16-9): Cố dùng `val` sau khi đã gửi nó xuống channel

Ở đây, chúng ta cố in `val` sau khi đã gửi nó xuống channel qua `tx.send`. Cho
phép điều này sẽ là một ý tưởng tồi: Một khi giá trị đã được gửi sang một thread
khác, thread đó có thể sửa đổi hoặc drop nó trước khi chúng ta cố dùng lại giá
trị. Có khả năng những sửa đổi của thread kia sẽ gây ra lỗi hoặc kết quả ngoài
mong đợi do dữ liệu không nhất quán hoặc không tồn tại. Tuy nhiên, Rust báo lỗi
nếu chúng ta cố compile code trong Listing 16-9:

```console
$ cargo run
   Compiling message-passing v0.1.0 (file:///projects/message-passing)
error[E0382]: borrow of moved value: `val`
  --> src/main.rs:10:27
   |
 8 |         let val = String::from("hi");
   |             --- move occurs because `val` has type `String`, which does not implement the `Copy` trait
 9 |         tx.send(val).unwrap();
   |                 --- value moved here
10 |         println!("val is {val}");
   |                           ^^^ value borrowed here after move

For more information about this error, try `rustc --explain E0382`.
error: could not compile `message-passing` (bin "message-passing") due to 1 previous error
```

Sai lầm về concurrency của chúng ta đã gây ra một lỗi compile time. Hàm `send`
lấy ownership của tham số, và khi giá trị bị move, receiver sẽ lấy ownership của
nó. Điều này ngăn chúng ta vô tình dùng lại giá trị sau khi đã gửi nó; hệ thống
ownership kiểm tra rằng mọi thứ đều ổn.

### Gửi nhiều giá trị

Code trong Listing 16-8 đã compile và chạy, nhưng nó chưa cho chúng ta thấy rõ
ràng rằng hai thread riêng biệt đang nói chuyện với nhau qua channel.

Trong Listing 16-10, chúng ta đã thực hiện một vài sửa đổi để chứng minh rằng
code trong Listing 16-8 đang chạy đồng thời: Thread được spawn giờ sẽ gửi nhiều
thông điệp và tạm dừng một giây giữa mỗi thông điệp.

Tên file: src/main.rs

```rust
use std::sync::mpsc;
use std::thread;
use std::time::Duration;

fn main() {
    let (tx, rx) = mpsc::channel();

    thread::spawn(move || {
        let vals = vec![
            String::from("hi"),
            String::from("from"),
            String::from("the"),
            String::from("thread"),
        ];

        for val in vals {
            tx.send(val).unwrap();
            thread::sleep(Duration::from_secs(1));
        }
    });

    for received in rx {
        println!("Got: {received}");
    }
}
```

[Listing 16-10](#listing-16-10): Gửi nhiều thông điệp và tạm dừng giữa mỗi thông điệp

Lần này, thread được spawn có một vector các string mà chúng ta muốn gửi tới
thread chính. Chúng ta lặp qua chúng, gửi từng cái một, và tạm dừng giữa mỗi lần
bằng cách gọi hàm `thread::sleep` với một giá trị `Duration` là một giây.

Trong thread chính, chúng ta không còn gọi hàm `recv` một cách tường minh nữa:
Thay vào đó, chúng ta coi `rx` như một iterator. Với mỗi giá trị nhận được,
chúng ta in nó ra. Khi channel đóng, việc lặp sẽ kết thúc.

Khi chạy code trong Listing 16-10, bạn sẽ thấy output sau với khoảng dừng một
giây giữa mỗi dòng:

```text
Got: hi
Got: from
Got: the
Got: thread
```

Vì chúng ta không có đoạn code nào tạm dừng hay trì hoãn trong vòng lặp `for` ở
thread chính, chúng ta có thể biết rằng thread chính đang chờ nhận các giá trị
từ thread được spawn.

### Tạo nhiều producer

Trước đó chúng ta đã đề cập rằng `mpsc` là từ viết tắt của *multiple producer,
single consumer*. Hãy đưa `mpsc` vào sử dụng và mở rộng code trong Listing 16-10
để tạo nhiều thread cùng gửi giá trị tới cùng một receiver. Chúng ta có thể làm
điều đó bằng cách clone transmitter, như trong Listing 16-11.

Tên file: src/main.rs

```rust
    // --snip--

    let (tx, rx) = mpsc::channel();

    let tx1 = tx.clone();
    thread::spawn(move || {
        let vals = vec![
            String::from("hi"),
            String::from("from"),
            String::from("the"),
            String::from("thread"),
        ];

        for val in vals {
            tx1.send(val).unwrap();
            thread::sleep(Duration::from_secs(1));
        }
    });

    thread::spawn(move || {
        let vals = vec![
            String::from("more"),
            String::from("messages"),
            String::from("for"),
            String::from("you"),
        ];

        for val in vals {
            tx.send(val).unwrap();
            thread::sleep(Duration::from_secs(1));
        }
    });

    for received in rx {
        println!("Got: {received}");
    }

    // --snip--
```

[Listing 16-11](#listing-16-11): Gửi nhiều thông điệp từ nhiều producer

Lần này, trước khi tạo thread được spawn đầu tiên, chúng ta gọi `clone` trên
transmitter. Việc này sẽ cho chúng ta một transmitter mới mà chúng ta có thể
truyền cho thread được spawn đầu tiên. Chúng ta truyền transmitter ban đầu cho
một thread được spawn thứ hai. Điều này cho chúng ta hai thread, mỗi thread gửi
các thông điệp khác nhau tới cùng một receiver.

Khi chạy code, output của bạn sẽ trông giống như thế này:

```text
Got: hi
Got: more
Got: from
Got: messages
Got: for
Got: the
Got: thread
Got: you
```

Bạn có thể thấy các giá trị theo một thứ tự khác, tùy thuộc vào hệ thống của
bạn. Đây chính là điều khiến concurrency vừa thú vị vừa khó khăn. Nếu bạn thử
nghiệm với `thread::sleep`, truyền cho nó các giá trị khác nhau ở các thread
khác nhau, mỗi lần chạy sẽ càng không tất định hơn và tạo ra output khác nhau
mỗi lần.

Giờ chúng ta đã xem channel hoạt động như thế nào, hãy cùng xem một phương pháp
concurrency khác.
