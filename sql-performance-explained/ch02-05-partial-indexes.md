## Partial index

Cho đến nay, chúng ta mới chỉ thảo luận nên thêm những *cột* nào vào một index. Với *partial index* (PostgreSQL) hoặc *filtered index* (SQL Server), bạn còn có thể chỉ định những *hàng* nào được đưa vào index.

> **Thận trọng**
>
> Oracle Database có một cách tiếp cận riêng đối với partial index. Phần tiếp theo giải thích cách tiếp cận đó dựa trên nội dung của phần này.

Partial index hữu ích cho các điều kiện `where` thường dùng có sử dụng giá trị hằng số, chẳng hạn mã trạng thái trong ví dụ sau:

```
SELECT message
  FROM messages
 WHERE processed = 'N'
   AND receiver  = ?
```

Những truy vấn như thế này rất phổ biến trong các hệ thống hàng đợi. Truy vấn lấy tất cả thông điệp chưa được xử lý dành cho một người nhận cụ thể. Các thông điệp đã được xử lý hiếm khi cần đến. Nếu cần, chúng thường được truy cập bằng một tiêu chí cụ thể hơn, chẳng hạn primary key.

Chúng ta có thể tối ưu truy vấn này bằng một index hai cột. Nếu chỉ xét truy vấn này, thứ tự cột không quan trọng vì không có điều kiện phạm vi.

```
CREATE INDEX messages_todo
          ON messages (receiver, processed)
```

Index hoàn thành mục đích của nó, nhưng lại chứa nhiều hàng không bao giờ được tìm kiếm, cụ thể là tất cả thông điệp đã được xử lý. Nhờ khả năng mở rộng theo logarit, index vẫn giúp truy vấn chạy rất nhanh dù lãng phí nhiều dung lượng đĩa.

<!-- page 61 -->

Với partial index, bạn có thể giới hạn index để chỉ chứa các thông điệp chưa được xử lý. Cú pháp cho việc này đơn giản đến bất ngờ: một mệnh đề `where`.

```
CREATE INDEX messages_todo
          ON messages (receiver)
       WHERE processed = 'N'
```

Index chỉ chứa các hàng thỏa mãn mệnh đề `where`. Trong trường hợp cụ thể này, chúng ta thậm chí có thể loại bỏ cột `PROCESSED` vì dù sao giá trị của nó luôn là `'N'`. Điều đó có nghĩa là index giảm kích thước theo hai chiều: theo chiều dọc vì chứa ít hàng hơn; theo chiều ngang do đã loại bỏ một cột.

Vì vậy, index rất nhỏ. Đối với một hàng đợi, điều này thậm chí có thể khiến kích thước index không đổi dù bảng tăng trưởng không giới hạn. Index không chứa tất cả thông điệp mà chỉ chứa những thông điệp chưa được xử lý.

Mệnh đề `where` của partial index có thể phức tạp tùy ý. Hạn chế cơ bản duy nhất liên quan đến các hàm: bạn chỉ có thể sử dụng các hàm xác định, giống như ở mọi nơi khác trong định nghĩa index. Tuy nhiên, SQL Server có các quy tắc hạn chế hơn và không cho phép cả hàm lẫn toán tử `OR` trong các index predicate.

Database có thể sử dụng partial index bất cứ khi nào mệnh đề `where` xuất hiện trong một truy vấn.

> **Suy ngẫm**
>
> Index nhỏ nhất có thể dùng cho truy vấn sau có điểm đặc biệt gì:

```
SELECT message
  FROM messages
 WHERE processed = 'N';
```

<!-- page 62 -->

## `NULL` trong Oracle Database

`NULL` trong SQL thường gây nhầm lẫn. Mặc dù ý tưởng cơ bản của `NULL`—biểu thị dữ liệu bị thiếu—khá đơn giản, nó vẫn có một số điểm đặc biệt. Chẳng hạn, bạn phải dùng `IS NULL` thay vì `= NULL`. Hơn nữa, Oracle Database còn có thêm những điểm khác thường về `NULL`: một mặt vì không phải lúc nào nó cũng xử lý `NULL` theo yêu cầu của tiêu chuẩn, mặt khác vì cách nó xử lý `NULL` trong index rất “đặc biệt”.

