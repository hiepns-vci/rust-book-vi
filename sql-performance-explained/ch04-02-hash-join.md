## Hash Join

Thuật toán hash join nhắm vào điểm yếu của nested loops join: phải tree traversal B-tree nhiều lần khi thực thi truy vấn bên trong. Thay vào đó, nó tải các bản ghi ứng viên từ một phía của join vào một bảng băm có thể được dò tìm rất nhanh cho mỗi hàng từ phía còn lại của join. Việc tinh chỉnh hash join đòi hỏi một cách đánh index hoàn toàn khác với nested loops join. Ngoài ra, bạn cũng có thể cải thiện hiệu năng hash join bằng cách chọn ít *cột* hơn — một thách thức đối với hầu hết công cụ ORM.

Chiến lược đánh index cho hash join rất khác vì không cần đánh index các cột join. Chỉ những index dành cho các predicate `where` *độc lập* mới cải thiện hiệu năng hash join.

> **Mẹo**
>
> Hãy đánh index các predicate `where` *độc lập* để cải thiện hiệu năng hash join.

Hãy xem xét ví dụ sau. Ví dụ này chọn tất cả giao dịch bán hàng trong sáu tháng vừa qua cùng với thông tin chi tiết của nhân viên tương ứng:

```
SELECT *
  FROM sales s
  JOIN employees e ON (s.subsidiary_id = e.subsidiary_id
                  AND  s.employee_id   = e.employee_id  )
 WHERE s.sale_date > trunc(sysdate) - INTERVAL '6' MONTH
```

Bộ lọc `SALE_DATE` là mệnh đề `where` độc lập duy nhất — điều đó có nghĩa là nó chỉ tham chiếu đến một bảng và không thuộc các join predicate.

<!-- page 111 -->

```
--------------------------------------------------------------
| Id | Operation          | Name      | Rows  | Bytes | Cost |
--------------------------------------------------------------
|  0 | SELECT STATEMENT   |           | 49244 |    59M| 12049|
|* 1 |  HASH JOIN         |           | 49244 |    59M| 12049|
|  2 |   TABLE ACCESS FULL| EMPLOYEES | 10000 |     9M|   478|
|* 3 |   TABLE ACCESS FULL| SALES     | 49244 |    10M| 10521|
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - access("S"."SUBSIDIARY_ID"="E"."SUBSIDIARY_ID"
          AND "S"."EMPLOYEE_ID"  ="E"."EMPLOYEE_ID")
   3 - filter("S"."SALE_DATE">TRUNC(SYSDATE@!)
                           -INTERVAL'+00-06' YEAR(2) TO MONTH)
```

Bước thực thi đầu tiên là full table scan để tải tất cả nhân viên vào một bảng băm (plan id 2). Bảng băm dùng các join predicate làm khóa. Trong bước tiếp theo, database thực hiện một full table scan khác trên bảng `SALES` và loại bỏ mọi giao dịch bán hàng không thỏa mãn điều kiện trên `SALE_DATE` (plan id 3). Đối với các bản ghi `SALES` còn lại, database truy cập bảng băm để tải thông tin chi tiết của nhân viên tương ứng.

Mục đích duy nhất của bảng băm là đóng vai trò một cấu trúc tạm thời trong bộ nhớ nhằm tránh phải truy cập bảng `EMPLOYEE` nhiều lần. Ban đầu, bảng băm được tải trong một lượt nên không cần index để lấy từng bản ghi một cách hiệu quả. Thông tin predicate xác nhận rằng không có một bộ lọc nào được áp dụng trên bảng `EMPLOYEES` (plan id 2). Truy vấn không có predicate độc lập nào trên bảng này.

> **Quan trọng**
>
> Đánh index các join predicate không cải thiện hiệu năng hash join.

Điều đó không có nghĩa là không thể đánh index cho hash join. Các predicate độc lập có thể được đánh index. Đây là những điều kiện được áp dụng trong một trong hai phép toán truy cập bảng. Trong ví dụ trên, đó là bộ lọc trên `SALE_DATE`.

```
CREATE INDEX sales_date ON sales (sale_date);
```

