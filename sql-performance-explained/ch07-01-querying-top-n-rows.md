## Truy vấn các hàng top-N

Truy vấn top-N là những truy vấn giới hạn kết quả ở một số lượng hàng cụ thể. Chúng thường là các truy vấn tìm những mục gần đây nhất hoặc “tốt nhất” trong một tập kết quả. Để thực thi hiệu quả, việc xếp hạng phải được thực hiện bằng một `order by` pipelined.

Cách đơn giản nhất để chỉ lấy những hàng đầu tiên của một truy vấn là lấy các hàng cần thiết rồi đóng câu lệnh. Không may là optimizer không thể biết trước điều đó khi chuẩn bị execution plan. Để chọn execution plan tốt nhất, optimizer phải biết liệu cuối cùng ứng dụng có lấy tất cả các hàng hay không. Trong trường hợp đó, một full table scan với thao tác sắp xếp tường minh có thể cho hiệu năng tốt nhất, mặc dù `order by` pipelined có thể tốt hơn khi chỉ lấy mười hàng, ngay cả khi database phải lấy riêng từng hàng. Điều đó có nghĩa là optimizer phải biết liệu bạn có dừng câu lệnh trước khi lấy tất cả các hàng hay không để nó có thể chọn execution plan tốt nhất.

<!-- page 153 -->

> **Mẹo**
>
> Hãy thông báo cho database bất cứ khi nào bạn không cần tất cả các hàng.

Trong một thời gian dài, tiêu chuẩn SQL không bao gồm yêu cầu này. Phần mở rộng tương ứng (`fetch first`) chỉ mới được đưa vào SQL:2008 và hiện chỉ có trong IBM DB2, PostgreSQL và SQL Server 2012. Một mặt, nguyên nhân là tính năng này là một phần mở rộng không thuộc phần lõi; mặt khác, mỗi database đã cung cấp giải pháp độc quyền riêng của mình trong nhiều năm.

Các ví dụ sau minh họa cách sử dụng những phần mở rộng quen thuộc này bằng việc truy vấn mười giao dịch bán hàng gần đây nhất. Cơ sở luôn giống nhau: lấy *tất cả* giao dịch bán hàng, bắt đầu từ giao dịch gần đây nhất. Cú pháp top-N tương ứng chỉ dừng việc thực thi sau khi lấy mười hàng.

MySQL

> MySQL và PostgreSQL sử dụng mệnh đề `limit` để giới hạn số hàng cần lấy.

```
SELECT *
  FROM sales
 ORDER BY sale_date DESC
 LIMIT 10;
```

Oracle Database

> Oracle database cung cấp pseudo column `ROWNUM`, tự động đánh số các hàng trong tập kết quả. Để sử dụng cột này trong một filter, chúng ta phải bọc truy vấn lại:

```
SELECT *
  FROM (
       SELECT *
         FROM sales
        ORDER BY sale_date DESC
       )
 WHERE rownum <= 10;
```

<!-- page 154 -->

PostgreSQL

> PostgreSQL hỗ trợ phần mở rộng `fetch first` kể từ phiên bản 8.4. Mệnh đề `limit` được sử dụng trước đây vẫn hoạt động như trong ví dụ MySQL.

```
SELECT *
  FROM sales
 ORDER BY sale_date DESC
 FETCH FIRST 10 ROWS ONLY;
```

SQL Server

> SQL Server cung cấp mệnh đề `top` để giới hạn số hàng cần lấy.

```
SELECT TOP 10 *
  FROM sales
 ORDER BY sale_date DESC;
```

> Kể từ bản phát hành 2012, SQL Server cũng hỗ trợ phần mở rộng `fetch first`.

Tất cả các truy vấn SQL trình bày ở trên đều đặc biệt vì các database nhận diện chúng là truy vấn top-N.

> **Quan trọng**
>
> Database chỉ có thể tối ưu hóa một truy vấn cho kết quả một phần nếu biết điều này ngay từ đầu.

Nếu optimizer biết rằng chúng ta chỉ cần mười hàng, nó sẽ ưu tiên sử dụng `order by` pipelined nếu có thể áp dụng:

```
-------------------------------------------------------------
| Operation                     | Name        | Rows | Cost |
-------------------------------------------------------------
| SELECT STATEMENT              |             |   10 |    9 |
|  COUNT STOPKEY                |             |      |      |
|   VIEW                        |             |   10 |    9 |
|    TABLE ACCESS BY INDEX ROWID| SALES       | 1004K|    9 |
|     INDEX FULL SCAN DESCENDING| SALES_DT_PR |   10 |    3 |
-------------------------------------------------------------
```

