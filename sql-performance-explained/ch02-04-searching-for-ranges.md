## Tìm kiếm theo khoảng

Các toán tử bất đẳng thức như `<`, `>` và `between` có thể sử dụng index giống như toán tử bằng đã giải thích ở trên. Ngay cả bộ lọc `LIKE` cũng có thể, trong một số trường hợp nhất định, sử dụng index giống như các điều kiện khoảng.

Việc sử dụng các phép toán này làm hạn chế cách chọn thứ tự cột trong index nhiều cột. Hạn chế này thậm chí có thể loại bỏ mọi phương án lập index tối ưu, vì có những truy vấn mà bạn hoàn toàn không thể xác định được thứ tự cột “đúng”.

### Lớn hơn, nhỏ hơn và BETWEEN

Rủi ro lớn nhất về hiệu năng của một `INDEX RANGE SCAN` là quá trình duyệt các leaf node. Vì vậy, quy tắc vàng của việc lập index là giữ cho khoảng index được quét nhỏ nhất có thể. Bạn có thể kiểm tra điều đó bằng cách tự hỏi một lượt quét index bắt đầu ở đâu và kết thúc ở đâu.

<!-- page 49 -->

Câu hỏi này rất dễ trả lời nếu câu lệnh SQL nêu rõ các điều kiện bắt đầu và kết thúc:

```
SELECT first_name, last_name, date_of_birth
  FROM employees
 WHERE date_of_birth >= TO_DATE(?, 'YYYY-MM-DD')
   AND date_of_birth <= TO_DATE(?, 'YYYY-MM-DD')
```

Một index trên `DATE_OF_BIRTH` chỉ được quét trong khoảng đã chỉ định. Quá trình quét bắt đầu ở ngày thứ nhất và kết thúc ở ngày thứ hai. Chúng ta không thể thu hẹp thêm khoảng index được quét.

Các điều kiện bắt đầu và kết thúc trở nên kém rõ ràng hơn khi có thêm một cột thứ hai:

```
SELECT first_name, last_name, date_of_birth
  FROM employees
 WHERE date_of_birth >= TO_DATE(?, 'YYYY-MM-DD')
   AND date_of_birth <= TO_DATE(?, 'YYYY-MM-DD')
   AND subsidiary_id  = ?
```

Dĩ nhiên, một index lý tưởng phải bao phủ cả hai cột, nhưng câu hỏi là chúng nên theo thứ tự nào?

Các hình sau cho thấy ảnh hưởng của thứ tự cột đối với khoảng index được quét. Trong minh họa này, chúng ta tìm tất cả nhân viên của công ty con 27 sinh từ ngày 1 đến ngày 9 tháng 1 năm 1971.

Hình 2.2 minh họa chi tiết của index trên `DATE_OF_BIRTH` và `SUBSIDIARY_ID`, theo đúng thứ tự đó. Database sẽ bắt đầu đi theo chuỗi leaf node ở đâu, hay nói cách khác: quá trình tree traversal sẽ kết thúc ở đâu?

Index được sắp xếp trước hết theo ngày sinh. Chỉ khi hai nhân viên sinh cùng ngày, `SUBSIDIARY_ID` mới được dùng để sắp xếp các bản ghi này. Tuy nhiên, truy vấn bao phủ một *khoảng* ngày. Vì vậy, thứ tự của `SUBSIDIARY_ID` không có tác dụng trong quá trình tree traversal. Điều đó trở nên rõ ràng khi bạn nhận ra rằng không có mục nào cho công ty con 27 trong các branch node, dù có một mục như vậy trong các leaf node. Do đó, bộ lọc trên `DATE_OF_BIRTH` là điều kiện duy nhất giới hạn khoảng index được quét. Quá trình quét bắt đầu tại mục đầu tiên khớp với khoảng ngày và kết thúc tại mục cuối cùng, tức là toàn bộ năm leaf node được minh họa trong Hình 2.2.

<!-- page 50 -->

**Hình 2.2. Quét theo khoảng trong index DATE_OF_BIRTH, SUBSIDIARY_ID**

![Hình 2.2. Quét theo khoảng trong index DATE_OF_BIRTH, SUBSIDIARY_ID](images/fig-02-02.png)

