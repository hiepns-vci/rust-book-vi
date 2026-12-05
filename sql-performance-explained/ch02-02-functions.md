## Hàm

Index trên `LAST_NAME` đã cải thiện đáng kể hiệu năng, nhưng nó yêu cầu bạn phải tìm kiếm bằng đúng kiểu chữ (hoa/thường) như được lưu trong database. Phần này giải thích cách loại bỏ hạn chế đó mà không làm giảm hiệu năng.

> **Ghi chú**
>
> MySQL 5.6 không hỗ trợ function-based index như mô tả bên dưới. Là một giải pháp thay thế, các cột ảo từng được lên kế hoạch cho MySQL 6.0 nhưng cuối cùng chỉ được giới thiệu trong MariaDB 5.2.

### Tìm kiếm không phân biệt chữ hoa chữ thường bằng UPPER hoặc LOWER

Việc bỏ qua kiểu chữ trong mệnh đề `where` rất đơn giản. Ví dụ, bạn có thể chuyển cả hai vế của phép so sánh sang dạng viết hoa toàn bộ:

```
SELECT first_name, last_name, phone_number
  FROM employees
 WHERE UPPER(last_name) = UPPER('winand');
```

Bất kể giá trị tìm kiếm hay cột `LAST_NAME` sử dụng kiểu viết hoa nào, hàm `UPPER` sẽ khiến chúng khớp nhau như mong muốn.

> **Ghi chú**
>
> Một cách khác để so khớp không phân biệt chữ hoa chữ thường là sử dụng một “collation” khác. Các collation mặc định mà SQL Server và MySQL sử dụng không phân biệt chữ hoa với chữ thường—chúng mặc định không phân biệt kiểu chữ.

<!-- page 34 -->

Logic của truy vấn này hoàn toàn hợp lý nhưng execution plan thì không:

```
----------------------------------------------------
| Id | Operation         | Name      | Rows | Cost |
----------------------------------------------------
|  0 | SELECT STATEMENT  |           |   10 |  477 |
|* 1 |  TABLE ACCESS FULL| EMPLOYEES |   10 |  477 |
----------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - filter(UPPER("LAST_NAME")='WINAND')
```

Người bạn cũ full table scan đã quay trở lại. Mặc dù có một index trên `LAST_NAME`, index đó không thể sử dụng được—vì phép tìm kiếm *không* thực hiện trên `LAST_NAME` mà trên `UPPER(LAST_NAME)`. Từ góc nhìn của database, đó là một thứ *hoàn toàn khác*.

Đây là một cái bẫy mà bất kỳ ai trong chúng ta cũng có thể mắc phải. Chúng ta nhận ra ngay mối liên hệ giữa `LAST_NAME` và `UPPER(LAST_NAME)` rồi kỳ vọng database cũng “nhìn thấy” điều đó. Trên thực tế, góc nhìn của optimizer giống thế này hơn:

```
SELECT first_name, last_name, phone_number
  FROM employees
 WHERE BLACKBOX(...) = 'WINAND';
```

Hàm `UPPER` chỉ là một hộp đen. Các tham số truyền vào hàm không có ý nghĩa liên quan vì không tồn tại mối quan hệ tổng quát nào giữa tham số của hàm và kết quả.

> **Mẹo**
>
> Hãy thay tên hàm bằng `BLACKBOX` để hiểu góc nhìn của optimizer.
>
> #### Đánh giá tại thời điểm biên dịch
>
> Optimizer có thể đánh giá biểu thức ở vế phải trong “thời điểm biên dịch” vì nó có tất cả tham số đầu vào. Do đó, execution plan của Oracle (phần “Predicate Information”) chỉ hiển thị dạng viết hoa của giá trị tìm kiếm. Hành vi này rất giống một compiler đánh giá các biểu thức hằng tại thời điểm biên dịch.

<!-- page 35 -->

Để hỗ trợ truy vấn đó, chúng ta cần một index bao phủ giá trị tìm kiếm thực tế. Điều này có nghĩa là chúng ta không cần index trên `LAST_NAME` mà cần index trên `UPPER(LAST_NAME)`:

```
CREATE INDEX emp_up_name
    ON employees (UPPER(last_name));
```

Một index có định nghĩa chứa hàm hoặc biểu thức được gọi là *function-based index (FBI)*. Thay vì sao chép trực tiếp dữ liệu cột vào index, function-based index áp dụng hàm trước rồi đưa kết quả vào index. Vì vậy, index lưu trữ các tên ở dạng viết hoa toàn bộ.

Database có thể sử dụng function-based index nếu biểu thức *chính xác* trong định nghĩa index xuất hiện trong một câu lệnh SQL—như trong ví dụ trên. Execution plan xác nhận điều này:

```
--------------------------------------------------------------
|Id |Operation                   | Name        | Rows | Cost |
--------------------------------------------------------------
| 0 |SELECT STATEMENT            |             |  100 |   41 |
| 1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES   |  100 |   41 |
|*2 |  INDEX RANGE SCAN          | EMP_UP_NAME |   40 |    1 |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
  2 - access(UPPER("LAST_NAME")='WINAND')
```

