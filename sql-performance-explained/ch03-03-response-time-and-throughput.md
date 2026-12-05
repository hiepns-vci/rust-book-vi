## Response time và throughput

Phần cứng lớn hơn không phải lúc nào cũng nhanh hơn, nhưng thường có thể xử lý nhiều tải hơn. Có thể ví phần cứng lớn hơn với một đường cao tốc rộng hơn thay vì một chiếc xe nhanh hơn: bạn không thể lái nhanh hơn, hay nói chính xác là bạn không được phép, chỉ vì đường có nhiều làn hơn. Đó là lý do việc bổ sung phần cứng không tự động cải thiện các truy vấn SQL chậm.

Chúng ta không còn ở thập niên 1990. Vào thời điểm đó, sức mạnh tính toán của CPU đơn nhân tăng nhanh chóng. Hầu hết vấn đề về response time đều biến mất trên phần cứng mới hơn chỉ nhờ CPU được cải thiện. Điều đó giống như các mẫu xe mới liên tục chạy nhanh gấp đôi các mẫu xe cũ qua mỗi năm! Tuy nhiên, sức mạnh CPU đơn nhân đã chạm giới hạn trong những năm đầu của thế kỷ 21. Hầu như không còn sự cải thiện nào trên phương diện này. Để tiếp tục chế tạo những CPU ngày càng mạnh hơn, các nhà cung cấp phải chuyển sang chiến lược đa nhân. Mặc dù chiến lược này cho phép nhiều tác vụ chạy đồng thời, nó không cải thiện hiệu năng nếu chỉ có một tác vụ. Hiệu năng có nhiều hơn một phương diện.

Mở rộng theo chiều ngang, tức là bổ sung thêm server, cũng có những hạn chế tương tự. Mặc dù nhiều server hơn có thể xử lý nhiều request hơn, chúng không cải thiện response time của một truy vấn cụ thể. Để tìm kiếm nhanh hơn, bạn cần một search tree hiệu quả, kể cả trong các hệ thống phi quan hệ như CouchDB và MongoDB.

> **Quan trọng**
>
> Đánh index đúng cách là phương pháp tốt nhất để giảm response time của truy vấn, trong cả database SQL quan hệ lẫn hệ thống phi quan hệ.

<!-- page 97 -->

Việc đánh index đúng cách nhằm khai thác triệt để khả năng mở rộng theo hàm logarit của index B-tree. Đáng tiếc, việc đánh index thường được thực hiện rất cẩu thả. Biểu đồ trong phần “Ảnh hưởng của khối lượng dữ liệu đến hiệu năng” cho thấy rõ tác động của việc đánh index cẩu thả.

**Hình 3.5. Response time theo khối lượng dữ liệu**

![Hình 3.5. Response time theo khối lượng dữ liệu](images/fig-03-05.png)

Sự khác biệt về response time giữa một index cẩu thả và một index đúng cách thật đáng kinh ngạc. Gần như không thể bù đắp tác động này bằng cách bổ sung thêm phần cứng. Ngay cả khi bạn có thể giảm response time bằng phần cứng, việc đó có phải là giải pháp tốt nhất cho vấn đề này hay không vẫn là điều đáng cân nhắc.

Nhiều hệ thống được gọi là NoSQL vẫn tuyên bố có thể giải quyết mọi vấn đề hiệu năng bằng khả năng mở rộng theo chiều ngang. Tuy nhiên, khả năng mở rộng này phần lớn chỉ giới hạn ở các operation ghi và được thực hiện bằng mô hình được gọi là eventual consistency. Database SQL sử dụng mô hình strict consistency làm chậm các operation ghi, nhưng điều đó không nhất thiết đồng nghĩa với throughput kém. Bạn có thể tìm hiểu thêm về chủ đề này trong khung có tiêu đề “Eventual consistency và định lý CAP”.

Phần cứng nhiều hơn thường không cải thiện response time. Trên thực tế, nó thậm chí có thể khiến hệ thống chậm hơn vì độ phức tạp bổ sung có thể tích lũy thêm latency. Network latency sẽ không phải là vấn đề nếu ứng dụng và database chạy trên cùng một máy tính, nhưng thiết lập này khá hiếm trong các môi trường production, nơi database và ứng dụng thường được cài đặt trên phần cứng chuyên dụng. Các chính sách bảo mật thậm chí có thể yêu cầu một firewall nằm giữa application server và database, thường làm network latency tăng gấp đôi. Hạ tầng càng phức tạp, latency tích lũy càng nhiều và phản hồi càng chậm. Tác động này thường dẫn đến một quan sát trái với trực giác: phần cứng production đắt tiền lại chậm hơn môi trường máy tính để bàn giá rẻ được dùng cho development.

