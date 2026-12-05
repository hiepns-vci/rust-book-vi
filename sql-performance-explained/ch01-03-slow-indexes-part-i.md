## Index chậm, Phần I

Mặc dù tree traversal rất hiệu quả, vẫn có những trường hợp việc tra cứu bằng index không nhanh như mong đợi. Mâu thuẫn này đã nuôi dưỡng huyền thoại về *“index suy thoái”* trong một thời gian dài. Huyền thoại đó xem việc xây dựng lại index là giải pháp thần kỳ. Lý do thực sự khiến các câu lệnh đơn giản có thể chạy chậm, ngay cả khi dùng index, có thể được giải thích dựa trên các phần trước.

Yếu tố đầu tiên khiến việc tra cứu bằng index chậm là chuỗi leaf node. Hãy xem lại quá trình tìm “57” trong Hình 1.3. Rõ ràng có hai mục khớp trong index. Nói chính xác hơn, có ít nhất hai mục giống nhau: leaf node tiếp theo có thể chứa thêm các mục mang giá trị “57”. Database *phải* đọc leaf node tiếp theo để kiểm tra xem còn mục nào khớp hay không. Điều đó có nghĩa việc tra cứu bằng index không chỉ cần thực hiện tree traversal mà còn phải đi theo chuỗi leaf node.

Yếu tố thứ hai khiến việc tra cứu bằng index chậm là truy cập bảng. Ngay cả một leaf node duy nhất cũng có thể chứa nhiều kết quả khớp, thường là hàng trăm. Dữ liệu bảng tương ứng thường nằm rải rác trên nhiều table block (xem Hình 1.1, “Các leaf node của index và dữ liệu bảng tương ứng”). Điều đó có nghĩa mỗi kết quả khớp lại cần thêm một lần truy cập bảng.

Một lần tra cứu bằng index cần ba bước: (1) tree traversal; (2) đi theo chuỗi leaf node; (3) lấy dữ liệu bảng. Tree traversal là bước duy nhất có giới hạn trên về số block phải truy cập, chính là độ sâu index. Hai bước còn lại có thể phải truy cập nhiều block; chúng là nguyên nhân khiến việc tra cứu bằng index chậm.

<!-- page 16 -->

> ### Khả năng mở rộng theo logarit
>
> Trong toán học, logarit của một số theo một cơ số cho trước là số mũ mà cơ số đó phải được nâng lên để tạo ra số ban đầu [Wikipedia1].
>
> Trong cây tìm kiếm, cơ số tương ứng với số mục trên mỗi branch node, còn số mũ tương ứng với độ sâu cây. Index ví dụ trong Hình 1.2 chứa tối đa bốn mục trên mỗi node và có độ sâu cây bằng ba. Điều đó có nghĩa index có thể chứa tối đa 64 (4<sup>3</sup>) mục. Nếu tăng thêm một tầng, nó đã có thể chứa 256 mục (4<sup>4</sup>). Mỗi khi một tầng được *thêm vào*, số mục index tối đa *tăng gấp bốn lần*. Logarit đảo ngược hàm này. Vì vậy, độ sâu cây là log<sub>4</sub>(số-mục-trong-index).
>
> Mức tăng theo logarit cho phép index ví dụ tìm kiếm trong một triệu bản ghi với mười tầng cây, nhưng index trong hệ thống thực tế còn hiệu quả hơn. Yếu tố chính ảnh hưởng đến độ sâu cây, và do đó ảnh hưởng đến hiệu năng tra cứu, là số mục trong mỗi tree node. Về mặt toán học, con số này tương ứng với cơ số của logarit. Cơ số càng lớn, cây càng nông và tree traversal càng nhanh.
>
> | **Độ sâu cây** | **Số mục trong index** |
> | ---: | ---: |
> | 3 | 64 |
> | 4 | 256 |
> | 5 | 1,024 |
> | 6 | 4,096 |
> | 7 | 16,384 |
> | 8 | 65,536 |
> | 9 | 262,144 |
> | 10 | 1,048,576 |
>
> Database khai thác tối đa khái niệm này và đặt nhiều mục nhất có thể vào mỗi node, thường là hàng trăm mục. Điều đó có nghĩa mỗi tầng index mới hỗ trợ số mục nhiều hơn gấp một trăm lần.

1 http://en.wikipedia.org/wiki/Logarithm

<!-- page 17 -->

Nguồn gốc của huyền thoại “index chậm” là quan niệm sai lầm rằng việc tra cứu bằng index chỉ thực hiện tree traversal, từ đó dẫn đến ý tưởng rằng một index chậm hẳn là do cây bị “hỏng” hoặc “mất cân bằng”. Sự thật là bạn có thể hỏi hầu hết database xem chúng sử dụng index như thế nào. Oracle Database cung cấp khá nhiều thông tin về vấn đề này và có ba operation riêng biệt để mô tả một lần tra cứu cơ bản bằng index:

INDEX UNIQUE SCAN

> `INDEX UNIQUE SCAN` chỉ thực hiện tree traversal. Oracle Database dùng operation này nếu một unique constraint đảm bảo rằng tiêu chí tìm kiếm sẽ khớp với không quá một mục.

INDEX RANGE SCAN

> `INDEX RANGE SCAN` thực hiện tree traversal *và* đi theo chuỗi leaf node để tìm tất cả các mục khớp. Đây là operation dự phòng nếu có khả năng nhiều mục cùng khớp với tiêu chí tìm kiếm.

TABLE ACCESS BY INDEX ROWID

> Operation `TABLE ACCESS BY INDEX ROWID` lấy hàng từ bảng. Operation này (thường) được thực hiện cho mỗi bản ghi khớp do một operation index scan đứng trước trả về.

Điểm quan trọng là `INDEX RANGE SCAN` có khả năng đọc một phần lớn của index. Nếu mỗi hàng còn cần thêm một lần truy cập bảng, truy vấn có thể trở nên chậm ngay cả khi đang dùng index.

<!-- page 18 -->
