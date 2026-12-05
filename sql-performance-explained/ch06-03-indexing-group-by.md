## Đánh index cho Group By

Các database SQL sử dụng hai thuật toán `group by` hoàn toàn khác nhau. Thuật toán đầu tiên, thuật toán hash, tổng hợp các bản ghi đầu vào trong một bảng hash tạm thời. Sau khi tất cả các bản ghi đầu vào được xử lý, bảng hash được trả về làm kết quả. Thuật toán thứ hai, thuật toán sort/group, trước tiên sắp xếp dữ liệu đầu vào theo khóa gom nhóm để các hàng của mỗi nhóm nối tiếp nhau ngay lập tức. Sau đó, database chỉ cần tổng hợp chúng. Nhìn chung, cả hai thuật toán đều cần hiện thực hóa một trạng thái trung gian, vì vậy chúng không được thực thi theo kiểu pipelined. Tuy nhiên, thuật toán sort/group có thể dùng một index để tránh thao tác sắp xếp, qua đó cho phép thực thi `group by` theo kiểu pipelined.

> **Ghi chú**
>
> MySQL 5.6 không sử dụng thuật toán hash. Tuy vậy, cách tối ưu cho thuật toán sort/group vẫn hoạt động như mô tả dưới đây.

Hãy xem xét truy vấn sau đây. Truy vấn trả về doanh thu của ngày hôm qua được gom nhóm theo `PRODUCT_ID`:

```
SELECT product_id, sum(eur_value)
  FROM sales
 WHERE sale_date = TRUNC(sysdate) - INTERVAL '1' DAY
 GROUP BY product_id;
```

Với index trên `SALE_DATE` và `PRODUCT_ID` đã biết từ phần trước, thuật toán sort/group phù hợp hơn vì một `INDEX RANGE SCAN` tự động trả về các hàng theo thứ tự cần thiết. Điều đó có nghĩa là database tránh việc hiện thực hóa vì không cần một thao tác sắp xếp tường minh—`group by` được thực thi theo kiểu pipelined.

```
---------------------------------------------------------------
|Id |Operation                    | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 |SELECT STATEMENT             |             |   17 |  192 |
| 1 | SORT GROUP BY NOSORT        |             |   17 |  192 |
| 2 |  TABLE ACCESS BY INDEX ROWID| SALES       |  321 |  192 |
|*3 |   INDEX RANGE SCAN          | SALES_DT_PR |  321 |    3 |
---------------------------------------------------------------
```

<!-- page 149 -->

Execution plan của database Oracle đánh dấu một thao tác `SORT GROUP BY` theo kiểu pipelined bằng phần bổ sung `NOSORT`. Execution plan của các database khác hoàn toàn không đề cập đến bất kỳ thao tác sắp xếp nào.

`group by` theo kiểu pipelined có các điều kiện tiên quyết giống như `order by` theo kiểu pipelined, ngoại trừ việc không có các modifier `ASC` và `DESC`. Điều đó có nghĩa là việc định nghĩa một index với các modifier `ASC`/`DESC` không nên ảnh hưởng đến việc thực thi `group by` theo kiểu pipelined. Điều tương tự cũng đúng với `NULLS FIRST`/`LAST`. Tuy nhiên, có những database không thể sử dụng đúng cách một index `ASC`/`DESC` cho `group by` theo kiểu pipelined.

> **Cảnh báo**
>
> Đối với PostgreSQL, bạn phải thêm một mệnh đề `order by` để làm cho index có cách sắp xếp `NULLS LAST` có thể được sử dụng cho `group by` theo kiểu pipelined.
>
> Database Oracle không thể đọc index theo chiều ngược lại để thực thi `group by` theo kiểu pipelined có một `order by` theo sau.

Nếu mở rộng truy vấn để xét tất cả giao dịch bán hàng *kể từ ngày hôm qua*, như chúng ta đã làm trong ví dụ về `order by` theo kiểu pipelined, việc này sẽ ngăn cản `group by` theo kiểu pipelined vì cùng một lý do như trước: `INDEX RANGE SCAN` không trả về các hàng được sắp xếp theo khóa gom nhóm (so sánh với Hình 6.1 ở trang 131).

```
SELECT product_id, sum(eur_value)
  FROM sales
 WHERE sale_date >= TRUNC(sysdate) - INTERVAL '1' DAY
 GROUP BY product_id;

---------------------------------------------------------------
|Id |Operation                    | Name        | Rows | Cost |
---------------------------------------------------------------
| 0 |SELECT STATEMENT             |             |   24 |  356 |
| 1 | HASH GROUP BY               |             |   24 |  356 |
| 2 |  TABLE ACCESS BY INDEX ROWID| SALES       |  596 |  355 |
|*3 |   INDEX RANGE SCAN          | SALES_DT_PR |  596 |    4 |
---------------------------------------------------------------
```

Thay vào đó, database Oracle sử dụng thuật toán hash. Ưu điểm của thuật toán hash là nó chỉ cần lưu đệm *kết quả đã tổng hợp*, trong khi thuật toán sort/group hiện thực hóa *toàn bộ tập dữ liệu đầu vào*. Nói cách khác: thuật toán hash cần ít bộ nhớ hơn.

<!-- page 150 -->

Cũng như với `order by` theo kiểu pipelined, thực thi nhanh không phải là khía cạnh quan trọng nhất của việc thực thi `group by` theo kiểu pipelined. Điều quan trọng hơn là database thực thi nó theo kiểu pipelined và trả về kết quả đầu tiên trước khi đọc toàn bộ dữ liệu đầu vào. Đây là điều kiện tiên quyết cho các phương pháp tối ưu nâng cao được giải thích trong chương tiếp theo.

> **Suy ngẫm**
>
> Bạn có thể nghĩ ra bất kỳ thao tác database nào khác—ngoài sắp xếp và gom nhóm—có khả năng sử dụng một index để tránh sắp xếp không?

<!-- page 151 -->

<!-- page 152 -->
