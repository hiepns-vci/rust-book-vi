<!-- source: https://doc.rust-lang.org/stable/book/ch21-02-multithreaded.html -->

## Từ server đơn luồng sang server đa luồng (multithreaded)

Hiện tại, server sẽ xử lý lần lượt từng request, nghĩa là nó sẽ không xử lý kết nối thứ hai cho đến khi kết nối đầu tiên xử lý xong. Nếu server nhận được ngày càng nhiều request, cách thực thi tuần tự này sẽ ngày càng kém hiệu quả. Nếu server nhận một request cần nhiều thời gian để xử lý, các request tiếp theo sẽ phải chờ cho đến khi request dài đó hoàn tất, kể cả khi các request mới có thể được xử lý nhanh chóng. Chúng ta sẽ cần khắc phục điều này, nhưng trước hết hãy xem vấn đề này xảy ra trong thực tế.

### Mô phỏng một request chậm

Chúng ta sẽ xem một request xử lý chậm có thể ảnh hưởng thế nào đến các request khác gửi tới bản triển khai server hiện tại. Listing 21-10 triển khai việc xử lý một request tới */sleep* với một phản hồi chậm được mô phỏng, khiến server ngủ (sleep) năm giây trước khi phản hồi.

Tên file: src/main.rs

```rust
use std::{
    fs,
    io::{BufReader, prelude::*},
    net::{TcpListener, TcpStream},
    thread,
    time::Duration,
};
// --snip--

fn handle_connection(mut stream: TcpStream) {
    // --snip--

    let (status_line, filename) = match &request_line[..] {
        "GET / HTTP/1.1" => ("HTTP/1.1 200 OK", "hello.html"),
        "GET /sleep HTTP/1.1" => {
            thread::sleep(Duration::from_secs(5));
            ("HTTP/1.1 200 OK", "hello.html")
        }
        _ => ("HTTP/1.1 404 NOT FOUND", "404.html"),
    };

    // --snip--
}
```

