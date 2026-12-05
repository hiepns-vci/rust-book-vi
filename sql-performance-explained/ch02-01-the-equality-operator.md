## Toán tử bằng

Toán tử bằng vừa là toán tử SQL đơn giản nhất vừa là toán tử được sử dụng thường xuyên nhất. Tuy vậy, những lỗi lập index ảnh hưởng đến hiệu năng vẫn rất phổ biến, và các mệnh đề `where` kết hợp nhiều điều kiện đặc biệt dễ gặp vấn đề.

Phần này trình bày cách xác minh việc sử dụng index và giải thích cách concatenated index có thể tối ưu hóa các điều kiện kết hợp. Để dễ hiểu, chúng ta sẽ phân tích một truy vấn chậm nhằm thấy được tác động trong thực tế của những nguyên nhân đã giải thích ở Chương 1.

<!-- page 19 -->

### Primary key

Chúng ta bắt đầu với mệnh đề `where` đơn giản nhất nhưng phổ biến nhất: tra cứu theo primary key. Trong các ví dụ xuyên suốt chương này, chúng ta sử dụng bảng `EMPLOYEES` được định nghĩa như sau:

```
CREATE TABLE employees (
   employee_id   NUMBER         NOT NULL,
   first_name    VARCHAR2(1000) NOT NULL,
   last_name     VARCHAR2(1000) NOT NULL,
   date_of_birth DATE           NOT NULL,
   phone_number  VARCHAR2(1000) NOT NULL,
   CONSTRAINT employees_pk PRIMARY KEY (employee_id)
);
```

Database tự động tạo một index cho primary key. Điều đó có nghĩa là cột `EMPLOYEE_ID` có một index, mặc dù không có câu lệnh `create index` nào.

Truy vấn sau sử dụng primary key để lấy tên của một nhân viên:

```
SELECT first_name, last_name
  FROM employees
 WHERE employee_id = 123
```

Mệnh đề `where` không thể khớp với nhiều hàng vì constraint primary key đảm bảo các giá trị `EMPLOYEE_ID` là duy nhất. Database không cần đi theo các leaf node của index mà chỉ cần duyệt cây index. Chúng ta có thể dùng *execution plan* để xác minh:

```
---------------------------------------------------------------
|Id |Operation                   | Name         | Rows | Cost |
---------------------------------------------------------------
| 0 |SELECT STATEMENT            |              |    1 |    2 |
| 1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES    |    1 |    2 |
|*2 |  INDEX UNIQUE SCAN         | EMPLOYEES_PK |    1 |    1 |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   2 - access("EMPLOYEE_ID"=123)
```

<!-- page 20 -->

Execution plan của Oracle hiển thị một `INDEX UNIQUE SCAN`, đây là operation chỉ duyệt cây index. Operation này tận dụng đầy đủ khả năng mở rộng theo hàm logarit của index để tìm entry rất nhanh, gần như không phụ thuộc vào kích thước bảng.

> **Mẹo**
>
> *Execution plan* (đôi khi được gọi là *explain plan* hoặc *query plan*) cho biết các bước database thực hiện để chạy một câu lệnh SQL. Phụ lục A ở trang 165 giải thích cách lấy và đọc execution plan với các database khác.

Sau khi truy cập index, database phải thực hiện thêm một bước để lấy dữ liệu được truy vấn (`FIRST_NAME`, `LAST_NAME`) từ vùng lưu trữ của bảng: operation `TABLE ACCESS BY INDEX ROWID`. Operation này có thể trở thành nút thắt hiệu năng, như đã giải thích trong “Index chậm, Phần I”, nhưng không có rủi ro đó khi kết hợp với một `INDEX UNIQUE SCAN`. Operation này không thể trả về nhiều hơn một entry, nên cũng không thể kích hoạt nhiều hơn một lần truy cập bảng. Điều đó có nghĩa là các thành phần tạo nên một truy vấn chậm không xuất hiện với `INDEX UNIQUE SCAN`.

