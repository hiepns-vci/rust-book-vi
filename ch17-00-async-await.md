<!-- source: https://doc.rust-lang.org/stable/book/ch17-00-async-await.html -->

# Nền tảng của lập trình bất đồng bộ: Async, Await, Future và Stream

Nhiều thao tác mà chúng ta yêu cầu máy tính thực hiện có thể mất một lúc mới hoàn thành. Sẽ thật tốt nếu chúng ta có thể làm việc khác trong khi chờ những tiến trình chạy lâu đó hoàn tất. Máy tính hiện đại cung cấp hai kỹ thuật để làm việc trên nhiều hơn một thao tác cùng lúc: parallelism (song song) và concurrency (đồng thời). Tuy nhiên, logic chương trình của chúng ta phần lớn được viết theo kiểu tuyến tính. Chúng ta muốn có thể chỉ ra các thao tác mà một chương trình cần thực hiện và những điểm mà tại đó một hàm có thể tạm dừng để một phần khác của chương trình chạy thay, mà không cần phải chỉ định trước chính xác thứ tự và cách thức mà từng đoạn code sẽ chạy. *Lập trình bất đồng bộ* (asynchronous programming) là một sự trừu tượng hóa cho phép chúng ta diễn đạt code theo các điểm có thể tạm dừng và các kết quả sẽ có về sau, đồng thời lo giúp chúng ta các chi tiết về việc điều phối.

Chương này xây dựng dựa trên việc dùng thread cho parallelism và concurrency ở Chương 16 bằng cách giới thiệu một cách tiếp cận khác để viết code: future, stream của Rust, cú pháp `async` và `await` cho phép chúng ta diễn đạt cách các thao tác có thể chạy bất đồng bộ, và các crate bên thứ ba implement các async runtime: code quản lý và điều phối việc thực thi các thao tác bất đồng bộ.

Hãy xem xét một ví dụ. Giả sử bạn đang xuất (export) một video bạn đã làm về một buổi lễ gia đình, một thao tác có thể mất từ vài phút đến vài giờ. Việc xuất video sẽ dùng nhiều sức mạnh CPU và GPU nhất có thể. Nếu bạn chỉ có một nhân CPU và hệ điều hành của bạn không tạm dừng việc xuất đó cho đến khi nó hoàn tất—tức là nếu nó thực thi việc xuất một cách *đồng bộ* (synchronously)—bạn sẽ không thể làm gì khác trên máy tính trong khi tác vụ đó đang chạy. Đó sẽ là một trải nghiệm khá bực bội. May mắn thay, hệ điều hành trên máy tính của bạn có thể, và thực sự có, ngắt việc xuất một cách vô hình đủ thường xuyên để bạn có thể làm các việc khác cùng lúc.

Giờ giả sử bạn đang tải xuống một video do người khác chia sẻ, việc này cũng có thể mất một lúc nhưng không chiếm nhiều thời gian CPU đến vậy. Trong trường hợp này, CPU phải chờ dữ liệu đến từ mạng. Dù bạn có thể bắt đầu đọc dữ liệu ngay khi nó bắt đầu đến, có thể mất một khoảng thời gian để toàn bộ dữ liệu xuất hiện. Ngay cả khi dữ liệu đã có đủ, nếu video khá lớn, có thể mất ít nhất một hai giây để tải toàn bộ. Nghe có vẻ không nhiều, nhưng đó là một khoảng thời gian rất dài đối với một bộ xử lý hiện đại, thứ có thể thực hiện hàng tỷ phép toán mỗi giây. Một lần nữa, hệ điều hành sẽ ngắt chương trình của bạn một cách vô hình để CPU có thể làm việc khác trong khi chờ lời gọi mạng hoàn tất.

Việc xuất video là ví dụ về một thao tác *CPU-bound* hay *compute-bound* (bị giới hạn bởi tính toán). Nó bị giới hạn bởi tốc độ xử lý dữ liệu tiềm năng của máy tính bên trong CPU hoặc GPU, và lượng tốc độ đó có thể dành cho thao tác. Việc tải video là ví dụ về một thao tác *I/O-bound*, vì nó bị giới hạn bởi tốc độ *nhập và xuất* (input and output) của máy tính; nó chỉ có thể nhanh bằng tốc độ dữ liệu được gửi qua mạng.