Hình ảnh trông hoàn toàn khác khi đảo ngược thứ tự cột. Hình 2.3 minh họa quá trình quét khi index bắt đầu bằng cột `SUBSIDIARY_ID`.

Điểm khác biệt là toán tử bằng giới hạn cột index đầu tiên ở một giá trị duy nhất. Trong khoảng dành cho giá trị này (`SUBSIDIARY_ID` 27), index được sắp xếp theo cột thứ hai, tức ngày sinh, nên không cần truy cập leaf node đầu tiên vì branch node đã cho biết rằng trong leaf node đầu tiên không có nhân viên nào của công ty con 27 sinh sau ngày 25 tháng 6 năm 1969.

<!-- page 51 -->

**Hình 2.3. Quét theo khoảng trong index SUBSIDIARY_ID, DATE_OF_BIRTH**

![Hình 2.3. Quét theo khoảng trong index SUBSIDIARY_ID, DATE_OF_BIRTH](images/fig-02-03.png)

Tree traversal dẫn thẳng đến leaf node thứ hai. Trong trường hợp này, tất cả điều kiện của mệnh đề `where` đều giới hạn khoảng index được quét, nên quá trình quét kết thúc ngay tại chính leaf node đó.

> **Mẹo**
>
> Quy tắc kinh nghiệm: tạo index cho điều kiện bằng trước, sau đó đến điều kiện khoảng.

Chênh lệch hiệu năng thực tế phụ thuộc vào dữ liệu và tiêu chí tìm kiếm. Chênh lệch có thể không đáng kể nếu bản thân bộ lọc trên `DATE_OF_BIRTH` đã có tính chọn lọc rất cao. Khoảng ngày càng lớn thì chênh lệch hiệu năng càng lớn.

<!-- page 52 -->

Với ví dụ này, chúng ta cũng có thể bác bỏ quan niệm sai lầm rằng cột có tính chọn lọc cao nhất nên nằm ở vị trí ngoài cùng bên trái của index. Nếu chỉ xem xét các hình và tính chọn lọc của cột đầu tiên, chúng ta thấy rằng cả hai điều kiện đều khớp với 13 bản ghi. Điều này đúng bất kể chúng ta chỉ lọc theo `DATE_OF_BIRTH` hay chỉ lọc theo `SUBSIDIARY_ID`. Tính chọn lọc không giúp ích gì ở đây, nhưng một thứ tự cột vẫn tốt hơn thứ tự còn lại.

Để tối ưu hiệu năng, việc biết rõ khoảng index được quét là rất quan trọng. Với hầu hết database, bạn thậm chí có thể thấy thông tin này trong execution plan, bạn chỉ cần biết phải tìm gì. Execution plan sau đây từ database Oracle cho thấy rõ ràng rằng index `EMP_TEST` bắt đầu bằng cột `DATE_OF_BIRTH`.

```
--------------------------------------------------------------
|Id | Operation                    | Name      | Rows | Cost |
--------------------------------------------------------------
| 0 | SELECT STATEMENT             |           |    1 |    4 |
|*1 |  FILTER                      |           |      |      |
| 2 |   TABLE ACCESS BY INDEX ROWID| EMPLOYEES |    1 |    4 |
|*3 |    INDEX RANGE SCAN          | EMP_TEST  |    2 |    2 |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
1 - filter(:END_DT >= :START_DT)
3 - access(DATE_OF_BIRTH >= :START_DT
       AND DATE_OF_BIRTH <= :END_DT)
    filter(SUBSIDIARY_ID  = :SUBS_ID)
```

Phần *predicate information* của `INDEX RANGE SCAN` cung cấp manh mối then chốt. Phần này xác định các điều kiện của mệnh đề `where` là *access predicate* hoặc *filter predicate*. Đây là cách database cho chúng ta biết cách nó sử dụng từng điều kiện.

> **Ghi chú**
>
> Execution plan đã được đơn giản hóa để dễ hiểu. Phụ lục ở trang 170 giải thích chi tiết phần “Predicate Information” trong execution plan của Oracle.

Các điều kiện trên cột `DATE_OF_BIRTH` là những điều kiện duy nhất được liệt kê dưới dạng access predicate; chúng giới hạn khoảng index được quét. Vì vậy, `DATE_OF_BIRTH` là cột đầu tiên trong index `EMP_TEST`. Cột `SUBSIDIARY_ID` chỉ được dùng làm bộ lọc.

