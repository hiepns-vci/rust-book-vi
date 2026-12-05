## Các điều kiện bị che khuất

Các phần sau trình bày một số phương pháp phổ biến để che khuất điều kiện. Điều kiện bị che khuất là các mệnh đề `where` được viết theo cách ngăn cản việc sử dụng index đúng cách. Phần này tập hợp những anti-pattern mà mọi lập trình viên (developer) đều nên biết và tránh.

### Kiểu ngày tháng

Phần lớn trường hợp che khuất đều liên quan đến kiểu `DATE`. Oracle database đặc biệt dễ gặp vấn đề này vì chỉ có một kiểu `DATE` duy nhất và kiểu này luôn bao gồm cả thành phần thời gian.

Việc dùng hàm `TRUNC` để loại bỏ thành phần thời gian đã trở thành thông lệ. Thực ra, hàm này không loại bỏ thời gian mà đặt thời gian về nửa đêm, vì Oracle database không có kiểu `DATE` thuần túy. Để bỏ qua thành phần thời gian khi tìm kiếm, bạn có thể dùng hàm `TRUNC` ở cả hai vế của phép so sánh, chẳng hạn để tìm doanh số của ngày hôm qua:

```
SELECT ...
  FROM sales
 WHERE TRUNC(sale_date) = TRUNC(sysdate - INTERVAL '1' DAY)
```

Đây là một câu lệnh hoàn toàn hợp lệ và chính xác, nhưng nó không thể sử dụng đúng cách index trên `SALE_DATE`. Nguyên nhân giống như phần “Tìm kiếm không phân biệt chữ hoa chữ thường bằng `UPPER` hoặc `LOWER`” ở trang 24; `TRUNC(sale_date)` hoàn toàn khác với `SALE_DATE` — các hàm là những hộp đen đối với database.

Có một giải pháp khá đơn giản cho vấn đề này: function-based index.

```
CREATE INDEX index_name
          ON table_name (TRUNC(sale_date))
```

Tuy nhiên, khi đó bạn phải luôn dùng `TRUNC(date_column)` trong mệnh đề `where`. Nếu sử dụng không nhất quán — lúc có `TRUNC`, lúc không — thì bạn cần hai index!

<!-- page 72 -->

Vấn đề này cũng xảy ra với các database có kiểu ngày tháng thuần túy nếu bạn tìm kiếm trong một khoảng thời gian dài hơn, như truy vấn MySQL sau đây:

```
SELECT ...
  FROM sales
 WHERE DATE_FORMAT(sale_date, "%Y-%M")
     = DATE_FORMAT(now()    , "%Y-%M')
```

Truy vấn sử dụng định dạng ngày tháng chỉ chứa năm và tháng: một lần nữa, đây là truy vấn hoàn toàn chính xác nhưng gặp cùng vấn đề như trước. Tuy nhiên, giải pháp ở trên không áp dụng được trong trường hợp này vì MySQL không có function-based index.

Giải pháp thay thế là dùng điều kiện phạm vi tường minh. Đây là giải pháp tổng quát, hoạt động với mọi database:

```
SELECT ...
  FROM sales
 WHERE sale_date BETWEEN quarter_begin(?)
                     AND quarter_end(?)
```

Nếu đã làm bài tập, có lẽ bạn nhận ra mẫu này từ bài tập về tất cả nhân viên 42 tuổi.

Một index trực tiếp trên `SALE_DATE` là đủ để tối ưu truy vấn này. Các hàm `QUARTER_BEGIN` và `QUARTER_END` tính ngày biên. Phép tính có thể hơi phức tạp vì toán tử `between` luôn bao gồm các giá trị biên. Do đó, hàm `QUARTER_END` phải trả về một timestamp ngay trước ngày đầu tiên của quý tiếp theo nếu `SALE_DATE` có thành phần thời gian. Logic này có thể được ẩn trong hàm.

Các ví dụ ở những trang tiếp theo trình bày cách triển khai các hàm `QUARTER_BEGIN` và `QUARTER_END` cho nhiều database khác nhau.