> #### Primary key không dùng unique index
>
> Primary key không nhất thiết phải dùng unique index; bạn cũng có thể dùng non-unique index. Trong trường hợp đó, database Oracle không dùng `INDEX UNIQUE SCAN` mà dùng operation `INDEX RANGE SCAN`. Tuy nhiên, constraint vẫn duy trì tính duy nhất của các khóa, vì vậy việc tra cứu index trả về nhiều nhất một entry.
>
> Một trong những lý do dùng non-unique index cho primary key là *deferrable constraint*. Khác với constraint thông thường được xác thực trong quá trình thực thi câu lệnh, database trì hoãn việc xác thực deferrable constraint cho đến khi transaction được commit. Deferred constraint là cần thiết khi chèn dữ liệu vào các bảng có quan hệ phụ thuộc vòng.

<!-- page 21 -->

### Concatenated index

Mặc dù database tự động tạo index cho primary key, vẫn có thể tinh chỉnh thủ công nếu khóa gồm nhiều cột. Trong trường hợp đó, database tạo một index trên tất cả các cột của primary key, được gọi là *concatenated index* (còn được gọi là index *multi-column*, *composite* hoặc *combined*). Lưu ý rằng thứ tự cột của concatenated index ảnh hưởng rất lớn đến khả năng sử dụng của nó, vì vậy bạn phải lựa chọn thứ tự này cẩn thận.

Để minh họa, hãy giả sử có một thương vụ sáp nhập công ty. Nhân viên của công ty kia được thêm vào bảng `EMPLOYEES` của chúng ta, khiến bảng lớn gấp mười lần. Chỉ có một vấn đề: `EMPLOYEE_ID` không duy nhất giữa hai công ty. Chúng ta cần mở rộng primary key bằng một mã định danh bổ sung, chẳng hạn ID công ty con. Vì vậy, primary key mới có hai cột: `EMPLOYEE_ID` như trước và `SUBSIDIARY_ID` để thiết lập lại tính duy nhất.

Do đó, index cho primary key mới được định nghĩa như sau:

```
CREATE UNIQUE INDEX employee_pk
    ON employees (employee_id, subsidiary_id);
```

Truy vấn tìm một nhân viên cụ thể phải xét đến toàn bộ primary key, tức là cột `SUBSIDIARY_ID` cũng phải được sử dụng:

```
SELECT first_name, last_name
  FROM employees
 WHERE employee_id   = 123
   AND subsidiary_id = 30;

---------------------------------------------------------------
|Id |Operation                   | Name         | Rows | Cost |
---------------------------------------------------------------
| 0 |SELECT STATEMENT            |              |    1 |    2 |
| 1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES    |    1 |    2 |
|*2 |  INDEX UNIQUE SCAN         | EMPLOYEES_PK |    1 |    1 |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   2 - access("EMPLOYEE_ID"=123 AND "SUBSIDIARY_ID"=30)
```

<!-- page 22 -->

Bất cứ khi nào một truy vấn sử dụng đầy đủ primary key, database có thể dùng `INDEX UNIQUE SCAN`, bất kể index có bao nhiêu cột. Nhưng điều gì xảy ra khi chỉ sử dụng một trong các cột của khóa, chẳng hạn khi tìm tất cả nhân viên của một công ty con?

```
SELECT first_name, last_name
  FROM employees
 WHERE subsidiary_id = 20;

----------------------------------------------------
| Id | Operation         | Name      | Rows | Cost |
----------------------------------------------------
|  0 | SELECT STATEMENT  |           |  106 |  478 |
|* 1 |  TABLE ACCESS FULL| EMPLOYEES |  106 |  478 |
----------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - filter("SUBSIDIARY_ID"=20)
```

Execution plan cho thấy database không dùng index. Thay vào đó, nó thực hiện một `FULL TABLE SCAN`. Vì vậy, database đọc toàn bộ bảng và đối chiếu từng hàng với mệnh đề `where`. Thời gian thực thi tăng theo kích thước bảng: nếu bảng lớn gấp mười lần, `FULL TABLE SCAN` sẽ mất thời gian gấp mười lần. Mối nguy của operation này là nó thường đủ nhanh trong một môi trường phát triển nhỏ, nhưng lại gây ra các vấn đề hiệu năng nghiêm trọng trên production.