Trong cả hai ví dụ này, những lần ngắt vô hình của hệ điều hành cung cấp một dạng concurrency. Tuy nhiên, concurrency đó chỉ xảy ra ở cấp độ toàn bộ chương trình: hệ điều hành ngắt một chương trình để các chương trình khác làm được việc. Trong nhiều trường hợp, vì chúng ta hiểu chương trình của mình ở mức chi tiết hơn nhiều so với hệ điều hành, chúng ta có thể nhận ra những cơ hội concurrency mà hệ điều hành không thấy được.

Ví dụ, nếu chúng ta đang xây dựng một công cụ quản lý việc tải file, chúng ta nên có thể viết chương trình sao cho việc bắt đầu một lượt tải sẽ không làm đứng UI, và người dùng nên có thể bắt đầu nhiều lượt tải cùng lúc. Tuy nhiên, nhiều API của hệ điều hành để tương tác với mạng là *blocking* (chặn); tức là chúng chặn tiến trình của chương trình cho đến khi dữ liệu mà chúng đang xử lý hoàn toàn sẵn sàng.

Lưu ý: Nếu bạn nghĩ kỹ thì đây là cách mà *hầu hết* các lời gọi hàm hoạt động. Tuy nhiên, thuật ngữ *blocking* thường được dành cho các lời gọi hàm tương tác với file, mạng, hoặc các tài nguyên khác trên máy tính, bởi vì đó là những trường hợp mà một chương trình riêng lẻ sẽ được lợi nếu thao tác là *không* chặn (*non*-blocking).

Chúng ta có thể tránh chặn main thread bằng cách tạo một thread riêng để tải từng file. Tuy nhiên, chi phí tài nguyên hệ thống mà những thread đó sử dụng rốt cuộc sẽ trở thành vấn đề. Sẽ tốt hơn nếu ngay từ đầu lời gọi không chặn, và thay vào đó chúng ta có thể định nghĩa một số tác vụ mà ta muốn chương trình hoàn thành và để runtime chọn thứ tự và cách thức tốt nhất để chạy chúng.

Đó chính xác là những gì mà sự trừu tượng *async* (viết tắt của *asynchronous*, bất đồng bộ) của Rust mang lại cho chúng ta. Trong chương này, bạn sẽ học tất cả về async khi chúng ta đi qua các chủ đề sau:

- Cách dùng cú pháp `async` và `await` của Rust và thực thi các hàm bất đồng bộ với một runtime
- Cách dùng mô hình async để giải quyết một số thử thách giống như những gì chúng ta đã xem ở Chương 16
- Cách mà đa luồng (multithreading) và async cung cấp những giải pháp bổ sung cho nhau mà bạn có thể kết hợp trong nhiều trường hợp

Tuy nhiên, trước khi xem async hoạt động trong thực tế thế nào, chúng ta cần rẽ ngang một chút để thảo luận về sự khác biệt giữa parallelism và concurrency.

## Parallelism và Concurrency

Cho đến giờ chúng ta hầu như đã coi parallelism và concurrency là có thể thay thế cho nhau. Giờ chúng ta cần phân biệt chúng chính xác hơn, bởi vì sự khác biệt sẽ lộ ra khi chúng ta bắt đầu làm việc.

Hãy xem xét những cách khác nhau mà một nhóm có thể chia công việc trong một dự án phần mềm. Bạn có thể giao cho một thành viên nhiều tác vụ, giao cho mỗi thành viên một tác vụ, hoặc kết hợp cả hai cách.

Khi một cá nhân làm nhiều tác vụ khác nhau trước khi bất kỳ tác vụ nào hoàn thành, đó là *concurrency*. Một cách để thực hiện concurrency giống như việc bạn có hai dự án khác nhau được checkout trên máy tính, và khi chán hoặc bị kẹt ở một dự án, bạn chuyển sang dự án kia. Bạn chỉ là một người, nên bạn không thể tiến triển trên cả hai tác vụ vào đúng cùng một thời điểm, nhưng bạn có thể làm đa nhiệm, tiến triển trên từng tác vụ một bằng cách chuyển qua lại giữa chúng (xem Hình 17-1).

