# Chương 6: Sắp xếp và gom nhóm

Sắp xếp là một thao tác tiêu tốn rất nhiều tài nguyên. Thao tác này cần một lượng thời gian CPU đáng kể, nhưng vấn đề chính là database phải tạm thời lưu đệm các kết quả. Xét cho cùng, một thao tác sắp xếp phải đọc toàn bộ dữ liệu đầu vào trước khi có thể tạo ra kết quả đầu tiên. Các thao tác sắp xếp không thể được thực thi theo kiểu pipelined—điều này có thể trở thành vấn đề với các tập dữ liệu lớn.

Một index cung cấp cách biểu diễn có thứ tự của dữ liệu được đánh index: nguyên lý này đã được mô tả trong Chương 1. Chúng ta cũng có thể nói rằng một index lưu dữ liệu ở dạng đã được sắp xếp trước. Trên thực tế, index được sắp xếp giống hệt như khi sử dụng định nghĩa index trong một mệnh đề `order by`. Vì vậy, không có gì ngạc nhiên khi chúng ta có thể dùng index để tránh thao tác sắp xếp nhằm đáp ứng một mệnh đề `order by`.

Trớ trêu thay, một `INDEX RANGE SCAN` cũng trở nên kém hiệu quả đối với các tập dữ liệu lớn—đặc biệt khi theo sau nó là một lần truy cập bảng. Điều này có thể triệt tiêu lợi ích thu được từ việc tránh thao tác sắp xếp. Trong trường hợp này, một `FULL TABLE SCAN` cùng với thao tác sắp xếp tường minh thậm chí có thể nhanh hơn. Một lần nữa, nhiệm vụ của optimizer là đánh giá các execution plan khác nhau và chọn ra phương án tốt nhất.

Tuy nhiên, việc thực thi `order by` bằng index không chỉ tiết kiệm công sức sắp xếp; nó còn có thể trả về các kết quả đầu tiên mà không cần xử lý toàn bộ dữ liệu đầu vào. Vì thế, `order by` được thực thi theo kiểu *pipelined*. Chương 7, “Kết quả từng phần”, giải thích cách khai thác việc thực thi pipelined để triển khai các truy vấn pagination hiệu quả. Điều này khiến `order by` theo kiểu pipelined trở nên quan trọng đến mức tôi gọi nó là *sức mạnh thứ ba của việc đánh index*.

Chương này giải thích cách sử dụng một index để thực thi `order by` theo kiểu pipelined. Để làm được điều đó, chúng ta phải đặc biệt chú ý đến sự tương tác với mệnh đề `where`, cũng như các modifier `ASC` và `DESC`. Chương này kết thúc bằng việc áp dụng các kỹ thuật đó cho cả các mệnh đề `group by`.

<!-- page 139 -->