<!-- page 53 -->

> **Quan trọng**
>
> *Access predicate* là điều kiện bắt đầu và kết thúc cho một lần tra cứu index. Chúng xác định khoảng index được quét.
>
> *Index filter predicate* chỉ được áp dụng trong quá trình duyệt leaf node. Chúng không thu hẹp khoảng index được quét.
>
> Phụ lục A giải thích cách nhận biết access predicate trong các database khác.

Database có thể dùng tất cả điều kiện làm access predicate nếu chúng ta đảo ngược định nghĩa index:

```
---------------------------------------------------------------
| Id | Operation                    | Name      | Rows | Cost |
---------------------------------------------------------------
|  0 | SELECT STATEMENT             |           |    1 |    3 |
|* 1 |  FILTER                      |           |      |      |
|  2 |   TABLE ACCESS BY INDEX ROWID| EMPLOYEES |    1 |    3 |
|* 3 |    INDEX RANGE SCAN          | EMP_TEST2 |    1 |    2 |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
1 - filter(:END_DT >= :START_DT)
3 - access(SUBSIDIARY_ID  = :SUBS_ID
       AND DATE_OF_BIRTH >= :START_DT
       AND DATE_OF_BIRTH <= :END_T)
```

Cuối cùng là toán tử `between`. Toán tử này cho phép bạn chỉ định cận trên và cận dưới trong một điều kiện duy nhất:

```
DATE_OF_BIRTH BETWEEN '01-JAN-71'
                  AND '10-JAN-71'
```

Lưu ý rằng `between` luôn bao gồm các giá trị đã chỉ định, giống như khi sử dụng toán tử nhỏ hơn hoặc bằng (`<=`) và lớn hơn hoặc bằng (`>=`):

```
    DATE_OF_BIRTH >= '01-JAN-71'
AND DATE_OF_BIRTH <= '10-JAN-71'
```

<!-- page 54 -->

### Lập index cho bộ lọc LIKE

Toán tử SQL `LIKE` rất thường gây ra hành vi hiệu năng ngoài dự kiến vì một số giá trị tìm kiếm ngăn cản việc sử dụng index hiệu quả. Điều đó có nghĩa là có những giá trị tìm kiếm có thể được lập index rất tốt, nhưng những giá trị khác thì không. Vị trí của các ký tự đại diện tạo nên toàn bộ khác biệt.

Ví dụ sau sử dụng ký tự đại diện `%` ở giữa giá trị tìm kiếm:

```
SELECT first_name, last_name, date_of_birth
  FROM employees
 WHERE UPPER(last_name) LIKE 'WIN%D'

---------------------------------------------------------------
|Id | Operation                   | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 | SELECT STATEMENT            |             |    1 |    4 |
| 1 |  TABLE ACCESS BY INDEX ROWID| EMPLOYEES   |    1 |    4 |
|*2 |   INDEX RANGE SCAN          | EMP_UP_NAME |    1 |    2 |
---------------------------------------------------------------
```

Bộ lọc `LIKE` chỉ có thể sử dụng các ký tự *đứng trước ký tự đại diện đầu tiên* trong quá trình tree traversal. Các ký tự còn lại chỉ là filter predicate và không thu hẹp khoảng index được quét. Do đó, một biểu thức `LIKE` có thể chứa hai loại predicate: (1) phần đứng trước ký tự đại diện đầu tiên đóng vai trò access predicate; (2) các ký tự còn lại đóng vai trò filter predicate.

> **Thận trọng**
>
> Với database PostgreSQL, bạn có thể cần chỉ định một operator class (ví dụ: `varchar_pattern_ops`) để sử dụng biểu thức `LIKE` làm access predicate. Hãy tham khảo “Operator Classes and Operator Families” trong tài liệu PostgreSQL để biết thêm chi tiết.

Tiền tố đứng trước ký tự đại diện đầu tiên càng có tính chọn lọc cao thì khoảng index được quét càng nhỏ. Nhờ đó, quá trình tra cứu index sẽ nhanh hơn. Hình 2.4 minh họa mối quan hệ này bằng ba biểu thức `LIKE` khác nhau. Cả ba đều chọn cùng một hàng, nhưng khoảng index được quét, và do đó cả hiệu năng, lại rất khác nhau.