<!-- page 73 -->

MySQL

```
CREATE FUNCTION quarter_begin(dt DATETIME)
RETURNS DATETIME DETERMINISTIC
RETURN CONVERT
       (
         CONCAT
         ( CONVERT(YEAR(dt),CHAR(4))
         , '-'
         , CONVERT(QUARTER(dt)*3-2,CHAR(2))
         , '-01'
         )
       , datetime
       );

CREATE FUNCTION quarter_end(dt DATETIME)
RETURNS DATETIME DETERMINISTIC
RETURN DATE_ADD
       ( DATE_ADD ( quarter_begin(dt), INTERVAL 3 MONTH )
       , INTERVAL -1 MICROSECOND);
```

Oracle Database

```
CREATE FUNCTION quarter_begin(dt IN DATE)
RETURN DATE
AS
BEGIN
   RETURN TRUNC(dt, 'Q');
END;
/

CREATE FUNCTION quarter_end(dt IN DATE)
RETURN DATE
AS
BEGIN
   -- the Oracle DATE type has seconds resolution
   -- subtract one second from the first
   -- day of the following quarter
   RETURN TRUNC(ADD_MONTHS(dt, +3), 'Q')
        - (1/(24*60*60));
END;
/
```

<!-- page 74 -->

PostgreSQL

```
CREATE FUNCTION quarter_begin(dt timestamp with time zone)
RETURNS timestamp with time zone AS $$
BEGIN
    RETURN date_trunc('quarter', dt);
END;
$$ LANGUAGE plpgsql;

CREATE FUNCTION quarter_end(dt timestamp with time zone)
RETURNS timestamp with time zone AS $$
BEGIN
   RETURN   date_trunc('quarter', dt)
          + interval '3 month'
          - interval '1 microsecond';
END;
$$ LANGUAGE plpgsql;
```

SQL Server

```
CREATE FUNCTION quarter_begin (@dt DATETIME )
RETURNS DATETIME
BEGIN
  RETURN DATEADD (qq, DATEDIFF (qq, 0, @dt), 0)
END
GO

CREATE FUNCTION quarter_end (@dt DATETIME )
RETURNS DATETIME
BEGIN
  RETURN DATEADD
         ( ms
         , -3
         , DATEADD(mm, 3, dbo.quarter_begin(@dt))
         );
END
GO
```

Bạn có thể dùng các hàm phụ trợ tương tự cho những khoảng thời gian khác — phần lớn sẽ ít phức tạp hơn các ví dụ trên, đặc biệt khi dùng điều kiện lớn hơn hoặc bằng (`>=`) và nhỏ hơn (`<`) thay cho toán tử `between`. Tất nhiên, nếu muốn, bạn có thể tính các ngày biên trong ứng dụng.

<!-- page 75 -->

> **Mẹo**
>
> Hãy viết các truy vấn cho khoảng thời gian liên tục dưới dạng điều kiện phạm vi tường minh. Hãy làm như vậy ngay cả với một ngày duy nhất, chẳng hạn đối với Oracle database:

```
    sale_date >= TRUNC(sysdate)
AND sale_date <  TRUNC(sysdate + INTERVAL '1' DAY)
```

Một cách che khuất phổ biến khác là so sánh ngày tháng dưới dạng chuỗi, như trong ví dụ PostgreSQL sau:

```
SELECT ...
  FROM sales
 WHERE TO_CHAR(sale_Date, 'YYYY-MM-DD') = '1970-01-01'
```

Vấn đề một lần nữa nằm ở việc chuyển đổi `DATE_COLUMN`. Những điều kiện như vậy thường được tạo ra do quan niệm rằng bạn không thể truyền các kiểu dữ liệu khác ngoài số và chuỗi vào database. Tuy nhiên, bind parameter hỗ trợ mọi kiểu dữ liệu. Điều đó có nghĩa là, chẳng hạn, bạn có thể dùng một đối tượng `java.util.Date` làm bind parameter. Đây là một lợi ích khác của bind parameter.

