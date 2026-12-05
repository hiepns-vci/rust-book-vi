## Truy vấn tham số hóa

Phần này trình bày một chủ đề bị bỏ qua trong hầu hết giáo trình SQL: *truy vấn tham số hóa* và *bind parameters*.

Bind parameters—còn được gọi là dynamic parameters hoặc bind variables—là một cách khác để truyền dữ liệu đến database. Thay vì đưa trực tiếp các giá trị vào câu lệnh SQL, bạn chỉ cần dùng một placeholder như `?`, `:name` hoặc `@name` rồi cung cấp các giá trị thực thông qua một lời gọi API riêng.

Việc viết trực tiếp các giá trị vào những câu lệnh ad-hoc không có gì sai; tuy nhiên, có hai lý do chính đáng để sử dụng bind parameters trong chương trình:

Bảo mật

> Bind variables là cách tốt nhất để ngăn chặn SQL injection1.

Hiệu năng

> Các database có execution plan cache như SQL Server và Oracle database có thể tái sử dụng một execution plan khi thực thi cùng một câu lệnh nhiều lần. Điều này tiết kiệm công sức xây dựng lại execution plan nhưng chỉ hoạt động nếu câu lệnh SQL *hoàn toàn* giống nhau. Nếu bạn đưa các giá trị khác nhau vào câu lệnh SQL, database sẽ xử lý nó như một câu lệnh khác và tạo lại execution plan.
>
> Khi sử dụng bind parameters, bạn không viết các giá trị thực mà thay vào đó chèn các placeholder vào câu lệnh SQL. Nhờ vậy, các câu lệnh không thay đổi khi được thực thi với những giá trị khác nhau.

1 http://en.wikipedia.org/wiki/SQL_injection

<!-- page 42 -->

Dĩ nhiên vẫn có ngoại lệ, chẳng hạn khi khối lượng dữ liệu bị ảnh hưởng phụ thuộc vào các giá trị thực:

```
99 rows selected.

SELECT first_name, last_name
  FROM employees
 WHERE subsidiary_id = 20;

---------------------------------------------------------------
|Id | Operation                   | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 | SELECT STATEMENT            |             |   99 |   70 |
| 1 |  TABLE ACCESS BY INDEX ROWID| EMPLOYEES   |   99 |   70 |
|*2 |   INDEX RANGE SCAN          | EMPLOYEE_PK |   99 |    2 |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------

   2 - access("SUBSIDIARY_ID"=20)
```

Tra cứu bằng index mang lại hiệu năng tốt nhất cho các chi nhánh nhỏ, nhưng `TABLE ACCESS FULL` có thể vượt qua index đối với các chi nhánh lớn:

```
1000 rows selected.

SELECT first_name, last_name
  FROM employees
 WHERE subsidiary_id = 30;

----------------------------------------------------
| Id | Operation         | Name      | Rows | Cost |
----------------------------------------------------
|  0 | SELECT STATEMENT  |           | 1000 |  478 |
|* 1 |  TABLE ACCESS FULL| EMPLOYEES | 1000 |  478 |
----------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------

   1 - filter("SUBSIDIARY_ID"=30)
```

Trong trường hợp này, histogram trên `SUBSIDIARY_ID` phát huy đúng mục đích. Optimizer sử dụng nó để xác định tần suất của ID chi nhánh được nêu trong truy vấn SQL. Vì vậy, optimizer thu được hai ước lượng số hàng khác nhau cho hai truy vấn.

<!-- page 43 -->

Do đó, phép tính cost tiếp theo sẽ cho ra hai giá trị cost khác nhau. Cuối cùng, khi optimizer chọn execution plan, nó chọn plan có giá trị cost thấp nhất. Đối với chi nhánh nhỏ hơn, đó là plan sử dụng index.

Cost của operation `TABLE ACCESS BY INDEX ROWID` rất nhạy với ước lượng số hàng. Việc chọn số hàng nhiều gấp mười lần sẽ làm giá trị cost tăng theo cùng hệ số đó. Khi ấy, tổng cost của phương án sử dụng index thậm chí còn cao hơn full table scan. Vì vậy, optimizer sẽ chọn execution plan còn lại cho chi nhánh lớn hơn.

Khi sử dụng bind parameters, optimizer không có sẵn các giá trị cụ thể để xác định tần suất của chúng. Khi đó, nó chỉ giả định một phân bố đồng đều và luôn thu được cùng một ước lượng số hàng cùng các giá trị cost. Cuối cùng, nó sẽ luôn chọn cùng một execution plan.