![Một sơ đồ với các hộp xếp chồng có nhãn Task A và Task B, bên trong có các hình thoi đại diện cho các tác vụ con. Các mũi tên trỏ từ A1 đến B1, B1 đến A2, A2 đến B2, B2 đến A3, A3 đến A4, và A4 đến B3. Các mũi tên giữa các tác vụ con băng qua giữa hộp Task A và Task B.](https://doc.rust-lang.org/stable/book/img/trpl17-01.svg)

Hình 17-1: Một luồng công việc concurrent, chuyển qua lại giữa Task A và Task B

Khi nhóm chia một nhóm tác vụ bằng cách để mỗi thành viên nhận một tác vụ và tự làm một mình, đó là *parallelism*. Mỗi người trong nhóm có thể tiến triển vào đúng cùng một thời điểm (xem Hình 17-2).

![Một sơ đồ với các hộp xếp chồng có nhãn Task A và Task B, bên trong có các hình thoi đại diện cho các tác vụ con. Các mũi tên trỏ từ A1 đến A2, A2 đến A3, A3 đến A4, B1 đến B2, và B2 đến B3. Không có mũi tên nào băng qua giữa hộp Task A và Task B.](https://doc.rust-lang.org/stable/book/img/trpl17-02.svg)

Hình 17-2: Một luồng công việc parallel, trong đó công việc trên Task A và Task B diễn ra độc lập

Trong cả hai luồng công việc này, bạn có thể phải phối hợp giữa các tác vụ khác nhau. Có thể bạn nghĩ tác vụ giao cho một người là hoàn toàn độc lập với công việc của những người khác, nhưng thực ra nó cần một người khác trong nhóm hoàn thành tác vụ của họ trước. Một phần công việc có thể được làm song song, nhưng một phần thực ra lại là *tuần tự* (serial): nó chỉ có thể diễn ra theo chuỗi, tác vụ này sau tác vụ kia, như trong Hình 17-3.

![Một sơ đồ với các hộp xếp chồng có nhãn Task A và Task B, bên trong có các hình thoi đại diện cho các tác vụ con. Trong Task A, các mũi tên trỏ từ A1 đến A2, từ A2 đến một cặp vạch dọc đậm giống ký hiệu “tạm dừng”, và từ ký hiệu đó đến A3. Trong Task B, các mũi tên trỏ từ B1 đến B2, từ B2 đến B3, từ B3 đến A3, và từ B3 đến B4.](https://doc.rust-lang.org/stable/book/img/trpl17-03.svg)

Hình 17-3: Một luồng công việc song song một phần, trong đó công việc trên Task A và Task B diễn ra độc lập cho đến khi Task A3 bị chặn chờ kết quả của Task B3.

Tương tự, bạn có thể nhận ra rằng một trong các tác vụ của chính bạn phụ thuộc vào một tác vụ khác của bạn. Giờ thì công việc concurrent của bạn cũng đã trở thành tuần tự.

Parallelism và concurrency cũng có thể giao nhau. Nếu bạn biết rằng một đồng nghiệp đang bị kẹt cho đến khi bạn hoàn thành một tác vụ của mình, có lẽ bạn sẽ dồn toàn bộ sức lực vào tác vụ đó để “gỡ kẹt” cho đồng nghiệp. Bạn và đồng nghiệp không còn có thể làm việc song song nữa, và bạn cũng không còn có thể làm việc đồng thời trên các tác vụ của riêng mình.

Những động lực cơ bản tương tự cũng xuất hiện với phần mềm và phần cứng. Trên một máy chỉ có một nhân CPU, CPU chỉ có thể thực hiện một thao tác tại một thời điểm, nhưng nó vẫn có thể làm việc một cách concurrent. Bằng cách dùng các công cụ như thread, process, và async, máy tính có thể tạm dừng một hoạt động và chuyển sang các hoạt động khác trước khi rốt cuộc quay vòng trở lại hoạt động đầu tiên. Trên một máy có nhiều nhân CPU, nó cũng có thể làm việc song song. Một nhân có thể đang thực hiện một tác vụ trong khi một nhân khác thực hiện một tác vụ hoàn toàn không liên quan, và những thao tác đó thực sự diễn ra cùng một lúc.

Việc chạy code async trong Rust thường diễn ra một cách concurrent. Tùy thuộc vào phần cứng, hệ điều hành, và async runtime mà chúng ta đang dùng (sẽ nói thêm về async runtime ngay sau đây), concurrency đó cũng có thể dùng parallelism ở bên dưới.

Giờ hãy cùng đi sâu vào cách lập trình async trong Rust thực sự hoạt động.