Nếu không thể làm như vậy, bạn chỉ cần chuyển đổi giá trị tìm kiếm thay vì cột của bảng:

```
SELECT ...
  FROM sales
 WHERE sale_date = TO_DATE('1970-01-01', 'YYYY-MM-DD')
```

Truy vấn này có thể dùng một index trực tiếp trên `SALE_DATE`. Ngoài ra, nó chỉ chuyển đổi chuỗi đầu vào một lần. Câu lệnh trước đó phải chuyển đổi tất cả ngày tháng được lưu trong bảng rồi mới có thể so sánh chúng với giá trị tìm kiếm.

Dù thực hiện thay đổi nào — dùng bind parameter hay chuyển đổi vế còn lại của phép so sánh — bạn đều có thể dễ dàng gây ra lỗi nếu `SALE_DATE` có thành phần thời gian. Trong trường hợp đó, bạn phải dùng điều kiện phạm vi tường minh:

```
SELECT ...
  FROM sales
 WHERE sale_date >= TO_DATE('1970-01-01', 'YYYY-MM-DD')
   AND sale_date <  TO_DATE('1970-01-01', 'YYYY-MM-DD')
                  + INTERVAL '1' DAY
```

Luôn cân nhắc dùng điều kiện phạm vi tường minh khi so sánh ngày tháng.

<!-- page 76 -->

`LIKE` trên các kiểu ngày tháng

Cách che khuất sau đây đặc biệt khó nhận biết:

```
sale_date LIKE SYSDATE
```

Thoạt nhìn, nó không giống một cách che khuất vì không sử dụng bất kỳ hàm nào.

Tuy nhiên, toán tử `LIKE` bắt buộc thực hiện phép so sánh chuỗi. Tùy theo database, điều này có thể gây lỗi hoặc khiến cả hai vế bị chuyển đổi kiểu ngầm định. Phần “Predicate Information” trong execution plan cho thấy Oracle database xử lý như thế nào:

```
filter( INTERNAL_FUNCTION(SALE_DATE)
   LIKE TO_CHAR(SYSDATE@!))
```

Hàm `INTERNAL_FUNCTION` chuyển đổi kiểu của cột `SALE_DATE`. Một tác dụng phụ là nó cũng ngăn việc sử dụng index trực tiếp trên `DATE_COLUMN`, *giống như bất kỳ hàm nào khác*.

<!-- page 77 -->

### Chuỗi số

Chuỗi số là các số được lưu trong cột văn bản. Mặc dù đây là một cách làm rất tệ, nó không tự động khiến index trở nên vô dụng nếu bạn luôn xử lý dữ liệu đó như chuỗi:

```
SELECT ...
  FROM ...
 WHERE numeric_string = '42'
```

Tất nhiên, câu lệnh này có thể dùng index trên `NUMERIC_STRING`. Tuy nhiên, nếu bạn so sánh nó bằng một số, database không còn có thể dùng điều kiện này làm access predicate.

```
SELECT ...
  FROM ...
 WHERE numeric_string = 42
```

Hãy chú ý rằng dấu nháy bị thiếu. Mặc dù một số database báo lỗi (ví dụ PostgreSQL), nhiều database chỉ thêm một phép chuyển đổi kiểu ngầm định.

```
SELECT ...
  FROM ...
 WHERE TO_NUMBER(numeric_string) = 42
```

Đây cũng là vấn đề giống như trước. Không thể dùng index trên `NUMERIC_STRING` do có lời gọi hàm. Giải pháp cũng giống như trước: không chuyển đổi cột của bảng mà chuyển đổi giá trị tìm kiếm.

```
SELECT ...
  FROM ...
 WHERE numeric_string = TO_CHAR(42)
```

Có thể bạn thắc mắc tại sao database không tự động làm theo cách này? Đó là vì việc chuyển đổi chuỗi thành số luôn cho kết quả không nhập nhằng. Điều này không đúng theo chiều ngược lại. Một số khi được định dạng dưới dạng văn bản có thể chứa khoảng trắng, dấu câu và các số 0 ở đầu. Một giá trị duy nhất có thể được viết theo nhiều cách:

```
42
042
0042
00042
...
```

<!-- page 78 -->

Database không thể biết định dạng số được dùng trong cột `NUMERIC_STRING`, vì vậy nó thực hiện theo chiều ngược lại: database chuyển đổi các chuỗi thành số — đây là phép chuyển đổi không nhập nhằng.

Hàm `TO_CHAR` chỉ trả về một cách biểu diễn số dưới dạng chuỗi. Vì vậy, nó chỉ khớp với chuỗi đầu tiên trong danh sách trên. Nếu dùng `TO_NUMBER`, nó sẽ khớp với tất cả các chuỗi đó. Điều này có nghĩa là hai biến thể không chỉ khác nhau về hiệu năng mà còn khác nhau về ngữ nghĩa!

Việc sử dụng chuỗi số nhìn chung gây nhiều rắc rối: quan trọng nhất là nó gây ra vấn đề hiệu năng do phép chuyển đổi ngầm định, đồng thời tạo ra nguy cơ gặp lỗi chuyển đổi vì số không hợp lệ. Ngay cả truy vấn đơn giản nhất, không dùng bất kỳ hàm nào trong mệnh đề `where`, cũng có thể bị hủy do lỗi chuyển đổi nếu trong bảng chỉ có một số không hợp lệ.

> **Mẹo**
>
> Hãy dùng kiểu số để lưu số.

Lưu ý rằng vấn đề không tồn tại theo chiều ngược lại:

```
SELECT ...
  FROM ...
 WHERE numeric_number = '42'
```

Database sẽ luôn chuyển đổi chuỗi thành số. Nó không áp dụng hàm lên cột có thể đã được đánh index, vì vậy index thông thường vẫn hoạt động. Tuy nhiên, bạn vẫn có thể thực hiện chuyển đổi thủ công theo cách sai:

```
SELECT ...
  FROM ...
 WHERE TO_CHAR(numeric_number) = '42'
```

<!-- page 79 -->

### Kết hợp các cột

Phần này nói về một cách che khuất phổ biến có ảnh hưởng đến concatenated index.

Ví dụ đầu tiên một lần nữa liên quan đến kiểu ngày tháng và thời gian, nhưng theo chiều ngược lại. Truy vấn MySQL sau kết hợp một cột ngày tháng và một cột thời gian để áp dụng bộ lọc phạm vi cho cả hai cột.

```
SELECT ...
  FROM ...
 WHERE ADDTIME(date_column, time_column)
     > DATE_ADD(now(), INTERVAL -1 DAY)
```

Truy vấn chọn tất cả bản ghi trong 24 giờ qua. Truy vấn không thể sử dụng đúng cách concatenated index trên (`DATE_COLUMN`, `TIME_COLUMN`) vì việc tìm kiếm không được thực hiện trên các cột đã đánh index mà trên dữ liệu dẫn xuất.

Bạn có thể tránh vấn đề này bằng cách dùng một kiểu dữ liệu có cả thành phần ngày tháng lẫn thời gian (ví dụ MySQL `DATETIME`). Khi đó, bạn có thể dùng cột này mà không cần gọi hàm:

```
SELECT ...
  FROM ...
 WHERE datetime_column
     > DATE_ADD(now(), INTERVAL -1 DAY)
```

Đáng tiếc là khi gặp vấn đề này, bạn thường không thể thay đổi bảng.

Lựa chọn tiếp theo là function-based index nếu database hỗ trợ — mặc dù giải pháp này có tất cả nhược điểm đã thảo luận trước đó. Với MySQL, dù sao function-based index cũng không phải là một lựa chọn.

Vẫn có thể viết truy vấn sao cho database có thể sử dụng concatenated index trên `DATE_COLUMN`, `TIME_COLUMN` với access predicate — ít nhất là một phần. Để làm vậy, chúng ta thêm một điều kiện phụ trên `DATE_COLUMN`.