<!-- page 55 -->

**Hình 2.4. Các phép tìm kiếm LIKE khác nhau**

![Hình 2.4. Các phép tìm kiếm LIKE khác nhau](images/fig-02-04.png)

Biểu thức đầu tiên có hai ký tự đứng trước ký tự đại diện. Chúng giới hạn khoảng index được quét còn 18 hàng. Chỉ một trong số đó khớp với toàn bộ biểu thức `LIKE`; 17 hàng còn lại được truy xuất nhưng bị loại bỏ. Biểu thức thứ hai có tiền tố dài hơn, giúp thu hẹp khoảng index được quét xuống còn hai hàng. Với biểu thức này, database chỉ đọc thêm một hàng không liên quan đến kết quả. Biểu thức cuối cùng hoàn toàn không có filter predicate: database chỉ đọc mục khớp với toàn bộ biểu thức `LIKE`.

> **Quan trọng**
>
> Chỉ phần đứng trước ký tự đại diện đầu tiên đóng vai trò access predicate.
>
> Các ký tự còn lại không thu hẹp khoảng index được quét; các mục không khớp chỉ đơn giản bị loại khỏi kết quả.

Trường hợp ngược lại cũng có thể xảy ra: một biểu thức `LIKE` bắt đầu bằng ký tự đại diện. Biểu thức `LIKE` như vậy không thể đóng vai trò access predicate. Database phải quét toàn bộ bảng nếu không có điều kiện nào khác cung cấp access predicate.

<!-- page 56 -->

> **Mẹo**
>
> Tránh các biểu thức `LIKE` có ký tự đại diện ở đầu (ví dụ: `'%TERM'`).

Vị trí của các ký tự đại diện ảnh hưởng đến việc sử dụng index, ít nhất là về mặt lý thuyết. Trên thực tế, optimizer tạo một execution plan dùng chung khi giá trị tìm kiếm được cung cấp qua bind parameter. Trong trường hợp đó, optimizer phải đoán xem phần lớn các lần thực thi có ký tự đại diện ở đầu hay không.

Hầu hết database chỉ giả định rằng không có ký tự đại diện ở đầu khi tối ưu một điều kiện `LIKE` có bind parameter, nhưng giả định này sai nếu biểu thức `LIKE` được dùng để tìm kiếm toàn văn. Đáng tiếc là không có cách trực tiếp nào để đánh dấu một điều kiện `LIKE` là tìm kiếm toàn văn. Khung “Gắn nhãn cho biểu thức `LIKE` tìm kiếm toàn văn” trình bày một cách thử nhưng không hiệu quả. Chỉ định giá trị tìm kiếm mà không dùng bind parameter là giải pháp hiển nhiên nhất, nhưng cách này làm tăng chi phí tối ưu hóa và mở ra lỗ hổng SQL injection. Một giải pháp hiệu quả nhưng vẫn an toàn và có tính khả chuyển là cố ý làm khó nhận diện điều kiện `LIKE`. Phần “Kết hợp các cột” ở trang 70 giải thích chi tiết cách này.

> #### Gắn nhãn cho biểu thức LIKE tìm kiếm toàn văn
>
> Khi sử dụng toán tử `LIKE` để tìm kiếm toàn văn, chúng ta có thể tách các ký tự đại diện khỏi giá trị tìm kiếm:

```
WHERE text_column LIKE '%' || ? || '%'
```

> Các ký tự đại diện được viết trực tiếp vào câu lệnh SQL, nhưng chúng ta dùng một bind parameter cho giá trị tìm kiếm. Biểu thức `LIKE` cuối cùng do chính database tạo ra bằng toán tử nối chuỗi `||` (Oracle, PostgreSQL). Mặc dù sử dụng bind parameter, biểu thức `LIKE` cuối cùng sẽ luôn bắt đầu bằng ký tự đại diện. Đáng tiếc là các database không nhận ra điều đó.

