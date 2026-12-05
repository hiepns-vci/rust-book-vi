## Duyệt qua kết quả theo trang

Sau khi triển khai một truy vấn top-N pipelined để truy xuất trang đầu tiên một cách hiệu quả, bạn thường cũng cần một truy vấn khác để lấy các trang tiếp theo. Thách thức phát sinh là truy vấn đó phải bỏ qua các hàng của những trang trước. Có hai phương pháp khác nhau để giải quyết thách thức này: thứ nhất là *offset method*, phương pháp đánh số các hàng từ đầu và dùng một filter trên số hàng này để loại bỏ những hàng đứng trước trang được yêu cầu. Phương pháp thứ hai, mà tôi gọi là *seek method*, tìm mục cuối cùng của trang trước và chỉ lấy những hàng theo sau.

<!-- page 157 -->

Các ví dụ sau trình bày offset method được sử dụng rộng rãi hơn. Ưu điểm chính của phương pháp này là rất dễ xử lý, đặc biệt với những database có từ khóa riêng cho nó (`offset`). Từ khóa này thậm chí còn được đưa vào tiêu chuẩn SQL như một phần của phần mở rộng `fetch first`.

MySQL

> MySQL và PostgreSQL cung cấp mệnh đề `offset` để loại bỏ số hàng đã chỉ định khỏi phần đầu của một truy vấn top-N. Mệnh đề `limit` được áp dụng sau đó.

```
SELECT *
  FROM sales
 ORDER BY sale_date DESC
 LIMIT 10 OFFSET 10;
```

Oracle Database

> Oracle database cung cấp pseudo column `ROWNUM`, tự động đánh số các hàng trong tập kết quả. Tuy nhiên, không thể áp dụng filter lớn hơn hoặc bằng (`>=`) trên pseudo-column này. Để làm được điều đó, trước tiên bạn cần “hiện thực hóa” số hàng bằng cách đổi tên cột với một alias.

```
SELECT *
  FROM ( SELECT tmp.*, rownum rn
           FROM ( SELECT *
                    FROM sales
                   ORDER BY sale_date DESC
                ) tmp
          WHERE rownum <= 20
       )
 WHERE rn > 10;
```

> Hãy lưu ý việc sử dụng alias `RN` cho cận dưới và chính pseudo column `ROWNUM` cho cận trên.

PostgreSQL

> Phần mở rộng `fetch first` cũng định nghĩa một mệnh đề `offset ... rows`. Tuy nhiên, PostgreSQL chỉ chấp nhận `offset` mà không có từ khóa `rows`. Cú pháp `limit/offset` được sử dụng trước đây vẫn hoạt động như trong ví dụ MySQL.

```
SELECT *
  FROM sales
 ORDER BY sale_date DESC
OFFSET 10
 FETCH NEXT 10 ROWS ONLY;
```

<!-- page 158 -->

SQL Server

> SQL Server không có phần mở rộng “offset” cho mệnh đề `top` độc quyền của mình, nhưng đã giới thiệu phần mở rộng `fetch first` trong SQL Server 2012 (“Denali”). Mệnh đề `offset` là bắt buộc mặc dù tiêu chuẩn định nghĩa nó là một phần bổ sung tùy chọn.

```
SELECT *
  FROM sales
 ORDER BY sale_date DESC
OFFSET 10 ROWS
 FETCH NEXT 10 ROWS ONLY;
```

Bên cạnh tính đơn giản, một ưu điểm khác của phương pháp này là bạn chỉ cần offset của hàng để lấy một trang bất kỳ. Dù vậy, database phải đếm tất cả các hàng từ đầu cho đến khi đi đến trang được yêu cầu. Hình 7.2 cho thấy phạm vi index được quét trở nên lớn hơn khi lấy thêm nhiều trang.

**Hình 7.2. Truy cập bằng offset method**

![Hình 7.2. Truy cập bằng offset method](images/fig-07-02.png)

Điều này có hai nhược điểm: (1) các trang bị xê dịch khi có giao dịch bán hàng mới được chèn vào vì việc đánh số luôn được thực hiện lại từ đầu; (2) response time tăng lên khi duyệt lùi xa hơn.

Seek method tránh được cả hai vấn đề vì nó dùng các *giá trị* của trang trước làm ranh giới. Điều đó có nghĩa là nó tìm những giá trị phải *đứng sau* mục cuối cùng của trang trước. Có thể biểu diễn việc này bằng một mệnh đề `where` đơn giản. Nói theo cách ngược lại: seek method đơn giản là không chọn các giá trị đã được hiển thị.