```
 WHERE ADDTIME(date_column, time_column)
     > DATE_ADD(now(), INTERVAL -1 DAY)
   AND date_column
    >= DATE(DATE_ADD(now(), INTERVAL -1 DAY))
```

<!-- page 80 -->

Điều kiện mới hoàn toàn dư thừa, nhưng đó là một bộ lọc trực tiếp trên `DATE_COLUMN` có thể được dùng làm access predicate. Mặc dù kỹ thuật này không hoàn hảo, nó thường là một cách xấp xỉ đủ tốt.

> **Mẹo**
>
> Hãy dùng một điều kiện dư thừa trên cột có thứ tự ưu tiên cao nhất khi một điều kiện phạm vi kết hợp nhiều cột.
>
> Với PostgreSQL, nên dùng cú pháp row values được mô tả ở trang 151.

Bạn cũng có thể dùng kỹ thuật này khi lưu ngày tháng và thời gian trong các cột văn bản, nhưng phải dùng các định dạng ngày tháng và thời gian tạo ra thứ tự theo thời gian khi sắp xếp theo thứ tự từ điển, chẳng hạn định dạng do ISO 8601 đề xuất (`YYYY-MM-DD HH:MM:SS`). Ví dụ sau sử dụng hàm `TO_CHAR` của Oracle database cho mục đích đó:

```
SELECT ...
  FROM ...
 WHERE date_string || time_string
     > TO_CHAR(sysdate - 1, 'YYYY-MM-DD HH24:MI:SS')
   AND date_string
    >= TO_CHAR(sysdate - 1, 'YYYY-MM-DD')
```

Chúng ta sẽ gặp lại vấn đề áp dụng điều kiện phạm vi trên nhiều cột trong phần có tiêu đề “Phân trang qua kết quả”. Chúng ta cũng sẽ dùng cùng phương pháp xấp xỉ để giảm nhẹ vấn đề này.

Đôi khi chúng ta gặp trường hợp ngược lại và có thể muốn cố ý che khuất một điều kiện để nó không còn được dùng làm access predicate. Chúng ta đã xem xét vấn đề này khi thảo luận ảnh hưởng của bind parameter đối với điều kiện `LIKE`. Hãy xem ví dụ sau:

```
SELECT last_name, first_name, employee_id
  FROM employees
 WHERE subsidiary_id = ?
   AND last_name LIKE ?
```

Giả sử có một index trên `SUBSIDIARY_ID` và một index khác trên `LAST_NAME`, index nào phù hợp hơn cho truy vấn này?

<!-- page 81 -->

Nếu không biết vị trí của ký tự đại diện trong giá trị tìm kiếm, chúng ta không thể đưa ra câu trả lời có cơ sở. Optimizer không còn lựa chọn nào khác ngoài việc “đoán”. Nếu *bạn biết* luôn có một ký tự đại diện ở đầu, bạn có thể cố ý che khuất điều kiện `LIKE` để optimizer không còn có thể xem xét index trên `LAST_NAME`.

```
SELECT last_name, first_name, employee_id
  FROM employees
 WHERE subsidiary_id = ?
   AND last_name || '' LIKE ?
```

Chỉ cần nối thêm một chuỗi rỗng vào cột `LAST_NAME`. Tuy nhiên, đây là lựa chọn cuối cùng. Chỉ làm vậy khi thật sự cần thiết.

### Logic thông minh

Một trong những tính năng chủ chốt của SQL database là hỗ trợ truy vấn ad-hoc: truy vấn mới có thể được thực thi bất cứ lúc nào. Điều này chỉ khả thi vì query optimizer (query planner) hoạt động trong thời gian chạy; nó phân tích từng câu lệnh khi nhận được và lập tức tạo ra một execution plan hợp lý. Có thể giảm thiểu chi phí do tối ưu hóa trong thời gian chạy bằng bind parameter.