> #### Full table scan
>
> Operation `TABLE ACCESS FULL`, còn được gọi là *full table scan*, vẫn có thể là operation hiệu quả nhất trong một số trường hợp, đặc biệt khi lấy một phần lớn của bảng.
>
> Điều này một phần là do bản thân việc tra cứu index có overhead, trong khi operation `TABLE ACCESS FULL` không có overhead này. Nguyên nhân chính là một lần tra cứu index đọc lần lượt từng block vì database không biết block tiếp theo cần đọc là block nào cho đến khi xử lý xong block hiện tại. Dù sao `FULL TABLE SCAN` cũng phải lấy toàn bộ bảng, nên database có thể đọc từng phần lớn hơn trong mỗi lần (*multi-block read*). Mặc dù database đọc nhiều dữ liệu hơn, nó có thể chỉ cần thực hiện ít operation đọc hơn.

<!-- page 23 -->

Database không dùng index vì không thể tùy ý sử dụng từng cột riêng lẻ từ một concatenated index. Xem xét kỹ hơn cấu trúc index sẽ làm rõ điều này.

Concatenated index chỉ là một B-tree index như mọi index khác, lưu dữ liệu được lập index trong một danh sách đã sắp xếp. Database xét từng cột theo vị trí của nó trong định nghĩa index để sắp xếp các entry của index. Cột đầu tiên là tiêu chí sắp xếp chính, còn cột thứ hai chỉ quyết định thứ tự khi hai entry có cùng giá trị ở cột đầu tiên, và cứ tiếp tục như vậy.

> **Quan trọng**
>
> Concatenated index là *một index trải trên nhiều cột*.

Do đó, thứ tự của một index hai cột giống như thứ tự của danh bạ điện thoại: trước tiên sắp xếp theo họ, sau đó theo tên. Điều đó có nghĩa là một index hai cột không hỗ trợ tìm kiếm chỉ theo cột thứ hai; việc này giống như tìm trong danh bạ điện thoại theo tên.

**Hình 2.1. Concatenated index**

![Hình 2.1. Concatenated index](images/fig-02-01.png)

Phần trích index trong Hình 2.1 cho thấy các entry của công ty con 20 không được lưu cạnh nhau. Cũng có thể thấy rằng không có entry nào mang `SUBSIDIARY_ID = 20` trong cây, mặc dù chúng tồn tại trong các leaf node. Vì vậy, cây không có ích cho truy vấn này.

<!-- page 24 -->

> **Mẹo**
>
> Trực quan hóa một index giúp bạn hiểu index đó hỗ trợ những truy vấn nào. Bạn có thể truy vấn database để lấy các entry theo thứ tự index (cú pháp SQL:2008, xem trang 144 để biết các giải pháp riêng dùng `LIMIT`, `TOP` hoặc `ROWNUM`):

```
SELECT <INDEX COLUMN LIST>
  FROM <TABLE>
 ORDER BY <INDEX COLUMN LIST>
 FETCH FIRST 100 ROWS ONLY;
```

> Nếu đưa định nghĩa index và tên bảng vào truy vấn, bạn sẽ nhận được một mẫu từ index. Hãy tự hỏi liệu các hàng được yêu cầu có tập trung ở một vị trí trung tâm hay không. Nếu không, cây index không thể giúp tìm ra vị trí đó.

Tất nhiên, chúng ta có thể thêm một index khác trên `SUBSIDIARY_ID` để cải thiện tốc độ truy vấn. Tuy nhiên, có một giải pháp tốt hơn, ít nhất nếu chúng ta giả định rằng việc chỉ tìm theo `EMPLOYEE_ID` không có ý nghĩa.

Chúng ta có thể tận dụng thực tế là cột đầu tiên của index luôn có thể dùng để tìm kiếm. Một lần nữa, điều này giống như danh bạ điện thoại: bạn không cần biết tên để tìm theo họ. Bí quyết là đảo ngược thứ tự cột trong index để `SUBSIDIARY_ID` nằm ở vị trí đầu tiên:

```
CREATE UNIQUE INDEX EMPLOYEES_PK
    ON EMPLOYEES (SUBSIDIARY_ID, EMPLOYEE_ID);
```

Hai cột kết hợp vẫn là duy nhất, vì vậy các truy vấn dùng đầy đủ primary key vẫn có thể sử dụng `INDEX UNIQUE SCAN`, nhưng trình tự các entry trong index đã hoàn toàn khác. `SUBSIDIARY_ID` trở thành tiêu chí sắp xếp chính. Điều đó có nghĩa là tất cả entry của một công ty con nằm liên tiếp trong index, nên database có thể dùng B-tree để tìm vị trí của chúng.

<!-- page 25 -->

> **Quan trọng**
>
> Điều quan trọng nhất khi định nghĩa một concatenated index là chọn thứ tự cột sao cho index có thể được sử dụng thường xuyên nhất có thể.

Execution plan xác nhận rằng database sử dụng index “đảo ngược”. Chỉ riêng `SUBSIDIARY_ID` không còn là duy nhất, nên database phải đi theo các leaf node để tìm tất cả entry khớp; do đó, nó sử dụng operation `INDEX RANGE SCAN`.

```
--------------------------------------------------------------
|Id |Operation                   | Name        | Rows | Cost |
--------------------------------------------------------------
| 0 |SELECT STATEMENT            |             |  106 |   75 |
| 1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES   |  106 |   75 |
|*2 |  INDEX RANGE SCAN          | EMPLOYEE_PK |  106 |    2 |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   2 - access("SUBSIDIARY_ID"=20)
```

Nhìn chung, database có thể sử dụng một concatenated index khi tìm kiếm bằng các cột đứng đầu (ngoài cùng bên trái). Một index có ba cột có thể được dùng khi tìm kiếm theo cột đầu tiên, khi tìm kiếm bằng hai cột đầu tiên cùng nhau và khi tìm kiếm bằng tất cả các cột.

Mặc dù giải pháp dùng hai index cũng mang lại hiệu năng `select` rất tốt, giải pháp dùng một index vẫn đáng ưu tiên hơn. Giải pháp này không chỉ tiết kiệm không gian lưu trữ mà còn tránh overhead bảo trì của index thứ hai. Bảng càng có ít index thì hiệu năng `insert`, `delete` và `update` càng tốt.

Để định nghĩa một index tối ưu, bạn không chỉ phải hiểu cách index hoạt động mà còn phải biết ứng dụng truy vấn dữ liệu như thế nào. Điều này có nghĩa là bạn phải biết những tổ hợp cột nào xuất hiện trong mệnh đề `where`.

Do đó, việc định nghĩa một index tối ưu rất khó đối với các chuyên gia tư vấn bên ngoài vì họ không có cái nhìn tổng thể về các access path của ứng dụng. Các chuyên gia tư vấn thường chỉ có thể xem xét một truy vấn. Họ không khai thác lợi ích bổ sung mà index có thể mang lại cho các truy vấn khác. DBA cũng ở vị trí tương tự, vì họ có thể biết schema của database nhưng không hiểu sâu về các access path.

<!-- page 26 -->

Nơi duy nhất mà kiến thức kỹ thuật về database gặp kiến thức chức năng của lĩnh vực kinh doanh là bộ phận phát triển. Các lập trình viên hiểu dữ liệu và biết access path. Họ có thể lập index đúng cách để mang lại lợi ích tốt nhất cho toàn bộ ứng dụng mà không cần nhiều công sức.

<!-- page 27 -->

### Index chậm, Phần II

Phần trước đã giải thích cách thu được thêm lợi ích từ một index hiện có bằng cách thay đổi thứ tự cột của nó, nhưng ví dụ chỉ xem xét hai câu lệnh SQL. Tuy nhiên, việc thay đổi một index có thể ảnh hưởng đến mọi truy vấn trên bảng được lập index. Phần này giải thích cách database chọn index và minh họa những tác dụng phụ có thể xảy ra khi thay đổi các index hiện có.

