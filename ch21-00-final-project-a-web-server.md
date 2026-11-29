<!-- source: https://doc.rust-lang.org/stable/book/ch21-00-final-project-a-web-server.html -->

# Dự án cuối: Xây dựng một web server đa luồng (multithreaded)

Đó là một hành trình dài, nhưng chúng ta đã đến phần cuối của cuốn sách. Trong
chương này, chúng ta sẽ cùng nhau xây dựng thêm một dự án nữa để minh họa một số
khái niệm đã đề cập trong những chương cuối, cũng như ôn lại một số bài học trước
đó.

Với dự án cuối cùng, chúng ta sẽ tạo một web server nói “Hello!” và trông giống
như Hình 21-1 trên trình duyệt web.

Đây là kế hoạch của chúng ta để xây dựng web server:

1. Tìm hiểu một chút về TCP và HTTP.
2. Lắng nghe các kết nối TCP trên một socket.
3. Parse một số lượng nhỏ HTTP request.
4. Tạo một HTTP response đúng chuẩn.
5. Cải thiện throughput (thông lượng) của server bằng một thread pool.

![Ảnh chụp màn hình trình duyệt web truy cập địa chỉ 127.0.0.1:8080, hiển thị một trang web với nội dung văn bản “Hello! Hi from Rust”](https://doc.rust-lang.org/stable/book/img/trpl21-01.png)

Hình 21-1: Dự án chung cuối cùng của chúng ta

Trước khi bắt đầu, chúng tôi cần nhắc đến hai chi tiết. Thứ nhất, phương pháp mà
chúng ta sẽ dùng không phải là cách tốt nhất để xây dựng web server bằng Rust.
Các thành viên trong cộng đồng đã publish nhiều crate sẵn sàng cho production có
trên [crates.io](https://crates.io/), cung cấp các implementation web server và
thread pool hoàn chỉnh hơn những gì chúng ta sẽ xây dựng. Tuy nhiên, mục đích của
chúng ta trong chương này là giúp bạn học, chứ không phải đi theo con đường dễ
dàng. Vì Rust là một ngôn ngữ lập trình hệ thống, chúng ta có thể chọn mức độ
trừu tượng mà mình muốn làm việc và có thể đi xuống mức thấp hơn những gì khả thi
hoặc thực tế trong các ngôn ngữ khác.

Thứ hai, chúng ta sẽ không dùng async và await ở đây. Bản thân việc xây dựng một
thread pool đã là một thử thách đủ lớn, chưa kể đến việc xây dựng một async
runtime! Tuy nhiên, chúng tôi sẽ lưu ý cách async và await có thể áp dụng cho một
số vấn đề tương tự mà chúng ta sẽ thấy trong chương này. Rốt cuộc, như chúng ta
đã lưu ý ở Chương 17, nhiều async runtime dùng thread pool để quản lý công việc
của chúng.

Vì vậy, chúng ta sẽ tự viết thủ công HTTP server cơ bản và thread pool để bạn có
thể học được các ý tưởng và kỹ thuật chung đằng sau những crate mà bạn có thể sẽ
dùng trong tương lai.