Với database PostgreSQL, vấn đề lại khác vì PostgreSQL giả định rằng *có* ký tự đại diện ở đầu khi sử dụng bind parameter cho một biểu thức `LIKE`. Trong trường hợp đó, PostgreSQL đơn giản là không sử dụng index. Cách duy nhất để có thể truy cập index cho một biểu thức `LIKE` là làm cho giá trị tìm kiếm thực tế hiển thị với optimizer. Nếu bạn không dùng bind parameter mà đặt trực tiếp giá trị tìm kiếm vào câu lệnh SQL, bạn phải áp dụng các biện pháp phòng ngừa khác chống lại tấn công SQL injection!

<!-- page 57 -->

Ngay cả khi database tối ưu execution plan cho trường hợp có ký tự đại diện ở đầu, nó vẫn có thể mang lại hiệu năng không đáp ứng yêu cầu. Trong trường hợp đó, bạn có thể dùng một phần khác của mệnh đề `where` để truy cập dữ liệu hiệu quả; xem thêm “Chủ ý sử dụng Index Filter Predicate” ở trang 112. Nếu không có đường truy cập nào khác, bạn có thể sử dụng một trong các giải pháp index toàn văn độc quyền sau đây.

MySQL

> MySQL cung cấp các từ khóa `match` và `against` để tìm kiếm toàn văn. Kể từ MySQL 5.6, bạn cũng có thể tạo index toàn văn cho các bảng InnoDB; trước đó, điều này chỉ có thể thực hiện với các bảng MyISAM. Xem “Full-Text Search Functions” trong tài liệu MySQL.

Oracle Database

> Database Oracle cung cấp từ khóa `contains`. Xem “Oracle Text Application Developer’s Guide.”

PostgreSQL

> PostgreSQL cung cấp toán tử `@@` để triển khai tìm kiếm toàn văn. Xem “Full Text Search” trong tài liệu PostgreSQL.
>
> Một lựa chọn khác là dùng phần mở rộng WildSpeed2 để tối ưu trực tiếp các biểu thức `LIKE`. Phần mở rộng này lưu trữ văn bản theo mọi phép xoay có thể để mỗi ký tự đều có một lần đứng ở đầu. Điều đó có nghĩa là văn bản được lập index không chỉ được lưu một lần mà được lưu nhiều lần bằng đúng số ký tự trong chuỗi, vì vậy nó cần rất nhiều dung lượng.

SQL Server

> SQL Server cung cấp từ khóa `contains`. Xem “Full-Text Search” trong tài liệu SQL Server.
>
> **Suy ngẫm**
>
> Làm thế nào để bạn lập index cho một phép tìm kiếm `LIKE` chỉ có một ký tự đại diện ở đầu giá trị tìm kiếm (`'%TERM'`)?

2 http://www.sai.msu.su/~megera/wiki/wildspeed

<!-- page 58 -->

### Kết hợp index

Một trong những câu hỏi phổ biến nhất về việc lập index là: nên tạo một index cho mỗi cột hay một index duy nhất cho tất cả cột trong một mệnh đề `where`? Trong hầu hết trường hợp, câu trả lời rất đơn giản: một index có nhiều cột sẽ tốt hơn.

Tuy vậy, có những truy vấn mà một index duy nhất không thể thực hiện hoàn hảo nhiệm vụ, bất kể bạn định nghĩa index như thế nào; ví dụ, các truy vấn có từ hai điều kiện khoảng độc lập trở lên như trong ví dụ sau:

```
SELECT first_name, last_name, date_of_birth
  FROM employees
 WHERE UPPER(last_name) < ?
   AND date_of_birth    < ?
```

Không thể định nghĩa một B-tree index hỗ trợ truy vấn này mà không cần filter predicate. Để hiểu lý do, bạn chỉ cần nhớ rằng index là một linked list.

Nếu bạn định nghĩa index theo thứ tự `UPPER(LAST_NAME)`, `DATE_OF_BIRTH`, danh sách sẽ bắt đầu bằng A và kết thúc bằng Z. Ngày sinh chỉ được xét đến khi có hai nhân viên cùng tên. Nếu bạn định nghĩa index theo thứ tự ngược lại, danh sách sẽ bắt đầu bằng những nhân viên lớn tuổi nhất và kết thúc bằng những người trẻ nhất. Trong trường hợp đó, tên chỉ có ảnh hưởng nhỏ đến thứ tự sắp xếp.