Ý chính của phần nhắc lại này là các database được tối ưu cho dynamic SQL — vì vậy hãy dùng nó nếu bạn cần.

Tuy vậy, có một cách làm được sử dụng rộng rãi nhằm tránh dynamic SQL để ưu tiên static SQL — thường do lầm tưởng rằng “dynamic SQL chậm”. Cách làm này gây hại nhiều hơn lợi nếu database sử dụng shared execution plan cache như DB2, Oracle database hoặc SQL Server.

Để minh họa, hãy hình dung một ứng dụng truy vấn bảng `EMPLOYEES`. Ứng dụng cho phép tìm kiếm theo mã công ty con, mã nhân viên và họ (không phân biệt chữ hoa chữ thường) với bất kỳ tổ hợp nào. Vẫn có thể viết một truy vấn duy nhất bao quát mọi trường hợp bằng cách dùng logic “thông minh”.

<!-- page 82 -->

```
SELECT first_name, last_name, subsidiary_id, employee_id
  FROM employees
 WHERE ( subsidiary_id    = :sub_id OR :sub_id IS NULL )
   AND ( employee_id      = :emp_id OR :emp_id IS NULL )
   AND ( UPPER(last_name) = :name   OR :name   IS NULL )
```

Truy vấn sử dụng bind variable có tên để dễ đọc hơn. Tất cả biểu thức lọc có thể có đều được viết tĩnh trong câu lệnh. Bất cứ khi nào không cần một bộ lọc, bạn chỉ cần dùng `NULL` thay cho giá trị tìm kiếm: logic `OR` sẽ vô hiệu hóa điều kiện đó.

Đây là một câu lệnh SQL hoàn toàn hợp lý. Việc dùng `NULL` thậm chí còn phù hợp với định nghĩa của nó theo logic ba giá trị trong SQL. Tuy nhiên, đây lại là một trong những *anti-pattern tệ nhất về hiệu năng*.

Database không thể tối ưu execution plan cho một bộ lọc cụ thể vì bất kỳ bộ lọc nào cũng có thể bị vô hiệu hóa trong thời gian chạy. Database phải chuẩn bị cho trường hợp xấu nhất — khi tất cả bộ lọc đều bị vô hiệu hóa:

```
----------------------------------------------------
| Id | Operation         | Name      | Rows | Cost |
----------------------------------------------------
|  0 | SELECT STATEMENT  |           |    2 |  478 |
|* 1 |  TABLE ACCESS FULL| EMPLOYEES |    2 |  478 |
----------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
1 - filter((:NAME   IS NULL OR UPPER("LAST_NAME")=:NAME)
       AND (:EMP_ID IS NULL OR "EMPLOYEE_ID"=:EMP_ID)
       AND (:SUB_ID IS NULL OR "SUBSIDIARY_ID"=:SUB_ID))
```

Do đó, database sử dụng full table scan *ngay cả khi có index* *cho từng cột*.

Không phải database không thể xử lý logic “thông minh”. Nó tạo execution plan tổng quát do sử dụng bind parameter để có thể đưa plan vào cache và tái sử dụng với các giá trị khác sau này. Nếu không dùng bind parameter mà ghi các giá trị thực tế vào câu lệnh SQL, optimizer sẽ chọn đúng index cho bộ lọc đang hoạt động:

```
   SELECT first_name, last_name, subsidiary_id, employee_id
     FROM employees
    WHERE( subsidiary_id    = NULL     OR NULL IS NULL )
      AND( employee_id      = NULL     OR NULL IS NULL )
      AND( UPPER(last_name) = 'WINAND' OR 'WINAND' IS NULL )

---------------------------------------------------------------
|Id | Operation                   | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 | SELECT STATEMENT            |             |    1 |    2 |
| 1 |  TABLE ACCESS BY INDEX ROWID| EMPLOYEES   |    1 |    2 |
|*2 |   INDEX RANGE SCAN          | EMP_UP_NAME |    1 |    1 |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
  2 - access(UPPER("LAST_NAME")='WINAND')
```