<!-- page 159 -->

Ví dụ tiếp theo trình bày seek method. Để minh họa, chúng ta sẽ bắt đầu với giả định rằng mỗi ngày chỉ có một giao dịch bán hàng. Điều này khiến `SALE_DATE` trở thành một khóa duy nhất. Để chọn các giao dịch bán hàng phải đứng sau một ngày cụ thể, bạn phải dùng điều kiện nhỏ hơn (`<`) do thứ tự sắp xếp giảm dần. Với thứ tự tăng dần, bạn sẽ phải dùng điều kiện lớn hơn (`>`). Mệnh đề `fetch first` chỉ được dùng để giới hạn kết quả ở mười hàng.

```
SELECT *
  FROM sales
 WHERE sale_date < ?
 ORDER BY sale_date DESC
 FETCH FIRST 10 ROWS ONLY;
```

Thay vì một số hàng, bạn dùng giá trị cuối cùng của trang trước để chỉ định cận dưới. Điều này mang lại lợi ích rất lớn về hiệu năng vì database có thể dùng điều kiện `SALE_DATE < ?` để truy cập index. Nghĩa là database thực sự có thể bỏ qua các hàng của những trang trước. Ngoài ra, bạn cũng nhận được kết quả ổn định nếu có các hàng mới được chèn vào.

Dù vậy, phương pháp này không hoạt động nếu có nhiều hơn một giao dịch bán hàng mỗi ngày, như trong Hình 7.2, vì việc dùng ngày cuối cùng của trang đầu tiên (“hôm qua”) sẽ bỏ qua *tất cả* kết quả của ngày hôm qua, chứ không chỉ những kết quả đã hiển thị trên trang đầu tiên. Vấn đề là mệnh đề `order by` không thiết lập một trình tự hàng có tính xác định. Tuy nhiên, đó lại là điều kiện tiên quyết để dùng một điều kiện phạm vi đơn giản cho các điểm ngắt trang.

Nếu không có mệnh đề `order by` mang tính xác định, theo định nghĩa database sẽ không trả về một trình tự hàng có tính xác định. Lý do duy nhất khiến bạn *thường* nhận được một trình tự hàng nhất quán là database *thường* thực thi truy vấn theo cùng một cách. Tuy vậy, trên thực tế database có thể xáo trộn các hàng có cùng `SALE_DATE` mà vẫn đáp ứng mệnh đề `order by`. Trong các bản phát hành gần đây, bạn thực sự có thể nhận được kết quả theo một thứ tự khác sau mỗi lần chạy truy vấn, không phải vì database cố ý xáo trộn kết quả mà vì database có thể sử dụng thực thi truy vấn song song. Điều đó có nghĩa là cùng một execution plan có thể tạo ra một trình tự hàng khác vì các thread thực thi hoàn thành theo thứ tự không xác định.

> **Quan trọng**
>
> Pagination yêu cầu một thứ tự sắp xếp có tính xác định.

<!-- page 160 -->

Ngay cả khi đặc tả chức năng chỉ yêu cầu sắp xếp “theo ngày, mới nhất trước”, chúng ta với tư cách lập trình viên phải bảo đảm mệnh đề `order by` tạo ra một trình tự hàng có tính xác định. Vì mục đích này, chúng ta có thể cần mở rộng mệnh đề `order by` bằng các cột bất kỳ chỉ để bảo đảm có được một trình tự hàng mang tính xác định. Nếu index được dùng cho `order` `by` pipelined có các cột bổ sung, việc thêm chúng vào mệnh đề `order by` là một khởi đầu tốt để chúng ta có thể tiếp tục dùng index này cho `order by` pipelined. Nếu điều đó vẫn không tạo ra thứ tự sắp xếp có tính xác định, chỉ cần thêm bất kỳ cột duy nhất nào và mở rộng index tương ứng.

Trong ví dụ sau, chúng ta mở rộng mệnh đề `order by` và index bằng primary key `SALE_ID` để có được một trình tự hàng mang tính xác định. Hơn nữa, chúng ta phải áp dụng logic “đứng sau” cho cả hai cột *cùng nhau* để có được kết quả mong muốn:

```
CREATE INDEX sl_dtid ON sales (sale_date, sale_id);

SELECT *
  FROM sales
 WHERE (sale_date, sale_id) < (?, ?)
 ORDER BY sale_date DESC, sale_id DESC
 FETCH FIRST 10 ROWS ONLY;
```

Mệnh đề `where` sử dụng cú pháp “row values” ít được biết đến (xem khung có tiêu đề “SQL Row Values”). Cú pháp này kết hợp nhiều giá trị thành một đơn vị logic có thể áp dụng cho các toán tử so sánh thông thường. Tương tự các giá trị vô hướng, điều kiện nhỏ hơn tương ứng với “đứng sau” khi sắp xếp theo thứ tự giảm dần. Điều đó có nghĩa là truy vấn chỉ xem xét những giao dịch bán hàng đứng sau cặp `SALE_DATE`, `SALE_ID` đã cho.

Mặc dù cú pháp row values là một phần của tiêu chuẩn SQL, chỉ có một vài database hỗ trợ nó. SQL Server 2012 (“Denali”) hoàn toàn không hỗ trợ row values. Về nguyên tắc, Oracle database hỗ trợ row values nhưng không thể áp dụng các toán tử phạm vi cho chúng (ORA-01796). MySQL đánh giá các biểu thức row value một cách chính xác nhưng không thể dùng chúng làm access predicate trong khi truy cập index. Tuy nhiên, PostgreSQL hỗ trợ cú pháp row value *và* dùng chúng để truy cập index nếu có index tương ứng.

<!-- page 161 -->

Dù vậy, vẫn có thể dùng một biến thể gần đúng của seek method với các database không hỗ trợ đúng cách row values, mặc dù phép gần đúng này không thanh lịch và hiệu quả bằng row values trong PostgreSQL. Đối với phép gần đúng này, chúng ta phải dùng các phép so sánh “thông thường” để biểu diễn logic cần thiết như trong ví dụ Oracle sau:

```
SELECT *
  FROM ( SELECT *
           FROM sales
          WHERE sale_date <= ?
            AND NOT (sale_date = ? AND sale_id >= ?)
          ORDER BY sale_date DESC, sale_id DESC
       )
 WHERE rownum <= 10;
```

Mệnh đề `where` gồm hai phần. Phần đầu tiên chỉ xem xét `SALE_DATE` và dùng điều kiện nhỏ hơn hoặc bằng (`<=`), nó chọn nhiều hàng hơn mức cần thiết. Phần này của mệnh đề `where` đủ đơn giản để tất cả database có thể dùng nó truy cập index. Phần thứ hai của mệnh đề `where` loại bỏ những hàng dư thừa đã được hiển thị trên trang trước. Khung có tiêu đề “Indexing Equivalent Logic” giải thích lý do mệnh đề `where` được biểu diễn theo cách này.

Execution plan cho thấy database dùng phần đầu tiên của mệnh đề `where` làm access predicate.

```
---------------------------------------------------------------
|Id | Operation                      | Name    |  Rows | Cost |
---------------------------------------------------------------
| 0 | SELECT STATEMENT               |         |    10 |    4 |
|*1 |  COUNT STOPKEY                 |         |       |      |
| 2 |   VIEW                         |         |    10 |    4 |
| 3 |    TABLE ACCESS BY INDEX ROWID | SALES   | 50218 |    4 |
|*4 |     INDEX RANGE SCAN DESCENDING| SL_DTIT |     2 |    3 |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - filter(ROWNUM<=10)
   4 - access("SALE_DATE"<=:SALE_DATE)
       filter("SALE_DATE"<>:SALE_DATE
           OR "SALE_ID"<TO_NUMBER(:SALE_ID))
```

Access predicate trên `SALE_DATE` cho phép database bỏ qua những ngày đã được hiển thị đầy đủ trên các trang trước. Phần thứ hai của mệnh đề `where` chỉ là một filter predicate. Điều đó có nghĩa là database kiểm tra lại một vài mục từ trang trước nhưng loại bỏ chúng ngay lập tức. Hình 7.3 cho thấy access path tương ứng.

<!-- page 162 -->

**Hình 7.3. Truy cập bằng seek method**

![Hình 7.3. Truy cập bằng seek method](images/fig-07-03.png)

