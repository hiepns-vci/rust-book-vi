<!-- source: https://doc.rust-lang.org/stable/book/ch11-00-testing.html -->

# Viết test tự động

Trong bài tiểu luận năm 1972 “The Humble Programmer” (Người lập trình khiêm tốn),
Edsger W. Dijkstra đã nói rằng “việc kiểm thử chương trình có thể là một cách rất hiệu
quả để chỉ ra sự tồn tại của bug, nhưng nó hoàn toàn không đủ để chỉ ra rằng bug không
tồn tại.” Điều đó không có nghĩa là chúng ta không nên cố gắng test nhiều nhất có thể!

*Tính đúng đắn* (correctness) trong chương trình của chúng ta là mức độ mà code làm
đúng những gì chúng ta muốn nó làm. Rust được thiết kế với sự quan tâm rất lớn tới tính
đúng đắn của chương trình, nhưng tính đúng đắn là một vấn đề phức tạp và không dễ chứng
minh. Hệ thống type của Rust gánh một phần rất lớn gánh nặng này, nhưng hệ thống type
không thể bắt được mọi thứ. Vì vậy, Rust có hỗ trợ việc viết các test phần mềm tự động.

Giả sử chúng ta viết một hàm `add_two` cộng thêm 2 vào bất kỳ số nào được truyền vào
nó. Signature của hàm này nhận một số nguyên làm tham số và trả về một số nguyên làm
kết quả. Khi chúng ta implement và compile hàm đó, Rust thực hiện mọi bước kiểm tra
type và kiểm tra borrow mà bạn đã học cho đến giờ để đảm bảo rằng, chẳng hạn, chúng ta
không truyền một giá trị `String` hoặc một reference không hợp lệ vào hàm này. Nhưng
Rust *không thể* kiểm tra rằng hàm này sẽ làm chính xác điều chúng ta muốn, tức là trả
về tham số cộng 2 chứ không phải, ví dụ như, tham số cộng 10 hay tham số trừ 50! Đó là
lúc test phát huy tác dụng.

Chúng ta có thể viết các test khẳng định (assert), ví dụ, rằng khi truyền `3` vào hàm
`add_two`, giá trị trả về là `5`. Chúng ta có thể chạy các test này bất cứ khi nào thay
đổi code để đảm bảo rằng mọi hành vi đúng hiện có không bị thay đổi.

Testing là một kỹ năng phức tạp: Mặc dù không thể trình bày trong một chương mọi chi
tiết về cách viết test tốt, trong chương này chúng ta sẽ bàn về cơ chế của các công cụ
testing trong Rust. Chúng ta sẽ nói về các annotation và macro có sẵn để bạn dùng khi
viết test, hành vi mặc định và các tùy chọn được cung cấp để chạy test, và cách tổ chức
test thành unit test và integration test.
