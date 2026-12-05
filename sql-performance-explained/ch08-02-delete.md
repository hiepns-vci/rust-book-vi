## Xóa dữ liệu (Delete)

Không giống câu lệnh `insert`, câu lệnh `delete` có mệnh đề `where` và có thể sử dụng tất cả các phương pháp được mô tả trong Chương 2, “*Mệnh đề Where*”, để hưởng lợi trực tiếp từ các index. Trên thực tế, câu lệnh `delete` hoạt động giống như một câu lệnh `select`, sau đó thực hiện thêm một bước để xóa các hàng đã xác định.

Quá trình thực sự xóa một hàng tương tự như quá trình chèn một hàng mới—đặc biệt là việc loại bỏ các tham chiếu khỏi index và các thao tác nhằm giữ cân bằng cho cây index. Vì vậy, biểu đồ hiệu năng trong Hình 8.2 rất giống biểu đồ dành cho `insert`.

**Hình 8.2. Hiệu năng xóa dữ liệu theo số lượng index**

![Hình 8.2. Hiệu năng xóa dữ liệu theo số lượng index](images/fig-08-02.png)

Về lý thuyết, chúng ta sẽ kỳ vọng một bảng không có index mang lại hiệu năng `delete` tốt nhất—cũng như đối với `insert`. Tuy nhiên, nếu không có index, database phải đọc toàn bộ bảng để tìm các hàng cần xóa. Điều đó có nghĩa là việc xóa hàng sẽ nhanh, nhưng việc tìm hàng lại rất chậm. Vì vậy, trường hợp này không được thể hiện trong Hình 8.2.

Dù vậy, thực thi một câu lệnh `delete` không dùng index vẫn có thể là lựa chọn hợp lý, cũng như thực thi một câu lệnh `select` không dùng index có thể hợp lý nếu câu lệnh đó trả về một phần lớn của bảng.

> **Mẹo**
>
> Ngay cả các câu lệnh `delete` và `update` cũng có execution plan.

<!-- page 172 -->

Câu lệnh `delete` không có mệnh đề `where` là một ví dụ rõ ràng mà database không thể sử dụng index, mặc dù đây là một trường hợp đặc biệt có lệnh SQL riêng: `truncate table`. Lệnh này có tác dụng giống như `delete` không có mệnh đề `where`, ngoại trừ việc nó xóa tất cả các hàng trong một lần. Lệnh này rất nhanh nhưng có hai tác dụng phụ quan trọng: (1) nó thực hiện một `commit` ngầm định (ngoại lệ: PostgreSQL); (2) nó không thực thi bất kỳ trigger nào.

> #### Tác dụng phụ của MVCC
>
> Kiểm soát tương tranh đa phiên bản (multiversion concurrency control, MVCC) là một cơ chế database cho phép truy cập dữ liệu đồng thời mà không gây chặn và cung cấp một góc nhìn transaction nhất quán. Tuy nhiên, cách triển khai khác nhau giữa các database và thậm chí có thể tác động đáng kể đến hiệu năng.
>
> Ví dụ, database PostgreSQL chỉ lưu thông tin phiên bản (=thông tin về khả năng hiển thị) ở cấp bảng: việc xóa một hàng chỉ đặt cờ “đã xóa” trong block của bảng. Vì vậy, hiệu năng xóa của PostgreSQL *không* phụ thuộc vào số lượng index trên bảng. Việc xóa vật lý hàng khỏi bảng và duy trì các index liên quan chỉ được thực hiện trong quy trình VACUUM.