<!-- page 98 -->

### Eventual consistency và định lý CAP

Việc duy trì strict consistency trong một hệ thống phân tán đòi hỏi sự phối hợp đồng bộ của tất cả các operation ghi giữa các node. Nguyên tắc này có hai tác dụng phụ không mong muốn: (1) nó bổ sung latency và làm tăng response time; (2) nó làm giảm availability tổng thể vì nhiều thành viên phải cùng lúc ở trạng thái sẵn sàng để hoàn thành một operation ghi.

Một database SQL *phân tán* thường bị nhầm với các cụm máy tính sử dụng hệ thống lưu trữ dùng chung hoặc cơ chế sao chép master-slave. Thực tế, một database *phân tán* giống một cửa hàng trực tuyến được tích hợp với hệ thống ERP hơn; chúng thường là hai sản phẩm khác nhau từ hai nhà cung cấp khác nhau. Consistency giữa hai hệ thống vẫn là một mục tiêu đáng mong muốn và thường đạt được bằng giao thức two-phase commit (2PC). Giao thức này thiết lập các transaction toàn cục mang lại hành vi “tất cả hoặc không gì cả” quen thuộc trên nhiều database. Chỉ có thể hoàn thành một transaction toàn cục nếu tất cả thành viên tham gia đều sẵn sàng. Do đó, giao thức này làm giảm availability tổng thể.

Hệ thống phân tán càng có nhiều node thì việc duy trì strict consistency càng trở nên khó khăn. Gần như không thể duy trì strict consistency nếu hệ thống có nhiều hơn một vài node. Mặt khác, việc từ bỏ strict consistency giải quyết vấn đề availability và loại bỏ response time gia tăng. Ý tưởng cơ bản là tái thiết lập consistency toàn cục sau khi hoàn thành operation ghi trên một tập con các node. Cách tiếp cận này chỉ để lại một vấn đề chưa được giải quyết: không thể ngăn chặn xung đột nếu hai node chấp nhận các thay đổi mâu thuẫn nhau. Cuối cùng, consistency đạt được bằng cách *xử lý* xung đột chứ không phải bằng cách *ngăn chặn* chúng. Trong ngữ cảnh đó, consistency có nghĩa là tất cả các node có cùng dữ liệu; đó không nhất thiết là dữ liệu chính xác hoặc tốt nhất.

Định lý CAP của Brewer mô tả các mối phụ thuộc tổng quát giữa *C*onsistency, *A*vailability và *P*artition tolerance.

<!-- page 99 -->

Một latency rất quan trọng khác là disk seek time. Ổ đĩa cứng quay (HDD) cần khá nhiều thời gian để định vị các bộ phận cơ học sao cho có thể đọc dữ liệu được yêu cầu, thường là vài mili giây. Latency này xuất hiện bốn lần khi duyệt một B-tree có bốn tầng, tổng cộng là vài chục mili giây. Mặc dù đó là khoảng thời gian gần như vô tận đối với máy tính, nó vẫn thấp hơn nhiều so với ngưỡng cảm nhận của chúng ta khi chỉ diễn ra một lần. Tuy nhiên, rất dễ kích hoạt hàng trăm hoặc thậm chí hàng nghìn lần disk seek chỉ bằng một câu lệnh SQL, đặc biệt khi kết hợp nhiều bảng bằng một operation join. Mặc dù caching làm giảm đáng kể vấn đề và các công nghệ mới như SSD rút ngắn seek time xuống một bậc độ lớn, join nhìn chung vẫn bị nghi ngờ là chậm. Vì vậy, chương tiếp theo sẽ giải thích cách sử dụng index để join các bảng một cách hiệu quả.

> #### Ổ đĩa thể rắn (SSD) và caching
>
> Ổ đĩa thể rắn (SSD) là một công nghệ lưu trữ khối không sử dụng bộ phận chuyển động. Seek time điển hình của SSD nhanh hơn một bậc độ lớn so với seek time của HDD. SSD bắt đầu được cung cấp cho hệ thống lưu trữ doanh nghiệp vào khoảng năm 2010 nhưng không được sử dụng phổ biến cho database do chi phí cao và tuổi thọ hạn chế.
>
> Tuy nhiên, database cache dữ liệu được truy cập thường xuyên trong bộ nhớ chính. Điều này đặc biệt hữu ích đối với dữ liệu cần thiết cho mọi lần truy cập index, chẳng hạn như các root node của index. Database có thể cache hoàn toàn các index được sử dụng thường xuyên để một lần tra cứu index không kích hoạt bất kỳ lần disk seek nào.

<!-- page 100 -->