> **Mẹo**
>
> Histogram của cột hữu ích nhất khi các giá trị không được phân bố đồng đều.
>
> Đối với các cột có phân bố đồng đều, việc chia số lượng giá trị riêng biệt cho số hàng trong bảng thường là đủ. Phương pháp này cũng hoạt động khi sử dụng bind parameters.

Nếu so sánh optimizer với compiler, bind variables giống như các biến trong chương trình, còn nếu bạn viết trực tiếp các giá trị vào câu lệnh thì chúng giống hằng số hơn. Database có thể sử dụng các giá trị trong câu lệnh SQL trong quá trình tối ưu hóa, tương tự như compiler có thể đánh giá các biểu thức hằng trong quá trình biên dịch. Nói đơn giản, bind parameters không hiển thị với optimizer, cũng như compiler không biết các giá trị runtime của biến.

Từ góc nhìn này, việc bind parameters có thể cải thiện hiệu năng có vẻ hơi nghịch lý, bởi khi không sử dụng bind parameters, optimizer luôn có thể chọn execution plan tốt nhất. Nhưng vấn đề là phải trả giá bao nhiêu? Việc tạo và đánh giá tất cả biến thể execution plan đòi hỏi công sức rất lớn mà không đem lại lợi ích nếu cuối cùng bạn vẫn nhận được cùng một kết quả.

<!-- page 44 -->

> **Mẹo**
>
> Không sử dụng bind parameters cũng giống như biên dịch lại một chương trình mỗi lần chạy.

Quyết định xây dựng một execution plan chuyên biệt hay tổng quát đặt database vào thế tiến thoái lưỡng nan. Hoặc database phải bỏ công đánh giá tất cả biến thể plan có thể có cho mỗi lần thực thi để luôn thu được execution plan tốt nhất, hoặc bỏ qua chi phí tối ưu hóa và sử dụng execution plan đã cache bất cứ khi nào có thể—đồng thời chấp nhận rủi ro sử dụng một execution plan dưới mức tối ưu. Khó khăn nằm ở chỗ database không biết liệu chu trình tối ưu hóa đầy đủ có tạo ra một execution plan khác hay không nếu chưa thực sự tiến hành tối ưu hóa đầy đủ. Các nhà cung cấp database cố gắng giải quyết thế tiến thoái lưỡng nan này bằng những phương pháp heuristic—nhưng chỉ đạt thành công rất hạn chế.

Với vai trò lập trình viên, bạn có thể chủ động sử dụng bind parameters để góp phần giải quyết thế tiến thoái lưỡng nan này. Nghĩa là bạn nên luôn sử dụng bind parameters, ngoại trừ những giá trị *cần phải* ảnh hưởng đến execution plan.

Các mã trạng thái phân bố không đồng đều như “todo” và “done” là một ví dụ điển hình. Số lượng mục “done” thường lớn hơn số bản ghi “todo” cả một bậc độ lớn. Trong trường hợp đó, sử dụng index chỉ hợp lý khi tìm kiếm các mục “todo”. Partitioning là một ví dụ khác—tức là khi bạn chia bảng và index ra nhiều vùng lưu trữ. Khi đó, các giá trị thực có thể ảnh hưởng đến việc phải quét những partition nào. Bind parameters cũng có thể làm giảm hiệu năng của các truy vấn `LIKE`, như chúng ta sẽ thấy trong phần tiếp theo.

> **Mẹo**
>
> Trên thực tế, chỉ có một vài trường hợp mà các giá trị thực ảnh hưởng đến execution plan. Vì vậy, khi còn phân vân, bạn nên sử dụng bind parameters—chỉ riêng việc ngăn chặn SQL injection đã là lý do đủ thuyết phục.

Các đoạn code sau minh họa cách sử dụng bind parameters trong nhiều ngôn ngữ lập trình.

<!-- page 45 -->

C#

Không dùng bind parameters:

```
int subsidiary_id;
SqlCommand cmd = new SqlCommand(
                   "select first_name, last_name"
                 + "  from employees"
                 + " where subsidiary_id = " + subsidiary_id
                 , connection);
```

Dùng một bind parameter:

```
int subsidiary_id;
SqlCommand cmd =
       new SqlCommand(
                      "select first_name, last_name"
                    + "  from employees"
                    + " where subsidiary_id = @subsidiary_id
                    , connection);
cmd.Parameters.AddWithValue("@subsidiary_id", subsidiary_id);
```

