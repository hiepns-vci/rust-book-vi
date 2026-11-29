<!-- source: https://doc.rust-lang.org/stable/book/ch21-03-graceful-shutdown-and-cleanup.html -->

## Tắt êm (graceful shutdown) và dọn dẹp

Code trong Listing 21-20 đang phản hồi các request một cách bất đồng bộ thông qua việc dùng thread pool, đúng như chúng ta dự định. Chúng ta nhận được vài cảnh báo về các field `workers`, `id` và `thread` mà chúng ta không dùng trực tiếp, điều này nhắc chúng ta rằng mình chưa dọn dẹp gì cả. Khi dùng cách kém tinh tế hơn là
`ctrl`-`C` để dừng thread chính, tất cả các thread khác cũng bị dừng ngay lập tức, kể cả khi chúng đang phục vụ dở một request.

Vì vậy, tiếp theo chúng ta sẽ triển khai trait `Drop` để gọi `join` trên từng thread trong pool, giúp chúng có thể hoàn tất các request đang xử lý trước khi đóng. Sau đó, chúng ta sẽ triển khai một cách để báo cho các thread biết rằng chúng nên ngừng nhận request mới và tắt. Để thấy code này hoạt động, chúng ta sẽ sửa server để chỉ nhận hai request trước khi tắt êm thread pool của nó.

Một điều cần lưu ý khi chúng ta tiến hành: không phần nào trong số này ảnh hưởng đến các phần code xử lý việc thực thi closure, nên mọi thứ ở đây sẽ giống hệt nếu chúng ta đang dùng thread pool cho một async runtime.

### Triển khai trait `Drop` cho `ThreadPool`

Hãy bắt đầu bằng việc triển khai `Drop` cho thread pool. Khi pool bị drop, tất cả các thread nên join để đảm bảo chúng hoàn tất công việc của mình. Listing 21-22 cho thấy lần thử đầu tiên triển khai `Drop`; code này sẽ chưa hẳn chạy được.

Tên file: src/lib.rs

```rust
impl Drop for ThreadPool {
    fn drop(&mut self) {
        for worker in &mut self.workers {
            println!("Shutting down worker {}", worker.id);

            worker.thread.join().unwrap();
        }
    }
}
```

