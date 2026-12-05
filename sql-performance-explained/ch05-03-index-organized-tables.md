## Index-Organized Table

Index-only scan thực thi một câu lệnh SQL chỉ bằng dữ liệu dư thừa được lưu trong index. Dữ liệu gốc trong heap table không cần thiết. Nếu nâng khái niệm đó lên một mức nữa và đưa tất cả các cột vào index, bạn có thể tự hỏi tại sao chúng ta cần heap table.

Một số database thực sự có thể dùng index làm nơi lưu trữ chính của bảng. Oracle Database gọi khái niệm này là *index-organized table (IOT)*, còn các database khác dùng thuật ngữ *clustered index*. Trong phần này, cả hai thuật ngữ được sử dụng tùy theo lúc cần nhấn mạnh đặc điểm của bảng hay của index.

Do đó, index-organized table là một B-tree index không có heap table. Điều này mang lại hai lợi ích: (1) tiết kiệm không gian cho cấu trúc heap; (2) mọi lần truy cập trên clustered index đều tự động là index-only scan. Cả hai lợi ích nghe có vẻ hứa hẹn nhưng khó đạt được trong thực tế.

<!-- page 132 -->

Nhược điểm của index-organized table trở nên rõ ràng khi tạo một index khác trên cùng bảng. Tương tự index thông thường, cái gọi là *secondary index* tham chiếu đến dữ liệu gốc của bảng—được lưu trong clustered index. Ở đó, dữ liệu không được lưu cố định như trong heap table mà có thể di chuyển bất cứ lúc nào để duy trì thứ tự index. Vì vậy, không thể lưu vị trí vật lý của các hàng trong index-organized table vào secondary index. Database phải dùng logical key thay thế.

Các hình sau minh họa một lần tra cứu index để tìm tất cả giao dịch bán hàng vào ngày 23 tháng 5 năm 2012. Để so sánh, trước tiên chúng ta sẽ xem Hình 5.1, minh họa quy trình khi dùng heap table. Việc thực thi gồm hai bước: (1) `INDEX RANGE SCAN`; (2) `TABLE ACCESS BY INDEX ROWID`.

**Hình 5.1. Truy cập dựa trên index trên heap table**

![Hình 5.1. Truy cập dựa trên index trên heap table](images/fig-05-01.png)

Mặc dù truy cập bảng có thể trở thành bottleneck, nó vẫn chỉ cần một thao tác đọc trên mỗi hàng vì index có `ROWID` làm con trỏ trực tiếp đến hàng trong bảng. Database có thể tải ngay hàng từ heap table vì index có vị trí chính xác của hàng đó. Tuy nhiên, tình hình thay đổi khi sử dụng secondary index trên index-organized table. Secondary index không lưu con trỏ vật lý (`ROWID`) mà chỉ lưu các giá trị key của clustered index—được gọi là *clustering key*. Thông thường, đó là primary key của index-organized table.

<!-- page 133 -->

Truy cập secondary index không trả về `ROWID` mà trả về logical key để tìm kiếm clustered index. Tuy nhiên, một lần truy cập đơn lẻ không đủ để tìm kiếm clustered index—việc này cần một tree traversal hoàn chỉnh. Điều đó có nghĩa là truy cập bảng thông qua secondary index sẽ tìm kiếm hai index: secondary index một lần (`INDEX RANGE SCAN`), sau đó là clustered index *cho mỗi hàng* tìm thấy trong secondary index (`INDEX UNIQUE SCAN`).

**Hình 5.2. Secondary index trên IOT**

![Hình 5.2. Secondary index trên IOT](images/fig-05-02.png)

Hình 5.2 cho thấy rõ B-tree của clustered index nằm giữa secondary index và dữ liệu bảng.

Truy cập index-organized table thông qua secondary index rất kém hiệu quả, và có thể ngăn điều này bằng chính cách người ta ngăn truy cập bảng trên heap table: sử dụng index-only scan—trong trường hợp này được mô tả chính xác hơn là “secondary-index-only scan”. Lợi thế hiệu năng của index-only scan thậm chí còn lớn hơn vì nó không chỉ ngăn một lần truy cập đơn lẻ mà ngăn toàn bộ một `INDEX UNIQUE SCAN`.

> **Quan trọng**
>
> Truy cập index-organized table thông qua secondary index rất kém hiệu quả.

<!-- page 134 -->

Qua ví dụ này, chúng ta cũng có thể thấy database tận dụng mọi dữ liệu dư thừa mà nó có. Hãy nhớ rằng secondary index lưu clustering key cho mỗi entry index. Do đó, chúng ta có thể truy vấn clustering key từ secondary index mà không cần truy cập index-organized table:

```
SELECT sale_id
  FROM sales_iot
 WHERE sale_date = ?;

-------------------------------------------------
| Id | Operation        | Name           | Cost |
-------------------------------------------------
|  0 | SELECT STATEMENT |                |    4 |
|* 1 |  INDEX RANGE SCAN| SALES_IOT_DATE |    4 |
-------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - access("SALE_DATE"=:DT)
```