Xem thêm: tài liệu về lớp `SqlParameterCollection`.

Java

Không dùng bind parameters:

```
int subsidiary_id;
Statement command = connection.createStatement(
                    "select first_name, last_name"
                  + "  from employees"
                  + " where subsidiary_id = " + subsidiary_id
                  );
```

Dùng một bind parameter:

```
int subsidiary_id;
PreparedStatement command = connection.prepareStatement(
                    "select first_name, last_name"
                  + "  from employees"
                  + " where subsidiary_id = ?"
                  );
command.setInt(1, subsidiary_id);
```

Xem thêm: tài liệu về lớp `PreparedStatement`.

<!-- page 46 -->

Perl

Không dùng bind parameters:

```
my $subsidiary_id;
my $sth = $dbh->prepare(
                  "select first_name, last_name"
                . "  from employees"
                . " where subsidiary_id = $subsidiary_id"
                );
$sth->execute();
```

Dùng một bind parameter:

```
my $subsidiary_id;
my $sth = $dbh->prepare(
                  "select first_name, last_name"
                . "  from employees"
                . " where subsidiary_id = ?"
                );
$sth->execute($subsidiary_id);
```

Xem: Programming the Perl DBI.

PHP

Dùng MySQL, không dùng bind parameters:

```
$mysqli->query("select first_name, last_name"
             . "  from employees"
             . " where subsidiary_id = " . $subsidiary_id);
```

Dùng một bind parameter:

```
if ($stmt = $mysqli->prepare("select first_name, last_name"
                           . "  from employees"
                           . " where subsidiary_id = ?"))
{
   $stmt->bind_param("i", $subsidiary_id);
   $stmt->execute();
} else {
  /* handle SQL error */
}
```

Xem thêm: tài liệu về lớp `mysqli_stmt::bind_param` và “Prepared statements and stored procedures” trong tài liệu PDO.

<!-- page 47 -->

Ruby

Không dùng bind parameters:

```
dbh.execute("select first_name, last_name"
          + "  from employees"
          + " where subsidiary_id = #{subsidiary_id}");
```

Dùng một bind parameter:

```
dbh.prepare("select first_name, last_name"
          + "  from employees"
          + " where subsidiary_id = ?");
dbh.execute(subsidiary_id);
```

Xem thêm: “Quoting, Placeholders, and Parameter Binding” trong Ruby DBI Tutorial.

Dấu hỏi (`?`) là ký tự placeholder duy nhất được tiêu chuẩn SQL định nghĩa. Dấu hỏi là các tham số theo vị trí. Điều đó có nghĩa là các dấu hỏi được đánh số từ trái sang phải. Để bind một giá trị với một dấu hỏi cụ thể, bạn phải chỉ định số thứ tự của nó. Tuy nhiên, cách này có thể rất bất tiện vì thứ tự đánh số thay đổi khi thêm hoặc xóa placeholder. Nhiều database cung cấp phần mở rộng riêng cho các tham số có tên để giải quyết vấn đề này—ví dụ, sử dụng ký hiệu “at” (`@name`) hoặc dấu hai chấm (`:name`).

> **Ghi chú**
>
> Bind parameters không thể thay đổi cấu trúc của một câu lệnh SQL.
>
> Điều đó có nghĩa là bạn không thể sử dụng bind parameters cho tên bảng hoặc tên cột. Các bind parameters sau không hoạt động:

```
String sql = prepare("SELECT * FROM ? WHERE ?");

sql.execute('employees', 'employee_id = 1');
```

> Nếu cần thay đổi cấu trúc của một câu lệnh SQL trong runtime, hãy sử dụng dynamic SQL.

<!-- page 48 -->

> #### Cursor Sharing và tự động tham số hóa
>
> Optimizer và truy vấn SQL càng phức tạp thì việc cache execution plan càng trở nên quan trọng. SQL Server và Oracle database có các tính năng tự động thay thế những giá trị literal trong một chuỗi SQL bằng bind parameters. Các tính năng này được gọi là `CURSOR_SHARING` (Oracle) hoặc *forced parameterization* (SQL Server).
>
> Cả hai tính năng đều là giải pháp tạm thời cho những ứng dụng hoàn toàn không sử dụng bind parameters. Việc bật các tính năng này ngăn lập trình viên chủ động sử dụng các giá trị literal.
