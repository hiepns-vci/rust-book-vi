## Nested Loops

Nested loops join là thuật toán join cơ bản nhất. Nó hoạt động giống như khi dùng hai truy vấn lồng nhau: truy vấn bên ngoài, hay truy vấn dẫn dắt, để lấy kết quả từ một bảng và một truy vấn thứ hai chạy *cho mỗi hàng* từ truy vấn dẫn dắt để lấy dữ liệu tương ứng từ bảng còn lại.

Bạn thực sự có thể dùng “các câu select lồng nhau” để tự triển khai thuật toán nested loops. Tuy nhiên, đó là một cách tiếp cận rắc rối vì độ trễ mạng phát sinh chồng lên độ trễ đĩa, khiến thời gian phản hồi tổng thể còn tệ hơn. “Các câu select lồng nhau” vẫn rất phổ biến vì người ta dễ dàng triển khai chúng mà không nhận ra. Các công cụ ánh xạ đối tượng-quan hệ (ORM) đặc biệt “hữu ích” về mặt này…đến mức cái gọi là *vấn đề N+1 câu select* đã mang tiếng xấu trong lĩnh vực này.

Các ví dụ sau cho thấy những join bằng “câu select lồng nhau ngoài ý muốn” do các công cụ ORM khác nhau tạo ra. Các ví dụ tìm những nhân viên có họ bắt đầu bằng `'WIN'` và lấy tất cả bản ghi `SALES` của những nhân viên này.

Các ORM không tạo SQL join, thay vào đó chúng truy vấn bảng `SALES` bằng các câu select lồng nhau. Hiệu ứng này được gọi là “vấn đề N+1 câu select”, hay ngắn gọn là “vấn đề N+1”, vì nó thực thi tổng cộng N+1 câu select nếu truy vấn dẫn dắt trả về N hàng.

<!-- page 102 -->

Java

Ví dụ JPA dùng interface CriteriaBuilder.

```
CriteriaBuilder queryBuilder = em.getCriteriaBuilder();
CriteriaQuery<Employees>
   query = queryBuilder.createQuery(Employees.class);
Root<Employees> r = query.from(Employees.class);
query.where(
  queryBuilder.like(
    queryBuilder.upper(r.get(Employees_.lastName)),
    "WIN%"
  )
);

List<Employees> emp = em.createQuery(query).getResultList();

for (Employees e: emp) {
  // process Employee
  for (Sales s: e.getSales()) {
    // process sale for Employee
  }
}
```

Hibernate JPA 3.6.0 tạo ra N+1 truy vấn `select`:

```
select employees0_.subsidiary_id as subsidiary1_0_
       -- MORE COLUMNS
  from employees employees0_
 where upper(employees0_.last_name) like ?

  select sales0_.subsidiary_id as subsidiary4_0_1_
         -- MORE COLUMNS
    from sales sales0_
   where sales0_.subsidiary_id=?
     and sales0_.employee_id=?

  select sales0_.subsidiary_id as subsidiary4_0_1_
         -- MORE COLUMNS
    from sales sales0_
   where sales0_.subsidiary_id=?
     and sales0_.employee_id=?
```

<!-- page 103 -->

Perl

Ví dụ sau minh họa framework DBIx::Class của Perl:

```
my @employees =
   $schema->resultset('Employees')
          ->search({'UPPER(last_name)' => {-like=>'WIN%'}});

foreach my $employee (@employees) {
   G process Employee
   foreach my $sale ($employee->sales) {
      G process Sale for Employee
   }
}
```

DBIx::Class 0.08192 tạo ra N+1 truy vấn `select`:

```
SELECT me.employee_id, me.subsidiary_id
     , me.last_name, me.first_name, me.date_of_birth
  FROM employees me
 WHERE ( UPPER(last_name) LIKE ? )

   SELECT me.sale_id, me.employee_id, me.subsidiary_id
        , me.sale_date, me.eur_value
     FROM sales me
    WHERE ( ( me.employee_id = ?
      AND me.subsidiary_id = ? ) )

   SELECT me.sale_id, me.employee_id, me.subsidiary_id
        , me.sale_date, me.eur_value
     FROM sales me
    WHERE ( ( me.employee_id = ?
      AND me.subsidiary_id = ? ) )
```

PHP

