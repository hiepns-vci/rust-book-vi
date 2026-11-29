<!-- source: https://doc.rust-lang.org/stable/book/ch16-00-concurrency.html -->

# Concurrency không sợ hãi (Fearless Concurrency)

Xử lý lập trình đồng thời một cách an toàn và hiệu quả là một trong những mục
tiêu lớn khác của Rust. *Lập trình đồng thời* (concurrent programming), trong
đó các phần khác nhau của chương trình thực thi độc lập với nhau, và *lập trình
song song* (parallel programming), trong đó các phần khác nhau của chương trình
thực thi cùng một lúc, đang ngày càng trở nên quan trọng khi ngày càng nhiều
máy tính tận dụng nhiều bộ xử lý của chúng. Trong lịch sử, lập trình trong
những bối cảnh này luôn khó khăn và dễ mắc lỗi. Rust hy vọng sẽ thay đổi điều
đó.

Ban đầu, đội ngũ Rust nghĩ rằng việc đảm bảo an toàn bộ nhớ và ngăn chặn các
vấn đề concurrency là hai thách thức riêng biệt cần được giải quyết bằng các
phương pháp khác nhau. Theo thời gian, đội ngũ phát hiện ra rằng hệ thống
ownership và hệ thống type là một bộ công cụ mạnh mẽ giúp quản lý cả an toàn bộ
nhớ *lẫn* các vấn đề concurrency! Bằng cách tận dụng ownership và kiểm tra
type, nhiều lỗi concurrency trong Rust là lỗi compile time thay vì lỗi runtime.
Vì vậy, thay vì bắt bạn mất nhiều thời gian cố tái hiện chính xác hoàn cảnh xảy
ra một lỗi concurrency lúc runtime, code sai sẽ từ chối compile và đưa ra một
lỗi giải thích vấn đề. Nhờ đó, bạn có thể sửa code ngay trong lúc đang viết thay
vì có thể là sau khi nó đã được đưa lên production. Chúng tôi đặt biệt danh cho
khía cạnh này của Rust là *fearless concurrency* (concurrency không sợ hãi).
Fearless concurrency cho phép bạn viết code không có những lỗi tinh vi và dễ
refactor mà không gây ra lỗi mới.

Lưu ý: Để cho đơn giản, chúng ta sẽ gọi nhiều vấn đề là *concurrent* (đồng
thời) thay vì nói chính xác hơn là *concurrent và/hoặc parallel* (đồng thời
và/hoặc song song). Trong chương này, mỗi khi chúng tôi dùng *concurrent*, bạn
hãy ngầm thay thế bằng *concurrent và/hoặc parallel*. Ở chương tiếp theo, nơi sự
phân biệt quan trọng hơn, chúng tôi sẽ nói cụ thể hơn.

Nhiều ngôn ngữ khá giáo điều về các giải pháp mà chúng đưa ra để xử lý các vấn
đề đồng thời. Ví dụ, Erlang có chức năng thanh lịch cho concurrency kiểu truyền
thông điệp (message-passing) nhưng chỉ có những cách khó hiểu để chia sẻ trạng
thái giữa các thread. Chỉ hỗ trợ một tập con các giải pháp khả dĩ là một chiến
lược hợp lý đối với các ngôn ngữ cấp cao, vì một ngôn ngữ cấp cao hứa hẹn lợi
ích từ việc từ bỏ một phần quyền kiểm soát để đổi lấy các abstraction. Tuy
nhiên, các ngôn ngữ cấp thấp được kỳ vọng sẽ cung cấp giải pháp có hiệu năng tốt
nhất trong bất kỳ tình huống nào và có ít abstraction hơn bên trên phần cứng. Vì
vậy, Rust cung cấp nhiều công cụ đa dạng để mô hình hóa vấn đề theo bất kỳ cách
nào phù hợp với tình huống và yêu cầu của bạn.

Dưới đây là các chủ đề chúng ta sẽ đề cập trong chương này:

- Cách tạo thread để chạy nhiều đoạn code cùng một lúc
- Concurrency kiểu *message-passing* (truyền thông điệp), trong đó các channel
  gửi thông điệp giữa các thread
- Concurrency kiểu *shared-state* (chia sẻ trạng thái), trong đó nhiều thread
  cùng có quyền truy cập vào một phần dữ liệu nào đó
- Các trait `Sync` và `Send`, giúp mở rộng các đảm bảo về concurrency của Rust
  cho cả các type do người dùng định nghĩa lẫn các type do thư viện chuẩn cung
  cấp
