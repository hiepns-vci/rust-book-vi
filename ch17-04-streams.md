<!-- source: https://doc.rust-lang.org/stable/book/ch17-04-streams.html -->

## Stream: Các Future theo trình tự

Hãy nhớ lại cách chúng ta đã dùng receiver cho async channel ở phần trước của chương này trong phần [“Message Passing”](ch17-02-concurrency-with-async.md#message-passing). Method async `recv` tạo ra một chuỗi các phần tử theo thời gian. Đây là một trường hợp của một pattern tổng quát hơn nhiều được gọi là *stream*. Nhiều khái niệm được biểu diễn một cách tự nhiên dưới dạng stream: các phần tử dần có sẵn trong một hàng đợi, các khối dữ liệu được lấy dần dần từ hệ thống file khi toàn bộ tập dữ liệu quá lớn so với bộ nhớ của máy tính, hoặc dữ liệu đến qua mạng theo thời gian. Vì stream là future, chúng ta có thể dùng chúng với bất kỳ loại future nào khác và kết hợp chúng theo những cách thú vị. Ví dụ, chúng ta có thể gom các sự kiện thành lô để tránh kích hoạt quá nhiều lời gọi mạng, đặt timeout cho chuỗi các thao tác chạy lâu, hoặc điều tiết (throttle) các sự kiện giao diện người dùng để tránh làm những việc không cần thiết.

Chúng ta đã thấy một chuỗi phần tử ở Chương 13, khi xem xét trait Iterator trong phần [“Trait Iterator và method `next`”](ch13-02-iterators.md#the-iterator-trait-and-the-next-method), nhưng có hai khác biệt giữa iterator và receiver của async channel. Khác biệt thứ nhất là thời gian: iterator là đồng bộ, trong khi receiver của channel là bất đồng bộ. Khác biệt thứ hai là API. Khi làm việc trực tiếp với `Iterator`, chúng ta gọi method đồng bộ `next` của nó. Riêng với stream `trpl::Receiver`, thay vào đó chúng ta đã gọi một method bất đồng bộ `recv`. Ngoài ra, các API này cho cảm giác rất giống nhau, và sự giống nhau đó không phải là ngẫu nhiên. Một stream giống như một dạng iteration bất đồng bộ. Tuy nhiên, trong khi `trpl::Receiver` chuyên chờ để nhận thông điệp, API stream đa dụng thì rộng hơn nhiều: nó cung cấp phần tử tiếp theo theo cách mà `Iterator` làm, nhưng một cách bất đồng bộ.

Sự giống nhau giữa iterator và stream trong Rust có nghĩa là chúng ta thực sự có thể tạo một stream từ bất kỳ iterator nào. Giống như với iterator, chúng ta có thể làm việc với một stream bằng cách gọi method `next` của nó rồi await output, như trong Listing 17-21, code này sẽ chưa compile được.

Tên file: src/main.rs

```rust
        let values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
        let iter = values.iter().map(|n| n * 2);
        let mut stream = trpl::stream_from_iter(iter);

        while let Some(value) = stream.next().await {
            println!("The value was: {value}");
        }
```

[Listing 17-21](#listing-17-21): Tạo một stream từ một iterator và in ra các giá trị của nó

Chúng ta bắt đầu với một mảng số, chuyển nó thành một iterator rồi gọi `map` trên đó để nhân đôi tất cả các giá trị. Sau đó chúng ta chuyển iterator thành một stream bằng hàm `trpl::stream_from_iter`. Tiếp theo, chúng ta lặp qua các phần tử trong stream khi chúng đến bằng vòng lặp `while let`.

Đáng tiếc là khi thử chạy code, nó không compile được mà thay vào đó báo rằng không có method `next` nào khả dụng:

```text
error[E0599]: no method named `next` found for struct `tokio_stream::iter::Iter` in the current scope
  --> src/main.rs:10:40
   |
10 |         while let Some(value) = stream.next().await {
   |                                        ^^^^
   |
   = help: items from traits can only be used if the trait is in scope
help: the following traits which provide `next` are implemented but not in scope; perhaps you want to import one of them
   |
1  + use crate::trpl::StreamExt;
   |
1  + use futures_util::stream::stream::StreamExt;
   |
1  + use std::iter::Iterator;
   |
1  + use std::str::pattern::Searcher;
   |
help: there is a method `try_next` with a similar name
   |
10 |         while let Some(value) = stream.try_next().await {
   |                                        ~~~~~~~~
```

Như output này giải thích, lý do của lỗi compiler là chúng ta cần có trait phù hợp trong scope để có thể dùng method `next`. Dựa trên những gì đã thảo luận cho đến giờ, bạn có thể kỳ vọng một cách hợp lý rằng trait đó là `Stream`, nhưng thực ra nó là `StreamExt`. Là viết tắt của *extension* (mở rộng), `Ext` là một pattern phổ biến trong cộng đồng Rust để mở rộng một trait bằng một trait khác.

Trait `Stream` định nghĩa một interface cấp thấp, về cơ bản kết hợp các trait `Iterator` và `Future`. `StreamExt` cung cấp một tập API cấp cao hơn bên trên `Stream`, bao gồm method `next` cũng như các method tiện ích khác tương tự như những method mà trait `Iterator` cung cấp. `Stream` và `StreamExt` chưa phải là một phần của thư viện chuẩn của Rust, nhưng hầu hết các crate trong hệ sinh thái đều dùng các định nghĩa tương tự.

Cách sửa lỗi compiler là thêm một câu lệnh `use` cho `trpl::StreamExt`, như trong Listing 17-22.

Tên file: src/main.rs

```rust
use trpl::StreamExt;

fn main() {
    trpl::block_on(async {
        let values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
        // --snip--
```

[Listing 17-22](#listing-17-22): Dùng thành công một iterator làm nền tảng cho một stream

Khi ghép tất cả các mảnh đó lại với nhau, code này hoạt động theo cách chúng ta muốn! Hơn nữa, giờ khi đã có `StreamExt` trong scope, chúng ta có thể dùng tất cả các method tiện ích của nó, giống như với iterator.