Execution plan sau dùng index này. Tuy nhiên, nó vẫn dùng full table scan cho bảng `EMPLOYEES` vì truy vấn không có predicate `where` độc lập nào trên `EMPLOYEES`.

<!-- page 112 -->

```
--------------------------------------------------------------
| Id | Operation                    | Name      | Bytes| Cost|
--------------------------------------------------------------
|  0 | SELECT STATEMENT             |           |   59M| 3252|
|* 1 |  HASH JOIN                   |           |   59M| 3252|
|  2 |   TABLE ACCESS FULL          | EMPLOYEES |    9M|  478|
|  3 |   TABLE ACCESS BY INDEX ROWID| SALES     |   10M| 1724|
|* 4 |    INDEX RANGE SCAN          | SALES_DATE|      |     |
--------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
   1 - access("S"."SUBSIDIARY_ID"="E"."SUBSIDIARY_ID"
          AND "S"."EMPLOYEE_ID"  ="E"."EMPLOYEE_ID"  )
   4 - access("S"."SALE_DATE" > TRUNC(SYSDATE@!)
                           -INTERVAL'+00-06' YEAR(2) TO MONTH)
```

Không giống nested loops join, việc đánh index cho hash join mang tính đối xứng. Điều đó có nghĩa là thứ tự join không ảnh hưởng đến việc đánh index. Index `SALES_DATE` có thể được dùng để tải bảng băm nếu thứ tự join bị đảo ngược.

> **Ghi chú**
>
> Việc đánh index cho hash join không phụ thuộc vào thứ tự join.

Một cách tiếp cận khá khác để tối ưu hiệu năng hash join là giảm thiểu kích thước bảng băm. Phương pháp này hiệu quả vì chỉ có thể thực hiện hash join tối ưu nếu toàn bộ bảng băm vừa trong bộ nhớ. Do đó, optimizer sẽ tự động dùng phía nhỏ hơn của join cho bảng băm. Execution plan của Oracle hiển thị nhu cầu bộ nhớ ước tính trong cột “Bytes”. Trong execution plan ở trên, bảng `EMPLOYEES` cần chín megabyte và vì thế là phía nhỏ hơn.

Bạn cũng có thể giảm kích thước bảng băm bằng cách thay đổi truy vấn SQL, chẳng hạn thêm các điều kiện bổ sung để database tải ít bản ghi ứng viên hơn vào bảng băm. Tiếp tục với ví dụ trên, điều đó có nghĩa là thêm bộ lọc trên thuộc tính `DEPARTMENT` để chỉ xem xét nhân viên bán hàng. Cách này cải thiện hiệu năng hash join ngay cả khi không có index trên thuộc tính `DEPARTMENT`, vì database không cần lưu vào bảng băm những nhân viên không thể có giao dịch bán hàng. Khi làm vậy, bạn phải bảo đảm không có bản ghi `SALES` nào dành cho nhân viên không làm việc trong phòng ban tương ứng. Hãy dùng constraint để bảo vệ các giả định của bạn.

<!-- page 113 -->

Khi giảm thiểu kích thước bảng băm, yếu tố quan trọng không phải là số hàng mà là dung lượng bộ nhớ chiếm dụng. Trên thực tế, bạn cũng có thể giảm kích thước bảng băm bằng cách chọn ít *cột* hơn — chỉ những thuộc tính bạn thực sự cần:

```
SELECT s.sale_date, s.eur_value
     , e.last_name, e.first_name
  FROM sales s
  JOIN employees e ON (s.subsidiary_id = e.subsidiary_id
                  AND  s.employee_id   = e.employee_id  )
 WHERE s.sale_date > trunc(sysdate) - INTERVAL '6' MONTH
```

Phương pháp đó hiếm khi gây ra lỗi vì bỏ nhầm cột có lẽ sẽ nhanh chóng dẫn đến thông báo lỗi. Tuy nhiên, bạn có thể giảm đáng kể kích thước bảng băm; trong trường hợp cụ thể này, từ 9 megabyte xuống 234 kilobyte — giảm 97%.

