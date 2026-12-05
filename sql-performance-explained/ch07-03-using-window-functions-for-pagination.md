## Sử dụng window function cho pagination

Window function cung cấp thêm một cách khác để triển khai pagination trong SQL. Đây là một phương pháp linh hoạt và trên hết là tuân thủ tiêu chuẩn. Tuy nhiên, chỉ SQL Server và Oracle database có thể dùng chúng cho truy vấn top-N pipelined. PostgreSQL không dừng quá trình quét index sau khi lấy đủ số hàng và do đó thực thi những truy vấn này rất kém hiệu quả. MySQL hoàn toàn không hỗ trợ window function.

Ví dụ sau dùng window function `ROW_NUMBER` cho một truy vấn pagination:

```
SELECT *
  FROM ( SELECT sales.*
              , ROW_NUMBER() OVER (ORDER BY sale_date DESC
                                          , sale_id   DESC) rn
           FROM sales
       ) tmp
 WHERE rn between 11 and 20
 ORDER BY sale_date DESC, sale_id DESC;
```

Hàm `ROW_NUMBER` đánh số các hàng theo thứ tự sắp xếp được định nghĩa trong mệnh đề `over`. Mệnh đề `where` bên ngoài dùng thứ tự đánh số này để giới hạn kết quả ở trang thứ hai (các hàng từ 11 đến 20).

Oracle database nhận diện điều kiện dừng và dùng index trên `SALE_DATE` và `SALE_ID` để tạo ra hành vi top-N pipelined:

```
---------------------------------------------------------------
|Id | Operation                      | Name    | Rows |  Cost |
---------------------------------------------------------------
| 0 | SELECT STATEMENT               |         | 1004K| 36877 |
|*1 |  VIEW                          |         | 1004K| 36877 |
|*2 |   WINDOW NOSORT STOPKEY        |         | 1004K| 36877 |
| 3 |    TABLE ACCESS BY INDEX ROWID | SALES   | 1004K| 36877 |
| 4 |     INDEX FULL SCAN DESCENDING | SL_DTID | 1004K|  2955 |
---------------------------------------------------------------

Predicate Information (identified by operation id):
---------------------------------------------------
1 - filter("RN">=11 AND "RN"<=20)
2 - filter(ROW_NUMBER() OVER (
           ORDER BY "SALE_DATE" DESC, "SALE_ID" DESC )<=20)
```

<!-- page 166 -->

Operation `WINDOW NOSORT STOPKEY` cho biết không có thao tác sắp xếp (`NOSORT`) và database dừng việc thực thi khi đạt đến ngưỡng trên (`STOPKEY`). Xét rằng các operation bị dừng được thực thi theo kiểu pipelined, điều đó có nghĩa là truy vấn này hiệu quả ngang với offset method được giải thích trong phần trước.

Tuy nhiên, điểm mạnh của window function không phải là pagination mà là các phép tính phân tích. Nếu bạn chưa từng dùng window function, bạn chắc chắn nên dành vài giờ nghiên cứu tài liệu tương ứng.

<!-- page 167 -->

<!-- page 168 -->