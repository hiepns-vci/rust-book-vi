<!-- source: https://doc.rust-lang.org/stable/book/ch17-06-futures-tasks-threads.html -->

## Kết hợp tất cả lại: Future, Task và Thread

Như chúng ta đã thấy ở [Chương 16](ch16-00-concurrency.md), thread cung cấp một cách
tiếp cận cho lập trình đồng thời (concurrency). Trong chương này chúng ta đã thấy một
cách tiếp cận khác: dùng async với future và stream. Nếu bạn đang thắc mắc khi nào nên
chọn phương pháp này thay vì phương pháp kia, câu trả lời là: còn tùy! Và trong nhiều
trường hợp, lựa chọn không phải là thread *hoặc* async mà là thread *và* async.

Nhiều hệ điều hành đã cung cấp các mô hình concurrency dựa trên thread trong nhiều
thập kỷ nay, và vì vậy nhiều ngôn ngữ lập trình hỗ trợ chúng. Tuy nhiên, các mô hình
này cũng có những đánh đổi riêng. Trên nhiều hệ điều hành, chúng dùng khá nhiều bộ nhớ
cho mỗi thread. Thread cũng chỉ là một lựa chọn khi hệ điều hành và phần cứng của bạn
hỗ trợ chúng. Không giống các máy tính để bàn và thiết bị di động phổ biến, một số hệ
thống nhúng hoàn toàn không có hệ điều hành, nên chúng cũng không có thread.

Mô hình async cung cấp một tập đánh đổi khác—và rốt cuộc là bổ sung cho nhau. Trong mô
hình async, các thao tác đồng thời không cần thread riêng của chúng. Thay vào đó, chúng
có thể chạy trên task, như khi chúng ta dùng `trpl::spawn_task` để khởi động công việc
từ một hàm đồng bộ trong phần về stream. Một task tương tự một thread, nhưng thay vì
được quản lý bởi hệ điều hành, nó được quản lý bởi code ở cấp thư viện: runtime.

Có lý do khiến các API để spawn thread và spawn task giống nhau đến vậy. Thread đóng
vai trò như một ranh giới cho các tập thao tác đồng bộ; concurrency có thể xảy ra
*giữa* các thread. Task đóng vai trò như một ranh giới cho các tập thao tác *bất đồng
bộ*; concurrency có thể xảy ra cả *giữa* lẫn *bên trong* các task, vì một task có thể
chuyển đổi giữa các future trong phần thân của nó. Cuối cùng, future là đơn vị
concurrency chi tiết nhất của Rust, và mỗi future có thể đại diện cho một cây gồm các
future khác. Runtime—cụ thể là executor của nó—quản lý các task, và task quản lý các
future. Về mặt đó, task tương tự như các thread nhẹ do runtime quản lý, với những khả
năng bổ sung đến từ việc được quản lý bởi runtime thay vì bởi hệ điều hành.

Điều này không có nghĩa là async task luôn tốt hơn thread (hoặc ngược lại).
Concurrency với thread theo một số khía cạnh là một mô hình lập trình đơn giản hơn so
với concurrency với `async`. Đó có thể là điểm mạnh hoặc điểm yếu. Thread phần nào
mang tính “bắn rồi quên” (fire and forget); chúng không có thứ gì tương đương gốc với
future, nên chúng chỉ đơn giản chạy cho đến khi hoàn tất mà không bị ngắt quãng, ngoại
trừ bởi chính hệ điều hành.

Và hóa ra thread và task thường làm việc rất tốt cùng nhau, vì task có thể (ít nhất là
trong một số runtime) được di chuyển qua lại giữa các thread. Thực tế, ở bên dưới,
runtime mà chúng ta đang dùng—bao gồm cả các hàm `spawn_blocking` và `spawn_task`—mặc
định là đa luồng (multithreaded)! Nhiều runtime dùng một cách tiếp cận gọi là *work
stealing* để di chuyển task giữa các thread một cách trong suốt, dựa trên mức độ các
thread đang được sử dụng, nhằm cải thiện hiệu năng tổng thể của hệ thống. Cách tiếp
cận đó thực sự cần cả thread *và* task, và do đó cần cả future.