Tiêu chuẩn SQL không định nghĩa `NULL` là một giá trị mà là một phần giữ chỗ cho giá trị bị thiếu hoặc chưa biết. Do đó, không giá trị nào có thể là `NULL`. Thay vào đó, Oracle Database coi chuỗi rỗng là `NULL`:

```
   SELECT     '0 IS NULL???' AS "what is NULL?" FROM dual
    WHERE      0 IS NULL
UNION ALL
   SELECT    '0 is not null' FROM dual
    WHERE     0 IS NOT NULL
UNION ALL
   SELECT ''''' IS NULL???'  FROM dual
    WHERE    '' IS NULL
UNION ALL
   SELECT ''''' is not null' FROM dual
    WHERE    '' IS NOT NULL;

what is NULL?
--------------
0 is not null
'' IS NULL???
```

Càng gây nhầm lẫn hơn, thậm chí còn có trường hợp Oracle Database coi `NULL` là chuỗi rỗng:

```
SELECT dummy
     , dummy || ''
     , dummy || NULL
  FROM dual;

D D D
- - -
X X X
```

Nối cột `DUMMY` (luôn chứa `'X'`) với `NULL` lẽ ra phải trả về `NULL`.

<!-- page 63 -->

Khái niệm `NULL` được dùng trong nhiều ngôn ngữ lập trình. Dù bạn xem xét ở đâu, chuỗi rỗng cũng không bao giờ là `NULL`…ngoại trừ trong Oracle Database. Trên thực tế, không thể lưu chuỗi rỗng trong một trường `VARCHAR2`. Nếu bạn thử, Oracle Database chỉ lưu `NULL`.

Điểm đặc biệt này không chỉ kỳ lạ mà còn nguy hiểm. Ngoài ra, sự khác thường về `NULL` của Oracle Database chưa dừng ở đây mà còn tiếp tục với việc đánh index.

### Đánh index cho NULL

Oracle Database không đưa một hàng vào index nếu tất cả các cột được đánh index đều là `NULL`. Điều đó có nghĩa là mọi index đều là một partial index, tương tự như có một mệnh đề `where`:

```
CREATE INDEX idx
          ON tbl (A, B, C, ...)
       WHERE A IS NOT NULL
          OR B IS NOT NULL
          OR C IS NOT NULL
             ...;
```

Hãy xem xét index `EMP_DOB`. Index này chỉ có một cột: `DATE_OF_BIRTH`. Một hàng không có giá trị `DATE_OF_BIRTH` sẽ không được thêm vào index này.

```
INSERT INTO employees ( subsidiary_id, employee_id
                      , first_name   , last_name
                      , phone_number)
               VALUES ( ?, ?, ?, ?, ? );
```

Câu lệnh `insert` không đặt giá trị cho `DATE_OF_BIRTH`, vì vậy giá trị mặc định của nó là `NULL`—do đó, bản ghi không được thêm vào index `EMP_DOB`. Vì thế, index không thể hỗ trợ truy vấn tìm các bản ghi có `DATE_OF_BIRTH` `IS NULL`:

```
SELECT first_name, last_name
  FROM employees
 WHERE date_of_birth IS NULL;

   ----------------------------------------------------
   | Id | Operation         | Name      | Rows | Cost |
   ----------------------------------------------------
   |  0 | SELECT STATEMENT  |           |    1 |  477 |
   |* 1 |  TABLE ACCESS FULL| EMPLOYEES |    1 |  477 |
   ----------------------------------------------------

   Predicate Information (identified by operation id):
   ---------------------------------------------------
      1 - filter("DATE_OF_BIRTH" IS NULL)
```

<!-- page 64 -->

