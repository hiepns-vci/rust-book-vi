## Đánh index cho Order By

Các truy vấn SQL có mệnh đề `order by` không cần sắp xếp kết quả một cách tường minh nếu index liên quan đã trả về các hàng theo đúng thứ tự cần thiết. Điều đó có nghĩa là cùng một index được sử dụng cho mệnh đề `where` cũng phải bao phủ mệnh đề `order by`.

Ví dụ, hãy xem xét truy vấn sau đây, truy vấn này chọn các giao dịch bán hàng của ngày hôm qua rồi sắp xếp theo ngày bán và ID sản phẩm:

```
SELECT sale_date, product_id, quantity
  FROM sales
 WHERE sale_date = TRUNC(sysdate) - INTERVAL '1' DAY
 ORDER BY sale_date, product_id;
```

Đã có một index trên `SALE_DATE` có thể được sử dụng cho mệnh đề `where`. Tuy nhiên, database phải thực hiện một thao tác sắp xếp tường minh để đáp ứng mệnh đề `order by`:

```
---------------------------------------------------------------
|Id | Operation                    | Name       | Rows | Cost |
---------------------------------------------------------------
| 0 | SELECT STATEMENT             |            |  320 |   18 |
| 1 |  SORT ORDER BY               |            |  320 |   18 |
| 2 |   TABLE ACCESS BY INDEX ROWID| SALES      |  320 |   17 |
|*3 |    INDEX RANGE SCAN          | SALES_DATE |  320 |    3 |
---------------------------------------------------------------
```

Một `INDEX RANGE SCAN` vốn đã trả về kết quả theo thứ tự của index. Để tận dụng điều này, chúng ta chỉ cần mở rộng định nghĩa index sao cho nó tương ứng với mệnh đề `order by`:

```
  DROP INDEX sales_date;
CREATE INDEX sales_dt_pr ON sales (sale_date, product_id);

---------------------------------------------------------------
|Id | Operation                   | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 | SELECT STATEMENT            |             |  320 |  300 |
| 1 |  TABLE ACCESS BY INDEX ROWID| SALES       |  320 |  300 |
|*2 |   INDEX RANGE SCAN          | SALES_DT_PR |  320 |    4 |
---------------------------------------------------------------
```

<!-- page 140 -->

Thao tác sắp xếp `SORT ORDER BY` đã biến mất khỏi execution plan mặc dù truy vấn vẫn có một mệnh đề `order by`. Database khai thác thứ tự của index và bỏ qua thao tác sắp xếp tường minh.

> **Quan trọng**
>
> Nếu thứ tự của index tương ứng với mệnh đề `order by`, database có thể bỏ qua thao tác sắp xếp tường minh.

Mặc dù execution plan mới có ít thao tác hơn, giá trị cost đã tăng đáng kể vì clustering factor của index mới kém hơn (xem “Clustering Factor được tối ưu tự động” ở trang 133). Tại thời điểm này, chỉ cần lưu ý rằng giá trị cost không phải lúc nào cũng là một chỉ báo tốt về công sức thực thi.

Đối với cách tối ưu này, chỉ cần vùng index được quét được sắp xếp theo mệnh đề `order by`. Vì vậy, cách tối ưu này cũng hoạt động cho chính ví dụ này khi chỉ sắp xếp theo `PRODUCT_ID`:

```
SELECT sale_date, product_id, quantity
  FROM sales
 WHERE sale_date = TRUNC(sysdate) - INTERVAL '1' DAY
 ORDER BY product_id;
```

Trong Hình 6.1, chúng ta có thể thấy `PRODUCT_ID` là tiêu chí sắp xếp duy nhất có liên quan trong vùng index được quét. Do đó, thứ tự của index tương ứng với mệnh đề `order by` trong *vùng index này*, nhờ vậy database có thể bỏ qua thao tác sắp xếp.

**Hình 6.1. Thứ tự sắp xếp trong vùng index liên quan**

![Hình 6.1. Thứ tự sắp xếp trong vùng index liên quan](images/fig-06-01.png)

<!-- page 141 -->

Cách tối ưu này có thể gây ra hành vi không mong đợi khi mở rộng vùng index được quét:

```
SELECT sale_date, product_id, quantity
  FROM sales
 WHERE sale_date >= TRUNC(sysdate) - INTERVAL '1' DAY
 ORDER BY product_id;
```