[Listing 21-22](#listing-21-22): Join từng thread khi thread pool ra khỏi scope

Đầu tiên, chúng ta lặp qua từng phần tử `workers` của thread pool. Chúng ta dùng `&mut` cho việc này vì `self` là một mutable reference, và chúng ta cũng cần có khả năng thay đổi `worker`. Với mỗi `worker`, chúng ta in ra một message cho biết instance `Worker` cụ thể này đang tắt, rồi gọi `join` trên thread của instance `Worker` đó. Nếu lời gọi `join` thất bại, chúng ta dùng `unwrap` để khiến Rust panic và rơi vào một lần tắt không êm.

Đây là lỗi chúng ta nhận được khi compile code này:

```console
$ cargo check
    Checking hello v0.1.0 (file:///projects/hello)
error[E0507]: cannot move out of `worker.thread` which is behind a mutable reference
  --> src/lib.rs:52:13
   |
52 |             worker.thread.join().unwrap();
   |             ^^^^^^^^^^^^^ ------ `worker.thread` moved due to this method call
   |             |
   |             move occurs because `worker.thread` has type `JoinHandle<()>`, which does not implement the `Copy` trait
   |
note: `JoinHandle::<T>::join` takes ownership of the receiver `self`, which moves `worker.thread`
  --> /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/std/src/thread/join_handle.rs:149:16

For more information about this error, try `rustc --explain E0507`.
error: could not compile `hello` (lib) due to 1 previous error
```

Lỗi cho chúng ta biết không thể gọi `join` vì chúng ta chỉ có một mutable borrow của mỗi `worker`, trong khi `join` lấy ownership của đối số. Để giải quyết vấn đề này, chúng ta cần move thread ra khỏi instance `Worker` đang sở hữu `thread` để `join` có thể tiêu thụ thread. Một cách để làm điều này là áp dụng cùng cách tiếp cận như trong Listing 18-15. Nếu `Worker` chứa một `Option<thread::JoinHandle<()>>`, chúng ta có thể gọi method `take` trên `Option` để move giá trị ra khỏi variant `Some` và để lại variant `None` ở vị trí đó. Nói cách khác, một `Worker` đang chạy sẽ có variant `Some` trong `thread`, và khi muốn dọn dẹp một `Worker`, chúng ta sẽ thay `Some` bằng `None` để `Worker` không còn thread nào để chạy.

Tuy nhiên, thời điểm *duy nhất* điều này xảy ra là khi drop `Worker`. Đổi lại, chúng ta sẽ phải xử lý một `Option<thread::JoinHandle<()>>` ở bất kỳ đâu truy cập `worker.thread`. Rust theo phong cách idiomatic dùng `Option` khá nhiều, nhưng khi bạn thấy mình bọc thứ gì đó mà bạn biết sẽ luôn tồn tại vào trong `Option` như một cách xoay xở như thế này, thì nên tìm các cách tiếp cận thay thế để làm code gọn gàng hơn và ít lỗi hơn.

Trong trường hợp này, có một lựa chọn tốt hơn: method `Vec::drain`. Nó nhận một tham số range để chỉ định những phần tử nào cần loại bỏ khỏi vector và trả về một iterator của những phần tử đó. Truyền cú pháp range `..` sẽ loại bỏ *mọi* giá trị khỏi vector.

Vì vậy, chúng ta cần cập nhật phần triển khai `drop` của `ThreadPool` như sau:

Tên file: src/lib.rs

```rust
impl Drop for ThreadPool {
    fn drop(&mut self) {
        for worker in self.workers.drain(..) {
            println!("Shutting down worker {}", worker.id);

            worker.thread.join().unwrap();
        }
    }
}
```

Điều này giải quyết lỗi compiler và không đòi hỏi thay đổi nào khác trong code. Lưu ý rằng, vì drop có thể được gọi khi đang panic, unwrap cũng có thể panic và gây ra double panic (panic kép), khiến chương trình crash ngay lập tức và chấm dứt mọi hoạt động dọn dẹp đang diễn ra. Điều này chấp nhận được với một chương trình ví dụ, nhưng không được khuyến nghị cho code production.

### Báo hiệu cho các thread ngừng lắng nghe job

Với tất cả các thay đổi đã thực hiện, code của chúng ta compile mà không có cảnh báo nào. Tuy nhiên, tin xấu là code này vẫn chưa hoạt động theo cách chúng ta mong muốn. Mấu chốt nằm ở logic trong các closure được chạy bởi thread của các instance `Worker`: hiện tại, chúng ta gọi `join`, nhưng điều đó sẽ không tắt các thread, vì chúng `loop` mãi mãi để tìm job. Nếu cố drop `ThreadPool` với bản triển khai `drop` hiện tại, thread chính sẽ bị block mãi mãi, chờ thread đầu tiên hoàn tất.

Để khắc phục vấn đề này, chúng ta cần một thay đổi trong phần triển khai `drop` của `ThreadPool` và sau đó là một thay đổi trong vòng lặp của `Worker`.

Đầu tiên, chúng ta sẽ thay đổi phần triển khai `drop` của `ThreadPool` để drop tường minh `sender` trước khi chờ các thread hoàn tất. Listing 21-23 cho thấy các thay đổi với `ThreadPool` để drop tường minh `sender`. Khác với trường hợp thread, ở đây chúng ta *thực sự* cần dùng `Option` để có thể move `sender` ra khỏi `ThreadPool` bằng `Option::take`.

Tên file: src/lib.rs

```rust
pub struct ThreadPool {
    workers: Vec<Worker>,
    sender: Option<mpsc::Sender<Job>>,
}
// --snip--
impl ThreadPool {
    pub fn new(size: usize) -> ThreadPool {
        // --snip--

        ThreadPool {
            workers,
            sender: Some(sender),
        }
    }

    pub fn execute<F>(&self, f: F)
    where
        F: FnOnce() + Send + 'static,
    {
        let job = Box::new(f);

        self.sender.as_ref().unwrap().send(job).unwrap();
    }
}

impl Drop for ThreadPool {
    fn drop(&mut self) {
        drop(self.sender.take());

        for worker in self.workers.drain(..) {
            println!("Shutting down worker {}", worker.id);

            worker.thread.join().unwrap();
        }
    }
}
```

[Listing 21-23](#listing-21-23): Drop tường minh `sender` trước khi join các thread `Worker`

Drop `sender` sẽ đóng channel, cho biết sẽ không còn message nào được gửi nữa. Khi điều đó xảy ra, mọi lời gọi `recv` mà các instance `Worker` thực hiện trong vòng lặp vô hạn sẽ trả về lỗi. Trong Listing 21-24, chúng ta thay đổi vòng lặp của `Worker` để thoát vòng lặp một cách êm đẹp trong trường hợp đó, nghĩa là các thread sẽ hoàn tất khi phần triển khai `drop` của `ThreadPool` gọi `join` trên chúng.

Tên file: src/lib.rs

```rust
impl Worker {
    fn new(id: usize, receiver: Arc<Mutex<mpsc::Receiver<Job>>>) -> Worker {
        let thread = thread::spawn(move || {
            loop {
                let message = receiver.lock().unwrap().recv();

                match message {
                    Ok(job) => {
                        println!("Worker {id} got a job; executing.");

                        job();
                    }
                    Err(_) => {
                        println!("Worker {id} disconnected; shutting down.");
                        break;
                    }
                }
            }
        });

        Worker { id, thread }
    }
}
```

[Listing 21-24](#listing-21-24): Thoát tường minh khỏi vòng lặp khi `recv` trả về lỗi

Để thấy code này hoạt động, hãy sửa `main` để chỉ nhận hai request trước khi tắt êm server, như trong Listing 21-25.

Tên file: src/main.rs

```rust
fn main() {
    let listener = TcpListener::bind("127.0.0.1:7878").unwrap();
    let pool = ThreadPool::new(4);

    for stream in listener.incoming().take(2) {
        let stream = stream.unwrap();

        pool.execute(|| {
            handle_connection(stream);
        });
    }

    println!("Shutting down.");
}
```

[Listing 21-25](#listing-21-25): Tắt server sau khi phục vụ hai request bằng cách thoát khỏi vòng lặp

Bạn sẽ không muốn một web server thực tế tắt sau khi chỉ phục vụ hai request. Code này chỉ minh họa rằng việc tắt êm và dọn dẹp đang hoạt động đúng.

Method `take` được định nghĩa trong trait `Iterator` và giới hạn việc lặp ở tối đa hai phần tử đầu tiên. `ThreadPool` sẽ ra khỏi scope ở cuối `main`, và phần triển khai `drop` sẽ chạy.

Khởi động server bằng `cargo run` và gửi ba request. Request thứ ba sẽ bị lỗi, và trong terminal, bạn sẽ thấy output tương tự như sau:

```console
$ cargo run
   Compiling hello v0.1.0 (file:///projects/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.41s
     Running `target/debug/hello`
Worker 0 got a job; executing.
Shutting down.
Shutting down worker 0
Worker 3 got a job; executing.
Worker 1 disconnected; shutting down.
Worker 2 disconnected; shutting down.
Worker 3 disconnected; shutting down.
Worker 0 disconnected; shutting down.
Shutting down worker 1
Shutting down worker 2
Shutting down worker 3
```

Bạn có thể thấy thứ tự ID của `Worker` và các message được in ra khác đi. Chúng ta có thể thấy code này hoạt động thế nào qua các message: các instance `Worker` 0 và 3 nhận hai request đầu tiên. Server ngừng nhận kết nối sau kết nối thứ hai, và phần triển khai `Drop` trên `ThreadPool` bắt đầu thực thi trước cả khi `Worker 3` bắt đầu job của nó. Drop `sender` ngắt kết nối tất cả các instance `Worker` và báo cho chúng tắt. Mỗi instance `Worker` in ra một message khi chúng ngắt kết nối, rồi thread pool gọi `join` để chờ từng thread `Worker` hoàn tất.

Hãy chú ý một khía cạnh thú vị của lần thực thi cụ thể này: `ThreadPool` đã drop `sender`, và trước khi bất kỳ `Worker` nào nhận được lỗi, chúng ta đã cố join `Worker 0`. `Worker 0` lúc đó chưa nhận được lỗi từ `recv`, nên thread chính bị block, chờ `Worker 0` hoàn tất. Trong lúc đó, `Worker 3` nhận được một job và sau đó tất cả các thread đều nhận được lỗi. Khi `Worker 0` hoàn tất, thread chính chờ các instance `Worker` còn lại hoàn tất. Tại thời điểm đó, tất cả chúng đều đã thoát khỏi vòng lặp và dừng lại.

Chúc mừng! Giờ chúng ta đã hoàn thành dự án; chúng ta có một web server cơ bản dùng thread pool để phản hồi bất đồng bộ. Chúng ta có thể tắt êm server, dọn dẹp tất cả các thread trong pool.

Đây là toàn bộ code để tham khảo:

Tên file: src/main.rs

```rust
use hello::ThreadPool;
use std::{
    fs,
    io::{BufReader, prelude::*},
    net::{TcpListener, TcpStream},
    thread,
    time::Duration,
};

fn main() {
    let listener = TcpListener::bind("127.0.0.1:7878").unwrap();
    let pool = ThreadPool::new(4);

    for stream in listener.incoming().take(2) {
        let stream = stream.unwrap();

        pool.execute(|| {
            handle_connection(stream);
        });
    }

    println!("Shutting down.");
}

fn handle_connection(mut stream: TcpStream) {
    let buf_reader = BufReader::new(&stream);
    let request_line = buf_reader.lines().next().unwrap().unwrap();

    let (status_line, filename) = match &request_line[..] {
        "GET / HTTP/1.1" => ("HTTP/1.1 200 OK", "hello.html"),
        "GET /sleep HTTP/1.1" => {
            thread::sleep(Duration::from_secs(5));
            ("HTTP/1.1 200 OK", "hello.html")
        }
        _ => ("HTTP/1.1 404 NOT FOUND", "404.html"),
    };

    let contents = fs::read_to_string(filename).unwrap();
    let length = contents.len();

    let response =
        format!("{status_line}\r\nContent-Length: {length}\r\n\r\n{contents}");

    stream.write_all(response.as_bytes()).unwrap();
}
```

Tên file: src/lib.rs

```rust
use std::{
    sync::{Arc, Mutex, mpsc},
    thread,
};

pub struct ThreadPool {
    workers: Vec<Worker>,
    sender: Option<mpsc::Sender<Job>>,
}

type Job = Box<dyn FnOnce() + Send + 'static>;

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

        let (sender, receiver) = mpsc::channel();

        let receiver = Arc::new(Mutex::new(receiver));

        let mut workers = Vec::with_capacity(size);

        for id in 0..size {
            workers.push(Worker::new(id, Arc::clone(&receiver)));
        }

        ThreadPool {
            workers,
            sender: Some(sender),
        }
    }

    pub fn execute<F>(&self, f: F)
    where
        F: FnOnce() + Send + 'static,
    {
        let job = Box::new(f);

        self.sender.as_ref().unwrap().send(job).unwrap();
    }
}

impl Drop for ThreadPool {
    fn drop(&mut self) {
        drop(self.sender.take());

        for worker in &mut self.workers {
            println!("Shutting down worker {}", worker.id);

            if let Some(thread) = worker.thread.take() {
                thread.join().unwrap();
            }
        }
    }
}

struct Worker {
    id: usize,
    thread: Option<thread::JoinHandle<()>>,
}

impl Worker {
    fn new(id: usize, receiver: Arc<Mutex<mpsc::Receiver<Job>>>) -> Worker {
        let thread = thread::spawn(move || {
            loop {
                let message = receiver.lock().unwrap().recv();

                match message {
                    Ok(job) => {
                        println!("Worker {id} got a job; executing.");

                        job();
                    }
                    Err(_) => {
                        println!("Worker {id} disconnected; shutting down.");
                        break;
                    }
                }
            }
        });

        Worker {
            id,
            thread: Some(thread),
        }
    }
}
```

Chúng ta còn có thể làm nhiều hơn nữa! Nếu bạn muốn tiếp tục cải tiến dự án này, đây là một vài ý tưởng:

- Thêm tài liệu cho `ThreadPool` và các method public của nó.
- Thêm test cho chức năng của thư viện.
- Thay các lời gọi `unwrap` bằng cách xử lý lỗi vững chắc hơn.
- Dùng `ThreadPool` để thực hiện một tác vụ nào đó khác ngoài việc phục vụ web request.
- Tìm một crate thread pool trên [crates.io](https://crates.io/) và triển khai một web server tương tự bằng crate đó. Sau đó, so sánh API và độ vững chắc của nó với thread pool mà chúng ta đã triển khai.

## Tổng kết

Làm tốt lắm! Bạn đã đi đến cuối cuốn sách! Chúng tôi muốn cảm ơn bạn đã tham gia cùng chúng tôi trong chuyến tham quan Rust này. Giờ bạn đã sẵn sàng để triển khai các dự án Rust của riêng mình và giúp đỡ các dự án của người khác. Hãy nhớ rằng có một cộng đồng Rustacean thân thiện, những người rất sẵn lòng giúp bạn vượt qua mọi thử thách bạn gặp phải trên hành trình Rust của mình.