Tuy nhiên, bản ghi vẫn được chèn vào một concatenated index nếu có ít nhất một cột trong index không phải là `NULL`:

```
CREATE INDEX demo_null
          ON employees (subsidiary_id, date_of_birth);
```

Hàng được tạo ở trên được thêm vào index vì `SUBSIDIARY_ID` không phải là `NULL`. Do đó, index này có thể hỗ trợ truy vấn tìm tất cả nhân viên của một công ty con cụ thể không có giá trị `DATE_OF_BIRTH`:

```
SELECT first_name, last_name
  FROM employees
 WHERE subsidiary_id = ?
   AND date_of_birth IS NULL;

--------------------------------------------------------------
| Id | Operation                   | Name      | Rows | Cost |
--------------------------------------------------------------
|  0 | SELECT STATEMENT            |           |    1 |    2 |
|  1 |  TABLE ACCESS BY INDEX ROWID| EMPLOYEES |    1 |    2 |
|* 2 |   INDEX RANGE SCAN          | DEMO_NULL |    1 |    1 |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   2 - access("SUBSIDIARY_ID"=TO_NUMBER(?)
          AND "DATE_OF_BIRTH" IS NULL)
```

Lưu ý rằng index bao phủ toàn bộ mệnh đề `where`; tất cả bộ lọc đều được dùng làm access predicate trong quá trình `INDEX RANGE SCAN`.

Chúng ta có thể mở rộng khái niệm này cho truy vấn ban đầu để tìm tất cả bản ghi có `DATE_OF_BIRTH` `IS NULL`. Để làm được điều đó, cột `DATE_OF_BIRTH` phải là cột ngoài cùng bên trái trong index để có thể được dùng làm access predicate. Mặc dù bản thân truy vấn không cần cột thứ hai trong index, chúng ta vẫn thêm một cột khác không bao giờ có thể là `NULL` để bảo đảm index chứa tất cả các hàng.

<!-- page 65 -->

Chúng ta có thể dùng bất kỳ cột nào có constraint `NOT NULL`, chẳng hạn `SUBSIDIARY_ID`, cho mục đích đó.

Ngoài ra, chúng ta có thể dùng một biểu thức hằng không bao giờ có thể là `NULL`. Cách này bảo đảm index chứa tất cả các hàng, ngay cả khi `DATE_OF_BIRTH` là `NULL`.

```
DROP   INDEX emp_dob;
CREATE INDEX emp_dob ON employees (date_of_birth, '1');
```

Về mặt kỹ thuật, đây là một function-based index. Ví dụ này cũng bác bỏ quan niệm sai lầm rằng Oracle Database không thể đánh index cho `NULL`.

> **Mẹo**
>
> Hãy thêm một cột không thể là `NULL` để đánh index cho `NULL` giống như mọi giá trị khác.

### Constraint `NOT NULL`

Để đánh index cho một điều kiện `IS NULL` trong Oracle Database, index phải có một cột không bao giờ có thể là `NULL`.

Dù vậy, việc không có mục nhập `NULL` vẫn chưa đủ. Database phải chắc chắn rằng một mục nhập `NULL` không bao giờ có thể xuất hiện; nếu không, database phải giả định rằng bảng có những hàng không nằm trong index.

Index sau chỉ hỗ trợ truy vấn nếu cột `LAST_NAME` có constraint `NOT NULL`:

```
DROP INDEX emp_dob;
CREATE INDEX emp_dob_name
          ON employees (date_of_birth, last_name);

SELECT *
  FROM employees
 WHERE date_of_birth IS NULL;

   ---------------------------------------------------------------
   |Id |Operation                   | Name         | Rows | Cost |
   ---------------------------------------------------------------
   | 0 |SELECT STATEMENT            |              |    1 |    3 |
   | 1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES    |    1 |    3 |
   |*2 |  INDEX RANGE SCAN          | EMP_DOB_NAME |    1 |    2 |
   ---------------------------------------------------------------

   Predicate Information (identified by operation id):
   ---------------------------------------------------
      2 - access("DATE_OF_BIRTH" IS NULL)
```