> #### Giá trị hàng trong SQL (SQL Row Values)
>
> Bên cạnh các giá trị vô hướng thông thường, tiêu chuẩn SQL cũng định nghĩa cái gọi là *row value constructor*. Chúng “Chỉ định một tập hợp giá trị có thứ tự được tạo thành một hàng hoặc một phần của hàng” [SQL:92, §7.1: &lt;row value constructor&gt;]. Về mặt cú pháp, row value là các danh sách nằm trong dấu ngoặc. Cú pháp này được biết đến nhiều nhất qua cách sử dụng trong câu lệnh `insert`.
>
> Tuy nhiên, việc dùng row value constructor trong mệnh đề `where` ít được biết đến hơn nhưng vẫn hoàn toàn hợp lệ. Trên thực tế, tiêu chuẩn SQL định nghĩa tất cả các toán tử so sánh cho row value constructor. Ví dụ, định nghĩa cho phép toán nhỏ hơn như sau:
>
> `"Rx < Ry"` là đúng khi và chỉ khi RXi = RYi với mọi i < n và RXn < RYn với một n nào đó.
>
> —SQL:92, §8.2.7.2
>
> Trong đó *i* và *n* biểu thị các index vị trí trong danh sách. Điều đó có nghĩa là một row value RX nhỏ hơn RY nếu có bất kỳ giá trị RXn nào nhỏ hơn RYn tương ứng và tất cả các cặp giá trị đứng trước đều bằng nhau (*RXi = RYi;* *với i<n*).
>
> Định nghĩa này khiến biểu thức RX < RY đồng nghĩa với “RX được sắp xếp trước RY”, chính xác là logic chúng ta cần cho seek method.

<!-- page 163 -->

Hình 7.4 so sánh các đặc tính hiệu năng của offset method và seek method. Độ chính xác của phép đo không đủ để nhận thấy sự khác biệt ở phía bên trái biểu đồ, tuy nhiên sự khác biệt có thể thấy rõ từ khoảng trang 20 trở đi.

**Hình 7.4. Khả năng mở rộng khi lấy trang tiếp theo**

![Hình 7.4. Khả năng mở rộng khi lấy trang tiếp theo](images/fig-07-04.png)

Tất nhiên seek method cũng có những nhược điểm, trong đó khó khăn khi xử lý nó là điều quan trọng nhất. Bạn không chỉ phải diễn đạt mệnh đề `where` rất cẩn thận mà còn không thể lấy một trang bất kỳ. Hơn nữa, bạn cần đảo ngược tất cả các phép so sánh và thao tác sắp xếp để thay đổi hướng duyệt. Chính xác hai chức năng này, bỏ qua các trang và duyệt ngược, lại không cần thiết khi dùng cơ chế cuộn vô hạn cho giao diện người dùng.

<!-- page 164 -->

### Index cho logic tương đương

Một điều kiện logic luôn có thể được biểu diễn theo nhiều cách khác nhau. Ví dụ, bạn cũng có thể triển khai logic bỏ qua trình bày ở trên như sau:

```
WHERE (
         (sale_date < ?)
       OR
         (sale_date = ? AND sale_id < ?)
      )
```

Biến thể này chỉ dùng các điều kiện bao gồm và có lẽ dễ hiểu hơn, ít nhất là đối với con người. Database có góc nhìn khác. Chúng không nhận ra rằng mệnh đề `where` chọn tất cả các hàng bắt đầu từ cặp `SALE_DATE`/`SALE_ID` tương ứng, với điều kiện `SALE_DATE` giống nhau ở cả hai nhánh. Thay vào đó, database dùng toàn bộ mệnh đề `where` làm filter predicate. Ít nhất chúng ta có thể kỳ vọng optimizer “tách điều kiện `SALE_DATE <= ?` ra làm nhân tử chung” khỏi hai nhánh or, nhưng không database nào cung cấp khả năng này.

Dù vậy, chúng ta có thể thêm điều kiện dư thừa này theo cách thủ công, mặc dù nó không làm tăng tính dễ đọc:

```
WHERE sale_date <= ?
  AND (
         (sale_date < ?)
       OR
         (sale_date = ? AND sale_id < ?)
      )
```

May mắn là tất cả database đều có thể dùng phần này của mệnh đề `where` làm access predicate. Tuy nhiên, mệnh đề đó thậm chí còn khó hiểu hơn logic gần đúng được trình bày ở trên. Hơn nữa, logic ban đầu tránh được rủi ro phần “không cần thiết” (dư thừa) vô tình bị xóa khỏi mệnh đề `where` về sau.

<!-- page 165 -->