Index `EMPLOYEE_PK` sau khi điều chỉnh cải thiện hiệu năng của mọi truy vấn chỉ tìm kiếm theo công ty con. Tuy nhiên, nó có thể được sử dụng cho tất cả truy vấn tìm kiếm theo `SUBSIDIARY_ID`, bất kể có thêm tiêu chí tìm kiếm nào khác hay không. Điều đó có nghĩa là index này trở nên khả dụng cho những truy vấn trước đây từng dùng một index khác dựa trên một phần khác của mệnh đề `where`. Trong trường hợp đó, nếu có nhiều access path, optimizer có nhiệm vụ chọn access path tốt nhất.

> #### Query optimizer
>
> Query optimizer, hay query planner, là thành phần database chuyển đổi một câu lệnh SQL thành execution plan. Quá trình này còn được gọi là *compiling* hoặc *parsing*. Có hai loại optimizer riêng biệt.
>
> *Cost-based optimizer* (CBO) tạo ra nhiều biến thể execution plan và tính một giá trị *cost* cho mỗi plan. Việc tính cost dựa trên các operation được sử dụng và số hàng ước tính. Cuối cùng, giá trị cost được dùng làm chuẩn để chọn execution plan “tốt nhất”.
>
> *Rule-based optimizer* (RBO) tạo execution plan bằng một tập quy tắc được mã hóa cứng. Rule-based optimizer kém linh hoạt hơn và ngày nay hiếm khi được sử dụng.

<!-- page 28 -->

Việc thay đổi một index cũng có thể gây ra những tác dụng phụ khó chịu. Trong ví dụ của chúng ta, ứng dụng danh bạ điện thoại nội bộ đã trở nên rất chậm kể từ khi sáp nhập. Phân tích ban đầu xác định truy vấn sau là nguyên nhân gây chậm:

```
SELECT first_name, last_name, subsidiary_id, phone_number
  FROM employees
 WHERE last_name  = 'WINAND'
   AND subsidiary_id = 30;
```

Execution plan là:

**Ví dụ 2.1. Execution plan với primary key index đã điều chỉnh**

```
---------------------------------------------------------------
|Id |Operation                   | Name         | Rows | Cost |
---------------------------------------------------------------
| 0 |SELECT STATEMENT            |              |    1 |   30 |
|*1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES    |    1 |   30 |
|*2 |  INDEX RANGE SCAN          | EMPLOYEES_PK |   40 |    2 |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
  1 - filter("LAST_NAME"='WINAND')
  2 - access("SUBSIDIARY_ID"=30)
```

Execution plan sử dụng một index và có tổng giá trị cost là 30. Cho đến đây, mọi thứ vẫn ổn. Tuy nhiên, điều đáng ngờ là nó sử dụng chính index mà chúng ta vừa thay đổi. Chỉ riêng điều đó đã đủ để nghi ngờ thay đổi index của chúng ta gây ra vấn đề hiệu năng, đặc biệt khi nhớ lại định nghĩa index cũ: nó bắt đầu bằng cột `EMPLOYEE_ID`, cột hoàn toàn không có trong mệnh đề `where`. Trước đây, truy vấn không thể sử dụng index đó.

Để phân tích sâu hơn, sẽ rất hữu ích nếu so sánh execution plan trước và sau khi thay đổi. Để lấy execution plan ban đầu, chúng ta có thể triển khai lại định nghĩa index cũ, tuy nhiên hầu hết database cung cấp một cách đơn giản hơn để ngăn một truy vấn cụ thể sử dụng index. Ví dụ sau sử dụng một *optimizer hint* của Oracle cho mục đích đó.

```
SELECT /*+ NO_INDEX(EMPLOYEES EMPLOYEE_PK) */
       first_name, last_name, subsidiary_id, phone_number
  FROM employees
 WHERE last_name  = 'WINAND'
   AND subsidiary_id = 30;
```

<!-- page 29 -->

Execution plan được cho là đã dùng trước khi thay đổi index hoàn toàn không sử dụng index:

```
----------------------------------------------------
| Id | Operation         | Name      | Rows | Cost |
----------------------------------------------------
|  0 | SELECT STATEMENT  |           |    1 |  477 |
|* 1 |  TABLE ACCESS FULL| EMPLOYEES |    1 |  477 |
----------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - filter("LAST_NAME"='WINAND' AND "SUBSIDIARY_ID"=30)
```

