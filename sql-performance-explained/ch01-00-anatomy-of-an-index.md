# Chương 1: Cấu tạo của một index

*“Index giúp truy vấn chạy nhanh”* là lời giải thích cơ bản nhất về index mà tôi từng thấy. Mặc dù mô tả rất đúng khía cạnh quan trọng nhất của index, lời giải thích này đáng tiếc vẫn chưa đủ cho cuốn sách. Chương này mô tả cấu trúc index theo cách ít hời hợt hơn nhưng không đi quá sâu vào chi tiết. Nội dung cung cấp vừa đủ kiến thức để bạn hiểu các khía cạnh về hiệu năng SQL được trình bày xuyên suốt cuốn sách.

Index là một cấu trúc riêng biệt trong database, được tạo bằng câu lệnh `create index`. Nó cần không gian đĩa riêng và lưu một bản sao dữ liệu của bảng đã được index. Điều đó có nghĩa index hoàn toàn là dữ liệu dư thừa. Việc tạo index không làm thay đổi dữ liệu của bảng; nó chỉ tạo ra một cấu trúc dữ liệu mới tham chiếu đến bảng. Xét cho cùng, index trong database rất giống phần mục lục tra cứu ở cuối sách: nó chiếm không gian riêng, chứa nhiều thông tin trùng lặp và tham chiếu đến nội dung thực tế được lưu ở một nơi khác.

> #### Clustered Indexes
>
> SQL Server và MySQL (khi dùng InnoDB) hiểu khái niệm “*index*” theo nghĩa rộng hơn. Chúng gọi những bảng chỉ bao gồm cấu trúc index là *clustered indexes*. Trong Oracle Database, các bảng này được gọi là Index-Organized Tables (IOT).
>
> Chương 5, “*Phân cụm dữ liệu*”, mô tả chúng chi tiết hơn và giải thích các ưu, nhược điểm của chúng.

Tìm kiếm trong index của database cũng giống như tìm kiếm trong một cuốn danh bạ điện thoại in trên giấy. Ý tưởng cốt lõi là mọi mục đều được sắp xếp theo một thứ tự xác định rõ ràng. Việc tìm dữ liệu trong một tập dữ liệu có thứ tự vừa nhanh vừa dễ vì thứ tự sắp xếp xác định vị trí của từng mục.

<!-- page 11 -->

Tuy nhiên, index trong database phức tạp hơn danh bạ in trên giấy vì nó liên tục thay đổi. Không thể cập nhật danh bạ in sau mỗi thay đổi, đơn giản vì giữa các mục hiện có không còn chỗ để thêm mục mới. Danh bạ in khắc phục vấn đề này bằng cách chỉ đưa các thay đổi đã tích lũy vào lần in tiếp theo. Một database SQL không thể chờ lâu như vậy. Nó phải xử lý ngay các câu lệnh `insert`, `delete` và `update`, đồng thời duy trì thứ tự index mà không di chuyển một lượng lớn dữ liệu.

Database kết hợp hai cấu trúc dữ liệu để giải quyết thách thức này: một doubly linked list và một cây tìm kiếm. Hai cấu trúc này giải thích phần lớn các đặc tính hiệu năng của database.
