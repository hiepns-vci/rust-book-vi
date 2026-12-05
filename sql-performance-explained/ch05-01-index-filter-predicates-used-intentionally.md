## Index filter predicate được sử dụng có chủ đích

Rất thường xuyên, index filter predicate cho thấy index được sử dụng không đúng cách do thứ tự cột sai trong một concatenated index. Tuy vậy, index filter predicate cũng có thể được sử dụng vì một lý do chính đáng—không phải để cải thiện hiệu năng range scan mà để gom dữ liệu được truy cập liên tiếp lại với nhau.

Các predicate trong mệnh đề `Where` không thể đóng vai trò access predicate là những ứng viên phù hợp cho kỹ thuật này:

```
SELECT first_name, last_name, subsidiary_id, phone_number
  FROM employees
 WHERE subsidiary_id = ?
   AND UPPER(last_name) LIKE '%INA%';
```

Hãy nhớ rằng biểu thức `LIKE` có ký tự đại diện ở đầu không thể sử dụng cây index. Điều đó có nghĩa là lập index cho `LAST_NAME` không thu hẹp phạm vi index được quét—bất kể bạn lập index cho `LAST_NAME` hay `UPPER(last_name)`. Vì vậy, điều kiện này không phải là ứng viên phù hợp để lập index.

Tuy nhiên, điều kiện trên `SUBSIDIARY_ID` rất phù hợp để lập index. Chúng ta thậm chí không cần thêm index mới vì `SUBSIDIARY_ID` đã là cột đứng đầu trong index của primary key.

<!-- page 122 -->

```
--------------------------------------------------------------
|Id | Operation                   | Name       | Rows | Cost |
--------------------------------------------------------------
| 0 | SELECT STATEMENT            |            |   17 |  230 |
|*1 |  TABLE ACCESS BY INDEX ROWID| EMPLOYEES  |   17 |  230 |
|*2 |   INDEX RANGE SCAN          | EMPLOYEE_PK|  333 |    2 |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - filter(UPPER("LAST_NAME") LIKE '%INA%')
   2 - access("SUBSIDIARY_ID"=TO_NUMBER(:A))
```

Trong execution plan trên, giá trị cost tăng gấp một trăm lần từ thao tác `INDEX RANGE SCAN` đến thao tác `TABLE ACCESS BY INDEX ROWID` ngay sau đó. Nói cách khác: truy cập bảng gây ra phần lớn công việc. Đây thực ra là một kiểu thường gặp và bản thân nó không phải là vấn đề. Tuy vậy, nó là yếu tố đóng góp lớn nhất vào tổng thời gian thực thi của truy vấn này.

Truy cập bảng không nhất thiết là bottleneck nếu các hàng được truy cập nằm trong một block của bảng vì database có thể lấy tất cả các hàng chỉ bằng một thao tác đọc. Ngược lại, nếu các hàng đó nằm rải rác trên nhiều block khác nhau, truy cập bảng có thể trở thành vấn đề hiệu năng nghiêm trọng vì database phải lấy nhiều block để truy xuất tất cả các hàng. Điều đó có nghĩa là hiệu năng phụ thuộc vào sự phân bố vật lý của các hàng được truy cập—nói cách khác: nó phụ thuộc vào việc phân cụm các hàng.

> **Ghi chú**
>
> Mối tương quan giữa thứ tự index và thứ tự bảng là một thước đo hiệu năng—được gọi là *index clustering factor*.

Trên thực tế, có thể cải thiện hiệu năng truy vấn bằng cách sắp xếp lại các hàng trong bảng để chúng tương ứng với thứ tự index. Tuy nhiên, phương pháp này hiếm khi áp dụng được vì bạn chỉ có thể lưu các hàng của bảng theo một trình tự. Điều đó có nghĩa là bạn chỉ có thể tối ưu bảng cho một index. Ngay cả khi có thể chọn một index duy nhất để tối ưu bảng, đây vẫn là nhiệm vụ khó khăn vì hầu hết database chỉ cung cấp các công cụ sơ khai cho việc này. Xét cho cùng, cái gọi là *sắp thứ tự hàng* là một cách tiếp cận khá thiếu thực tế.

<!-- page 123 -->

> #### Index clustering factor
>
> Index clustering factor là thước đo gián tiếp về xác suất hai entry index kế tiếp trỏ đến cùng một block của bảng. Optimizer tính đến xác suất này khi tính giá trị cost của thao tác `TABLE ACCESS BY INDEX ROWID`.

