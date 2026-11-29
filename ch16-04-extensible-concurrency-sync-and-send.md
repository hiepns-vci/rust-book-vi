<!-- source: https://doc.rust-lang.org/stable/book/ch16-04-extensible-concurrency-sync-and-send.html -->

## Concurrency mở rộng được với `Send` và `Sync`

Thú vị là hầu như mọi tính năng concurrency mà chúng ta đã nói đến cho tới giờ trong chương này đều là một phần của thư viện chuẩn, không phải của ngôn ngữ. Các lựa chọn để xử lý concurrency của bạn không bị giới hạn trong ngôn ngữ hay thư viện chuẩn; bạn có thể tự viết các tính năng concurrency của riêng mình hoặc dùng những tính năng do người khác viết.

Tuy nhiên, trong số các khái niệm concurrency then chốt được tích hợp sẵn trong ngôn ngữ thay vì trong thư viện chuẩn có các trait `Send` và `Sync` thuộc `std::marker`.

### Chuyển ownership giữa các thread

Marker trait `Send` cho biết rằng ownership của các giá trị thuộc type implement `Send` có thể được chuyển giữa các thread. Hầu như mọi type trong Rust đều implement `Send`, nhưng có một số ngoại lệ, bao gồm `Rc<T>`: type này không thể implement `Send` vì nếu bạn clone một giá trị `Rc<T>` rồi thử chuyển ownership của bản clone sang một thread khác, cả hai thread có thể cùng lúc cập nhật bộ đếm tham chiếu. Vì lý do này, `Rc<T>` được implement để dùng trong các tình huống đơn thread, nơi bạn không muốn trả cái giá về hiệu năng của sự an toàn với thread.

Do đó, hệ thống type và trait bound của Rust đảm bảo rằng bạn không bao giờ có thể vô tình gửi một giá trị `Rc<T>` qua các thread một cách không an toàn. Khi chúng ta thử làm điều này ở Listing 16-14, chúng ta đã nhận lỗi `` the trait `Send` is not implemented for `Rc<Mutex<i32>>` ``. Khi chuyển sang `Arc<T>`, type có implement `Send`, code đã compile được.

Bất kỳ type nào được cấu thành hoàn toàn từ các type `Send` cũng sẽ tự động được đánh dấu là `Send`. Hầu như tất cả các type nguyên thủy đều là `Send`, ngoại trừ raw pointer, thứ mà chúng ta sẽ thảo luận ở Chương 20.

### Truy cập từ nhiều thread

Marker trait `Sync` cho biết rằng type implement `Sync` có thể được tham chiếu từ nhiều thread một cách an toàn. Nói cách khác, một type `T` bất kỳ implement `Sync` nếu `&T` (một immutable reference tới `T`) implement `Send`, nghĩa là reference đó có thể được gửi an toàn sang một thread khác. Tương tự như `Send`, các type nguyên thủy đều implement `Sync`, và các type được cấu thành hoàn toàn từ những type implement `Sync` cũng implement `Sync`.

Smart pointer `Rc<T>` cũng không implement `Sync` vì cùng những lý do khiến nó không implement `Send`. Type `RefCell<T>` (mà chúng ta đã nói ở Chương 15) và họ các type `Cell<T>` liên quan không implement `Sync`. Phần implementation của việc kiểm tra borrow mà `RefCell<T>` thực hiện ở runtime không an toàn với thread. Smart pointer `Mutex<T>` implement `Sync` và có thể được dùng để chia sẻ quyền truy cập với nhiều thread, như bạn đã thấy ở phần [“Truy cập dùng chung vào `Mutex<T>`”](ch16-03-shared-state.md#shared-access-to-mutext).

### Tự implement `Send` và `Sync` là unsafe

Vì các type được cấu thành hoàn toàn từ những type khác có implement các trait `Send` và `Sync` cũng tự động implement `Send` và `Sync`, chúng ta không cần phải tự implement các trait đó. Là marker trait, chúng thậm chí không có method nào để implement. Chúng chỉ hữu ích cho việc áp đặt các bất biến (invariant) liên quan đến concurrency.

Việc tự implement các trait này đòi hỏi phải viết code Rust unsafe. Chúng ta sẽ nói về việc dùng code Rust unsafe ở Chương 20; còn hiện tại, thông tin quan trọng là việc xây dựng các type concurrent mới không được cấu thành từ các phần `Send` và `Sync` đòi hỏi phải suy nghĩ cẩn thận để giữ vững các đảm bảo an toàn. [“The Rustonomicon”](https://doc.rust-lang.org/stable/nomicon/index.html) có thêm thông tin về những đảm bảo này và cách giữ vững chúng.

## Tóm tắt

Đây chưa phải là lần cuối bạn gặp concurrency trong cuốn sách này: chương tiếp theo tập trung vào lập trình async, và dự án ở Chương 21 sẽ dùng các khái niệm trong chương này trong một tình huống thực tế hơn so với những ví dụ nhỏ được thảo luận ở đây.

Như đã đề cập trước đó, vì rất ít phần trong cách Rust xử lý concurrency thuộc về ngôn ngữ, nhiều giải pháp concurrency được implement dưới dạng crate. Những crate này phát triển nhanh hơn thư viện chuẩn, vì vậy hãy nhớ tìm kiếm trực tuyến các crate hiện hành, tiên tiến nhất để dùng trong các tình huống đa thread.

Thư viện chuẩn của Rust cung cấp channel cho message passing và các type smart pointer, chẳng hạn `Mutex<T>` và `Arc<T>`, an toàn để dùng trong các ngữ cảnh concurrent. Hệ thống type và borrow checker đảm bảo rằng code dùng các giải pháp này sẽ không gặp data race hay reference không hợp lệ. Một khi code của bạn đã compile được, bạn có thể yên tâm rằng nó sẽ chạy vui vẻ trên nhiều thread mà không gặp những loại bug khó truy vết thường thấy trong các ngôn ngữ khác. Lập trình concurrent không còn là một khái niệm đáng sợ nữa: Hãy tiến lên và làm cho chương trình của bạn concurrent, một cách không sợ hãi!
