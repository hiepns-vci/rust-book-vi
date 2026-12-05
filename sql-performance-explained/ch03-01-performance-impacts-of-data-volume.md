## Ảnh hưởng của khối lượng dữ liệu đến hiệu năng

Lượng dữ liệu được lưu trữ trong database có ảnh hưởng lớn đến hiệu năng của database. Mọi người thường chấp nhận rằng một truy vấn sẽ chậm hơn khi database có thêm dữ liệu. Nhưng hiệu năng bị ảnh hưởng đến mức nào nếu khối lượng dữ liệu tăng gấp đôi? Và làm thế nào chúng ta có thể cải thiện tỷ lệ này? Đây là những câu hỏi then chốt khi thảo luận về khả năng mở rộng của database.

Để làm ví dụ, chúng ta phân tích response time của truy vấn sau khi sử dụng hai index khác nhau. Hiện tại, các định nghĩa index vẫn chưa được tiết lộ; chúng sẽ được trình bày trong quá trình thảo luận.

```
SELECT count(*)
  FROM scale_data
 WHERE section = ?
   AND id2 = ?
```

Cột `SECTION` có một mục đích đặc biệt trong truy vấn này: cột này kiểm soát khối lượng dữ liệu. Số `SECTION` càng lớn thì truy vấn càng chọn nhiều hàng. Hình 3.1 cho thấy response time đối với một `SECTION` nhỏ.

**Hình 3.1. So sánh hiệu năng**

![Hình 3.1. So sánh hiệu năng](images/fig-03-01.png)

Có sự khác biệt đáng kể về hiệu năng giữa hai phương án đánh index. Cả hai response time vẫn thấp hơn nhiều so với một phần mười giây, vì vậy ngay cả truy vấn chậm hơn có lẽ cũng đủ nhanh trong hầu hết trường hợp. Tuy nhiên, biểu đồ hiệu năng chỉ hiển thị một điểm kiểm thử. Thảo luận về khả năng mở rộng có nghĩa là xem xét tác động lên hiệu năng khi thay đổi các tham số môi trường, chẳng hạn như khối lượng dữ liệu.

<!-- page 90 -->

> **Quan trọng**
>
> Khả năng mở rộng cho thấy hiệu năng phụ thuộc vào các yếu tố như khối lượng dữ liệu.
>
> Một giá trị hiệu năng chỉ là một điểm dữ liệu duy nhất trên biểu đồ khả năng mở rộng.

Hình 3.2 cho thấy response time theo số `SECTION`, tức là khi khối lượng dữ liệu tăng lên.

**Hình 3.2. Khả năng mở rộng theo khối lượng dữ liệu**

![Hình 3.2. Khả năng mở rộng theo khối lượng dữ liệu](images/fig-03-02.png)

Biểu đồ cho thấy response time tăng lên đối với cả hai index. Ở phía bên phải biểu đồ, khi khối lượng dữ liệu lớn gấp một trăm lần, truy vấn nhanh hơn mất thời gian dài hơn gấp đôi so với ban đầu, trong khi response time của truy vấn chậm hơn tăng gấp 20 lần lên hơn một giây.

Response time của một truy vấn SQL phụ thuộc vào nhiều yếu tố. Khối lượng dữ liệu là một trong số đó. Nếu một truy vấn đủ nhanh trong những điều kiện kiểm thử nhất định, điều đó không có nghĩa là truy vấn sẽ đủ nhanh trong môi trường production. Điều này đặc biệt đúng với các môi trường development chỉ có một phần nhỏ lượng dữ liệu của hệ thống production.

Tuy nhiên, việc các truy vấn chậm hơn khi khối lượng dữ liệu tăng lên không phải là điều bất ngờ. Nhưng khoảng cách nổi bật giữa hai index lại có phần khó lường. Lý do nào dẫn đến tốc độ tăng khác nhau như vậy?

<!-- page 91 -->

Có thể dễ dàng tìm ra nguyên nhân bằng cách so sánh hai execution plan.

```
------------------------------------------------------
| Id | Operation         | Name       | Rows  | Cost |
------------------------------------------------------
|  0 | SELECT STATEMENT  |            |     1 |  972 |
|  1 |  SORT AGGREGATE   |            |     1 |      |
|* 2 |   INDEX RANGE SCAN| SCALE_SLOW |  3000 |  972 |
------------------------------------------------------

------------------------------------------------------
| Id   Operation         | Name       | Rows  | Cost |
------------------------------------------------------
|  0 | SELECT STATEMENT  |            |     1 |   13 |
|  1 |  SORT AGGREGATE   |            |     1 |      |
|* 2 |   INDEX RANGE SCAN| SCALE_FAST |  3000 |   13 |
------------------------------------------------------
```

Các execution plan gần như giống hệt nhau; chúng chỉ sử dụng index khác nhau. Mặc dù các giá trị cost phản ánh sự khác biệt về tốc độ, nguyên nhân lại không hiển thị trong execution plan.