Đây chính xác là lúc *sức mạnh thứ hai của index*—phân cụm dữ liệu—phát huy tác dụng. Bạn có thể thêm nhiều cột vào một index để chúng tự động được lưu theo một thứ tự xác định rõ ràng. Điều đó biến index thành một công cụ mạnh mẽ nhưng đơn giản để phân cụm dữ liệu.

Để áp dụng khái niệm này cho truy vấn trên, chúng ta phải mở rộng index để bao phủ tất cả các cột trong mệnh đề `where`—ngay cả khi chúng không thu hẹp phạm vi index được quét:

```
CREATE INDEX empsubupnam ON employees
       (subsidiary_id, UPPER(last_name));
```

Cột `SUBSIDIARY_ID` là cột index đầu tiên nên có thể được dùng làm access predicate. Biểu thức `UPPER(last_name)` bao phủ bộ lọc `LIKE` dưới dạng *index filter predicate*. Lập index cho dạng chữ hoa giúp tiết kiệm một vài chu kỳ CPU trong khi thực thi, nhưng index trực tiếp trên `LAST_NAME` cũng hoạt động. Bạn sẽ tìm hiểu thêm về điều này trong phần tiếp theo.

```
--------------------------------------------------------------
|Id | Operation                   | Name       | Rows | Cost |
--------------------------------------------------------------
| 0 | SELECT STATEMENT            |            |   17 |   20 |
| 1 |  TABLE ACCESS BY INDEX ROWID| EMPLOYEES  |   17 |   20 |
|*2 |   INDEX RANGE SCAN          | EMPSUBUPNAM|   17 |    3 |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   2 - access("SUBSIDIARY_ID"=TO_NUMBER(:A))
       filter(UPPER("LAST_NAME") LIKE '%INA%')
```

Execution plan mới hiển thị chính các thao tác giống như trước. Tuy vậy, giá trị cost đã giảm đáng kể. Trong phần thông tin predicate, chúng ta có thể thấy bộ lọc `LIKE` đã được áp dụng ngay trong `INDEX RANGE SCAN`. Các hàng không thỏa mãn bộ lọc `LIKE` bị loại bỏ ngay lập tức. Truy cập bảng không còn filter predicate nào nữa. Điều đó có nghĩa là nó không tải các hàng không thỏa mãn mệnh đề `where`.

<!-- page 124 -->

Sự khác biệt giữa hai execution plan thể hiện rõ trong cột “Rows”. Theo ước tính của optimizer, cuối cùng truy vấn khớp 17 bản ghi. Tuy vậy, index scan trong execution plan đầu tiên trả về 333 hàng. Sau đó, database phải tải 333 hàng này từ bảng để áp dụng bộ lọc `LIKE`, qua đó giảm kết quả xuống còn 17 hàng. Trong execution plan thứ hai, ngay từ đầu thao tác truy cập index không trả về những hàng đó nên database chỉ cần thực hiện thao tác `TABLE ACCESS BY INDEX ROWID` 17 lần.

Bạn cũng nên lưu ý rằng giá trị cost của thao tác `INDEX RANGE SCAN` tăng từ hai lên ba vì cột bổ sung làm index lớn hơn. Xét đến mức cải thiện hiệu năng, đây là một sự đánh đổi chấp nhận được.

> **Cảnh báo**
>
> Đừng tạo index mới chỉ nhằm phục vụ filter predicate. Thay vào đó, hãy mở rộng một index hiện có và giữ chi phí bảo trì ở mức thấp. Với một số database, bạn thậm chí có thể thêm vào index của primary key những cột không thuộc primary key.

Ví dụ đơn giản này có vẻ xác nhận quan niệm phổ biến rằng nên lập index cho mọi cột trong mệnh đề `where`. Tuy nhiên, “quan niệm” này bỏ qua tầm quan trọng của thứ tự cột, yếu tố quyết định những điều kiện nào có thể được dùng làm access predicate và do đó có ảnh hưởng rất lớn đến hiệu năng. Vì vậy, quyết định về thứ tự cột tuyệt đối không nên được phó mặc cho ngẫu nhiên.

Kích thước index cũng tăng theo số lượng cột—đặc biệt khi thêm các cột văn bản. Dĩ nhiên, hiệu năng không tốt hơn với một index lớn hơn, mặc dù khả năng mở rộng theo logarit hạn chế đáng kể tác động này. Bạn tuyệt đối không nên thêm vào index tất cả các cột được nhắc đến trong mệnh đề `where`; thay vào đó, chỉ nên chủ đích dùng index filter predicate để giảm khối lượng dữ liệu tại một bước thực thi sớm hơn.

<!-- page 125 -->