Bảng `SALES_IOT` là một index-organized table dùng `SALE_ID` làm clustering key. Mặc dù index `SALE_IOT_DATE` chỉ nằm trên cột `SALE_DATE`, nó vẫn có một bản sao của clustering key `SALE_ID` nên có thể đáp ứng truy vấn chỉ bằng secondary index.

Khi chọn các cột khác, database phải chạy một `INDEX UNIQUE SCAN` trên clustered index cho mỗi hàng:

```
SELECT eur_value
  FROM sales_iot
 WHERE sale_date = ?;

---------------------------------------------------
| Id  | Operation         | Name           | Cost |
---------------------------------------------------
|   0 | SELECT STATEMENT  |                |   13 |
|*  1 |  INDEX UNIQUE SCAN| SALES_IOT_PK   |   13 |
|*  2 |   INDEX RANGE SCAN| SALES_IOT_DATE |    4 |
---------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - access("SALE_DATE"=:DT)
   2 - access("SALE_DATE"=:DT)
```

<!-- page 135 -->

Xét cho cùng, index-organized table và clustered index không hữu ích như vẻ bề ngoài. Những cải thiện hiệu năng trên clustered index dễ dàng bị mất khi sử dụng secondary index. Clustering key thường dài hơn `ROWID`, khiến secondary index lớn hơn so với trên heap table và thường triệt tiêu phần không gian tiết kiệm được nhờ bỏ heap table. Điểm mạnh của index-organized table và clustered index chủ yếu giới hạn ở các bảng không cần index thứ hai. Heap table có lợi thế là cung cấp một bản sao chính cố định, có thể được tham chiếu dễ dàng.

> **Quan trọng**
>
> Các bảng chỉ có một index được triển khai tốt nhất dưới dạng clustered index hoặc index-organized table.
>
> Các bảng có nhiều index hơn thường có thể hưởng lợi từ heap table. Bạn vẫn có thể dùng index-only scan để tránh truy cập bảng. Cách này mang lại hiệu năng `select` của clustered index mà không làm chậm các index khác.

Mức độ hỗ trợ index-organized table và clustered index giữa các database rất thiếu nhất quán. Phần tổng quan ở trang sau giải thích những đặc điểm riêng quan trọng nhất.

> #### Tại sao secondary index không có ROWID
>
> Một con trỏ trực tiếp đến hàng trong bảng cũng là điều đáng mong muốn đối với secondary index. Nhưng điều đó chỉ có thể thực hiện nếu hàng trong bảng giữ nguyên tại vị trí lưu trữ cố định. Thật không may, điều đó không thể xảy ra nếu hàng là một phần của cấu trúc index được duy trì theo thứ tự. Việc giữ thứ tự index đôi khi đòi hỏi phải di chuyển các hàng. Điều này cũng đúng với những thao tác không tác động đến bản thân hàng. Ví dụ, một câu lệnh `insert` có thể chia tách leaf node để tạo không gian cho entry mới. Điều đó có nghĩa là một số entry được chuyển sang một block dữ liệu mới ở vị trí khác.
>
> Mặt khác, heap table không duy trì các hàng theo bất kỳ thứ tự nào. Database lưu entry mới vào bất kỳ nơi nào tìm thấy đủ không gian. Sau khi được ghi, dữ liệu không di chuyển trong heap table.

<!-- page 136 -->

MySQL

Storage engine MyISAM chỉ dùng heap table trong khi engine InnoDB luôn dùng clustered index. Điều đó có nghĩa là bạn không trực tiếp có quyền lựa chọn.

Oracle Database

Oracle Database dùng heap table theo mặc định. Có thể tạo index-organized table bằng mệnh đề `ORGANIZATION INDEX`:

```
CREATE TABLE (
   id    NUMBER NOT NULL PRIMARY KEY,
   [...]
) ORGANIZATION INDEX;
```

Oracle Database luôn dùng primary key làm clustering key.

PostgreSQL

PostgreSQL chỉ dùng heap table.

Tuy nhiên, bạn có thể dùng mệnh đề `CLUSTER` để căn chỉnh nội dung của heap table theo một index.

SQL Server

Theo mặc định, SQL Server dùng clustered index (index-organized table) với primary key làm clustering key. Tuy vậy, bạn có thể dùng các cột bất kỳ làm clustering key—kể cả các cột không unique.

Để tạo heap table, bạn phải dùng mệnh đề `NONCLUSTERED` trong phần định nghĩa primary key:

```
CREATE TABLE (
   id    NUMBER NOT NULL,
   [...]
   CONSTRAINT pk PRIMARY KEY NONCLUSTERED (id)
);
```

Việc xóa clustered index sẽ chuyển bảng thành heap table.

Hành vi mặc định của SQL Server thường gây ra vấn đề hiệu năng khi sử dụng secondary index.

<!-- page 137 -->

<!-- page 138 -->