Đây là một `INDEX RANGE SCAN` thông thường như được mô tả trong Chương 1. Database duyệt B-tree và lần theo chuỗi leaf node. Không có operation hay từ khóa chuyên biệt nào dành cho function-based index.

> **Cảnh báo**
>
> Đôi khi các công cụ ORM sử dụng `UPPER` và `LOWER` mà lập trình viên không biết. Chẳng hạn, Hibernate ngầm chèn một `LOWER` cho các phép tìm kiếm không phân biệt chữ hoa chữ thường.

Execution plan vẫn chưa giống như trong phần trước khi không có `UPPER`; ước lượng số hàng quá cao. Điều đặc biệt kỳ lạ là optimizer dự kiến lấy từ bảng nhiều hàng hơn số hàng mà `INDEX RANGE SCAN` cung cấp ngay từ đầu. Làm sao nó có thể lấy 100 hàng từ bảng nếu lần quét index trước đó chỉ trả về 40 hàng? Câu trả lời là nó không thể. Những ước lượng mâu thuẫn như vậy thường cho thấy có vấn đề với statistics. Trong trường hợp cụ thể này, nguyên nhân là Oracle database không cập nhật statistics của bảng khi tạo index mới (xem thêm “Oracle Statistics for Function-Based Indexes” ở trang 28).

<!-- page 36 -->

Sau khi cập nhật statistics, optimizer tính toán được các ước lượng chính xác hơn:

```
--------------------------------------------------------------
|Id |Operation                   | Name        | Rows | Cost |
--------------------------------------------------------------
| 0 |SELECT STATEMENT            |             |    1 |    3 |
| 1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES   |    1 |    3 |
|*2 |  INDEX RANGE SCAN          | EMP_UP_NAME |    1 |    1 |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
  2 - access(UPPER("LAST_NAME")='WINAND')
```

> **Ghi chú**
>
> “Extended statistics” dành cho các biểu thức và nhóm cột đã được giới thiệu trong Oracle phiên bản 11*g*.

Mặc dù statistics đã cập nhật không cải thiện hiệu năng thực thi trong trường hợp này—dù sao index cũng đã được sử dụng đúng cách—việc kiểm tra các ước lượng của optimizer luôn là một ý hay. Số hàng được xử lý cho mỗi operation (ước lượng cardinality) là một số liệu đặc biệt quan trọng và cũng được hiển thị trong execution plan của SQL Server và PostgreSQL.

> **Mẹo**
>
> Phụ lục A, “*Execution Plans*”, mô tả các ước lượng số hàng trong execution plan của SQL Server và PostgreSQL.

SQL Server không hỗ trợ function-based index như đã mô tả, nhưng cung cấp các cột tính toán có thể dùng thay thế. Để sử dụng tính năng này, trước tiên bạn phải thêm vào bảng một cột tính toán để sau đó có thể tạo index trên cột đó:

```
ALTER TABLE employees ADD last_name_up AS UPPER(last_name);
CREATE INDEX emp_up_name ON employees (last_name_up);
```

SQL Server có thể sử dụng index này bất cứ khi nào biểu thức được đánh index xuất hiện trong câu lệnh. Bạn không cần viết lại truy vấn để sử dụng cột tính toán.

<!-- page 37 -->

### Statistics của Oracle dành cho function-based index

Oracle database duy trì thông tin về số lượng giá trị cột riêng biệt như một phần của statistics của bảng. Những số liệu này được tái sử dụng nếu một cột thuộc nhiều index.

Statistics cho một function-based index (FBI) cũng được lưu ở cấp bảng dưới dạng *cột ảo*. Mặc dù Oracle database tự động thu thập *statistics của index* cho các index mới (kể từ phiên bản 10*g*), nó không cập nhật *statistics của bảng*. Vì lý do này, tài liệu Oracle khuyến nghị cập nhật statistics của bảng sau khi tạo một function-based index:

> Sau khi tạo một function-based index, hãy thu thập statistics cho cả index và bảng cơ sở của nó bằng package `DBMS_STATS`. Những statistics này sẽ cho phép Oracle Database quyết định chính xác khi nào nên sử dụng index.
>
> —Oracle Database SQL Language Reference

Khuyến nghị cá nhân của tôi còn đi xa hơn: sau mỗi thay đổi đối với index, hãy cập nhật statistics cho bảng cơ sở và tất cả index của bảng. Tuy nhiên, việc đó cũng có thể dẫn đến những tác dụng phụ không mong muốn. Hãy phối hợp hoạt động này với các quản trị viên database (DBA) và sao lưu statistics ban đầu.

<!-- page 38 -->

### Hàm do người dùng định nghĩa

