## Các leaf node của index

Mục đích chính của index là cung cấp một biểu diễn có thứ tự cho dữ liệu được index. Tuy nhiên, không thể lưu dữ liệu tuần tự vì một câu lệnh `insert` sẽ phải di chuyển các mục phía sau để tạo chỗ cho mục mới. Việc di chuyển một lượng lớn dữ liệu tốn rất nhiều thời gian, vì vậy câu lệnh `insert` sẽ rất chậm. Giải pháp cho vấn đề này là thiết lập một thứ tự logic độc lập với thứ tự vật lý trong bộ nhớ.

Thứ tự logic được thiết lập thông qua một doubly linked list. Mỗi node có liên kết đến hai mục lân cận, rất giống một mắt xích. Các node mới được chèn vào giữa hai node hiện có bằng cách cập nhật liên kết của chúng để tham chiếu đến node mới. Vị trí vật lý của node mới không quan trọng vì doubly linked list duy trì thứ tự logic.

Cấu trúc dữ liệu này được gọi là *doubly linked list* vì mỗi node tham chiếu đến node đứng trước và node đứng sau nó. Cấu trúc này cho phép database đọc index theo chiều xuôi hoặc ngược khi cần. Nhờ đó, database có thể chèn các mục mới mà không phải di chuyển một lượng lớn dữ liệu; nó chỉ cần thay đổi một số con trỏ.

Doubly linked list cũng được dùng cho các collection (container) trong nhiều ngôn ngữ lập trình.

<!-- page 12 -->

| **Ngôn ngữ lập trình** | **Tên** |
| --- | --- |
| Java | java.util.LinkedList |
| .NET Framework | System.Collections.Generic.LinkedList |
| C++ | std::list |

Database dùng doubly linked list để kết nối các thành phần được gọi là *leaf node* của index. Mỗi leaf node được lưu trong một *database block* hoặc *page*, tức đơn vị lưu trữ nhỏ nhất của database. Tất cả index block đều có cùng kích thước, thường là vài kilobyte. Database tận dụng tối đa không gian trong mỗi block và lưu nhiều mục index nhất có thể vào từng block. Điều đó có nghĩa thứ tự index được duy trì ở hai cấp độ khác nhau: các mục index bên trong mỗi leaf node và các leaf node với nhau thông qua một doubly linked list.

**Hình 1.1. Các leaf node của index và dữ liệu bảng tương ứng**

![Hình 1.1. Các leaf node của index và dữ liệu bảng tương ứng](images/fig-01-01.png)

Hình 1.1 minh họa các leaf node của index và mối liên kết của chúng với dữ liệu bảng. Mỗi mục index bao gồm các cột được index (key, cột 2) và tham chiếu đến hàng tương ứng trong bảng (thông qua `ROWID` hoặc `RID`). Không giống index, dữ liệu bảng được lưu trong cấu trúc heap và hoàn toàn không được sắp xếp. Không có mối quan hệ nào giữa các hàng được lưu trong cùng một table block, cũng không có bất kỳ liên kết nào giữa các block.

<!-- page 13 -->