Mặc dù `TABLE ACCESS FULL` phải đọc và xử lý toàn bộ bảng, trong trường hợp này nó có vẻ nhanh hơn việc sử dụng index. Điều đó đặc biệt bất thường vì truy vấn chỉ khớp với một hàng. Dùng index để tìm một hàng lẽ ra phải nhanh hơn nhiều so với full table scan, nhưng trong trường hợp này thì không. Index có vẻ chậm.

Trong những trường hợp như vậy, tốt nhất là xem xét từng bước của execution plan gây vấn đề. Bước đầu tiên là `INDEX RANGE SCAN` trên index `EMPLOYEES_PK`. Index đó không bao gồm cột `LAST_NAME`; `INDEX RANGE SCAN` chỉ có thể xét bộ lọc `SUBSIDIARY_ID`. Database Oracle thể hiện điều này trong khu vực “Predicate Information”, tại entry “2” của execution plan. Ở đó, bạn có thể thấy các điều kiện được áp dụng cho từng operation.

> **Mẹo**
>
> Phụ lục A, “*Execution Plan*”, giải thích cách tìm “Predicate Information” cho các database khác.

`INDEX RANGE SCAN` với operation ID 2 (Ví dụ 2.1 ở trang 19) chỉ áp dụng bộ lọc `SUBSIDIARY_ID=30`. Điều đó có nghĩa là nó duyệt cây index để tìm entry đầu tiên cho `SUBSIDIARY_ID` 30. Tiếp theo, nó đi theo chuỗi leaf node để tìm tất cả entry khác của công ty con đó. Kết quả của `INDEX RANGE SCAN` là danh sách các `ROWIDs` thỏa mãn điều kiện `SUBSIDIARY_ID`: tùy theo quy mô công ty con, có thể chỉ có một vài giá trị hoặc có đến hàng trăm giá trị.

Bước tiếp theo là operation `TABLE ACCESS BY INDEX ROWID`. Nó dùng các `ROWIDs` từ bước trước để lấy các hàng, bao gồm tất cả cột, từ bảng. Khi cột `LAST_NAME` đã có, database có thể đánh giá phần còn lại của mệnh đề `where`. Điều đó có nghĩa là database phải lấy tất cả hàng có `SUBSIDIARY_ID=30` trước khi có thể áp dụng bộ lọc `LAST_NAME`.

<!-- page 30 -->

Thời gian phản hồi của câu lệnh không phụ thuộc vào kích thước tập kết quả mà phụ thuộc vào số nhân viên trong công ty con cụ thể đó. Nếu công ty con chỉ có vài thành viên, `INDEX RANGE SCAN` mang lại hiệu năng tốt hơn. Tuy vậy, `TABLE ACCESS FULL` có thể nhanh hơn đối với một công ty con rất lớn vì nó có thể đọc những phần lớn của bảng trong một lần (xem “Full Table Scan” ở trang 13).

Truy vấn chậm vì việc tra cứu index trả về nhiều `ROWIDs`, mỗi nhân viên của công ty ban đầu có một giá trị, và database phải lấy riêng từng hàng. Đây là sự kết hợp hoàn hảo của hai thành phần khiến index trở nên chậm: database đọc một phạm vi index rộng và phải lấy riêng nhiều hàng.

Việc chọn execution plan tốt nhất cũng phụ thuộc vào phân bố dữ liệu của bảng, vì vậy optimizer sử dụng statistics về nội dung của database. Trong ví dụ của chúng ta, một histogram chứa phân bố nhân viên giữa các công ty con được sử dụng. Điều này cho phép optimizer ước tính số hàng được trả về từ việc tra cứu index; kết quả được dùng để tính cost.