Bất kể bạn xoay xở định nghĩa index như thế nào, các mục luôn được sắp xếp dọc theo một chuỗi. Ở một đầu là các mục nhỏ và ở đầu kia là các mục lớn. Vì vậy, một index chỉ có thể hỗ trợ một điều kiện khoảng làm access predicate. Việc hỗ trợ hai điều kiện khoảng độc lập đòi hỏi một trục thứ hai, chẳng hạn như một bàn cờ vua. Khi đó, truy vấn trên sẽ khớp với tất cả mục từ một góc của bàn cờ, nhưng index không giống bàn cờ mà giống một chuỗi. Chuỗi không có góc.

Dĩ nhiên, bạn có thể chấp nhận filter predicate và vẫn dùng một index nhiều cột. Dù sao đây cũng là giải pháp tốt nhất trong nhiều trường hợp. Khi đó, định nghĩa index nên đặt cột có tính chọn lọc cao hơn lên trước để cột đó có thể được dùng với access predicate. Đây có thể là nguồn gốc của quan niệm sai lầm “cột có tính chọn lọc cao nhất đứng trước”, nhưng quy tắc này chỉ đúng nếu bạn không thể tránh filter predicate.

<!-- page 59 -->

Lựa chọn còn lại là sử dụng hai index riêng biệt, mỗi cột một index. Khi đó, database phải quét cả hai index trước rồi kết hợp các kết quả. Chỉ riêng việc tra cứu index hai lần đã tốn nhiều công sức hơn vì database phải duyệt hai cây index. Ngoài ra, database cần rất nhiều bộ nhớ và thời gian CPU để kết hợp các kết quả trung gian.

> **Ghi chú**
>
> Một lần quét index nhanh hơn hai lần.

Database sử dụng hai phương pháp để kết hợp các index. Thứ nhất là index join. Chương 4, “Phép toán Join”, giải thích chi tiết các thuật toán liên quan. Cách tiếp cận thứ hai sử dụng chức năng từ thế giới data warehouse.

Data warehouse là nguồn gốc của mọi truy vấn ad-hoc. Chỉ cần vài cú nhấp chuột là có thể kết hợp các điều kiện tùy ý thành truy vấn bạn muốn. Không thể dự đoán các tổ hợp cột có thể xuất hiện trong mệnh đề `where`, và điều đó khiến việc lập index theo cách đã giải thích cho đến đây gần như bất khả thi.

Data warehouse sử dụng một loại index chuyên dụng để giải quyết vấn đề đó: loại được gọi là *bitmap index*. Ưu điểm của bitmap index là chúng có thể được kết hợp khá dễ dàng. Điều đó có nghĩa là bạn đạt được hiệu năng khá tốt khi lập index riêng cho từng cột. Ngược lại, nếu biết trước truy vấn để có thể tạo một B-tree index nhiều cột được thiết kế riêng, index đó vẫn nhanh hơn việc kết hợp nhiều bitmap index.

Điểm yếu lớn nhất của bitmap index là khả năng mở rộng tệ đến mức khó tin đối với `insert`, `update` và `delete`. Các thao tác ghi đồng thời gần như không thể thực hiện. Đây không phải là vấn đề trong data warehouse vì các quy trình nạp dữ liệu được lên lịch lần lượt. Trong các ứng dụng trực tuyến, bitmap index hầu như vô dụng.

> **Quan trọng**
>
> Bitmap index gần như không thể sử dụng cho xử lý giao dịch trực tuyến (OLTP).

<!-- page 60 -->

Nhiều sản phẩm database cung cấp một giải pháp kết hợp giữa B-tree index và bitmap index. Khi không có đường truy cập nào tốt hơn, chúng chuyển đổi kết quả của nhiều lần quét B-tree thành các cấu trúc bitmap trong bộ nhớ. Các cấu trúc này có thể được kết hợp hiệu quả. Cấu trúc bitmap không được lưu trữ lâu dài mà bị loại bỏ sau khi câu lệnh thực thi xong, nhờ đó tránh được vấn đề về khả năng mở rộng kém khi ghi. Nhược điểm là phương pháp này cần rất nhiều bộ nhớ và thời gian CPU. Xét cho cùng, phương pháp này là hành động tuyệt vọng của optimizer.
