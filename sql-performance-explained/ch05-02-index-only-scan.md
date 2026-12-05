## Index-Only Scan

Index-only scan là một trong những phương pháp tinh chỉnh mạnh mẽ nhất. Nó không chỉ tránh truy cập bảng để đánh giá mệnh đề `where`, mà còn tránh truy cập bảng hoàn toàn nếu database có thể tìm thấy các cột được chọn ngay trong index.

Để bao phủ toàn bộ một truy vấn, index phải chứa *tất cả* các cột trong câu lệnh SQL—đặc biệt là cả các cột trong mệnh đề `select` như ví dụ sau:

```
CREATE INDEX sales_sub_eur
    ON sales
     ( subsidiary_id, eur_value );

SELECT SUM(eur_value)
  FROM sales
 WHERE subsidiary_id = ?;
```

Dĩ nhiên, việc lập index cho mệnh đề `where` được ưu tiên hơn các mệnh đề khác. Vì vậy, cột `SUBSIDIARY_ID` nằm ở vị trí đầu tiên để đủ điều kiện làm access predicate.

Execution plan hiển thị index scan mà không có thao tác truy cập bảng (`TABLE ACCESS BY INDEX ROWID`) theo sau.

```
----------------------------------------------------------
| Id  | Operation         | Name          |  Rows | Cost |
----------------------------------------------------------
|   0 | SELECT STATEMENT  |               |     1 |  104 |
|   1 |  SORT AGGREGATE   |               |     1 |      |
|*  2 |   INDEX RANGE SCAN| SALES_SUB_EUR | 40388 |  104 |
----------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   2 - access("SUBSIDIARY_ID"=TO_NUMBER(:A))
```

Index bao phủ toàn bộ truy vấn nên nó còn được gọi là *covering index*.

<!-- page 126 -->

> **Ghi chú**
>
> Nếu một index ngăn được việc truy cập bảng, nó còn được gọi là *covering index*.
>
> Tuy nhiên, thuật ngữ này dễ gây hiểu nhầm vì nghe như thể đó là một thuộc tính của index. Cụm từ index-only scan cho thấy chính xác rằng đây là một thao tác trong execution plan.

Index có một bản sao của cột `EUR_VALUE` nên database có thể sử dụng giá trị được lưu trong index. Không cần truy cập bảng vì index có tất cả thông tin cần thiết để đáp ứng truy vấn.

Index-only scan có thể cải thiện hiệu năng rất lớn. Chỉ cần nhìn vào ước tính số hàng trong execution plan: optimizer dự kiến gom nhóm hơn 40.000 hàng. Điều đó có nghĩa là index-only scan ngăn 40.000 lần lấy dữ liệu từ bảng—nếu mỗi hàng nằm trong một block bảng khác nhau. Nếu index có clustering factor tốt—nghĩa là các hàng tương ứng được phân cụm tốt trong một vài block bảng—lợi ích có thể thấp hơn đáng kể.

Ngoài clustering factor, số hàng được chọn cũng giới hạn mức cải thiện hiệu năng tiềm năng của index-only scan. Ví dụ, nếu bạn chọn một hàng duy nhất, bạn chỉ có thể tiết kiệm một lần truy cập bảng. Xét rằng tree traversal cũng cần lấy một vài block, lần truy cập bảng tiết kiệm được có thể trở nên không đáng kể.

> **Quan trọng**
>
> Lợi thế hiệu năng của index-only scan phụ thuộc vào số lượng hàng được truy cập và clustering factor của index.

Index-only scan là một chiến lược lập index quyết liệt. Đừng thiết kế index cho index-only scan chỉ dựa trên phỏng đoán vì việc đó sử dụng bộ nhớ không cần thiết và làm tăng công sức bảo trì cho các câu lệnh `update`. Xem Chương 8, “*Sửa đổi dữ liệu*”. Trong thực tế, trước tiên bạn nên lập index mà chưa xét đến mệnh đề `select` và chỉ mở rộng index nếu cần.

<!-- page 127 -->

Index-only scan cũng có thể gây ra những bất ngờ khó chịu, chẳng hạn khi chúng ta giới hạn truy vấn ở các giao dịch bán hàng gần đây:

```
SELECT SUM(eur_value)
  FROM sales
 WHERE subsidiary_id = ?
   AND sale_date > ?;
```

Nếu không xem execution plan, người ta có thể kỳ vọng truy vấn chạy nhanh hơn vì nó chọn ít hàng hơn. Tuy nhiên, mệnh đề `where` tham chiếu đến một cột không có trong index nên database phải truy cập bảng để tải cột này.

