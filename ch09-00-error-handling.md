<!-- source: https://doc.rust-lang.org/stable/book/ch09-00-error-handling.html -->

# Xử lý lỗi

Lỗi là chuyện không thể tránh khỏi trong phần mềm, vì vậy Rust có một số tính năng để xử lý những tình huống khi có điều gì đó không ổn. Trong nhiều trường hợp, Rust yêu cầu bạn thừa nhận khả năng xảy ra lỗi và thực hiện một hành động nào đó trước khi code của bạn được biên dịch. Yêu cầu này khiến chương trình của bạn vững chắc hơn bằng cách đảm bảo rằng bạn sẽ phát hiện ra lỗi và xử lý chúng một cách thích hợp trước khi triển khai code lên môi trường production!

Rust chia lỗi thành hai nhóm chính: lỗi có thể khôi phục (recoverable) và lỗi không thể khôi phục (unrecoverable). Với một *lỗi có thể khôi phục*, chẳng hạn như lỗi *không tìm thấy file*, nhiều khả năng chúng ta chỉ muốn báo vấn đề cho người dùng và thử lại thao tác. *Lỗi không thể khôi phục* luôn là triệu chứng của bug, chẳng hạn như cố truy cập một vị trí vượt quá cuối một array, và vì vậy chúng ta muốn dừng chương trình ngay lập tức.

Hầu hết các ngôn ngữ không phân biệt hai loại lỗi này và xử lý cả hai theo cùng một cách, bằng các cơ chế như exception. Rust không có exception. Thay vào đó, nó có type `Result<T, E>` cho các lỗi có thể khôi phục và macro `panic!` dừng việc thực thi khi chương trình gặp một lỗi không thể khôi phục. Chương này trình bày việc gọi `panic!` trước, sau đó nói về việc trả về các giá trị `Result<T, E>`. Ngoài ra, chúng ta sẽ tìm hiểu những điều cần cân nhắc khi quyết định nên cố gắng khôi phục từ một lỗi hay dừng việc thực thi.
