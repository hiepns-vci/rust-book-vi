## Cây tìm kiếm (B-tree)

Các leaf node của index được lưu theo thứ tự tùy ý; vị trí trên đĩa không tương ứng với vị trí logic theo thứ tự index. Điều này giống như một cuốn danh bạ điện thoại có các trang bị xáo trộn. Nếu bạn tìm “Smith” nhưng lần đầu lại mở danh bạ ở “Robinson”, hoàn toàn không thể chắc rằng Smith nằm sau Robinson. Database cần một cấu trúc thứ hai để nhanh chóng tìm mục cần thiết giữa các trang bị xáo trộn: một *cây tìm kiếm cân bằng*, gọi tắt là B-tree.

**Hình 1.2. Cấu trúc B-tree**

![Hình 1.2. Cấu trúc B-tree](images/fig-01-02.png)

Hình 1.2 trình bày một index ví dụ có 30 mục. Doubly linked list thiết lập thứ tự logic giữa các leaf node. Root node và branch node hỗ trợ tìm kiếm nhanh giữa các leaf node.

Hình này làm nổi bật một branch node và các leaf node mà nó tham chiếu đến. Mỗi mục trong branch node tương ứng với giá trị lớn nhất trong leaf node liên quan. Cụ thể, giá trị lớn nhất trong leaf node đầu tiên là 46 nên mục đầu tiên trong branch node cũng là 46. Điều tương tự áp dụng cho các leaf node khác, vì vậy cuối cùng branch node chứa các giá trị 46, 53, 57 và 83. Theo cách này, một tầng branch node được xây dựng cho đến khi tất cả leaf node đều được một branch node bao phủ.

<!-- page 14 -->

Tầng tiếp theo được xây dựng theo cách tương tự nhưng nằm phía trên tầng branch node đầu tiên. Quy trình này lặp lại cho đến khi tất cả key nằm vừa trong một node duy nhất, đó là *root node*. Cấu trúc này là một *cây tìm kiếm cân bằng* vì độ sâu của cây bằng nhau tại mọi vị trí; khoảng cách từ root node đến leaf node ở mọi nơi đều như nhau.

> **Ghi chú**
>
> B-tree là một cây cân bằng, không phải cây nhị phân.

Sau khi được tạo, index sẽ do database tự động duy trì. Database áp dụng mọi thao tác `insert`, `delete` và `update` lên index, đồng thời giữ cho cây cân bằng, do đó phát sinh chi phí duy trì đối với các thao tác ghi. Chương 8, “*Thay đổi dữ liệu*”, giải thích nội dung này chi tiết hơn.

**Hình 1.3. Tree traversal trên B-tree**

![Hình 1.3. Tree traversal trên B-tree](images/fig-01-03.png)

Hình 1.3 trình bày một phần của index để minh họa quá trình tìm kiếm key “57”. Tree traversal bắt đầu tại root node ở phía bên trái. Mỗi mục được xử lý theo thứ tự tăng dần cho đến khi gặp một giá trị lớn hơn hoặc bằng (>=) giá trị tìm kiếm (57). Trong hình, đó là mục 83. Database đi theo tham chiếu đến branch node tương ứng và lặp lại quy trình cho đến khi tree traversal đến một leaf node.

> **Quan trọng**
>
> B-tree cho phép database nhanh chóng tìm thấy một leaf node.

<!-- page 15 -->

Tree traversal là một thao tác rất hiệu quả, hiệu quả đến mức tôi gọi nó là *sức mạnh đầu tiên của việc dùng index*. Nó diễn ra gần như tức thời, ngay cả trên một tập dữ liệu khổng lồ. Điều này trước hết là nhờ tính cân bằng của cây, cho phép truy cập mọi phần tử với cùng số bước, và tiếp đến là nhờ độ sâu cây tăng theo logarit. Điều đó có nghĩa độ sâu cây tăng rất chậm so với số lượng leaf node. Index trong hệ thống thực tế với hàng triệu bản ghi thường có độ sâu bằng bốn hoặc năm. Hầu như không bao giờ gặp cây có độ sâu bằng sáu. Khung “Khả năng mở rộng theo logarit” mô tả nội dung này chi tiết hơn.