Execution plan của Oracle cho biết việc kết thúc theo kế hoạch bằng operation `COUNT STOPKEY`. Điều đó có nghĩa là database đã nhận diện cú pháp top-N.

<!-- page 155 -->

> **Mẹo**
>
> Phụ lục A, “*Execution Plan*”, tóm tắt các operation tương ứng cho MySQL, Oracle, PostgreSQL và SQL Server.

Sử dụng đúng cú pháp mới chỉ là một nửa câu chuyện, vì để kết thúc việc thực thi một cách hiệu quả, các operation nền tảng phải được thực thi theo kiểu pipelined. Điều đó có nghĩa là mệnh đề `order by` phải được một index bao phủ, trong ví dụ này là index `SALE_DT_PR` trên `SALE_DATE` và `PRODUCT_ID`. Bằng cách sử dụng index này, database có thể tránh một thao tác sắp xếp tường minh và nhờ đó gửi ngay các hàng đến ứng dụng khi chúng được đọc từ index. Việc thực thi bị dừng sau khi lấy mười hàng, nên database không đọc nhiều hàng hơn số hàng được chọn.

> **Quan trọng**
>
> Một truy vấn top-N pipelined không cần đọc và sắp xếp toàn bộ tập kết quả.

Nếu không có index phù hợp trên `SALE_DATE` cho `order by` pipelined, database phải đọc và sắp xếp toàn bộ bảng. Hàng đầu tiên chỉ được chuyển đến sau khi hàng cuối cùng trong bảng đã được đọc.

```
--------------------------------------------------
| Operation               | Name  | Rows |  Cost |
--------------------------------------------------
| SELECT STATEMENT        |       |   10 | 59558 |
|  COUNT STOPKEY          |       |      |       |
|   VIEW                  |       | 1004K| 59558 |
|    SORT ORDER BY STOPKEY|       | 1004K| 59558 |
|     TABLE ACCESS FULL   | SALES | 1004K|  9246 |
--------------------------------------------------
```

Execution plan này không có `order by` pipelined và gần như chậm ngang với việc dừng thực thi từ phía client. Sử dụng cú pháp top-N vẫn tốt hơn vì database không cần hiện thực hóa toàn bộ kết quả mà chỉ cần mười hàng gần đây nhất. Việc này cần ít bộ nhớ hơn đáng kể. Execution plan của Oracle thể hiện sự tối ưu hóa này bằng modifier `STOPKEY` trên operation `SORT ORDER BY`.

Ưu điểm của một truy vấn top-N pipelined không chỉ bao gồm mức cải thiện hiệu năng tức thời mà còn cả khả năng mở rộng tốt hơn. Nếu không dùng thực thi pipelined, response time của truy vấn top-N này tăng theo kích thước bảng. Tuy nhiên, response time khi dùng thực thi pipelined chỉ tăng theo số hàng được chọn. Nói cách khác, response time của một truy vấn top-N pipelined luôn như nhau; nó gần như không phụ thuộc vào kích thước bảng. Chỉ khi độ sâu B-tree tăng thì truy vấn mới chậm hơn một chút.

<!-- page 156 -->

Hình 7.1 cho thấy khả năng mở rộng của cả hai biến thể khi khối lượng dữ liệu tăng lên. Có thể thấy rõ response time tăng tuyến tính đối với cách thực thi không có `order by` pipelined. Response time của cách thực thi pipelined vẫn không đổi.

**Hình 7.1. Khả năng mở rộng của truy vấn top-N**

![Hình 7.1. Khả năng mở rộng của truy vấn top-N](images/fig-07-01.png)

Mặc dù response time của một truy vấn top-N pipelined không phụ thuộc vào kích thước bảng, nó vẫn tăng theo số hàng được chọn. Vì vậy, response time sẽ tăng gấp đôi khi chọn số hàng gấp đôi. Điều này đặc biệt quan trọng đối với các truy vấn “phân trang” tải thêm kết quả, vì những truy vấn này thường bắt đầu lại từ mục đầu tiên; chúng sẽ đọc những hàng đã được hiển thị trên trang trước rồi loại bỏ chúng trước khi cuối cùng đi đến các kết quả của trang thứ hai. Tuy vậy, vấn đề này cũng có một giải pháp như chúng ta sẽ thấy trong phần tiếp theo.