<!-- page 83 -->

Tuy nhiên, đây không phải là giải pháp. Nó chỉ chứng minh rằng database có thể xử lý những điều kiện này.

> **Cảnh báo**
>
> Việc sử dụng giá trị literal khiến ứng dụng dễ bị tấn công SQL injection và có thể gây ra vấn đề hiệu năng do tăng chi phí tối ưu hóa.

Giải pháp hiển nhiên cho truy vấn động là dynamic SQL. Theo nguyên tắc KISS3, chỉ cần cho database biết bạn cần gì ngay lúc này — và không thêm gì khác.

```
SELECT first_name, last_name, subsidiary_id, employee_id
  FROM employees
 WHERE UPPER(last_name) = :name
```

Lưu ý rằng truy vấn dùng bind parameter.

> **Mẹo**
>
> Hãy dùng dynamic SQL nếu bạn cần các mệnh đề `where` động.
>
> Vẫn phải dùng bind parameter khi tạo dynamic SQL — nếu không, lầm tưởng “dynamic SQL chậm” sẽ trở thành sự thật.

Vấn đề được mô tả trong phần này rất phổ biến. Mọi database sử dụng shared execution plan cache đều có một tính năng để xử lý vấn đề đó — và tính năng này thường tạo ra các vấn đề cùng lỗi mới.

3 http://en.wikipedia.org/wiki/KISS_principle

<!-- page 84 -->

MySQL

MySQL không gặp vấn đề cụ thể này vì hoàn toàn không có execution plan cache. Một yêu cầu tính năng từ năm 2009 thảo luận về tác động của việc lưu execution plan vào cache. Có vẻ optimizer của MySQL đủ đơn giản nên việc lưu execution plan vào cache không mang lại lợi ích.

Oracle Database

Oracle database sử dụng shared execution plan cache (“SQL area”) và chịu ảnh hưởng đầy đủ của vấn đề được mô tả trong phần này.

Oracle giới thiệu tính năng được gọi là *bind peeking* trong bản phát hành 9*i*. Bind peeking cho phép optimizer sử dụng các giá trị bind thực tế của lần thực thi đầu tiên khi chuẩn bị execution plan. Vấn đề của cách tiếp cận này là hành vi không xác định: các giá trị từ lần thực thi đầu tiên ảnh hưởng đến mọi lần thực thi. Execution plan có thể thay đổi mỗi khi database được khởi động lại hoặc, khó dự đoán hơn, khi plan trong cache hết hạn và optimizer tạo lại plan bằng các giá trị khác trong lần tiếp theo câu lệnh được thực thi.

Bản phát hành 11*g* giới thiệu *adaptive cursor sharing* để cải thiện thêm tình hình. Tính năng này cho phép database lưu nhiều execution plan cho cùng một câu lệnh SQL trong cache. Ngoài ra, optimizer xem xét các bind parameter và lưu độ chọn lọc ước tính của chúng cùng với execution plan. Khi cache được truy cập sau đó, độ chọn lọc của các giá trị bind hiện tại phải nằm trong phạm vi độ chọn lọc của một execution plan trong cache thì plan đó mới được tái sử dụng. Nếu không, optimizer tạo một execution plan mới và so sánh nó với các execution plan đã có trong cache cho truy vấn này. Nếu đã có một execution plan như vậy, database thay thế nó bằng execution plan mới cũng bao phủ các ước tính độ chọn lọc của giá trị bind hiện tại. Nếu chưa có, database lưu một biến thể execution plan mới cho truy vấn này vào cache — tất nhiên là cùng với các ước tính độ chọn lọc.

PostgreSQL

Query plan cache của PostgreSQL chỉ hoạt động đối với các câu lệnh đang mở — tức là trong thời gian bạn giữ `PreparedStatement` ở trạng thái mở. Vấn đề được mô tả ở trên chỉ xảy ra khi tái sử dụng một statement handle. Lưu ý rằng JDBC driver của PostgreSQL chỉ kích hoạt cache sau lần thực thi thứ năm.

