<!-- source: https://doc.rust-lang.org/stable/book/appendix-05-editions.html -->

## Phụ lục E: Edition

Ở Chương 1, bạn đã thấy `cargo new` thêm một chút metadata về edition vào file *Cargo.toml* của bạn. Phụ lục này nói về ý nghĩa của điều đó!

Ngôn ngữ và compiler Rust có chu kỳ phát hành sáu tuần, nghĩa là người dùng liên tục nhận được các tính năng mới. Các ngôn ngữ lập trình khác phát hành những thay đổi lớn hơn nhưng ít thường xuyên hơn; Rust phát hành những bản cập nhật nhỏ hơn nhưng thường xuyên hơn. Sau một thời gian, tất cả những thay đổi nhỏ này cộng dồn lại. Nhưng từ bản phát hành này sang bản phát hành khác, có thể khó mà nhìn lại và nói rằng, “Chà, giữa Rust 1.10 và Rust 1.31, Rust đã thay đổi rất nhiều!”

Cứ khoảng ba năm một lần, nhóm Rust lại cho ra một Rust *edition* mới. Mỗi edition gom các tính năng đã được đưa vào thành một gói rõ ràng, với tài liệu và công cụ được cập nhật đầy đủ. Các edition mới được phát hành như một phần của quy trình phát hành sáu tuần thông thường.

Edition phục vụ những mục đích khác nhau cho những người khác nhau:

- Với người dùng Rust thường xuyên, một edition mới gom các thay đổi tăng dần thành một gói dễ hiểu.
- Với những người chưa dùng, một edition mới báo hiệu rằng một số tiến bộ lớn đã được đưa vào, điều có thể khiến Rust đáng để xem xét lại.
- Với những người phát triển Rust, một edition mới đóng vai trò là điểm tập hợp cho toàn bộ dự án.

Tại thời điểm viết sách, có bốn Rust edition: Rust 2015, Rust 2018, Rust 2021 và Rust 2024. Cuốn sách này được viết theo phong cách (idiom) của Rust edition 2024.

Key `edition` trong *Cargo.toml* cho biết compiler nên dùng edition nào cho code của bạn. Nếu key này không tồn tại, Rust dùng `2015` làm giá trị edition vì lý do tương thích ngược.

Mỗi dự án có thể chọn dùng một edition khác với edition mặc định 2015. Các edition có thể chứa những thay đổi không tương thích, chẳng hạn như thêm một từ khóa mới xung đột với định danh trong code. Tuy nhiên, trừ khi bạn chọn áp dụng những thay đổi đó, code của bạn sẽ tiếp tục compile được ngay cả khi bạn nâng cấp phiên bản compiler Rust đang dùng.

Mọi phiên bản compiler Rust đều hỗ trợ bất kỳ edition nào đã tồn tại trước khi compiler đó được phát hành, và chúng có thể liên kết các crate thuộc bất kỳ edition được hỗ trợ nào với nhau. Thay đổi về edition chỉ ảnh hưởng đến cách compiler phân tích (parse) code ban đầu. Vì vậy, nếu bạn đang dùng Rust 2015 và một trong các dependency của bạn dùng Rust 2018, dự án của bạn vẫn sẽ compile và có thể dùng dependency đó. Tình huống ngược lại, khi dự án của bạn dùng Rust 2018 và một dependency dùng Rust 2015, cũng hoạt động bình thường.

Nói rõ hơn: hầu hết các tính năng sẽ có sẵn trên mọi edition. Lập trình viên dùng bất kỳ Rust edition nào cũng sẽ tiếp tục thấy những cải tiến khi các bản phát hành ổn định mới ra đời. Tuy nhiên, trong một số trường hợp, chủ yếu là khi có từ khóa mới được thêm vào, một số tính năng mới có thể chỉ có sẵn ở các edition sau. Bạn sẽ cần chuyển edition nếu muốn tận dụng những tính năng như vậy.

Để biết thêm chi tiết, hãy xem [*The Rust Edition Guide*](https://doc.rust-lang.org/stable/edition-guide). Đây là một cuốn sách hoàn chỉnh liệt kê những khác biệt giữa các edition và giải thích cách tự động nâng cấp code của bạn lên edition mới thông qua `cargo fix`.