Khi cân nhắc nên dùng phương pháp nào vào lúc nào, hãy xem xét các quy tắc kinh nghiệm
sau:

- Nếu công việc *rất dễ song song hóa* (tức là CPU-bound), chẳng hạn như xử lý một
  lượng lớn dữ liệu mà mỗi phần có thể được xử lý riêng biệt, thread là lựa chọn tốt
  hơn.
- Nếu công việc *rất đồng thời* (tức là I/O-bound), chẳng hạn như xử lý message từ
  nhiều nguồn khác nhau có thể đến theo các khoảng thời gian hoặc tốc độ khác nhau,
  async là lựa chọn tốt hơn.

Và nếu bạn cần cả song song (parallelism) lẫn đồng thời (concurrency), bạn không cần
phải chọn giữa thread và async. Bạn có thể tự do dùng chúng cùng nhau, để mỗi thứ đảm
nhận vai trò mà nó làm tốt nhất. Ví dụ, Listing 17-25 cho thấy một ví dụ khá phổ biến
về kiểu kết hợp này trong code Rust thực tế.

Tên file: src/main.rs

```rust
use std::{thread, time::Duration};

fn main() {
    let (tx, mut rx) = trpl::channel();

    thread::spawn(move || {
        for i in 1..11 {
            tx.send(i).unwrap();
            thread::sleep(Duration::from_secs(1));
        }
    });

    trpl::block_on(async {
        while let Some(message) = rx.recv().await {
            println!("{message}");
        }
    });
}
```

[Listing 17-25](#listing-17-25): Gửi message bằng code blocking trong một thread và await các message trong một async block

Chúng ta bắt đầu bằng việc tạo một async channel, rồi spawn một thread lấy ownership
của phía gửi (sender) của channel bằng từ khóa `move`. Bên trong thread, chúng ta gửi
các số từ 1 đến 10, ngủ một giây giữa mỗi lần gửi. Cuối cùng, chúng ta chạy một future
được tạo bằng một async block truyền vào `trpl::block_on`, giống như chúng ta đã làm
xuyên suốt chương này. Trong future đó, chúng ta await các message đó, giống như trong
các ví dụ message-passing khác mà chúng ta đã thấy.

Để quay lại tình huống mà chúng ta đã mở đầu chương, hãy tưởng tượng việc chạy một
tập các task mã hóa video bằng một thread chuyên dụng (vì mã hóa video là
compute-bound) nhưng thông báo cho UI rằng các thao tác đó đã hoàn tất bằng một async
channel. Có vô số ví dụ về những kiểu kết hợp như thế này trong các trường hợp sử dụng
thực tế.

## Tóm tắt

Đây chưa phải là lần cuối bạn thấy concurrency trong cuốn sách này. Dự án ở
[Chương 21](ch21-00-final-project-a-web-server.md) sẽ áp dụng các khái niệm này trong
một tình huống thực tế hơn so với các ví dụ đơn giản được thảo luận ở đây, và so sánh
việc giải quyết vấn đề bằng thread với bằng task và future một cách trực tiếp hơn.

Dù bạn chọn cách tiếp cận nào trong số này, Rust đều cung cấp cho bạn những công cụ
cần thiết để viết code đồng thời an toàn và nhanh—dù là cho một web server có
throughput cao hay một hệ điều hành nhúng.

Tiếp theo, chúng ta sẽ nói về các cách idiomatic để mô hình hóa vấn đề và cấu trúc
giải pháp khi các chương trình Rust của bạn trở nên lớn hơn. Ngoài ra, chúng ta sẽ
thảo luận cách các idiom của Rust liên quan thế nào tới những idiom mà bạn có thể đã
quen thuộc từ lập trình hướng đối tượng.