Ví dụ Doctrine dùng interface query builder:

```
$qb = $em->createQueryBuilder();
$qb->select('e')
   ->from('Employees', 'e')
   ->where("upper(e.last_name) like :last_name")
   ->setParameter('last_name', 'WIN%');
$r = $qb->getQuery()->getResult();

foreach ($r as $row) {
   // process Employee
   foreach ($row->getSales() as $sale) {
      // process Sale for Employee
   }
}
```

<!-- page 104 -->

Doctrine 2.0.5 tạo ra N+1 truy vấn `select`:

```
SELECT e0_.employee_id AS employee_id0 -- MORE COLUMNS
  FROM employees e0_
 WHERE UPPER(e0_.last_name) LIKE ?

   SELECT t0.sale_id AS SALE_ID1 -- MORE COLUMNS
     FROM sales t0
    WHERE t0.subsidiary_id = ?
      AND t0.employee_id = ?

   SELECT t0.sale_id AS SALE_ID1 -- MORE COLUMNS
     FROM sales t0
    WHERE t0.subsidiary_id = ?
      AND t0.employee_id = ?
```

#### Bật ghi log SQL

Hãy bật ghi log SQL trong quá trình phát triển và xem xét các câu lệnh SQL được tạo ra.

DBIx::Class

> Chạy `export DBIC_TRACE=1` trong shell của bạn.

Doctrine

> Chỉ thực hiện được ở cấp mã nguồn — đừng quên tắt tính năng này trong môi trường production. Hãy cân nhắc tự xây dựng một logger có thể cấu hình.

```
$logger = new \Doctrine\DBAL\Logging\EchoSqlLogger;
$config->setSQLLogger($logger);
```

Hibernate (native)

> Đặt `<property name="show_sql">true</property>` trong `App.config` hoặc

```
hibernate.cfg.xml
```

JPA

> Đặt trong `persistence.xml`, nhưng nội dung phụ thuộc vào JPA provider:

```
<property name="eclipselink.logging.level" value="FINE"/>
<property name="hibernate.show_sql" value="TRUE"/>
<property name="openjpa.Log" value="SQL=TRACE"/>
```

Hầu hết ORM cũng cung cấp cách bật ghi log SQL bằng chương trình. Cách này có nguy cơ khiến thiết lập vô tình được triển khai lên môi trường production.

<!-- page 105 -->

Mặc dù cách tiếp cận bằng “các câu select lồng nhau” là một anti-pattern, nó vẫn giải thích nested loops join khá rõ. Database thực thi join đúng như các công cụ ORM ở trên. Vì vậy, việc đánh index cho nested loops join cũng giống như đánh index cho các câu lệnh `select` trình bày ở trên. Đó là một function-based index trên bảng `EMPLOYEES` và một concatenated index cho các join predicate trên bảng `SALES`:

```
CREATE INDEX emp_up_name ON employees (UPPER(last_name));
CREATE INDEX sales_emp ON sales (subsidiary_id, employee_id);
```

SQL join vẫn hiệu quả hơn cách dùng các câu select lồng nhau, mặc dù nó thực hiện cùng các thao tác tra cứu index, vì nó tránh được rất nhiều lượt giao tiếp qua mạng. Nó còn nhanh hơn ngay cả khi tổng lượng dữ liệu truyền đi lớn hơn do các thuộc tính của nhân viên bị lặp lại cho mỗi giao dịch bán hàng. Nguyên nhân nằm ở hai khía cạnh của hiệu năng: thời gian phản hồi và throughput; trong mạng máy tính, chúng ta gọi hai khía cạnh này là *latency* và *bandwidth*. Bandwidth chỉ ảnh hưởng nhỏ đến thời gian phản hồi, nhưng latency lại ảnh hưởng rất lớn. Điều đó có nghĩa là số lượt khứ hồi đến database quan trọng đối với thời gian phản hồi hơn lượng dữ liệu được truyền.

> **Mẹo**
>
> Hãy thực hiện join trong database.