```
--------------------------------------------------------------
|Id | Operation                    | Name      | Rows  |Cost |
--------------------------------------------------------------
| 0 | SELECT STATEMENT             |           |     1 | 371 |
| 1 |  SORT AGGREGATE              |           |     1 |     |
|*2 |   TABLE ACCESS BY INDEX ROWID| SALES     |  2019 | 371 |
|*3 |    INDEX RANGE SCAN          | SALES_DATE| 10541 |  30 |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   2 - filter("SUBSIDIARY_ID"=TO_NUMBER(:A))
   3 - access("SALE_DATE">:B)
```

Truy cập bảng làm tăng thời gian phản hồi mặc dù truy vấn chọn ít hàng hơn. Yếu tố liên quan không phải là truy vấn trả về bao nhiêu hàng mà là database phải kiểm tra bao nhiêu hàng để tìm ra chúng.

> **Cảnh báo**
>
> Việc mở rộng mệnh đề `where` có thể gây ra hành vi hiệu năng “phi logic”. Hãy kiểm tra execution plan trước khi mở rộng truy vấn.

Nếu một index không còn có thể được dùng cho index-only scan, optimizer sẽ chọn execution plan tốt thứ hai. Điều đó có nghĩa là optimizer có thể chọn một execution plan hoàn toàn khác hoặc, như trên, một execution plan tương tự với index khác. Trong trường hợp này, nó sử dụng một index trên `SALE_DATE`, được giữ lại từ chương trước.

<!-- page 128 -->

Từ góc nhìn của optimizer, index này có hai lợi thế so với `SALES_SUB_EUR`. Optimizer cho rằng bộ lọc trên `SALE_DATE` có tính chọn lọc cao hơn bộ lọc trên `SUBSIDIARY_ID`. Bạn có thể thấy điều đó trong cột “Rows” tương ứng của hai execution plan gần nhất (khoảng 10.000 so với 40.000). Tuy nhiên, các ước tính này hoàn toàn tùy ý vì truy vấn sử dụng bind parameter. Ví dụ, điều kiện `SALE_DATE` có thể chọn toàn bộ bảng khi được cung cấp ngày của giao dịch bán hàng đầu tiên.

Lợi thế thứ hai của index `SALES_DATE` là nó có clustering factor tốt hơn. Đây là lý do hợp lệ vì bảng `SALES` chỉ tăng trưởng theo trình tự thời gian. Các hàng mới luôn được nối vào cuối bảng miễn là không có hàng nào bị xóa. Vì vậy, thứ tự bảng tương ứng với thứ tự index do cả hai gần như được sắp xếp theo trình tự thời gian—index có clustering factor tốt.

Khi sử dụng index có clustering factor tốt, các hàng được chọn trong bảng được lưu gần nhau nên database chỉ cần đọc một vài block bảng để lấy tất cả các hàng. Khi dùng index này, truy vấn có thể đủ nhanh mà không cần index-only scan. Trong trường hợp đó, chúng ta nên loại bỏ lại các cột không cần thiết khỏi index kia.

> **Ghi chú**
>
> Một số index tự động có clustering factor tốt nên lợi thế hiệu năng của index-only scan là rất nhỏ.

Trong ví dụ cụ thể này, đã có một sự trùng hợp may mắn. Bộ lọc mới trên `SALE_DATE` không chỉ ngăn index-only scan mà đồng thời còn mở ra một đường truy cập mới. Do đó, optimizer có thể hạn chế tác động về hiệu năng của thay đổi này. Tuy nhiên, cũng có thể ngăn index-only scan bằng cách thêm cột vào các mệnh đề khác. Dẫu vậy, việc thêm một cột vào mệnh đề `select` không bao giờ có thể mở ra đường truy cập mới để hạn chế tác động của việc mất index-only scan.

> **Mẹo**
>
> Hãy duy trì các index-only scan của bạn.
>
> Hãy thêm các comment nhắc bạn về một index-only scan và trỏ đến trang này để bất kỳ ai cũng có thể đọc về nó.

<!-- page 129 -->

Function-based index cũng có thể gây ra những bất ngờ khó chịu khi kết hợp với index-only scan. Một index trên `UPPER(last_name)` không thể được dùng cho index-only scan khi chọn cột `LAST_NAME`. Trong phần trước, lẽ ra chúng ta nên lập index trực tiếp cho cột `LAST_NAME` để hỗ trợ bộ lọc `LIKE` và cho phép sử dụng index-only scan khi chọn cột `LAST_NAME`.

> **Mẹo**
>
> Luôn hướng đến việc lập index cho dữ liệu gốc vì đó thường là thông tin hữu ích nhất mà bạn có thể đưa vào index.
>
> Tránh function-based index cho các biểu thức không thể được dùng làm access predicate.