Function-based indexing là một cách tiếp cận rất tổng quát. Bên cạnh các hàm như `UPPER`, bạn cũng có thể đánh index các biểu thức như `A + B` và thậm chí sử dụng các hàm do người dùng định nghĩa trong định nghĩa index.

Có một ngoại lệ quan trọng. Ví dụ, không thể tham chiếu đến thời gian hiện tại trong định nghĩa index, dù trực tiếp hay gián tiếp, như trong ví dụ sau.

```
CREATE FUNCTION get_age(date_of_birth DATE)
RETURN NUMBER
AS
BEGIN
  RETURN
    TRUNC(MONTHS_BETWEEN(SYSDATE, date_of_birth)/12);
END;
/
```

Hàm `GET_AGE` sử dụng ngày hiện tại (`SYSDATE`) để tính tuổi dựa trên ngày sinh được cung cấp. Bạn có thể sử dụng hàm này trong mọi phần của một truy vấn SQL, chẳng hạn trong các mệnh đề `select` và `where`:

```
SELECT first_name, last_name, get_age(date_of_birth)
  FROM employees
 WHERE get_age(date_of_birth) = 42;
```

Truy vấn liệt kê tất cả nhân viên 42 tuổi. Sử dụng function-based index là một ý tưởng hiển nhiên để tối ưu hóa truy vấn này, nhưng bạn không thể sử dụng hàm `GET_AGE` trong định nghĩa index vì nó không mang tính *deterministic*. Điều đó có nghĩa là kết quả của lời gọi hàm không hoàn toàn do các tham số của hàm quyết định. Chỉ những hàm luôn trả về cùng một kết quả cho cùng các tham số—tức các hàm mang tính deterministic—mới có thể được đánh index.

Lý do đằng sau hạn chế này rất đơn giản. Khi chèn một hàng mới, database gọi hàm, lưu kết quả vào index và kết quả đó nằm nguyên ở đó, không thay đổi. Không có tiến trình định kỳ nào cập nhật index. Database chỉ cập nhật tuổi được đánh index khi ngày sinh bị thay đổi bởi một câu lệnh `update`. Sau sinh nhật tiếp theo, tuổi được lưu trong index sẽ sai.

<!-- page 39 -->

Ngoài việc *thực sự* mang tính deterministic, PostgreSQL và Oracle database còn yêu cầu các hàm phải được *khai báo* là deterministic khi dùng trong index, vì vậy bạn phải sử dụng từ khóa `DETERMINISTIC` (Oracle) hoặc `IMMUTABLE` (PostgreSQL).

> **Thận trọng**
>
> PostgreSQL và Oracle database tin vào các khai báo `DETERMINISTIC` hoặc `IMMUTABLE`—điều đó có nghĩa là chúng tin tưởng lập trình viên.
>
> Bạn có thể khai báo hàm `GET_AGE` là deterministic và sử dụng nó trong định nghĩa index. Bất kể khai báo đó, hàm vẫn *không* hoạt động như mong muốn vì tuổi được lưu trong index sẽ không tăng theo năm tháng; các nhân viên sẽ không già đi—ít nhất là trong index.

Các ví dụ khác về những hàm không thể được “đánh index” là trình tạo số ngẫu nhiên và các hàm phụ thuộc vào biến môi trường.

> **Suy ngẫm**
>
> Làm thế nào bạn vẫn có thể sử dụng index để tối ưu hóa truy vấn tìm tất cả nhân viên 42 tuổi?

<!-- page 40 -->

### Đánh index quá mức

Nếu khái niệm function-based indexing còn mới với bạn, bạn có thể bị cám dỗ đánh index mọi thứ, nhưng thực tế đây chính là điều cuối cùng bạn nên làm. Lý do là mọi index đều kéo theo công việc bảo trì liên tục. Function-based index đặc biệt phiền toái vì chúng khiến việc tạo ra các *index dư thừa* trở nên rất dễ dàng.

Phép tìm kiếm không phân biệt chữ hoa chữ thường ở trên cũng có thể được triển khai bằng hàm `LOWER`:

```
SELECT first_name, last_name, phone_number
  FROM employees
 WHERE LOWER(last_name) = LOWER('winand');
```

Một index duy nhất không thể hỗ trợ cả hai phương pháp bỏ qua kiểu chữ. Tất nhiên, chúng ta có thể tạo index thứ hai trên `LOWER(last_name)` cho truy vấn này, nhưng điều đó đồng nghĩa database phải duy trì hai index cho mỗi câu lệnh `insert`, `update` và `delete` (xem thêm Chương 8, “*Modifying Data*”). Để một index là đủ, bạn nên nhất quán sử dụng cùng một hàm trong toàn bộ ứng dụng.

> **Mẹo**
>
> Hãy thống nhất access path để một index có thể được nhiều truy vấn sử dụng.
>
> **Mẹo**
>
> Luôn hướng đến việc đánh index dữ liệu gốc vì đó thường là thông tin hữu ích nhất mà bạn có thể đưa vào index.

<!-- page 41 -->
