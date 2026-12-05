# Chương 4: Phép toán Join

> *Một truy vấn SQL bước vào quán bar và nhìn thấy hai bảng.* *Nó tiến lại gần và hỏi: “Tôi có thể join với hai bạn không?”*
>
> —Nguồn: Không rõ

Phép toán join chuyển đổi dữ liệu từ mô hình chuẩn hóa thành dạng phi chuẩn hóa phù hợp với một mục đích xử lý cụ thể. Join đặc biệt nhạy cảm với độ trễ tìm kiếm trên đĩa vì nó kết hợp các mảnh dữ liệu nằm rải rác. Một lần nữa, đánh index đúng cách là giải pháp tốt nhất để giảm thời gian phản hồi. Tuy nhiên, index phù hợp phụ thuộc vào thuật toán nào trong ba thuật toán join phổ biến được dùng cho truy vấn.

Dù vậy, mọi thuật toán join đều có một điểm chung: chúng chỉ xử lý hai bảng tại một thời điểm. Một truy vấn SQL có nhiều bảng hơn cần nhiều bước: trước tiên tạo tập kết quả trung gian bằng cách join hai bảng, sau đó join kết quả với bảng tiếp theo, và cứ thế tiếp tục.

Mặc dù thứ tự join không ảnh hưởng đến kết quả cuối cùng, nó vẫn ảnh hưởng đến hiệu năng. Vì vậy, optimizer sẽ đánh giá mọi hoán vị thứ tự join có thể có và chọn phương án tốt nhất. Điều đó có nghĩa là chỉ riêng việc tối ưu một câu lệnh phức tạp cũng có thể trở thành vấn đề hiệu năng. Càng nhiều bảng cần join thì càng có nhiều biến thể execution plan phải đánh giá — nói theo toán học là: n! (tăng trưởng giai thừa), dù đây không phải là vấn đề khi dùng bind parameter.

> **Quan trọng**
>
> Câu lệnh càng phức tạp thì việc dùng bind parameter càng quan trọng.
>
> Không dùng bind parameter cũng giống như biên dịch lại chương trình mỗi lần chạy.

<!-- page 101 -->

> #### Pipelining kết quả trung gian
>
> Mặc dù kết quả trung gian giúp giải thích thuật toán rất rõ, điều đó không có nghĩa là database phải vật chất hóa chúng. Làm như vậy đồng nghĩa với việc lưu kết quả trung gian của join đầu tiên trước khi bắt đầu join tiếp theo. Thay vào đó, database dùng pipelining để giảm mức sử dụng bộ nhớ. Điều này có nghĩa là mỗi hàng từ kết quả trung gian được *pipelined* ngay lập tức sang phép toán join tiếp theo, nhờ đó không cần lưu tập kết quả trung gian.