Có vẻ như chúng ta đang gặp một “trải nghiệm index chậm”: truy vấn chậm mặc dù sử dụng index. Tuy vậy, chúng ta không còn tin vào huyền thoại “index bị hỏng”. Thay vào đó, chúng ta nhớ đến hai thành phần khiến một lần tra cứu index trở nên chậm: (1) truy cập bảng và (2) quét một phạm vi index rộng.

Không có execution plan nào hiển thị operation `TABLE ACCESS BY INDEX ROWID`, vì vậy một execution plan phải quét phạm vi index rộng hơn execution plan còn lại. Vậy execution plan hiển thị phạm vi index được quét ở đâu? Tất nhiên là trong thông tin predicate!

> **Mẹo**
>
> Hãy chú ý đến thông tin predicate.

Thông tin predicate hoàn toàn không phải là một chi tiết không cần thiết mà bạn có thể lược bỏ như ở trên. Một execution plan không có thông tin predicate là không đầy đủ. Điều đó có nghĩa là bạn không thể thấy nguyên nhân của sự khác biệt về hiệu năng trong các execution plan được trình bày ở trên. Nếu xem các execution plan đầy đủ, chúng ta có thể thấy sự khác biệt.

<!-- page 92 -->

```
------------------------------------------------------
| Id | Operation         | Name       | Rows  | Cost |
------------------------------------------------------
|  0 | SELECT STATEMENT  |            |     1 |  972 |
|  1 |  SORT AGGREGATE   |            |     1 |      |
|* 2 |   INDEX RANGE SCAN| SCALE_SLOW |  3000 |  972 |
------------------------------------------------------

Predicate Information (identified by operation id):
   2 - access("SECTION"=TO_NUMBER(:A))
       filter("ID2"=TO_NUMBER(:B))

------------------------------------------------------
| Id   Operation         | Name       | Rows  | Cost |
------------------------------------------------------
|  0 | SELECT STATEMENT  |            |     1 |   13 |
|  1 |  SORT AGGREGATE   |            |     1 |      |
|* 2 |   INDEX RANGE SCAN| SCALE_FAST |  3000 |   13 |
------------------------------------------------------

Predicate Information (identified by operation id):
   2 - access("SECTION"=TO_NUMBER(:A) AND "ID2"=TO_NUMBER(:B))
```

> **Ghi chú**
>
> Execution plan đã được đơn giản hóa để dễ hiểu. Phụ lục ở trang 170 giải thích chi tiết phần “Predicate Information” trong execution plan của Oracle.

Giờ đây sự khác biệt đã rõ ràng: khi sử dụng index `SCALE_SLOW`, chỉ điều kiện trên `SECTION` là access predicate. Database đọc tất cả các hàng trong section và loại bỏ những hàng không khớp với filter predicate trên `ID2`. Response time tăng theo số lượng hàng trong section. Với index `SCALE_FAST`, database sử dụng tất cả các điều kiện làm access predicate. Response time tăng theo số lượng hàng được chọn.

> **Quan trọng**
>
> Filter predicate giống như những thiết bị nổ chưa phát nổ. Chúng có thể phát nổ bất cứ lúc nào.

Những mảnh ghép cuối cùng còn thiếu trong bài toán của chúng ta là các định nghĩa index. Chúng ta có thể tái dựng các định nghĩa index từ execution plan không?

<!-- page 93 -->

Định nghĩa của index `SACLE_SLOW` phải bắt đầu bằng cột `SECTION`; nếu không, cột này không thể được dùng làm access predicate. Điều kiện trên `ID2` không phải là access predicate, vì vậy cột này không thể đứng ngay sau `SECTION` trong định nghĩa index. Điều đó có nghĩa là index `SCALE_SLOW` phải có tối thiểu ba cột, trong đó `SECTION` là cột thứ nhất và `ID2` không phải cột thứ hai. Đó chính xác là cấu trúc của định nghĩa index được dùng cho kiểm thử này:

```
CREATE INDEX scale_slow ON scale_data (section, id1, id2);
```

Database không thể sử dụng `ID2` làm access predicate vì cột `ID1` nằm ở vị trí thứ hai.

Định nghĩa của index `SCALE_FAST` phải có các cột `SECTION` và `ID2` ở hai vị trí đầu tiên vì cả hai đều được dùng cho access predicate. Dù vậy, chúng ta không thể khẳng định thứ tự của chúng. Index được dùng cho kiểm thử bắt đầu bằng cột `SECTION` và có thêm cột `ID1` ở vị trí thứ ba:

```
CREATE INDEX scale_fast ON scale_data (section, id2, id1);
```

Cột `ID1` chỉ được thêm vào để index này có cùng kích thước với `SCALE_SLOW`; nếu không, bạn có thể cho rằng kích thước gây ra sự khác biệt.

<!-- page 94 -->