```
--------------------------------------------------------------
| Id | Operation                    | Name      | Bytes| Cost|
--------------------------------------------------------------
|  0 | SELECT STATEMENT             |           | 2067K| 2202|
|* 1 |  HASH JOIN                   |           | 2067K| 2202|
|  2 |   TABLE ACCESS FULL          | EMPLOYEES |  234K|  478|
|  3 |   TABLE ACCESS BY INDEX ROWID| SALES     |  913K| 1724|
|* 4 |    INDEX RANGE SCAN          | SALES_DATE|      |  133|
--------------------------------------------------------------
```

> **Mẹo**
>
> Hãy chọn ít cột hơn để cải thiện hiệu năng hash join.

Mặc dù thoạt nhìn việc loại bỏ vài cột khỏi một câu lệnh SQL có vẻ đơn giản, đây lại là thách thức thực sự khi dùng công cụ ánh xạ đối tượng-quan hệ (ORM). Khả năng hỗ trợ cái gọi là *đối tượng từng phần* rất hạn chế. Các ví dụ sau trình bày một số khả năng.

Java

> JPA định nghĩa `FetchType.LAZY` trong annotation `@Basic`. Có thể áp dụng annotation này ở cấp thuộc tính:

```
@Column(name="junk")
@Basic(fetch=FetchType.LAZY)
private String junk;
```

<!-- page 114 -->

Các JPA provider có thể tùy ý bỏ qua nó:

> Chiến lược LAZY là một gợi ý cho runtime của persistence provider rằng dữ liệu nên được lấy theo cách lazy khi được truy cập lần đầu. Phần triển khai được phép lấy ngay dữ liệu đã được chỉ định gợi ý chiến lược LAZY.
>
> —EJB 3.0 JPA, đoạn 9.1.18

Hibernate 3.6 triển khai việc lấy thuộc tính theo cách lazy thông qua instrumentation bytecode tại thời điểm biên dịch. Instrumentation bổ sung mã vào các lớp đã biên dịch để không lấy các thuộc tính `LAZY` cho đến khi chúng được truy cập. Cách tiếp cận này hoàn toàn trong suốt đối với ứng dụng, nhưng nó mở ra một chiều mới của vấn đề N+1: một câu `select` cho mỗi bản ghi *và thuộc tính*. Điều này đặc biệt nguy hiểm vì JPA không cung cấp quyền kiểm soát trong runtime để lấy dữ liệu theo cách eager khi cần.

Ngôn ngữ truy vấn HQL native của Hibernate giải quyết vấn đề bằng mệnh đề `FETCH ALL PROPERTIES`:

```
select s from Sales s FETCH ALL PROPERTIES
 inner join fetch s.employee e FETCH ALL PROPERTIES
 where s.saleDate >:dt
```

Mệnh đề `FETCH ALL PROPERTIES` buộc Hibernate lấy entity theo cách eager — ngay cả khi dùng mã đã được instrumentation và annotation `LAZY`.

Một lựa chọn khác để chỉ tải các cột đã chọn là dùng các đối tượng truyền dữ liệu (DTO) thay cho entity. Phương pháp này hoạt động giống nhau trong HQL và JPQL, tức là bạn khởi tạo một đối tượng trong truy vấn:

```
select new SalesHeadDTO(s.saleDate , s.eurValue
                       ,e.firstName, e.lastName)
  from Sales s
  join s.employee e
 where s.saleDate > :dt
```

Truy vấn chỉ chọn dữ liệu được yêu cầu và trả về một đối tượng `SalesHeadDTO` — một đối tượng Java đơn giản (POJO), không phải entity.

<!-- page 115 -->

Perl

Framework DBIx::Class không hoạt động như một entity manager nên tính kế thừa không gây ra vấn đề aliasing1. Cookbook hỗ trợ cách tiếp cận này. Định nghĩa schema sau định nghĩa lớp `Sales` trên hai cấp:

```
package UseTheIndexLuke::Schema::Result::SalesHead;
use base qw/DBIx::Class::Core/;

__PACKAGE__->table('sales');
__PACKAGE__->add_columns(qw/sale_id employee_id subsidiary_id
                            sale_date eur_value/);
__PACKAGE__->set_primary_key(qw/sale_id/);
__PACKAGE__->belongs_to('employee', 'Employees',
           {'foreign.employee_id'   => 'self.employee_id'
           ,'foreign.subsidiary_id' => 'self.subsidiary_id'});

package UseTheIndexLuke::Schema::Result::Sales;
use base qw/UseTheIndexLuke::Schema::Result::SalesHead/;

__PACKAGE__->table('sales');
__PACKAGE__->add_columns(qw/junk/);
```

Lớp `Sales` được dẫn xuất từ lớp `SalesHead` và bổ sung thuộc tính còn thiếu. Bạn có thể dùng cả hai lớp tùy theo nhu cầu. Lưu ý rằng việc thiết lập bảng cũng là bắt buộc trong lớp dẫn xuất.

Bạn có thể lấy toàn bộ thông tin chi tiết về nhân viên qua prefetch hoặc chỉ lấy các cột đã chọn như dưới đây:

```
my @sales =
   $schema->resultset('SalesHead')
          ->search($cond
                  ,{      join => 'employee'
                   ,'+columns' => ['employee.first_name'
                                  ,'employee.last_name']
                   }
                  );
```

Không thể chỉ tải các cột đã chọn từ bảng gốc — trong trường hợp này là `SalesHead`.

1 http://en.wikipedia.org/wiki/Aliasing_%28computing%29

<!-- page 116 -->

DBIx::Class 0.08192 tạo ra SQL sau. Nó lấy tất cả các cột từ bảng `SALES` và những thuộc tính đã chọn từ `EMPLOYEES`:

```
SELECT me.sale_id,
       me.employee_id,
       me.subsidiary_id,
       me.sale_date,
       me.eur_value,
       employee.first_name,
       employee.last_name
  FROM sales me
  JOIN employees employee
        ON( employee.employee_id   = me.employee_id
       AND  employee.subsidiary_id = me.subsidiary_id)
 WHERE(sale_date > ?)
```

PHP

Phiên bản 2 của framework Doctrine hỗ trợ lựa chọn thuộc tính trong runtime. Tài liệu cho biết các đối tượng được tải một phần có thể hoạt động bất thường và yêu cầu từ khóa `partial` để xác nhận rằng bạn chấp nhận các rủi ro. Ngoài ra, bạn phải chọn các cột primary key một cách tường minh:

```
$qb = $em->createQueryBuilder();
$qb->select('partial s.{sale_id, sale_date, eur_value},'
          . 'partial e.{employee_id, subsidiary_id, '
                     . 'first_name , last_name}')
   ->from('Sales', 's')
   ->join('s.employee', 'e')
   ->where("s.sale_date > :dt")
   ->setParameter('dt', $dt, Type::DATETIME);
```

SQL được tạo chứa các cột được yêu cầu và thêm một lần nữa các cột `SUBSIDIARY_ID` cùng `EMPLOYEE_ID` từ bảng `SALES`.

<!-- page 117 -->

```
SELECT s0_.sale_id       AS sale_id0,
       s0_.sale_date     AS sale_date1,
       s0_.eur_value     AS eur_value2,
       e1_.employee_id   AS employee_id3,
       e1_.subsidiary_id AS subsidiary_id4,
       e1_.first_name    AS first_name5,
       e1_.last_name     AS last_name6,
       s0_.subsidiary_id AS subsidiary_id7,
       s0_.employee_id   AS employee_id8
  FROM sales s0_
 INNER JOIN employees e1_
         ON s0_.subsidiary_id = e1_.subsidiary_id
        AND s0_.employee_id   = e1_.employee_id
 WHERE s0_.sale_date > ?
```

Các đối tượng được trả về tương thích với đối tượng đã được tải đầy đủ, nhưng những cột bị thiếu vẫn chưa được khởi tạo. Việc truy cập chúng *không* kích hoạt exception.

#### Cảnh báo

MySQL hoàn toàn không hỗ trợ hash join (feature request #59025)

<!-- page 118 -->