<!-- page 85 -->

SQL Server

> SQL Server sử dụng tính năng được gọi là *parameter sniffing*. Parameter sniffing cho phép optimizer sử dụng các giá trị bind thực tế của lần thực thi đầu tiên trong quá trình phân tích. Vấn đề của cách tiếp cận này là hành vi không xác định: các giá trị từ lần thực thi đầu tiên ảnh hưởng đến mọi lần thực thi. Execution plan có thể thay đổi mỗi khi database được khởi động lại hoặc, khó dự đoán hơn, khi plan trong cache hết hạn và optimizer tạo lại plan bằng các giá trị khác trong lần tiếp theo câu lệnh được thực thi.
>
> SQL Server 2005 bổ sung các query hint mới để kiểm soát parameter sniffing và việc biên dịch lại tốt hơn. Query hint `RECOMPILE` bỏ qua plan cache cho một câu lệnh được chọn. `OPTIMIZE FOR` cho phép chỉ định các giá trị parameter thực tế chỉ dùng cho việc tối ưu hóa. Cuối cùng, bạn có thể cung cấp toàn bộ execution plan bằng hint `USE PLAN`.
>
> Cách triển khai ban đầu của hint `OPTION(RECOMPILE)` có một lỗi khiến nó không xem xét tất cả bind variable. Cách triển khai mới được giới thiệu cùng SQL Server 2008 lại có một lỗi khác, khiến tình hình trở nên rất khó hiểu. Erland Sommarskog4 đã tổng hợp tất cả thông tin liên quan cho mọi bản phát hành SQL Server.

Mặc dù các phương pháp heuristic có thể cải thiện vấn đề “logic thông minh” ở một mức độ nhất định, chúng thực ra được xây dựng để xử lý những vấn đề của bind parameter liên quan đến histogram của cột và biểu thức `LIKE`.

Phương pháp đáng tin cậy nhất để có được execution plan tốt nhất là tránh các bộ lọc không cần thiết trong câu lệnh SQL.

4 http://www.sommarskog.se/dyn-search-2008.html

<!-- page 86 -->

### Phép toán

Còn một lớp cách che khuất khác vừa có vẻ thông minh vừa ngăn cản việc sử dụng index đúng cách. Thay vì dùng biểu thức logic, cách này sử dụng một phép tính.

Hãy xem câu lệnh sau. Nó có thể dùng index trên `NUMERIC_NUMBER` không?

```
SELECT numeric_number
  FROM table_name
 WHERE numeric_number - 1000 > ?
```

Tương tự, câu lệnh sau có thể dùng index trên `A` và `B` không — bạn có thể chọn thứ tự?

```
SELECT a, b
  FROM table_name
 WHERE 3*a + 5 = b
```

Hãy nhìn các câu hỏi này từ một góc độ khác; nếu đang phát triển một SQL database, bạn có thêm một trình giải phương trình không? Hầu hết nhà cung cấp database chỉ đơn giản trả lời “Không!” và vì vậy, cả hai ví dụ đều không dùng index.

Bạn thậm chí có thể dùng phép toán để cố ý che khuất một điều kiện — như chúng ta đã làm trước đó với tìm kiếm `LIKE` toàn văn. Chẳng hạn, chỉ cần cộng thêm số không:

```
SELECT numeric_number
  FROM table_name
 WHERE numeric_number + 0 = ?
```

Tuy nhiên, chúng ta có thể đánh index các biểu thức này bằng function-based index nếu sử dụng phép tính một cách thông minh và biến đổi mệnh đề `where` như một phương trình:

```
SELECT a, b
  FROM table_name
 WHERE 3*a - b = -5
```

Chúng ta chỉ chuyển các tham chiếu bảng sang một vế và các hằng số sang vế còn lại. Sau đó, chúng ta có thể tạo function-based index cho vế trái của phương trình:

```
CREATE INDEX math ON table_name (3*a - b)
```

<!-- page 87 -->

<!-- page 88 -->