Các truy vấn gom nhóm như truy vấn trình bày ở trên là ứng viên phù hợp cho index-only scan. Chúng truy vấn nhiều hàng nhưng chỉ một vài cột, khiến một index gọn là đủ để hỗ trợ index-only scan. Bạn truy vấn càng nhiều cột thì càng phải thêm nhiều cột vào index để hỗ trợ index-only scan. Vì vậy, với vai trò lập trình viên, bạn chỉ nên chọn những cột thực sự cần.

> **Mẹo**
>
> Tránh `select *` và chỉ lấy những cột bạn cần.

Bên cạnh thực tế rằng lập index cho nhiều hàng cần rất nhiều không gian, bạn cũng có thể chạm đến các giới hạn của database. Hầu hết database áp đặt các giới hạn khá cứng nhắc về số cột trên mỗi index và tổng kích thước của một entry index. Điều đó có nghĩa là bạn không thể lập index cho số lượng cột tùy ý hay cho các cột dài tùy ý. Phần tổng quan sau liệt kê những giới hạn quan trọng nhất. Dù vậy, vẫn có những index bao phủ toàn bộ một bảng như chúng ta sẽ thấy trong phần tiếp theo.

> **Suy ngẫm**
>
> Những truy vấn không chọn bất kỳ cột nào của bảng thường được thực thi bằng index-only scan.
>
> Bạn có thể nghĩ ra một ví dụ có ý nghĩa không?

<!-- page 130 -->

MySQL

MySQL 5.6 với InnoDB giới hạn từng cột riêng lẻ ở 767 byte và tất cả các cột cộng lại ở 3072 byte. Index MyISAM bị giới hạn ở 16 cột và độ dài key tối đa 1000 byte.

MySQL có một tính năng độc đáo gọi là “prefix indexing” (đôi khi còn gọi là “partial indexing”). Điều này có nghĩa là chỉ lập index cho một vài ký tự đầu tiên của cột—vì vậy nó không liên quan đến partial index được mô tả trong Chương 2. Nếu bạn lập index cho một cột vượt quá độ dài cột cho phép (767 byte đối với InnoDB), MySQL tự động cắt ngắn cột cho phù hợp. Đây là lý do câu lệnh `create index` thành công kèm cảnh báo “Specified key was too long; max key length is 767 bytes” nếu bạn vượt quá giới hạn. Điều đó có nghĩa là index không còn chứa bản sao đầy đủ của cột nên chỉ có mức hữu dụng hạn chế đối với index-only scan (tương tự function-based index).

Bạn có thể chủ động sử dụng prefix indexing của MySQL để tránh vượt quá giới hạn tổng độ dài key nếu nhận được thông báo lỗi “Specified key was too long; max key length is [1000/3072] bytes.” Ví dụ sau chỉ lập index cho mười ký tự đầu tiên của cột `LAST_NAME`.

```
CREATE INDEX .. ON employees (last_name(10));
```

Oracle Database

Độ dài tối đa của index key phụ thuộc vào kích thước block và các tham số lưu trữ của index (75% kích thước block database trừ đi một phần chi phí phụ). Một B-tree index bị giới hạn ở 32 cột.

Khi sử dụng Oracle 11*g* với toàn bộ thiết lập mặc định (block 8k), độ dài tối đa của index key là 6398 byte. Vượt quá giới hạn này gây ra thông báo lỗi “ORA-01450: maximum key length (6398) exceeded.”

PostgreSQL

Database PostgreSQL hỗ trợ index-only scan kể từ bản phát hành 9.2.

Độ dài key của B-tree index bị giới hạn ở 2713 byte (được mã hóa cứng, xấp xỉ `BLCKSZ/3`). Thông báo lỗi tương ứng “*index row size ...* *exceeds btree maximum, 2713*” chỉ xuất hiện khi thực thi một câu lệnh `insert` hoặc `update` vượt quá giới hạn. B-tree index có thể chứa tối đa 32 cột.

<!-- page 131 -->

SQL Server

> SQL Server giới hạn độ dài key ở 900 byte và 16 cột key. Tuy vậy, SQL Server có một tính năng cho phép bạn thêm các cột dài tùy ý vào index chỉ nhằm hỗ trợ index-only scan. Để làm điều đó, SQL Server phân biệt giữa cột key và cột nonkey.
>
> Cột key là các cột index như đã thảo luận cho đến đây. Cột nonkey là các cột bổ sung chỉ được lưu trong các leaf node của index. Cột nonkey có thể dài tùy ý nhưng không thể được dùng làm access predicate (seek predicate).
>
> Cột nonkey được định nghĩa bằng từ khóa `include` của lệnh `create index`:

```
 CREATE INDEX empsubupnam
     ON employees
       (subsidiary_id, last_name)
INCLUDE(phone_number, first_name);
```
