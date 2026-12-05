## Đánh index cho ASC, DESC và NULLS FIRST/LAST

Database có thể đọc index theo cả hai chiều. Điều đó có nghĩa là `order by` theo kiểu pipelined cũng khả thi nếu vùng index được quét có thứ tự hoàn toàn ngược lại với thứ tự được chỉ định trong mệnh đề `order by`. Mặc dù các modifier `ASC` và `DESC` trong mệnh đề `order by` có thể ngăn việc thực thi theo kiểu pipelined, hầu hết database đều cung cấp một cách đơn giản để thay đổi thứ tự index, nhờ đó một index có thể được dùng cho `order by` theo kiểu pipelined.

Ví dụ sau đây sử dụng một index theo thứ tự ngược lại. Nó trả về các giao dịch bán hàng kể từ ngày hôm qua, được sắp xếp theo ngày giảm dần và `PRODUCT_ID` giảm dần.

```
SELECT sale_date, product_id, quantity
  FROM sales
 WHERE sale_date >= TRUNC(sysdate) - INTERVAL '1' DAY
 ORDER BY sale_date DESC, product_id DESC;
```

Execution plan cho thấy database đọc index theo chiều giảm dần.

```
---------------------------------------------------------------
|Id |Operation                    | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 |SELECT STATEMENT             |             |  320 |  300 |
| 1 | TABLE ACCESS BY INDEX ROWID | SALES       |  320 |  300 |
|*2 |  INDEX RANGE SCAN DESCENDING| SALES_DT_PR |  320 |    4 |
---------------------------------------------------------------
```

Trong trường hợp này, database dùng cây index để tìm entry khớp *cuối cùng*. Từ đó, nó đi theo chuỗi leaf node “lên trên” như minh họa trong Hình 6.2. Xét cho cùng, đây chính là lý do database dùng một doubly linked list để xây dựng chuỗi leaf node.

Tất nhiên, điều cốt yếu là vùng index được quét phải có thứ tự hoàn toàn ngược lại với thứ tự mà mệnh đề `order by` yêu cầu.

> **Quan trọng**
>
> Database có thể đọc index theo cả hai chiều.

<!-- page 144 -->

**Hình 6.2. Quét index theo chiều ngược lại**

![Hình 6.2. Quét index theo chiều ngược lại](images/fig-06-02.png)

Ví dụ sau đây không đáp ứng điều kiện tiên quyết này vì nó trộn lẫn các modifier `ASC` và `DESC` trong mệnh đề `order by`:

```
SELECT sale_date, product_id, quantity
  FROM sales
 WHERE sale_date >= TRUNC(sysdate) - INTERVAL '1' DAY
 ORDER BY sale_date ASC, product_id DESC;
```

Trước tiên, truy vấn phải trả về các giao dịch bán hàng của ngày hôm qua được sắp xếp theo `PRODUCT_ID` giảm dần, rồi đến các giao dịch bán hàng của hôm nay, cũng theo `PRODUCT_ID` giảm dần. Hình 6.3 minh họa quá trình này. Để lấy các giao dịch bán hàng theo thứ tự yêu cầu, database sẽ phải “nhảy” trong quá trình quét index.

**Hình 6.3. Không thể thực thi order by theo kiểu pipelined**

![Hình 6.3. Không thể thực thi order by theo kiểu pipelined](images/fig-06-03.png)

<!-- page 145 -->

Tuy nhiên, index không có liên kết từ giao dịch bán hàng của ngày hôm qua có `PRODUCT_ID` nhỏ nhất đến giao dịch bán hàng của hôm nay có giá trị lớn nhất. Vì vậy, database không thể dùng index này để tránh một thao tác sắp xếp tường minh.

Đối với những trường hợp như thế này, hầu hết database cung cấp một phương thức đơn giản để điều chỉnh thứ tự index theo mệnh đề `order by`. Cụ thể, điều này có nghĩa là bạn có thể dùng các modifier `ASC` và `DESC` trong phần khai báo index:

```
  DROP INDEX sales_dt_pr;

CREATE INDEX sales_dt_pr
    ON sales (sale_date ASC, product_id DESC);
```

> **Cảnh báo**
>
> Database MySQL bỏ qua các modifier `ASC` và `DESC` trong định nghĩa index.

