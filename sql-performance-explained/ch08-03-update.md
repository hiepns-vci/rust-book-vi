## Cập nhật dữ liệu (Update)

Một câu lệnh `update` phải di chuyển các mục index đã thay đổi để duy trì thứ tự của index. Để làm điều đó, database phải xóa mục cũ và thêm mục mới vào vị trí mới. Về cơ bản, thời gian phản hồi bằng tổng thời gian của hai câu lệnh `delete` và `insert` tương ứng.

Tương tự như `insert` và `delete`, hiệu năng của `update` cũng phụ thuộc vào số lượng index trên bảng. Điểm khác biệt duy nhất là các câu lệnh `update` không nhất thiết tác động đến tất cả các cột vì chúng thường chỉ sửa đổi một vài cột được chọn. Do đó, một câu lệnh `update` không nhất thiết tác động đến tất cả các index trên bảng mà chỉ tác động đến những index chứa các cột được cập nhật.

<!-- page 173 -->

Hình 8.3 cho thấy thời gian phản hồi của hai câu lệnh `update`: câu lệnh thứ nhất gán giá trị cho tất cả các cột và tác động đến tất cả các index, còn câu lệnh thứ hai cập nhật một cột duy nhất nên chỉ tác động đến một index.

**Hình 8.3. Hiệu năng cập nhật theo số lượng index và cột**

![Hình 8.3. Hiệu năng cập nhật theo số lượng index và cột](images/fig-08-03.png)

Câu lệnh `update` trên tất cả các cột thể hiện cùng một kiểu biến đổi mà chúng ta đã quan sát trong các phần trước: thời gian phản hồi tăng lên theo mỗi index được bổ sung. Thời gian phản hồi của câu lệnh `update` chỉ tác động đến một index không tăng nhiều như vậy vì phần lớn các index vẫn không thay đổi.

Để tối ưu hiệu năng của `update`, bạn phải bảo đảm chỉ cập nhật những cột đã thay đổi. Điều này là hiển nhiên nếu bạn tự viết câu lệnh `update`. Tuy nhiên, các công cụ ORM có thể tạo ra những câu lệnh `update` luôn gán giá trị cho tất cả các cột. Ví dụ, Hibernate thực hiện điều này khi chế độ *dynamic-update mode* bị tắt. Kể từ phiên bản 4.0, chế độ này được bật theo mặc định.

Khi sử dụng các công cụ ORM, thỉnh thoảng bật tính năng ghi log truy vấn trong môi trường phát triển để kiểm tra các câu lệnh SQL được tạo ra là một phương pháp tốt. Mẹo có tiêu đề “Bật tính năng ghi log SQL” ở trang 95 cung cấp phần tổng quan ngắn gọn về cách bật tính năng ghi log SQL trong một số công cụ ORM được sử dụng rộng rãi.

> **Suy ngẫm**
>
> Bạn có thể nghĩ ra trường hợp nào mà các câu lệnh `insert` hoặc `delete` không tác động đến tất cả các index của một bảng không?

<!-- page 174 -->