Truy vấn này không lấy các giao dịch bán hàng *của ngày hôm qua* mà lấy tất cả giao dịch bán hàng *kể từ ngày hôm qua*. Điều đó có nghĩa là truy vấn bao phủ nhiều ngày và quét một vùng index không được sắp xếp hoàn toàn theo `PRODUCT_ID`. Nếu nhìn lại Hình 6.1 và mở rộng vùng được quét xuống phía dưới, chúng ta có thể thấy các giá trị `PRODUCT_ID` nhỏ hơn lại xuất hiện. Vì vậy, database phải dùng một thao tác sắp xếp tường minh để đáp ứng mệnh đề `order by`.

```
---------------------------------------------------------------
|Id |Operation                    | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 |SELECT STATEMENT             |             |  320 |  301 |
| 1 | SORT ORDER BY               |             |  320 |  301 |
| 2 |  TABLE ACCESS BY INDEX ROWID| SALES       |  320 |  300 |
|*3 |   INDEX RANGE SCAN          | SALES_DT_PR |  320 |    4 |
---------------------------------------------------------------
```

Nếu database sử dụng một thao tác sắp xếp trong khi bạn mong đợi việc thực thi theo kiểu pipelined, có thể có hai nguyên nhân: (1) execution plan có thao tác sắp xếp tường minh mang giá trị cost tốt hơn; (2) thứ tự của index trong vùng index được quét không tương ứng với mệnh đề `order by`.

Một cách đơn giản để phân biệt hai trường hợp là dùng toàn bộ định nghĩa index trong mệnh đề `order by`—nghĩa là điều chỉnh truy vấn theo index để loại bỏ nguyên nhân thứ hai. Nếu database vẫn dùng một thao tác sắp xếp tường minh, optimizer ưu tiên plan này do giá trị cost của nó; nếu không, database không thể dùng index cho mệnh đề `order by` ban đầu.

> **Mẹo**
>
> Hãy dùng toàn bộ định nghĩa index trong mệnh đề `order by` để tìm nguyên nhân của một thao tác sắp xếp tường minh.

<!-- page 142 -->

Trong cả hai trường hợp, bạn có thể tự hỏi liệu có thể đạt được việc thực thi `order by` theo kiểu pipelined hay không và bằng cách nào. Để làm điều này, bạn có thể thực thi truy vấn với toàn bộ định nghĩa index trong mệnh đề `order by` rồi kiểm tra kết quả. Bạn thường sẽ nhận ra rằng mình đã hình dung sai về index và thứ tự của index thực sự không đúng như mệnh đề `order by` ban đầu yêu cầu, vì thế database không thể dùng index để tránh một thao tác sắp xếp.

Nếu optimizer ưu tiên một thao tác sắp xếp tường minh vì giá trị cost, nguyên nhân thường là optimizer chọn execution plan tốt nhất cho việc *thực thi đầy đủ* truy vấn. Nói cách khác, optimizer chọn execution plan có thể lấy bản ghi cuối cùng nhanh nhất. Nếu database phát hiện ứng dụng chỉ lấy vài hàng đầu tiên, ngược lại nó có thể ưu tiên một `order by` dùng index. Chương 7, “Kết quả từng phần”, giải thích các phương pháp tối ưu tương ứng.

> #### Clustering Factor được tối ưu tự động
>
> Database Oracle giữ clustering factor ở mức tối thiểu bằng cách xem xét `ROWID` để xác định thứ tự của index. Bất cứ khi nào hai entry của index có cùng giá trị khóa, `ROWID` sẽ quyết định thứ tự cuối cùng của chúng. Do đó, index cũng được sắp xếp theo thứ tự của bảng và vì vậy có clustering factor nhỏ nhất có thể, bởi `ROWID` biểu diễn địa chỉ vật lý của hàng trong bảng.
>
> Khi thêm một cột khác vào index, bạn chèn một tiêu chí sắp xếp mới *trước* `ROWID`. Database có ít quyền tự do hơn trong việc sắp xếp các entry của index theo thứ tự của bảng, vì vậy clustering factor của index chỉ có thể trở nên kém hơn.
>
> Dù vậy, thứ tự của index vẫn có thể gần tương ứng với thứ tự của bảng. Các giao dịch bán hàng trong một ngày có lẽ vẫn được đặt gần nhau trong bảng cũng như trong index—mặc dù trình tự của chúng không còn hoàn toàn giống nhau. Database phải đọc các block của bảng nhiều lần khi sử dụng index `SALE_DT_PR`—nhưng đó vẫn chỉ là những block của bảng giống như trước. Nhờ cache dữ liệu được truy cập thường xuyên, tác động đến hiệu năng có thể thấp hơn đáng kể so với những gì các giá trị cost biểu thị.

<!-- page 143 -->