Giờ đây, thứ tự index tương ứng với mệnh đề `order by`, nhờ vậy database có thể bỏ qua thao tác sắp xếp:

```
---------------------------------------------------------------
|Id | Operation                   | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 | SELECT STATEMENT            |             |  320 |  301 |
| 1 |  TABLE ACCESS BY INDEX ROWID| SALES       |  320 |  301 |
|*2 |   INDEX RANGE SCAN          | SALES_DT_PR |  320 |    4 |
---------------------------------------------------------------
```

Hình 6.4 cho thấy thứ tự index mới. Theo một cách nào đó, việc thay đổi chiều sắp xếp cho cột thứ hai đã hoán đổi hướng của các mũi tên trong hình trước. Điều đó làm cho mũi tên thứ nhất kết thúc tại nơi mũi tên thứ hai bắt đầu, vì vậy index chứa các hàng theo thứ tự mong muốn.

> **Quan trọng**
>
> Khi sử dụng kết hợp các modifier `ASC` và `DESC` trong mệnh đề `order by`, bạn phải định nghĩa index theo cách tương tự để dùng nó cho `order by` theo kiểu pipelined.
>
> Điều này không ảnh hưởng đến khả năng sử dụng index cho mệnh đề `where`.

<!-- page 146 -->

**Hình 6.4. Index có thứ tự kết hợp**

![Hình 6.4. Index có thứ tự kết hợp](images/fig-06-04.png)

Việc đánh index theo `ASC`/`DESC` chỉ cần thiết để sắp xếp từng cột riêng lẻ theo các chiều ngược nhau. Nó không cần thiết để đảo ngược thứ tự của tất cả các cột vì database vẫn có thể đọc index theo chiều giảm dần khi cần—secondary index trên index-organized table là ngoại lệ duy nhất. Secondary index ngầm thêm clustering key vào index mà không cung cấp bất kỳ khả năng nào để chỉ định thứ tự sắp xếp. Nếu cần sắp xếp clustering key theo chiều giảm dần, bạn không có lựa chọn nào khác ngoài việc sắp xếp tất cả các cột còn lại theo chiều giảm dần. Khi đó, database có thể đọc index theo chiều ngược lại để lấy thứ tự mong muốn.

Bên cạnh `ASC` và `DESC`, tiêu chuẩn SQL còn định nghĩa hai modifier ít được biết đến cho mệnh đề `order by`: `NULLS FIRST` và `NULLS LAST`. Khả năng kiểm soát tường minh việc sắp xếp `NULL` đã được đưa vào “gần đây” dưới dạng một phần mở rộng *tùy chọn* trong SQL:2003. Do đó, mức độ hỗ trợ của các database còn hạn chế. Điều này đặc biệt đáng lo ngại vì tiêu chuẩn không định nghĩa chính xác thứ tự sắp xếp của `NULL`. Tiêu chuẩn chỉ quy định rằng tất cả giá trị `NULL` phải xuất hiện cùng nhau sau khi sắp xếp, nhưng không chỉ rõ chúng phải xuất hiện trước hay sau các entry khác. Nói một cách chặt chẽ, để có hành vi được xác định rõ ràng, bạn thực sự cần chỉ định cách sắp xếp `NULL` cho tất cả các cột có thể nhận giá trị null trong mệnh đề `order by`.

Tuy nhiên, thực tế là phần mở rộng tùy chọn này không được SQL Server 2012 hay MySQL 5.6 triển khai. Trái lại, database Oracle đã hỗ trợ việc sắp xếp `NULLS` ngay cả trước khi tính năng này được đưa vào tiêu chuẩn, nhưng đến bản phát hành 11*g* vẫn không chấp nhận nó trong các định nghĩa index. Vì vậy, database Oracle không thể thực hiện `order by` theo kiểu pipelined khi sắp xếp với `NULLS FIRST`. Chỉ database PostgreSQL (kể từ bản phát hành 8.3) hỗ trợ modifier `NULLS` trong cả mệnh đề `order by` lẫn định nghĩa index.

<!-- page 147 -->

Phần tổng quan sau đây tóm tắt các tính năng do những database khác nhau cung cấp.

**Hình 6.5. Ma trận database/tính năng**

![Hình 6.5. Ma trận database/tính năng](images/fig-06-05.png)

<!-- page 148 -->