Hầu hết công cụ ORM đều cung cấp một cách nào đó để tạo SQL join. Chế độ được gọi là *eager* *fetching* có lẽ là cách quan trọng nhất. Chế độ này thường được cấu hình ở cấp thuộc tính trong ánh xạ entity, chẳng hạn cho thuộc tính `employees` trong lớp `Sales`. Khi đó, công cụ ORM sẽ luôn join bảng `EMPLOYEES` lúc truy cập bảng `SALES`. Việc cấu hình eager fetching trong ánh xạ entity chỉ hợp lý nếu bạn luôn cần thông tin chi tiết về nhân viên cùng với dữ liệu bán hàng.

Eager fetching gây tác dụng ngược nếu bạn không cần các bản ghi con mỗi khi truy cập đối tượng cha. Đối với ứng dụng danh bạ điện thoại, tải các bản ghi `SALES` khi hiển thị thông tin chi tiết về nhân viên là không hợp lý. Trong những trường hợp khác, bạn có thể cần dữ liệu bán hàng liên quan, nhưng không phải lúc nào cũng cần. Cấu hình tĩnh không phải là giải pháp.

Để đạt hiệu năng tối ưu, bạn cần nắm toàn quyền kiểm soát các join. Những ví dụ sau cho thấy cách đạt được tính linh hoạt cao nhất bằng việc kiểm soát hành vi join trong runtime.

<!-- page 106 -->

Java

Interface JPA `CriteriaBuilder` cung cấp phương thức `Root<>.fetch()` để kiểm soát các join. Phương thức này cho phép bạn chỉ định thời điểm và cách join các đối tượng được tham chiếu vào truy vấn chính. Trong ví dụ này, chúng ta dùng left join để lấy tất cả nhân viên, kể cả khi một số người không có dữ liệu bán hàng.

> **Cảnh báo**
>
> JPA và Hibernate trả về nhân viên *cho mỗi giao dịch bán hàng.*
>
> Điều đó có nghĩa là một nhân viên có 30 giao dịch bán hàng sẽ xuất hiện 30 lần. Mặc dù rất khó chịu, đây là hành vi đã được quy định (EJB 3.0 persistency, đoạn 4.4.5.3 “Fetch Joins”). Bạn có thể tự loại bỏ bản ghi trùng lặp trong quan hệ cha hoặc dùng hàm `distinct()` như trong ví dụ.

```
CriteriaBuilder qb = em.getCriteriaBuilder();
CriteriaQuery<Employees> q = qb.createQuery(Employees.class);
Root<Employees> r = q.from(Employees.class);
q.where(queryBuilder.like(
    queryBuilder.upper(r.get(Employees_.lastName)),
    "WIN%")
);

r.fetch("sales", JoinType.LEFT);
// needed to avoid duplication of Employee records
query.distinct(true);

List<Employees> emp = em.createQuery(query).getResultList();
```

Hibernate 3.6.0 tạo câu lệnh SQL sau:

```
select distinct
       employees0_.subsidiary_id as subsidiary1_0_0_
     , employees0_.employee_id as employee2_0_0_
       -- MORE COLUMNS
     , sales1_.sale_id as sale1_0__
  from employees employees0_
  left outer join sales sales1_
          on employees0_.subsidiary_id=sales1_.subsidiary_id
         and employees0_.employee_id=sales1_.employee_id
 where upper(employees0_.last_name) like ?
```

Truy vấn có left join như mong đợi nhưng cũng có thêm từ khóa `distinct` không cần thiết. Đáng tiếc là JPA không cung cấp các lệnh gọi API riêng để lọc các mục cha bị trùng mà không đồng thời loại bỏ trùng lặp ở các bản ghi con. Từ khóa `distinct` trong truy vấn SQL là điều đáng lo vì hầu hết database sẽ thực sự lọc các bản ghi trùng lặp. Chỉ một số ít database nhận ra rằng primary key vốn đã bảo đảm tính duy nhất trong trường hợp này.

<!-- page 107 -->

API Hibernate native giải quyết vấn đề ở phía client bằng một result set transformer:

```
Criteria c = session.createCriteria(Employees.class);
c.add(Restrictions.ilike("lastName", 'Win%'));

c.setFetchMode("sales", FetchMode.JOIN);
c.setResultTransformer(Criteria.DISTINCT_ROOT_ENTITY);

List<Employees> result = c.list();
```

Nó tạo ra truy vấn sau:

```
select this_.subsidiary_id as subsidiary1_0_1_
     , this_.employee_id as employee2_0_1_
       -- MORE this_ columns on employees
     , sales2_.sale_id as sale1_3_
       -- MORE sales2_ columns on sales
  from employees this_
  left outer join sales sales2_
          on this_.subsidiary_id=sales2_.subsidiary_id
         and this_.employee_id=sales2_.employee_id
 where lower(this_.last_name) like ?
```

Phương thức này tạo ra SQL thuần túy, không có các mệnh đề ngoài ý muốn. Lưu ý rằng Hibernate dùng `lower()` cho các truy vấn không phân biệt chữ hoa chữ thường — đây là một chi tiết quan trọng đối với function-based index.

<!-- page 108 -->

Perl

Ví dụ sau dùng framework DBIx::Class của Perl:

```
my @employees =
   $schema->resultset('Employees')
          ->search({ 'UPPER(last_name)' => {-like => 'WIN%'}
                   , {prefetch => ['sales']}
                   });
```

DBIx::Class 0.08192 tạo câu lệnh SQL sau:

```
SELECT me.employee_id, me.subsidiary_id, me.last_name
       -- MORE COLUMNS
  FROM employees me
  LEFT JOIN sales sales
         ON (sales.employee_id   = me.employee_id
        AND  sales.subsidiary_id = me.subsidiary_id)
 WHERE ( UPPER(last_name) LIKE ? )
 ORDER BY sales.employee_id, sales.subsidiary_id
```

Hãy lưu ý mệnh đề `order by` — ứng dụng không yêu cầu mệnh đề này. Database phải sắp xếp tập kết quả tương ứng, và việc đó có thể mất một khoảng thời gian.

PHP

Ví dụ sau dùng framework Doctrine của PHP:

```
$qb = $em->createQueryBuilder();
$qb->select('e,s')
   ->from('Employees', 'e')
   ->leftJoin('e.sales', 's')
   ->where("upper(e.last_name) like :last_name")
   ->setParameter('last_name', 'WIN%');
$r = $qb->getQuery()->getResult();
```

Doctrine 2.0.5 tạo câu lệnh SQL sau:

```
SELECT e0_.employee_id AS employee_id0
       -- MORE COLUMNS
  FROM employees e0_
  LEFT JOIN sales s1_
         ON e0_.subsidiary_id = s1_.subsidiary_id
        AND e0_.employee_id = s1_.employee_id
 WHERE UPPER(e0_.last_name) LIKE ?
```

<!-- page 109 -->

Execution plan cho thấy phép toán `NESTED LOOPS OUTER`:

```
---------------------------------------------------------------
|Id |Operation                    | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 |SELECT STATEMENT             |             |  822 |   38 |
| 1 | NESTED LOOPS OUTER          |             |  822 |   38 |
| 2 |  TABLE ACCESS BY INDEX ROWID| EMPLOYEES   |    1 |    4 |
|*3 |   INDEX RANGE SCAN          | EMP_UP_NAME |    1 |      |
| 4 |  TABLE ACCESS BY INDEX ROWID| SALES       |  821 |   34 |
|*5 |   INDEX RANGE SCAN          | SALES_EMP   |   31 |      |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
  3 - access(UPPER("LAST_NAME") LIKE 'WIN%')
      filter(UPPER("LAST_NAME") LIKE 'WIN%')
  5 - access("E0_"."SUBSIDIARY_ID"="S1_"."SUBSIDIARY_ID"(+)
        AND  "E0_"."EMPLOYEE_ID"  ="S1_"."EMPLOYEE_ID"(+))
```

Trước tiên, database lấy kết quả từ bảng `EMPLOYEES` thông qua `EMP_UP_NAME`, sau đó lấy các bản ghi tương ứng từ bảng `SALES` cho từng nhân viên.

> **Mẹo**
>
> Hãy tìm hiểu kỹ ORM của bạn và kiểm soát các join.

Nested loops join mang lại hiệu năng tốt nếu truy vấn dẫn dắt trả về một tập kết quả nhỏ. Nếu không, optimizer có thể chọn một thuật toán join hoàn toàn khác, chẳng hạn như hash join được mô tả trong phần tiếp theo, nhưng điều này chỉ có thể xảy ra nếu ứng dụng dùng join để cho database biết dữ liệu mà nó thực sự cần.

<!-- page 110 -->
