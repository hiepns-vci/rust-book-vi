<!-- source: https://doc.rust-lang.org/stable/book/ch14-00-more-about-cargo.html -->

# Tìm hiểu thêm về Cargo và Crates.io

Cho đến giờ, chúng ta mới chỉ dùng những tính năng cơ bản nhất của Cargo để build, chạy và test code, nhưng nó còn làm được nhiều hơn thế. Trong chương này, chúng ta sẽ thảo luận một số tính năng khác, nâng cao hơn của nó để chỉ cho bạn cách làm những việc sau:

- Tùy chỉnh quá trình build thông qua release profile.
- Publish thư viện lên [crates.io](https://crates.io/).
- Tổ chức các dự án lớn bằng workspace.
- Cài đặt binary từ [crates.io](https://crates.io/).
- Mở rộng Cargo bằng các lệnh tùy chỉnh.

Cargo còn có thể làm nhiều hơn những chức năng mà chúng ta đề cập trong chương này, vì vậy để có lời giải thích đầy đủ về tất cả tính năng của nó, hãy xem [tài liệu của Cargo](https://doc.rust-lang.org/cargo/).