<!-- page 66 -->

Việc loại bỏ constraint `NOT NULL` khiến index không thể được dùng cho truy vấn này:

```
ALTER TABLE employees MODIFY last_name NULL;

SELECT *
  FROM employees
 WHERE date_of_birth IS NULL;

----------------------------------------------------
| Id | Operation         | Name      | Rows | Cost |
----------------------------------------------------
|  0 | SELECT STATEMENT  |           |    1 |  477 |
|* 1 |  TABLE ACCESS FULL| EMPLOYEES |    1 |  477 |
----------------------------------------------------
```

> **Mẹo**
>
> Việc thiếu constraint `NOT NULL` có thể ngăn Oracle Database sử dụng index, đặc biệt đối với các truy vấn `count(*)`.

Ngoài các constraint `NOT NULL`, database còn biết rằng các biểu thức hằng như trong phần trước không thể trở thành `NULL`.

Tuy nhiên, index trên một hàm do người dùng định nghĩa không áp đặt constraint `NOT NULL` lên biểu thức index:

```
   CREATE OR REPLACE FUNCTION blackbox(id IN NUMBER) RETURN NUMBER
   DETERMINISTIC
   IS BEGIN
      RETURN id;
   END;

   DROP INDEX emp_dob_name;
   CREATE INDEX emp_dob_bb
       ON employees (date_of_birth, blackbox(employee_id));

SELECT *
  FROM employees
 WHERE date_of_birth IS NULL;

----------------------------------------------------
| Id | Operation         | Name      | Rows | Cost |
----------------------------------------------------
|  0 | SELECT STATEMENT  |           |    1 |  477 |
|* 1 |  TABLE ACCESS FULL| EMPLOYEES |    1 |  477 |
----------------------------------------------------
```

<!-- page 67 -->

Tên hàm `BLACKBOX` nhấn mạnh thực tế rằng optimizer không hề biết hàm này làm gì. Chúng ta có thể thấy hàm chuyển thẳng giá trị đầu vào sang đầu ra, nhưng đối với database, đó chỉ là một hàm trả về một số. Thuộc tính `NOT NULL` của tham số bị mất. Mặc dù index chắc chắn chứa tất cả các hàng, database không biết điều đó nên không thể dùng index cho truy vấn.

Nếu *bạn biết* hàm không bao giờ trả về `NULL`, như trong ví dụ này, bạn có thể thay đổi truy vấn để thể hiện điều đó:

```
SELECT *
  FROM employees
 WHERE date_of_birth IS NULL
   AND blackbox(employee_id) IS NOT NULL;

-------------------------------------------------------------
|Id |Operation                   | Name       | Rows | Cost |
-------------------------------------------------------------
| 0 |SELECT STATEMENT            |            |    1 |    3 |
| 1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES  |    1 |    3 |
|*2 |  INDEX RANGE SCAN          | EMP_DOB_BB |    1 |    2 |
-------------------------------------------------------------
```

Điều kiện bổ sung trong mệnh đề `where` luôn đúng nên không làm thay đổi kết quả. Tuy vậy, Oracle Database nhận ra rằng theo định nghĩa, bạn chỉ truy vấn những hàng chắc chắn phải nằm trong index.

Đáng tiếc là không có cách nào đánh dấu một hàm không bao giờ trả về `NULL`, nhưng bạn có thể chuyển lời gọi hàm sang một cột ảo (kể từ 11*g*) và đặt constraint `NOT NULL` cho cột này.

