<!-- source: https://doc.rust-lang.org/stable/book/ch12-00-an-io-project.html -->

# Một dự án I/O: Xây dựng chương trình dòng lệnh

Chương này là phần ôn tập lại nhiều kỹ năng bạn đã học cho đến giờ, đồng thời khám phá
thêm một vài tính năng của thư viện chuẩn. Chúng ta sẽ xây dựng một công cụ dòng lệnh
tương tác với file và input/output dòng lệnh để thực hành một số khái niệm Rust mà giờ
bạn đã nắm trong tay.

Tốc độ, độ an toàn, khả năng xuất ra một file binary duy nhất và hỗ trợ đa nền tảng của
Rust khiến nó trở thành một ngôn ngữ lý tưởng để tạo các công cụ dòng lệnh, vì vậy với
dự án của mình, chúng ta sẽ tự làm phiên bản riêng của công cụ tìm kiếm dòng lệnh kinh
điển `grep` (**g**lobally search a **r**egular **e**xpression and **p**rint — tìm kiếm
toàn cục một biểu thức chính quy và in ra). Trong trường hợp sử dụng đơn giản nhất,
`grep` tìm kiếm một chuỗi được chỉ định trong một file được chỉ định. Để làm vậy, `grep`
nhận đối số là một đường dẫn file và một chuỗi. Sau đó, nó đọc file, tìm các dòng trong
file đó có chứa chuỗi đối số, và in những dòng đó ra.

Trong quá trình làm, chúng ta sẽ cho thấy cách làm cho công cụ dòng lệnh của mình sử
dụng các tính năng terminal mà nhiều công cụ dòng lệnh khác vẫn dùng. Chúng ta sẽ đọc
giá trị của một biến môi trường để cho phép người dùng cấu hình hành vi của công cụ.
Chúng ta cũng sẽ in thông báo lỗi ra luồng console lỗi chuẩn (`stderr`) thay vì output
chuẩn (`stdout`) để, ví dụ, người dùng có thể chuyển hướng output thành công vào một
file trong khi vẫn thấy được thông báo lỗi trên màn hình.

Một thành viên của cộng đồng Rust, Andrew Gallant, đã tạo ra một phiên bản `grep` đầy
đủ tính năng và rất nhanh, có tên là `ripgrep`. So với nó, phiên bản của chúng ta sẽ khá
đơn giản, nhưng chương này sẽ cung cấp cho bạn một phần kiến thức nền cần thiết để hiểu
một dự án thực tế như `ripgrep`.

Dự án `grep` của chúng ta sẽ kết hợp một số khái niệm bạn đã học cho đến giờ:

- Tổ chức code ([Chương 7](ch07-00-managing-growing-projects-with-packages-crates-and-modules.md))
- Sử dụng vector và string ([Chương 8](ch08-00-common-collections.md))
- Xử lý lỗi ([Chương 9](ch09-00-error-handling.md))
- Sử dụng trait và lifetime khi phù hợp ([Chương 10](ch10-00-generics.md))
- Viết test ([Chương 11](ch11-00-testing.md))

Chúng ta cũng sẽ giới thiệu ngắn gọn về closure, iterator và trait object, những chủ đề
mà [Chương 13](ch13-00-functional-features.md) và [Chương 18](ch18-00-oop.md) sẽ trình
bày chi tiết.