[Listing 21-10](#listing-21-10): Mô phỏng một request chậm bằng cách sleep năm giây

Chúng ta đã chuyển từ `if` sang `match` vì giờ có ba trường hợp. Chúng ta cần match tường minh trên một slice của `request_line` để pattern-match với các giá trị string literal; `match` không tự động tham chiếu (referencing) và giải tham chiếu (dereferencing) như method so sánh bằng làm.

Nhánh (arm) đầu tiên giống với khối `if` trong Listing 21-9. Nhánh thứ hai match với một request tới */sleep*. Khi nhận được request đó, server sẽ sleep năm giây trước khi render trang HTML thành công. Nhánh thứ ba giống với khối `else` trong Listing 21-9.

Bạn có thể thấy server của chúng ta thô sơ đến mức nào: các thư viện thực tế sẽ xử lý việc nhận diện nhiều loại request theo cách gọn gàng hơn nhiều!

Khởi động server bằng `cargo run`. Sau đó, mở hai cửa sổ trình duyệt: một cho *http://127.0.0.1:7878* và một cho *http://127.0.0.1:7878/sleep*. Nếu bạn nhập URI */* vài lần như trước, bạn sẽ thấy nó phản hồi nhanh. Nhưng nếu bạn nhập */sleep* rồi tải */*, bạn sẽ thấy */* phải chờ cho đến khi `sleep` ngủ đủ năm giây rồi mới tải.

Có nhiều kỹ thuật chúng ta có thể dùng để tránh việc các request bị dồn ứ phía sau một request chậm, bao gồm dùng async như chúng ta đã làm ở Chương 17; kỹ thuật mà chúng ta sẽ triển khai là thread pool.

### Cải thiện thông lượng (throughput) với thread pool

*Thread pool* là một nhóm các thread đã được spawn sẵn, sẵn sàng và đang chờ để xử lý một tác vụ. Khi chương trình nhận một tác vụ mới, nó giao một trong các thread trong pool cho tác vụ đó, và thread đó sẽ xử lý tác vụ. Các thread còn lại trong pool sẵn sàng xử lý bất kỳ tác vụ nào khác đến trong lúc thread đầu tiên đang xử lý. Khi thread đầu tiên xử lý xong tác vụ của nó, nó được trả về pool các thread rảnh, sẵn sàng xử lý một tác vụ mới. Thread pool cho phép bạn xử lý các kết nối một cách đồng thời (concurrently), tăng thông lượng của server.

Chúng ta sẽ giới hạn số thread trong pool ở một con số nhỏ để bảo vệ mình khỏi các cuộc tấn công DoS; nếu chương trình tạo một thread mới cho mỗi request đến, ai đó gửi 10 triệu request tới server của chúng ta có thể gây hỗn loạn bằng cách dùng hết toàn bộ tài nguyên của server và khiến việc xử lý request bị đình trệ hoàn toàn.

Vì vậy, thay vì spawn không giới hạn thread, chúng ta sẽ có một số lượng cố định các thread chờ trong pool. Các request đến được gửi vào pool để xử lý. Pool sẽ duy trì một hàng đợi (queue) các request đến. Mỗi thread trong pool sẽ lấy một request ra khỏi hàng đợi này, xử lý request, rồi hỏi hàng đợi để lấy request khác. Với thiết kế này, chúng ta có thể xử lý đồng thời tối đa *`N`* request, trong đó *`N`* là số thread. Nếu mỗi thread đang phản hồi một request chạy lâu, các request tiếp theo vẫn có thể bị dồn lại trong hàng đợi, nhưng chúng ta đã tăng được số request chạy lâu mà mình có thể xử lý trước khi chạm tới điểm đó.

Kỹ thuật này chỉ là một trong nhiều cách để cải thiện thông lượng của một web server. Các lựa chọn khác bạn có thể tìm hiểu là mô hình fork/join, mô hình async I/O đơn luồng và mô hình async I/O đa luồng. Nếu bạn quan tâm đến chủ đề này, bạn có thể đọc thêm về các giải pháp khác và thử triển khai chúng; với một ngôn ngữ cấp thấp như Rust, tất cả các lựa chọn này đều khả thi.

Trước khi bắt đầu triển khai thread pool, hãy bàn xem việc sử dụng pool nên trông như thế nào. Khi bạn thiết kế code, viết interface phía client trước có thể giúp định hướng thiết kế. Hãy viết API của code sao cho nó có cấu trúc theo cách bạn muốn gọi nó; sau đó, triển khai chức năng bên trong cấu trúc đó, thay vì triển khai chức năng trước rồi mới thiết kế public API.

Tương tự như cách chúng ta dùng test-driven development trong dự án ở Chương 12, ở đây chúng ta sẽ dùng compiler-driven development (phát triển dẫn dắt bởi compiler). Chúng ta sẽ viết code gọi các hàm mình muốn, rồi xem các lỗi từ compiler để xác định cần thay đổi gì tiếp theo để code chạy được. Tuy nhiên, trước khi làm vậy, chúng ta sẽ tìm hiểu kỹ thuật mà mình sẽ không dùng, như một điểm khởi đầu.

#### Spawn một thread cho mỗi request

Đầu tiên, hãy xem code của chúng ta sẽ trông thế nào nếu nó tạo một thread mới cho mỗi kết nối. Như đã đề cập, đây không phải kế hoạch cuối cùng của chúng ta do các vấn đề khi có thể spawn một số lượng thread không giới hạn, nhưng đây là điểm khởi đầu để có trước một server đa luồng chạy được. Sau đó, chúng ta sẽ thêm thread pool như một cải tiến, và việc so sánh hai giải pháp sẽ dễ dàng hơn.

Listing 21-11 cho thấy các thay đổi cần thực hiện với `main` để spawn một thread mới xử lý mỗi stream bên trong vòng lặp `for`.

Tên file: src/main.rs

```rust
fn main() {
    let listener = TcpListener::bind("127.0.0.1:7878").unwrap();

    for stream in listener.incoming() {
        let stream = stream.unwrap();

        thread::spawn(|| {
            handle_connection(stream);
        });
    }
}
```

[Listing 21-11](#listing-21-11): Spawn một thread mới cho mỗi stream

Như bạn đã học ở Chương 16, `thread::spawn` sẽ tạo một thread mới rồi chạy code trong closure ở thread mới đó. Nếu bạn chạy code này và tải */sleep* trong trình duyệt, rồi tải */* trong hai tab trình duyệt nữa, bạn sẽ thấy đúng là các request tới */* không phải chờ */sleep* hoàn tất. Tuy nhiên, như chúng ta đã đề cập, cuối cùng điều này sẽ làm quá tải hệ thống vì bạn tạo thread mới mà không có giới hạn nào.

Bạn cũng có thể nhớ lại từ Chương 17 rằng đây chính xác là loại tình huống mà async và await thực sự tỏa sáng! Hãy ghi nhớ điều đó khi chúng ta xây dựng thread pool và suy nghĩ xem mọi thứ sẽ khác hay giống ra sao nếu dùng async.

#### Tạo một số lượng thread hữu hạn

Chúng ta muốn thread pool hoạt động theo cách tương tự, quen thuộc, để việc chuyển từ thread sang thread pool không đòi hỏi thay đổi lớn đối với code sử dụng API của chúng ta. Listing 21-12 cho thấy interface giả định cho struct `ThreadPool` mà chúng ta muốn dùng thay cho `thread::spawn`.

Tên file: src/main.rs

```rust
fn main() {
    let listener = TcpListener::bind("127.0.0.1:7878").unwrap();
    let pool = ThreadPool::new(4);

    for stream in listener.incoming() {
        let stream = stream.unwrap();

        pool.execute(|| {
            handle_connection(stream);
        });
    }
}
```

[Listing 21-12](#listing-21-12): Interface `ThreadPool` lý tưởng của chúng ta

Chúng ta dùng `ThreadPool::new` để tạo một thread pool mới với số thread có thể cấu hình, trong trường hợp này là bốn. Sau đó, trong vòng lặp `for`, `pool.execute` có interface tương tự `thread::spawn` ở chỗ nó nhận một closure mà pool sẽ chạy cho mỗi stream. Chúng ta cần triển khai `pool.execute` sao cho nó nhận closure và giao nó cho một thread trong pool để chạy. Code này chưa compile được, nhưng chúng ta sẽ thử để compiler có thể hướng dẫn chúng ta cách sửa.

#### Xây dựng `ThreadPool` bằng compiler-driven development

Hãy thực hiện các thay đổi trong Listing 21-12 vào *src/main.rs*, rồi dùng các lỗi compiler từ `cargo check` để dẫn dắt quá trình phát triển. Đây là lỗi đầu tiên chúng ta nhận được:

```console
$ cargo check
    Checking hello v0.1.0 (file:///projects/hello)
error[E0433]: cannot find type `ThreadPool` in this scope
  --> src/main.rs:11:16
   |
11 |     let pool = ThreadPool::new(4);
   |                ^^^^^^^^^^ use of undeclared type `ThreadPool`

For more information about this error, try `rustc --explain E0433`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

Tuyệt! Lỗi này cho chúng ta biết cần một type hoặc module `ThreadPool`, vì vậy chúng ta sẽ xây dựng nó ngay bây giờ. Bản triển khai `ThreadPool` sẽ độc lập với loại công việc mà web server đang làm. Vì vậy, hãy chuyển crate `hello` từ binary crate thành library crate để chứa bản triển khai `ThreadPool`. Sau khi chuyển sang library crate, chúng ta cũng có thể dùng thư viện thread pool riêng biệt này cho bất kỳ công việc nào muốn làm bằng thread pool, chứ không chỉ để phục vụ web request.

Tạo file *src/lib.rs* chứa nội dung sau, đây là định nghĩa đơn giản nhất của struct `ThreadPool` mà chúng ta có thể có lúc này:

Tên file: src/lib.rs

```rust
pub struct ThreadPool;
```

Sau đó, sửa file *main.rs* để đưa `ThreadPool` từ library crate vào scope bằng cách thêm code sau vào đầu *src/main.rs*:

Tên file: src/main.rs

```rust
use hello::ThreadPool;
```

Code này vẫn chưa chạy được, nhưng hãy kiểm tra lại để nhận lỗi tiếp theo cần xử lý:

```console
$ cargo check
    Checking hello v0.1.0 (file:///projects/hello)
error[E0599]: no associated function or constant named `new` found for struct `ThreadPool` in the current scope
  --> src/main.rs:12:28
   |
12 |     let pool = ThreadPool::new(4);
   |                            ^^^ associated function or constant not found in `ThreadPool`

For more information about this error, try `rustc --explain E0599`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

Lỗi này cho biết tiếp theo chúng ta cần tạo một associated function tên là `new` cho `ThreadPool`. Chúng ta cũng biết rằng `new` cần có một tham số có thể nhận `4` làm đối số và nên trả về một instance `ThreadPool`. Hãy triển khai hàm `new` đơn giản nhất có những đặc điểm đó:

Tên file: src/lib.rs

```rust
pub struct ThreadPool;

impl ThreadPool {
    pub fn new(size: usize) -> ThreadPool {
        ThreadPool
    }
}
```

Chúng ta chọn `usize` làm type của tham số `size` vì biết rằng một số lượng thread âm là vô nghĩa. Chúng ta cũng biết sẽ dùng số `4` này làm số phần tử trong một collection các thread, và đó chính là mục đích của type `usize`, như đã bàn trong phần [“Các kiểu số nguyên”](ch03-02-data-types.md#integer-types) ở Chương 3.

Hãy kiểm tra code lần nữa:

```console
$ cargo check
    Checking hello v0.1.0 (file:///projects/hello)
error[E0599]: no method named `execute` found for struct `ThreadPool` in the current scope
  --> src/main.rs:17:14
   |
17 |         pool.execute(|| {
   |         -----^^^^^^^ method not found in `ThreadPool`

For more information about this error, try `rustc --explain E0599`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

Giờ lỗi xảy ra vì chúng ta chưa có method `execute` trên `ThreadPool`. Hãy nhớ lại từ phần [“Tạo một số lượng thread hữu hạn”](#creating-a-finite-number-of-threads) rằng chúng ta đã quyết định thread pool nên có interface tương tự `thread::spawn`. Ngoài ra, chúng ta sẽ triển khai hàm `execute` sao cho nó nhận closure được truyền vào và giao closure đó cho một thread đang rảnh trong pool để chạy.

Chúng ta sẽ định nghĩa method `execute` trên `ThreadPool` nhận một closure làm tham số. Hãy nhớ lại từ phần [“Di chuyển giá trị đã capture ra khỏi closure”](ch13-01-closures.md#moving-captured-values-out-of-closures) ở Chương 13 rằng chúng ta có thể nhận closure làm tham số với ba trait khác nhau: `Fn`, `FnMut` và `FnOnce`. Chúng ta cần quyết định dùng loại closure nào ở đây. Chúng ta biết rằng cuối cùng mình sẽ làm điều gì đó tương tự bản triển khai `thread::spawn` của thư viện chuẩn, nên có thể xem signature của `thread::spawn` đặt những bound nào lên tham số của nó. Tài liệu cho chúng ta thấy như sau:

```rust
pub fn spawn<F, T>(f: F) -> JoinHandle<T>
    where
        F: FnOnce() -> T,
        F: Send + 'static,
        T: Send + 'static,
```

Tham số type `F` là cái chúng ta quan tâm ở đây; tham số type `T` liên quan đến giá trị trả về, và chúng ta không quan tâm đến nó. Chúng ta có thể thấy `spawn` dùng `FnOnce` làm trait bound trên `F`. Đây có lẽ cũng là thứ chúng ta muốn, vì cuối cùng chúng ta sẽ truyền đối số nhận được trong `execute` cho `spawn`. Chúng ta càng có thể tự tin hơn rằng `FnOnce` là trait mình muốn dùng vì thread chạy một request sẽ chỉ thực thi closure của request đó một lần, khớp với chữ `Once` trong `FnOnce`.

Tham số type `F` cũng có trait bound `Send` và lifetime bound `'static`, những thứ hữu ích trong tình huống của chúng ta: chúng ta cần `Send` để chuyển closure từ thread này sang thread khác và `'static` vì chúng ta không biết thread sẽ mất bao lâu để thực thi. Hãy tạo method `execute` trên `ThreadPool` nhận một tham số generic kiểu `F` với các bound này:

Tên file: src/lib.rs

```rust
impl ThreadPool {
    // --snip--
    pub fn execute<F>(&self, f: F)
    where
        F: FnOnce() + Send + 'static,
    {
    }
}
```

Chúng ta vẫn dùng `()` sau `FnOnce` vì `FnOnce` này biểu diễn một closure không nhận tham số nào và trả về unit type `()`. Giống như định nghĩa hàm, kiểu trả về có thể được bỏ khỏi signature, nhưng kể cả khi không có tham số, chúng ta vẫn cần cặp ngoặc đơn.

Một lần nữa, đây là bản triển khai đơn giản nhất của method `execute`: nó không làm gì cả, nhưng chúng ta chỉ đang cố làm cho code compile được. Hãy kiểm tra lại:

```console
$ cargo check
    Checking hello v0.1.0 (file:///projects/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.24s
```

Nó compile rồi! Nhưng lưu ý rằng nếu bạn thử `cargo run` và gửi một request trong trình duyệt, bạn sẽ thấy trong trình duyệt các lỗi mà chúng ta đã thấy ở đầu chương. Thư viện của chúng ta thực ra vẫn chưa gọi closure được truyền cho `execute`!

Lưu ý: Một câu nói bạn có thể nghe về các ngôn ngữ có compiler nghiêm ngặt, như Haskell và Rust, là “Nếu code compile được, nó sẽ chạy đúng.” Nhưng câu nói này không phải lúc nào cũng đúng. Dự án của chúng ta compile được, nhưng nó hoàn toàn không làm gì cả! Nếu đang xây dựng một dự án thực tế, hoàn chỉnh, đây sẽ là thời điểm tốt để bắt đầu viết unit test nhằm kiểm tra rằng code compile được *và* có hành vi chúng ta mong muốn.

Hãy cân nhắc: Điều gì sẽ khác ở đây nếu chúng ta định thực thi một future thay vì một closure?

#### Kiểm tra tính hợp lệ của số thread trong `new`

Chúng ta chưa làm gì với các tham số của `new` và `execute`. Hãy triển khai phần thân của các hàm này với hành vi mong muốn. Để bắt đầu, hãy nghĩ về `new`. Trước đó chúng ta đã chọn một type không dấu cho tham số `size` vì một pool có số thread âm là vô nghĩa. Tuy nhiên, một pool không có thread nào cũng vô nghĩa, nhưng số 0 lại là một giá trị `usize` hoàn toàn hợp lệ. Chúng ta sẽ thêm code kiểm tra rằng `size` lớn hơn 0 trước khi trả về một instance `ThreadPool`, và sẽ khiến chương trình panic nếu nhận được số 0 bằng cách dùng macro `assert!`, như trong Listing 21-13.

Tên file: src/lib.rs

```rust
impl ThreadPool {
    /// Create a new ThreadPool.
    ///
    /// The size is the number of threads in the pool.
    ///
    /// # Panics
    ///
    /// The `new` function will panic if the size is zero.
    pub fn new(size: usize) -> ThreadPool {
        assert!(size > 0);

        ThreadPool
    }

    // --snip--
}
```

[Listing 21-13](#listing-21-13): Triển khai `ThreadPool::new` để panic nếu `size` bằng 0

Chúng ta cũng đã thêm một số tài liệu cho `ThreadPool` bằng doc comment. Lưu ý rằng chúng ta đã tuân theo thực hành viết tài liệu tốt bằng cách thêm một phần nêu rõ các tình huống mà hàm có thể panic, như đã bàn ở Chương 14. Hãy thử chạy `cargo doc --open` và nhấp vào struct `ThreadPool` để xem tài liệu được sinh ra cho `new` trông như thế nào!

Thay vì thêm macro `assert!` như ở đây, chúng ta có thể đổi `new` thành `build` và trả về một `Result` giống như đã làm với `Config::build` trong dự án I/O ở Listing 12-9. Nhưng trong trường hợp này, chúng ta quyết định rằng việc cố tạo một thread pool không có thread nào nên là một lỗi không thể phục hồi. Nếu bạn cảm thấy có tham vọng, hãy thử viết một hàm tên `build` với signature sau để so sánh với hàm `new`:

```rust
pub fn build(size: usize) -> Result<ThreadPool, PoolCreationError> {
```

#### Tạo không gian để lưu trữ các thread

Giờ đã có cách để biết mình có một số lượng thread hợp lệ để lưu trong pool, chúng ta có thể tạo các thread đó và lưu chúng trong struct `ThreadPool` trước khi trả về struct. Nhưng làm thế nào để “lưu” một thread? Hãy xem lại signature của `thread::spawn`:

```rust
pub fn spawn<F, T>(f: F) -> JoinHandle<T>
    where
        F: FnOnce() -> T,
        F: Send + 'static,
        T: Send + 'static,
```

Hàm `spawn` trả về một `JoinHandle<T>`, trong đó `T` là type mà closure trả về. Hãy thử dùng `JoinHandle` luôn và xem điều gì xảy ra. Trong trường hợp của chúng ta, các closure truyền cho thread pool sẽ xử lý kết nối và không trả về gì, nên `T` sẽ là unit type `()`.

Code trong Listing 21-14 sẽ compile được, nhưng nó chưa tạo thread nào. Chúng ta đã thay đổi định nghĩa của `ThreadPool` để chứa một vector các instance `thread::JoinHandle<()>`, khởi tạo vector với capacity là `size`, thiết lập một vòng lặp `for` sẽ chạy một số code để tạo các thread, và trả về một instance `ThreadPool` chứa chúng.

Tên file: src/lib.rs

```rust
use std::thread;

pub struct ThreadPool {
    threads: Vec<thread::JoinHandle<()>>,
}

impl ThreadPool {
    // --snip--
    pub fn new(size: usize) -> ThreadPool {
        assert!(size > 0);

        let mut threads = Vec::with_capacity(size);

        for _ in 0..size {
            // create some threads and store them in the vector
        }

        ThreadPool { threads }
    }
    // --snip--
}
```

[Listing 21-14](#listing-21-14): Tạo một vector để `ThreadPool` chứa các thread

Chúng ta đã đưa `std::thread` vào scope trong library crate vì đang dùng `thread::JoinHandle` làm type của các phần tử trong vector trong `ThreadPool`.

Khi nhận được một size hợp lệ, `ThreadPool` tạo một vector mới có thể chứa `size` phần tử. Hàm `with_capacity` thực hiện cùng nhiệm vụ như `Vec::new` nhưng có một khác biệt quan trọng: nó cấp phát trước không gian trong vector. Vì biết mình cần lưu `size` phần tử trong vector, việc cấp phát trước như vậy hiệu quả hơn một chút so với dùng `Vec::new`, vốn tự thay đổi kích thước khi các phần tử được thêm vào.

Khi bạn chạy lại `cargo check`, nó sẽ thành công.

#### Gửi code từ `ThreadPool` tới một thread

Chúng ta đã để lại một comment trong vòng lặp `for` ở Listing 21-14 liên quan đến việc tạo thread. Ở đây, chúng ta sẽ xem cách thực sự tạo thread. Thư viện chuẩn cung cấp `thread::spawn` như một cách để tạo thread, và `thread::spawn` mong nhận được code mà thread sẽ chạy ngay khi thread được tạo. Tuy nhiên, trong trường hợp của chúng ta, chúng ta muốn tạo các thread và để chúng *chờ* code mà chúng ta sẽ gửi sau. Bản triển khai thread của thư viện chuẩn không có cách nào để làm điều đó; chúng ta phải tự triển khai thủ công.

Chúng ta sẽ triển khai hành vi này bằng cách đưa vào một cấu trúc dữ liệu mới nằm giữa `ThreadPool` và các thread, chịu trách nhiệm quản lý hành vi mới này. Chúng ta sẽ gọi cấu trúc dữ liệu này là *Worker*, một thuật ngữ phổ biến trong các bản triển khai pooling. `Worker` nhận code cần chạy và chạy code đó trong thread của nó.

Hãy hình dung những người làm việc trong bếp của một nhà hàng: các nhân viên chờ cho đến khi có đơn gọi món từ khách, rồi họ chịu trách nhiệm nhận các đơn đó và hoàn thành chúng.

Thay vì lưu một vector các instance `JoinHandle<()>` trong thread pool, chúng ta sẽ lưu các instance của struct `Worker`. Mỗi `Worker` sẽ lưu một instance `JoinHandle<()>` duy nhất. Sau đó, chúng ta sẽ triển khai một method trên `Worker` nhận một closure chứa code cần chạy và gửi nó tới thread đang chạy sẵn để thực thi. Chúng ta cũng sẽ cấp cho mỗi `Worker` một `id` để có thể phân biệt các instance `Worker` khác nhau trong pool khi ghi log hoặc debug.

Đây là quy trình mới sẽ diễn ra khi chúng ta tạo một `ThreadPool`. Chúng ta sẽ triển khai code gửi closure tới thread sau khi đã thiết lập `Worker` theo cách này:

1. Định nghĩa một struct `Worker` chứa một `id` và một `JoinHandle<()>`.
2. Thay đổi `ThreadPool` để chứa một vector các instance `Worker`.
3. Định nghĩa một hàm `Worker::new` nhận một số `id` và trả về một instance `Worker` chứa `id` đó cùng một thread được spawn với một closure rỗng.
4. Trong `ThreadPool::new`, dùng biến đếm của vòng lặp `for` để sinh ra một `id`, tạo một `Worker` mới với `id` đó, và lưu `Worker` vào vector.

Nếu bạn muốn thử thách, hãy thử tự triển khai các thay đổi này trước khi xem code trong Listing 21-15.

Sẵn sàng chưa? Đây là Listing 21-15 với một cách thực hiện các sửa đổi trên.

Tên file: src/lib.rs

```rust
use std::thread;

pub struct ThreadPool {
    workers: Vec<Worker>,
}

impl ThreadPool {
    // --snip--
    pub fn new(size: usize) -> ThreadPool {
        assert!(size > 0);

        let mut workers = Vec::with_capacity(size);

        for id in 0..size {
            workers.push(Worker::new(id));
        }

        ThreadPool { workers }
    }
    // --snip--
}

struct Worker {
    id: usize,
    thread: thread::JoinHandle<()>,
}

impl Worker {
    fn new(id: usize) -> Worker {
        let thread = thread::spawn(|| {});

        Worker { id, thread }
    }
}
```

[Listing 21-15](#listing-21-15): Sửa `ThreadPool` để chứa các instance `Worker` thay vì chứa trực tiếp các thread

Chúng ta đã đổi tên field trên `ThreadPool` từ `threads` thành `workers` vì giờ nó chứa các instance `Worker` thay vì các instance `JoinHandle<()>`. Chúng ta dùng biến đếm trong vòng lặp `for` làm đối số cho `Worker::new`, và lưu mỗi `Worker` mới vào vector tên `workers`.

Code bên ngoài (như server của chúng ta trong *src/main.rs*) không cần biết chi tiết triển khai liên quan đến việc dùng struct `Worker` bên trong `ThreadPool`, nên chúng ta để struct `Worker` và hàm `new` của nó ở chế độ private. Hàm `Worker::new` dùng `id` mà chúng ta truyền vào và lưu một instance `JoinHandle<()>` được tạo ra bằng cách spawn một thread mới với một closure rỗng.

Lưu ý: Nếu hệ điều hành không thể tạo thread vì không đủ tài nguyên hệ thống, `thread::spawn` sẽ panic. Điều đó sẽ khiến toàn bộ server của chúng ta panic, kể cả khi việc tạo một số thread có thể thành công. Để đơn giản, hành vi này chấp nhận được, nhưng trong một bản triển khai thread pool cho môi trường production, có lẽ bạn sẽ muốn dùng [`std::thread::Builder`](https://doc.rust-lang.org/stable/std/thread/struct.Builder.html) và method [`spawn`](https://doc.rust-lang.org/stable/std/thread/struct.Builder.html#method.spawn) của nó, vốn trả về `Result`.

Code này sẽ compile được và sẽ lưu số lượng instance `Worker` mà chúng ta chỉ định làm đối số cho `ThreadPool::new`. Nhưng chúng ta *vẫn* chưa xử lý closure nhận được trong `execute`. Hãy xem cách làm điều đó tiếp theo.

#### Gửi request tới các thread qua channel

Vấn đề tiếp theo cần giải quyết là các closure truyền cho `thread::spawn` hoàn toàn không làm gì cả. Hiện tại, chúng ta nhận closure muốn thực thi trong method `execute`. Nhưng chúng ta cần đưa cho `thread::spawn` một closure để chạy khi tạo mỗi `Worker` trong quá trình tạo `ThreadPool`.

Chúng ta muốn các struct `Worker` vừa tạo lấy code cần chạy từ một hàng đợi do `ThreadPool` nắm giữ và gửi code đó tới thread của nó để chạy.

Các channel mà chúng ta đã học ở Chương 16 — một cách đơn giản để giao tiếp giữa hai thread — sẽ hoàn hảo cho trường hợp sử dụng này. Chúng ta sẽ dùng một channel đóng vai trò hàng đợi các job, và `execute` sẽ gửi một job từ `ThreadPool` tới các instance `Worker`, rồi `Worker` sẽ gửi job đó tới thread của nó. Đây là kế hoạch:

1. `ThreadPool` sẽ tạo một channel và giữ lại đầu gửi (sender).
2. Mỗi `Worker` sẽ giữ đầu nhận (receiver).
3. Chúng ta sẽ tạo một struct `Job` mới để chứa các closure mà chúng ta muốn gửi qua channel.
4. Method `execute` sẽ gửi job mà nó muốn thực thi qua sender.
5. Trong thread của mình, `Worker` sẽ lặp trên receiver và thực thi closure của bất kỳ job nào nó nhận được.

Hãy bắt đầu bằng cách tạo một channel trong `ThreadPool::new` và giữ sender trong instance `ThreadPool`, như trong Listing 21-16. Struct `Job` hiện tại chưa chứa gì nhưng sẽ là type của phần tử mà chúng ta gửi qua channel.

Tên file: src/lib.rs

```rust
use std::{sync::mpsc, thread};

pub struct ThreadPool {
    workers: Vec<Worker>,
    sender: mpsc::Sender<Job>,
}

struct Job;

impl ThreadPool {
    // --snip--
    pub fn new(size: usize) -> ThreadPool {
        assert!(size > 0);

        let (sender, receiver) = mpsc::channel();

        let mut workers = Vec::with_capacity(size);

        for id in 0..size {
            workers.push(Worker::new(id));
        }

        ThreadPool { workers, sender }
    }
    // --snip--
}
```

[Listing 21-16](#listing-21-16): Sửa `ThreadPool` để lưu sender của một channel truyền các instance `Job`

Trong `ThreadPool::new`, chúng ta tạo channel mới và để pool giữ sender. Code này sẽ compile thành công.

Hãy thử truyền receiver của channel vào mỗi `Worker` khi thread pool tạo channel. Chúng ta biết mình muốn dùng receiver trong thread mà các instance `Worker` spawn, nên sẽ tham chiếu tới tham số `receiver` trong closure. Code trong Listing 21-17 sẽ chưa hẳn compile được.

Tên file: src/lib.rs

```rust
impl ThreadPool {
    // --snip--
    pub fn new(size: usize) -> ThreadPool {
        assert!(size > 0);

        let (sender, receiver) = mpsc::channel();

        let mut workers = Vec::with_capacity(size);

        for id in 0..size {
            workers.push(Worker::new(id, receiver));
        }

        ThreadPool { workers, sender }
    }
    // --snip--
}

// --snip--

impl Worker {
    fn new(id: usize, receiver: mpsc::Receiver<Job>) -> Worker {
        let thread = thread::spawn(|| {
            receiver;
        });

        Worker { id, thread }
    }
}
```

[Listing 21-17](#listing-21-17): Truyền receiver cho mỗi `Worker`

Chúng ta đã thực hiện vài thay đổi nhỏ và đơn giản: truyền receiver vào `Worker::new`, rồi dùng nó bên trong closure.

Khi thử check code này, chúng ta nhận được lỗi sau:

```console
$ cargo check
    Checking hello v0.1.0 (file:///projects/hello)
error[E0382]: use of moved value: `receiver`
  --> src/lib.rs:26:42
   |
21 |         let (sender, receiver) = mpsc::channel();
   |                      -------- move occurs because `receiver` has type `std::sync::mpsc::Receiver<Job>`, which does not implement the `Copy` trait
...
25 |         for id in 0..size {
   |         ----------------- inside of this loop
26 |             workers.push(Worker::new(id, receiver));
   |                                          ^^^^^^^^ value moved here, in previous iteration of loop
   |
note: consider changing this parameter type in method `new` to borrow instead if owning the value isn't necessary
  --> src/lib.rs:47:33
   |
47 |     fn new(id: usize, receiver: mpsc::Receiver<Job>) -> Worker {
   |        --- in this method       ^^^^^^^^^^^^^^^^^^^ this parameter takes ownership of the value

For more information about this error, try `rustc --explain E0382`.
error: could not compile `hello` (lib) due to 1 previous error
```

Code đang cố truyền `receiver` cho nhiều instance `Worker`. Điều này không thể hoạt động, như bạn còn nhớ từ Chương 16: bản triển khai channel mà Rust cung cấp là nhiều *producer* (bên sản xuất), một *consumer* (bên tiêu thụ). Điều này có nghĩa là chúng ta không thể đơn giản clone đầu tiêu thụ của channel để sửa code này. Chúng ta cũng không muốn gửi một message nhiều lần cho nhiều consumer; chúng ta muốn một danh sách message với nhiều instance `Worker` sao cho mỗi message được xử lý đúng một lần.

Ngoài ra, việc lấy một job ra khỏi hàng đợi của channel liên quan đến việc thay đổi (mutate) `receiver`, nên các thread cần một cách an toàn để chia sẻ và sửa đổi `receiver`; nếu không, chúng ta có thể gặp race condition (như đã trình bày ở Chương 16).

Hãy nhớ lại các smart pointer an toàn luồng (thread-safe) đã bàn ở Chương 16: để chia sẻ ownership giữa nhiều thread và cho phép các thread thay đổi giá trị, chúng ta cần dùng `Arc<Mutex<T>>`. Type `Arc` sẽ cho phép nhiều instance `Worker` cùng sở hữu receiver, và `Mutex` sẽ đảm bảo rằng tại một thời điểm chỉ một `Worker` lấy job từ receiver. Listing 21-18 cho thấy các thay đổi cần thực hiện.

Tên file: src/lib.rs

```rust
use std::{
    sync::{Arc, Mutex, mpsc},
    thread,
};
// --snip--

impl ThreadPool {
    // --snip--
    pub fn new(size: usize) -> ThreadPool {
        assert!(size > 0);

        let (sender, receiver) = mpsc::channel();

        let receiver = Arc::new(Mutex::new(receiver));

        let mut workers = Vec::with_capacity(size);

        for id in 0..size {
            workers.push(Worker::new(id, Arc::clone(&receiver)));
        }

        ThreadPool { workers, sender }
    }

    // --snip--
}

// --snip--

impl Worker {
    fn new(id: usize, receiver: Arc<Mutex<mpsc::Receiver<Job>>>) -> Worker {
        // --snip--
    }
}
```

[Listing 21-18](#listing-21-18): Chia sẻ receiver giữa các instance `Worker` bằng `Arc` và `Mutex`

Trong `ThreadPool::new`, chúng ta đặt receiver vào trong một `Arc` và một `Mutex`. Với mỗi `Worker` mới, chúng ta clone `Arc` để tăng bộ đếm tham chiếu (reference count) nhờ đó các instance `Worker` có thể cùng chia sẻ ownership của receiver.

Với những thay đổi này, code đã compile! Chúng ta sắp đến đích rồi!

#### Triển khai method `execute`

Cuối cùng hãy triển khai method `execute` trên `ThreadPool`. Chúng ta cũng sẽ đổi `Job` từ một struct thành một type alias cho một trait object chứa loại closure mà `execute` nhận. Như đã bàn trong phần [“Type đồng nghĩa và type alias”](ch20-03-advanced-types.md#type-synonyms-and-type-aliases) ở Chương 20, type alias cho phép chúng ta rút ngắn các type dài để dễ sử dụng hơn. Hãy xem Listing 21-19.

Tên file: src/lib.rs

```rust
// --snip--

type Job = Box<dyn FnOnce() + Send + 'static>;

impl ThreadPool {
    // --snip--

    pub fn execute<F>(&self, f: F)
    where
        F: FnOnce() + Send + 'static,
    {
        let job = Box::new(f);

        self.sender.send(job).unwrap();
    }
}

// --snip--
```

[Listing 21-19](#listing-21-19): Tạo một type alias `Job` cho một `Box` chứa mỗi closure rồi gửi job qua channel

Sau khi tạo một instance `Job` mới từ closure nhận được trong `execute`, chúng ta gửi job đó qua đầu gửi của channel. Chúng ta gọi `unwrap` trên `send` cho trường hợp việc gửi thất bại. Điều này có thể xảy ra nếu, chẳng hạn, chúng ta dừng tất cả các thread khỏi việc thực thi, nghĩa là đầu nhận đã ngừng nhận message mới. Hiện tại, chúng ta không thể dừng các thread thực thi: các thread tiếp tục thực thi chừng nào pool còn tồn tại. Lý do chúng ta dùng `unwrap` là vì biết trường hợp thất bại sẽ không xảy ra, nhưng compiler thì không biết điều đó.

Nhưng chúng ta vẫn chưa hoàn toàn xong! Trong `Worker`, closure truyền cho `thread::spawn` vẫn chỉ *tham chiếu* tới đầu nhận của channel. Thay vào đó, chúng ta cần closure lặp mãi mãi, hỏi đầu nhận của channel để lấy job và chạy job khi nhận được. Hãy thực hiện thay đổi trong Listing 21-20 cho `Worker::new`.

Tên file: src/lib.rs

```rust
// --snip--

impl Worker {
    fn new(id: usize, receiver: Arc<Mutex<mpsc::Receiver<Job>>>) -> Worker {
        let thread = thread::spawn(move || {
            loop {
                let job = receiver.lock().unwrap().recv().unwrap();

                println!("Worker {id} got a job; executing.");

                job();
            }
        });

        Worker { id, thread }
    }
}
```

[Listing 21-20](#listing-21-20): Nhận và thực thi các job trong thread của instance `Worker`

Ở đây, trước tiên chúng ta gọi `lock` trên `receiver` để giành mutex, rồi gọi `unwrap` để panic khi có bất kỳ lỗi nào. Việc giành lock có thể thất bại nếu mutex đang ở trạng thái *poisoned* (bị nhiễm độc), điều có thể xảy ra nếu một thread khác panic trong khi đang giữ lock thay vì giải phóng lock. Trong tình huống này, gọi `unwrap` để thread này panic là hành động đúng đắn. Bạn cứ thoải mái đổi `unwrap` này thành `expect` với một thông báo lỗi có ý nghĩa với bạn.

Nếu giành được lock trên mutex, chúng ta gọi `recv` để nhận một `Job` từ channel. Một lời gọi `unwrap` cuối cùng cũng xử lý luôn mọi lỗi ở đây, vốn có thể xảy ra nếu thread đang giữ sender đã tắt, tương tự cách method `send` trả về `Err` nếu receiver tắt.

Lời gọi `recv` sẽ block, nên nếu chưa có job nào, thread hiện tại sẽ chờ cho đến khi có job. `Mutex<T>` đảm bảo rằng tại một thời điểm chỉ có một thread `Worker` đang cố yêu cầu job.

Thread pool của chúng ta giờ đã hoạt động! Hãy chạy `cargo run` và gửi vài request:

```console
$ cargo run
   Compiling hello v0.1.0 (file:///projects/hello)
warning: field `workers` is never read
 --> src/lib.rs:7:5
  |
6 | pub struct ThreadPool {
  |            ---------- field in this struct
7 |     workers: Vec<Worker>,
  |     ^^^^^^^
  |
  = note: `#[warn(dead_code)]` on by default

warning: fields `id` and `thread` are never read
  --> src/lib.rs:48:5
   |
47 | struct Worker {
   |        ------ fields in this struct
48 |     id: usize,
   |     ^^
49 |     thread: thread::JoinHandle<()>,
   |     ^^^^^^

warning: `hello` (lib) generated 2 warnings
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 4.91s
     Running `target/debug/hello`
Worker 0 got a job; executing.
Worker 2 got a job; executing.
Worker 1 got a job; executing.
Worker 3 got a job; executing.
Worker 0 got a job; executing.
Worker 2 got a job; executing.
Worker 1 got a job; executing.
Worker 3 got a job; executing.
Worker 0 got a job; executing.
Worker 2 got a job; executing.
```

Thành công! Giờ chúng ta có một thread pool thực thi các kết nối một cách bất đồng bộ. Không bao giờ có quá bốn thread được tạo, nên hệ thống sẽ không bị quá tải nếu server nhận nhiều request. Nếu chúng ta gửi request tới */sleep*, server vẫn có thể phục vụ các request khác bằng cách để một thread khác chạy chúng.

Lưu ý: Nếu bạn mở */sleep* trong nhiều cửa sổ trình duyệt cùng lúc, chúng có thể tải lần lượt từng cái một, cách nhau năm giây. Một số trình duyệt web thực thi tuần tự nhiều instance của cùng một request vì lý do caching. Giới hạn này không phải do web server của chúng ta gây ra.

Đây là thời điểm tốt để dừng lại và suy nghĩ xem code trong Listing 21-18, 21-19 và 21-20 sẽ khác như thế nào nếu chúng ta dùng future thay vì closure cho công việc cần làm. Những type nào sẽ thay đổi? Signature của các method sẽ khác ra sao, nếu có? Những phần nào của code sẽ giữ nguyên?

Sau khi học về vòng lặp `while let` ở Chương 17 và Chương 19, có thể bạn đang thắc mắc tại sao chúng ta không viết code thread của `Worker` như trong Listing 21-21.

Tên file: src/lib.rs

```rust
// --snip--

impl Worker {
    fn new(id: usize, receiver: Arc<Mutex<mpsc::Receiver<Job>>>) -> Worker {
        let thread = thread::spawn(move || {
            while let Ok(job) = receiver.lock().unwrap().recv() {
                println!("Worker {id} got a job; executing.");

                job();
            }
        });

        Worker { id, thread }
    }
}
```

[Listing 21-21](#listing-21-21): Một cách triển khai thay thế cho `Worker::new` dùng `while let`

Code này compile và chạy được nhưng không cho ra hành vi đa luồng mong muốn: một request chậm vẫn khiến các request khác phải chờ được xử lý. Lý do khá tinh tế: struct `Mutex` không có method `unlock` public vì ownership của lock dựa trên lifetime của `MutexGuard<T>` bên trong `LockResult<MutexGuard<T>>` mà method `lock` trả về. Tại compile time, borrow checker khi đó có thể thực thi quy tắc rằng một tài nguyên được bảo vệ bởi `Mutex` không thể được truy cập trừ khi chúng ta đang giữ lock. Tuy nhiên, cách triển khai này cũng có thể dẫn đến việc lock bị giữ lâu hơn dự định nếu chúng ta không để ý đến lifetime của `MutexGuard<T>`.

Code trong Listing 21-20 dùng `let job = receiver.lock().unwrap().recv().unwrap();` hoạt động được vì với `let`, mọi giá trị tạm thời dùng trong biểu thức ở vế phải dấu bằng sẽ bị drop ngay lập tức khi câu lệnh `let` kết thúc. Tuy nhiên, `while let` (cùng `if let` và `match`) không drop các giá trị tạm thời cho đến cuối khối tương ứng. Trong Listing 21-21, lock vẫn bị giữ suốt thời gian gọi `job()`, nghĩa là các instance `Worker` khác không thể nhận job.