```
ALTER TABLE employees ADD bb_expression
      GENERATED ALWAYS AS (blackbox(employee_id)) NOT NULL;

DROP   INDEX emp_dob_bb;
CREATE INDEX emp_dob_bb
    ON employees (date_of_birth, bb_expression);

   SELECT *
     FROM employees
    WHERE date_of_birth IS NULL;

   -------------------------------------------------------------
   |Id |Operation                   | Name       | Rows | Cost |
   -------------------------------------------------------------
   | 0 |SELECT STATEMENT            |            |    1 |    3 |
   | 1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES  |    1 |    3 |
   |*2 |  INDEX RANGE SCAN          | EMP_DOB_BB |    1 |    2 |
   -------------------------------------------------------------
```

<!-- page 68 -->

Oracle Database biết rằng một số hàm nội bộ chỉ trả về `NULL` nếu đầu vào là `NULL`.

```
DROP INDEX emp_dob_bb;

CREATE INDEX emp_dob_upname
    ON employees (date_of_birth, upper(last_name));

SELECT *
  FROM employees
 WHERE date_of_birth IS NULL;

----------------------------------------------------------
|Id |Operation                   | Name           | Cost |
----------------------------------------------------------
| 0 |SELECT STATEMENT            |                |    3 |
| 1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES      |    3 |
|*2 |  INDEX RANGE SCAN          | EMP_DOB_UPNAME |    2 |
----------------------------------------------------------
```

Hàm `UPPER` bảo toàn thuộc tính `NOT NULL` của cột `LAST_NAME`. Tuy nhiên, việc loại bỏ constraint khiến index không thể được dùng:

```
ALTER TABLE employees MODIFY last_name NULL;

SELECT *
  FROM employees
 WHERE date_of_birth IS NULL;

----------------------------------------------------
| Id | Operation         | Name      | Rows | Cost |
----------------------------------------------------
|  0 | SELECT STATEMENT  |           |    1 |  477 |
|* 1 |  TABLE ACCESS FULL| EMPLOYEES |    1 |  477 |
----------------------------------------------------
```

<!-- page 69 -->

### Mô phỏng partial index

Có thể tận dụng cách Oracle Database xử lý `NULL` kỳ lạ trong index để mô phỏng partial index. Để làm vậy, chúng ta chỉ cần dùng `NULL` cho những hàng không nên được đưa vào index.

Để minh họa, chúng ta mô phỏng partial index sau:

```
CREATE INDEX messages_todo
          ON messages (receiver)
       WHERE processed = 'N'
```

Trước tiên, chúng ta cần một hàm chỉ trả về giá trị `RECEIVER` khi giá trị `PROCESSED` là `'N'`.

```
CREATE OR REPLACE
FUNCTION pi_processed(processed CHAR, receiver NUMBER)
RETURN NUMBER
DETERMINISTIC
AS BEGIN
   IF processed IN ('N') THEN
      RETURN receiver;
   ELSE
      RETURN NULL;
   END IF;
END;
/
```

Hàm phải có tính xác định để có thể được dùng trong định nghĩa index.

Bây giờ, chúng ta có thể tạo một index chỉ chứa các hàng có `PROCESSED='N'`.

```
CREATE INDEX messages_todo
          ON messages (pi_processed(processed, receiver));
```

<!-- page 70 -->

Để sử dụng index, bạn phải dùng biểu thức đã được đánh index trong truy vấn:

```
SELECT message
  FROM messages
 WHERE pi_processed(processed, receiver) = ?

----------------------------------------------------------
|Id | Operation                   | Name          | Cost |
----------------------------------------------------------
| 0 | SELECT STATEMENT            |               | 5330 |
| 1 |  TABLE ACCESS BY INDEX ROWID| MESSAGES      | 5330 |
|*2 |   INDEX RANGE SCAN          | MESSAGES_TODO | 5303 |
----------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   2 - access("PI_PROCESSED"("PROCESSED","RECEIVER")=:X)
```

> #### Partial index, Phần II
>
> Kể từ bản phát hành 11*g*, có một cách thứ hai—đáng sợ không kém—để mô phỏng partial index trong Oracle Database bằng cách sử dụng một index partition bị cố ý làm hỏng và tham số `SKIP_UNUSABLE_INDEX`.

<!-- page 71 -->
