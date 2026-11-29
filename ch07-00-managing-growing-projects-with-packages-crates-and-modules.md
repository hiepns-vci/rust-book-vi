<!-- source: https://doc.rust-lang.org/stable/book/ch07-00-managing-growing-projects-with-packages-crates-and-modules.html -->

# Package, Crate và Module

Khi bạn viết các chương trình lớn, việc tổ chức code sẽ ngày càng trở nên
quan trọng. Bằng cách nhóm các chức năng liên quan và tách code có các tính năng
riêng biệt, bạn sẽ làm rõ nơi tìm code implement một tính năng cụ thể
và nơi cần tới để thay đổi cách một tính năng hoạt động.

Các chương trình chúng ta viết cho tới giờ đều nằm trong một module trong một file. Khi một
dự án lớn dần, bạn nên tổ chức code bằng cách chia nó thành nhiều module
rồi nhiều file. Một package có thể chứa nhiều binary crate và
tùy chọn thêm một library crate. Khi một package lớn dần, bạn có thể tách các phần ra thành
các crate riêng biệt để trở thành dependency bên ngoài. Chương này đề cập tất cả
những kỹ thuật đó. Với những dự án rất lớn gồm một tập các package có liên quan
cùng phát triển với nhau, Cargo cung cấp workspace, mà chúng ta sẽ đề cập trong
[“Cargo Workspace”](ch14-03-cargo-workspaces.md) ở Chương 14.

Chúng ta cũng sẽ thảo luận về việc đóng gói (encapsulate) chi tiết implementation, điều cho phép bạn tái sử dụng
code ở mức cao hơn: Một khi bạn đã implement một thao tác, code khác có thể
gọi code của bạn thông qua interface public của nó mà không cần biết
implementation hoạt động thế nào. Cách bạn viết code xác định phần nào là public để
code khác sử dụng và phần nào là chi tiết implementation private mà bạn
giữ quyền thay đổi. Đây là một cách khác để giới hạn lượng chi tiết
mà bạn phải ghi nhớ trong đầu.

Một khái niệm liên quan là scope: Ngữ cảnh lồng nhau mà code được viết trong đó có một
tập các tên được định nghĩa là “trong scope”. Khi đọc, viết và
compile code, lập trình viên và compiler cần biết liệu một
tên cụ thể ở một vị trí cụ thể đang tham chiếu tới một biến, hàm, struct, enum, module,
hằng số hay item nào khác, và item đó có ý nghĩa gì. Bạn có thể tạo scope và
thay đổi tên nào nằm trong hay ngoài scope. Bạn không thể có hai item cùng
tên trong cùng một scope; có sẵn các công cụ để giải quyết xung đột tên.

Rust có một số tính năng cho phép bạn quản lý cách tổ chức code,
bao gồm chi tiết nào được để lộ ra, chi tiết nào là private,
và những tên nào có trong mỗi scope của chương trình. Những tính năng này, đôi khi
được gọi chung là *module system* (hệ thống module), bao gồm:

- **Package**: Một tính năng của Cargo cho phép bạn build, test và chia sẻ crate
- **Crate**: Một cây các module tạo ra một thư viện hoặc file thực thi
- **Module và use**: Cho phép bạn kiểm soát cách tổ chức, scope và tính private của
  path
- **Path**: Một cách đặt tên cho một item, chẳng hạn như struct, hàm hoặc module

Trong chương này, chúng ta sẽ đề cập tất cả các tính năng này, thảo luận cách chúng tương tác, và
giải thích cách dùng chúng để quản lý scope. Đến cuối chương, bạn sẽ có hiểu biết
vững chắc về module system và có thể làm việc với scope như một chuyên gia!