> #### Statistics
>
> Cost-based optimizer sử dụng statistics về các bảng, cột và index. Hầu hết statistics được thu thập ở cấp độ cột: số lượng giá trị riêng biệt, giá trị nhỏ nhất và lớn nhất (phạm vi dữ liệu), số lần xuất hiện `NULL` và histogram của cột (phân bố dữ liệu). Giá trị statistics quan trọng nhất đối với một bảng là kích thước của bảng đó (theo số hàng và số block).
>
> Các statistics quan trọng nhất của index là độ sâu cây, số lượng leaf node, số lượng khóa riêng biệt và clustering factor (xem Chương 5, “*Clustering Data*”).
>
> Optimizer sử dụng các giá trị này để ước tính selectivity của các predicate trong mệnh đề `where`.

<!-- page 31 -->

Nếu không có statistics, chẳng hạn vì chúng đã bị xóa, optimizer sử dụng các giá trị mặc định. Statistics mặc định của database Oracle biểu thị một index nhỏ với selectivity trung bình. Chúng dẫn đến ước tính rằng `INDEX RANGE SCAN` sẽ trả về 40 hàng. Execution plan hiển thị ước tính này trong cột Rows (một lần nữa, xem Ví dụ 2.1 ở trang 19). Rõ ràng đây là mức ước tính thấp hơn thực tế rất nhiều, vì có 1000 nhân viên làm việc cho công ty con này.

Nếu chúng ta cung cấp statistics chính xác, optimizer sẽ thực hiện tốt hơn. Execution plan sau hiển thị ước tính mới: 1000 hàng cho `INDEX RANGE SCAN`. Do đó, nó tính giá trị cost cao hơn cho lần truy cập bảng tiếp theo.

```
---------------------------------------------------------------
|Id |Operation                   | Name         | Rows | Cost |
---------------------------------------------------------------
| 0 |SELECT STATEMENT            |              |    1 |  680 |
|*1 | TABLE ACCESS BY INDEX ROWID| EMPLOYEES    |    1 |  680 |
|*2 |  INDEX RANGE SCAN          | EMPLOYEES_PK | 1000 |    4 |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
  1 - filter("LAST_NAME"='WINAND')
  2 - access("SUBSIDIARY_ID"=30)
```

Giá trị cost 680 thậm chí còn cao hơn giá trị cost của execution plan dùng `FULL TABLE SCAN` (477, xem trang 20). Vì vậy, optimizer sẽ tự động ưu tiên `FULL TABLE SCAN`.

Ví dụ về một index chậm này không nên che khuất thực tế rằng lập index đúng cách là giải pháp tốt nhất. Tất nhiên, việc tìm kiếm theo họ được hỗ trợ tốt nhất bởi một index trên `LAST_NAME`:

```
CREATE INDEX emp_name ON employees (last_name);
```

<!-- page 32 -->

Khi dùng index mới, optimizer tính được giá trị cost là 3:

**Ví dụ 2.2. Execution plan với index chuyên dụng**

```
--------------------------------------------------------------
| Id | Operation                   | Name      | Rows | Cost |
--------------------------------------------------------------
|  0 | SELECT STATEMENT            |           |    1 |    3 |
|* 1 |  TABLE ACCESS BY INDEX ROWID| EMPLOYEES |    1 |    3 |
|* 2 |   INDEX RANGE SCAN          | EMP_NAME  |    1 |    1 |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - filter("SUBSIDIARY_ID"=30)
   2 - access("LAST_NAME"='WINAND')
```

Theo ước tính của optimizer, việc truy cập index chỉ trả về một hàng. Vì vậy, database chỉ phải lấy hàng đó từ bảng: cách này chắc chắn nhanh hơn `FULL TABLE SCAN`. Một index được định nghĩa đúng vẫn tốt hơn full table scan ban đầu.

Hai execution plan trong Ví dụ 2.1 (trang 19) và Ví dụ 2.2 gần như giống hệt nhau. Database thực hiện cùng các operation và optimizer tính các giá trị cost tương tự, tuy nhiên plan thứ hai hoạt động tốt hơn nhiều. Hiệu quả của `INDEX RANGE SCAN` có thể thay đổi trong một phạm vi rất rộng, đặc biệt khi theo sau là một lần truy cập bảng. Việc sử dụng index không tự động có nghĩa là câu lệnh được thực thi theo cách tốt nhất có thể.

<!-- page 33 -->
