## Chèn dữ liệu (Insert)

Số lượng index trên một bảng là yếu tố chi phối mạnh nhất đến hiệu năng của `insert`. Bảng càng có nhiều index, quá trình thực thi càng chậm. Câu lệnh `insert` là thao tác duy nhất không thể hưởng lợi trực tiếp từ việc đánh index vì nó không có mệnh đề `where`.

Việc thêm một hàng mới vào bảng gồm nhiều bước. Trước tiên, database phải tìm một vị trí để lưu hàng đó. Với một heap table thông thường—không sắp xếp các hàng theo bất kỳ thứ tự cụ thể nào—database có thể chọn bất kỳ block nào của bảng còn đủ chỗ trống. Đây là một quy trình rất đơn giản và nhanh chóng, phần lớn được thực hiện trong bộ nhớ chính. Sau đó, tất cả những gì database phải làm là thêm mục mới vào block dữ liệu tương ứng.

<!-- page 169 -->

Nếu bảng có các index, database phải bảo đảm rằng mục mới cũng có thể được tìm thấy qua những index này. Vì vậy, database phải thêm mục mới vào từng index trên bảng đó. Do đó, số lượng index là hệ số nhân đối với chi phí của một câu lệnh `insert`.

Hơn nữa, việc thêm một mục vào index tốn kém hơn nhiều so với chèn mục đó vào cấu trúc heap, vì database phải duy trì thứ tự của index và sự cân bằng của cây. Điều đó có nghĩa là mục mới không thể được ghi vào một block bất kỳ—nó thuộc về một leaf node cụ thể. Mặc dù database sử dụng chính cây index để tìm leaf node phù hợp, nó vẫn phải đọc một vài block của index trong quá trình tree traversal.

Sau khi xác định đúng leaf node, database kiểm tra xem node này còn đủ chỗ trống hay không. Nếu không, database tách leaf node và phân phối các mục giữa node cũ và một node mới. Quy trình này cũng tác động đến tham chiếu trong branch node tương ứng vì tham chiếu đó cũng phải được nhân đôi. Dĩ nhiên, branch node cũng có thể hết chỗ, nên nó có thể cũng phải được tách. Trong trường hợp xấu nhất, database phải tách tất cả các node lên đến root node. Đây là trường hợp duy nhất cây có thêm một tầng và tăng chiều sâu.

Xét cho cùng, việc duy trì index là phần tốn kém nhất của thao tác `insert`. Điều đó cũng thể hiện trong Hình 8.1, “Hiệu năng chèn dữ liệu theo số lượng index”: thời gian thực thi gần như không thể nhìn thấy nếu bảng không có index nào. Tuy nhiên, chỉ cần thêm một index là đủ để tăng thời gian thực thi lên một trăm lần. Mỗi index bổ sung đều làm quá trình thực thi chậm hơn nữa.

**Hình 8.1. Hiệu năng chèn dữ liệu theo số lượng index**

![Hình 8.1. Hiệu năng chèn dữ liệu theo số lượng index](images/fig-08-01.png)

<!-- page 170 -->

> **Ghi chú**
>
> Index đầu tiên tạo ra khác biệt lớn nhất.

Để tối ưu hiệu năng của `insert`, việc giữ số lượng index ở mức thấp là rất quan trọng.

> **Mẹo**
>
> Hãy sử dụng index có chủ đích và tiết chế, đồng thời tránh các index dư thừa bất cứ khi nào có thể. Điều này cũng có lợi cho các câu lệnh `delete` và `update`.

Nếu chỉ xét các câu lệnh `insert`, tốt nhất là tránh hoàn toàn index—cách này mang lại hiệu năng `insert` tốt hơn hẳn. Tuy nhiên, các bảng không có index khá phi thực tế trong những ứng dụng thực tế. Thông thường, bạn sẽ muốn truy xuất lại dữ liệu đã lưu, nên bạn cần index để cải thiện tốc độ truy vấn. Ngay cả các bảng log chỉ dùng để ghi cũng thường có primary key và một index tương ứng.

Dù vậy, hiệu năng khi không có index tốt đến mức việc tạm thời loại bỏ tất cả index trong lúc nạp một lượng lớn dữ liệu có thể là lựa chọn hợp lý—với điều kiện không có câu lệnh SQL nào khác cần đến các index đó trong thời gian này. Cách làm này có thể tạo ra mức tăng tốc đáng kể như biểu đồ cho thấy và trên thực tế là một phương pháp phổ biến trong các data warehouse.

> **Suy ngẫm**
>
> Hình 8.1 sẽ thay đổi như thế nào khi sử dụng index-organized table hoặc clustered index?
>
> Có cách gián tiếp nào để một câu lệnh `insert` có thể hưởng lợi từ việc đánh index hay không? Nói cách khác, một index bổ sung có thể làm cho câu lệnh `insert` nhanh hơn không?

<!-- page 171 -->
