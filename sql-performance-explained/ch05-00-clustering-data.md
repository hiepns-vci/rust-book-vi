# Chương 5: Phân cụm dữ liệu

### Sức mạnh thứ hai của index

Thuật ngữ *cluster* được sử dụng trong nhiều lĩnh vực khác nhau. Ví dụ, một cụm sao là một nhóm các ngôi sao. Mặt khác, một cụm máy tính là một nhóm máy tính phối hợp chặt chẽ với nhau—để giải quyết một bài toán phức tạp (cụm điện toán hiệu năng cao) hoặc để tăng tính sẵn sàng (cụm chuyển đổi dự phòng). Nói chung, cluster là những đối tượng có liên quan xuất hiện cùng nhau.

Trong lĩnh vực điện toán còn có một loại cluster khác—một loại thường bị hiểu sai: data cluster. Phân cụm dữ liệu nghĩa là lưu trữ dữ liệu được truy cập liên tiếp ở gần nhau để việc truy cập cần ít thao tác IO hơn. Data cluster rất quan trọng đối với việc tinh chỉnh database. Mặt khác, cụm máy tính cũng rất phổ biến trong bối cảnh database—do đó khiến thuật ngữ *cluster* trở nên rất mơ hồ. Câu “Hãy dùng một cluster để cải thiện hiệu năng database” chỉ là một ví dụ; câu này có thể đề cập đến cụm máy tính nhưng cũng có thể nói đến data cluster. Trong chương này, cluster thường đề cập đến *data cluster*.

Data cluster đơn giản nhất trong một database SQL là hàng. Database lưu trữ tất cả các cột của một hàng trong cùng một block database nếu có thể. Có ngoại lệ nếu một hàng không vừa trong một block—ví dụ khi có các kiểu LOB.

> #### Kho lưu trữ dạng cột
>
> Database hướng cột, hay column-store, tổ chức các bảng theo dạng cột. Mô hình này có lợi khi truy cập nhiều hàng nhưng chỉ một vài cột—một kiểu truy cập rất phổ biến trong data warehouse (OLAP).

<!-- page 121 -->

Index cho phép phân cụm dữ liệu. Nền tảng của điều này đã được giải thích trong Chương 1, “*Cấu trúc của một index*”: các leaf node của index lưu trữ các cột được lập index theo thứ tự để các giá trị tương tự nằm cạnh nhau. Điều đó có nghĩa là index tạo ra các cụm hàng có giá trị tương tự. Khả năng phân cụm dữ liệu này quan trọng đến mức tôi gọi nó là *sức mạnh* *thứ hai của index*.

Các phần sau giải thích cách dùng index để phân cụm dữ liệu và cải thiện hiệu năng truy vấn.
