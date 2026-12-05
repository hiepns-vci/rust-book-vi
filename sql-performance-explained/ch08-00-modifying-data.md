# Chương 8: Thay đổi dữ liệu

Cho đến đây, chúng ta mới chỉ thảo luận về hiệu năng truy vấn, nhưng SQL không chỉ dành cho các truy vấn. SQL cũng hỗ trợ thao tác dữ liệu. Các lệnh tương ứng—`insert`, `delete` và `update`—tạo thành cái gọi là “ngôn ngữ thao tác dữ liệu” (DML)—một phần của tiêu chuẩn SQL. Hiệu năng của các lệnh này phần lớn chịu tác động tiêu cực từ các index.

Index hoàn toàn là dữ liệu dư thừa. Nó chỉ chứa dữ liệu cũng được lưu trong bảng. Trong các thao tác ghi, database phải giữ cho những dữ liệu dư thừa đó nhất quán. Cụ thể, điều này có nghĩa là `insert`, `delete` và `update` không chỉ tác động đến bảng mà còn đến các index lưu bản sao của dữ liệu bị ảnh hưởng.
