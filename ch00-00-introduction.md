<!-- source: https://doc.rust-lang.org/stable/book/ch00-00-introduction.html -->

# Giới thiệu

Lưu ý: Phiên bản này của cuốn sách giống với [The Rust Programming
Language](https://nostarch.com/rust-programming-language-3rd-edition) có sẵn ở dạng sách in và ebook từ [No Starch
Press](https://nostarch.com/).

Chào mừng bạn đến với *The Rust Programming Language*, một cuốn sách nhập môn về Rust.
Ngôn ngữ lập trình Rust giúp bạn viết phần mềm nhanh hơn, đáng tin cậy hơn.
Tính tiện dụng ở mức cao (high-level ergonomics) và khả năng kiểm soát ở mức thấp (low-level control) thường mâu thuẫn nhau trong thiết kế ngôn ngữ
lập trình; Rust thách thức mâu thuẫn đó. Bằng cách cân bằng giữa năng lực
kỹ thuật mạnh mẽ và trải nghiệm tuyệt vời cho lập trình viên, Rust cho bạn lựa chọn
kiểm soát các chi tiết ở mức thấp (chẳng hạn như việc sử dụng bộ nhớ) mà không gặp phải mọi phiền toái
vốn thường gắn liền với việc kiểm soát như vậy.

## Rust dành cho ai

Rust là lựa chọn lý tưởng cho nhiều người vì nhiều lý do khác nhau. Hãy cùng xem qua một vài
nhóm quan trọng nhất.

### Các đội ngũ lập trình viên

Rust đang chứng tỏ là một công cụ hiệu quả để cộng tác giữa các đội ngũ lớn gồm những
lập trình viên có trình độ hiểu biết khác nhau về lập trình hệ thống. Code ở mức thấp
dễ mắc phải nhiều bug tinh vi, mà trong phần lớn các ngôn ngữ khác chỉ có thể
được phát hiện thông qua việc test kỹ lưỡng và review code cẩn thận bởi các lập trình viên
giàu kinh nghiệm. Trong Rust, compiler đóng vai trò người gác cổng bằng cách từ chối
compile code có chứa những bug khó nắm bắt này, kể cả các bug về concurrency. Bằng cách làm việc
cùng với compiler, cả đội có thể dành thời gian tập trung vào logic của chương trình
thay vì phải truy lùng bug.

Rust cũng mang đến những công cụ phát triển hiện đại cho thế giới lập trình hệ thống:

- Cargo, công cụ quản lý dependency và công cụ build đi kèm, giúp việc thêm,
  compile và quản lý dependency trở nên dễ dàng và nhất quán trong toàn bộ hệ sinh thái
  Rust.
- Công cụ định dạng `rustfmt` đảm bảo phong cách viết code nhất quán giữa các
  lập trình viên.
- Rust Language Server hỗ trợ tích hợp vào môi trường phát triển tích hợp (IDE)
  để tự động hoàn thành code (code completion) và hiển thị thông báo lỗi ngay trong dòng code.

Bằng cách sử dụng những công cụ này cùng các công cụ khác trong hệ sinh thái Rust, lập trình viên có thể
làm việc hiệu quả khi viết code ở cấp độ hệ thống.

### Sinh viên

Rust dành cho sinh viên và những ai quan tâm đến việc học các khái niệm
về hệ thống. Thông qua Rust, nhiều người đã học được các chủ đề như phát triển
hệ điều hành. Cộng đồng rất thân thiện và sẵn lòng trả lời
câu hỏi của sinh viên. Thông qua những nỗ lực như cuốn sách này, các nhóm Rust muốn
làm cho các khái niệm về hệ thống trở nên dễ tiếp cận hơn với nhiều người hơn, đặc biệt là những người mới
bắt đầu lập trình.

### Các công ty

Hàng trăm công ty, cả lớn lẫn nhỏ, sử dụng Rust trong môi trường production cho nhiều
tác vụ khác nhau, bao gồm công cụ dòng lệnh, dịch vụ web, công cụ DevOps, thiết bị
nhúng, phân tích và chuyển mã âm thanh và video, tiền mã hoá,
tin sinh học, công cụ tìm kiếm, ứng dụng Internet of Things, học
máy, và thậm chí cả những phần chính của trình duyệt web Firefox.

### Các lập trình viên mã nguồn mở

Rust dành cho những người muốn xây dựng ngôn ngữ lập trình Rust, cộng đồng,
các công cụ phát triển và thư viện. Chúng tôi rất mong bạn đóng góp cho ngôn ngữ
Rust.

### Những người coi trọng tốc độ và sự ổn định

Rust dành cho những người khao khát tốc độ và sự ổn định ở một ngôn ngữ. Khi nói tốc độ, chúng tôi
muốn nói đến cả việc code Rust có thể chạy nhanh đến đâu lẫn tốc độ mà Rust cho phép bạn
viết chương trình. Các bước kiểm tra của compiler Rust đảm bảo sự ổn định trong quá trình
thêm tính năng và refactor. Điều này trái ngược với code legacy dễ vỡ trong
các ngôn ngữ không có những bước kiểm tra này, thứ mà các lập trình viên thường e ngại sửa đổi. Bằng cách
hướng tới các zero-cost abstraction—những tính năng cấp cao hơn được compile thành
code cấp thấp hơn nhanh ngang với code viết thủ công—Rust nỗ lực làm cho code an toàn
cũng đồng thời là code nhanh.

Ngôn ngữ Rust cũng hy vọng hỗ trợ được nhiều người dùng khác nữa; những nhóm được nhắc đến
ở đây chỉ là một vài trong số những bên liên quan lớn nhất. Nhìn chung, tham vọng lớn nhất
của Rust là loại bỏ những sự đánh đổi mà các lập trình viên đã chấp nhận trong nhiều
thập kỷ, bằng cách mang lại sự an toàn *và* năng suất, tốc độ *và* sự tiện dụng. Hãy thử
Rust và xem liệu những lựa chọn của nó có phù hợp với bạn không.

## Cuốn sách này dành cho ai

Cuốn sách này giả định rằng bạn đã từng viết code bằng một ngôn ngữ lập trình khác, nhưng
không đặt ra giả định nào về việc đó là ngôn ngữ nào. Chúng tôi đã cố gắng làm cho
nội dung dễ tiếp cận rộng rãi với những người đến từ nhiều nền tảng lập trình
khác nhau. Chúng tôi không dành nhiều thời gian để nói về lập trình *là* gì
hay cách tư duy về nó. Nếu bạn hoàn toàn mới với lập trình, bạn sẽ
được lợi hơn khi đọc một cuốn sách chuyên giới thiệu nhập môn về
lập trình.

## Cách sử dụng cuốn sách này

Nhìn chung, cuốn sách này giả định rằng bạn đọc nó theo thứ tự từ đầu đến
cuối. Các chương sau xây dựng dựa trên những khái niệm ở các chương trước, và các chương
trước có thể không đi sâu vào chi tiết của một chủ đề cụ thể nhưng sẽ quay lại
chủ đề đó ở một chương sau.

Bạn sẽ thấy hai loại chương trong cuốn sách này: chương khái niệm và chương dự
án. Trong các chương khái niệm, bạn sẽ học về một khía cạnh của Rust. Trong các chương
dự án, chúng ta sẽ cùng nhau xây dựng những chương trình nhỏ, áp dụng những gì bạn đã học được cho
đến lúc đó. Chương 2, Chương 12 và Chương 21 là các chương dự án; những chương còn lại là
chương khái niệm.

**Chương 1** giải thích cách cài đặt Rust, cách viết một chương trình “Hello, world!”,
và cách sử dụng Cargo, trình quản lý package và công cụ build của Rust. **Chương
2** là phần giới thiệu thực hành về việc viết một chương trình bằng Rust, trong đó bạn sẽ xây dựng
một trò chơi đoán số. Ở đây, chúng ta đề cập các khái niệm ở mức tổng quan, và các chương
sau sẽ cung cấp thêm chi tiết. Nếu bạn muốn bắt tay vào làm
ngay, Chương 2 chính là nơi dành cho bạn. Nếu bạn là người học đặc biệt
tỉ mỉ, thích nắm rõ mọi chi tiết trước khi chuyển sang phần
tiếp theo, bạn có thể muốn bỏ qua Chương 2 và đi thẳng tới **Chương 3**, chương
đề cập đến các tính năng của Rust tương tự với các ngôn ngữ lập trình khác;
sau đó, bạn có thể quay lại Chương 2 khi muốn làm một dự án áp dụng
những chi tiết bạn đã học.

Trong **Chương 4**, bạn sẽ học về hệ thống ownership của Rust. **Chương 5**
thảo luận về struct và method. **Chương 6** đề cập đến enum, biểu thức `match`,
và các cấu trúc luồng điều khiển `if let` và `let...else`. Bạn sẽ dùng struct
và enum để tạo ra các type tuỳ chỉnh.

Trong **Chương 7**, bạn sẽ học về hệ thống module của Rust và về các quy tắc
quyền riêng tư (privacy) để tổ chức code và giao diện lập trình ứng dụng
(API) công khai của nó. **Chương 8** thảo luận về một số cấu trúc dữ liệu collection phổ biến mà
thư viện chuẩn cung cấp: vector, string và hash map. **Chương 9**
khám phá triết lý và kỹ thuật xử lý lỗi của Rust.

**Chương 10** đi sâu vào generic, trait và lifetime, những thứ cho bạn
khả năng định nghĩa code áp dụng được cho nhiều type. **Chương 11** hoàn toàn
nói về testing, thứ mà ngay cả với những đảm bảo an toàn của Rust vẫn cần thiết để đảm bảo
logic chương trình của bạn là đúng. Trong **Chương 12**, chúng ta sẽ tự xây dựng
một bản implementation cho một phần chức năng của công cụ dòng lệnh `grep`,
công cụ tìm kiếm văn bản bên trong file. Để làm điều này, chúng ta sẽ sử dụng nhiều khái niệm
đã thảo luận ở các chương trước.

**Chương 13** khám phá closure và iterator: những tính năng của Rust bắt nguồn từ
các ngôn ngữ lập trình hàm. Trong **Chương 14**, chúng ta sẽ xem xét Cargo
sâu hơn và nói về các best practice để chia sẻ thư viện của bạn với
người khác. **Chương 15** thảo luận về các smart pointer mà thư viện chuẩn
cung cấp và các trait cho phép chúng hoạt động.

Trong **Chương 16**, chúng ta sẽ đi qua các mô hình lập trình đồng thời
khác nhau và nói về cách Rust giúp bạn lập trình đa thread một cách
không sợ hãi. Trong **Chương 17**, chúng ta mở rộng điều đó bằng cách khám phá cú pháp async và
await của Rust, cùng với task, future và stream, và mô hình concurrency
nhẹ mà chúng mang lại.

**Chương 18** xem xét các idiom của Rust so với các nguyên tắc lập trình hướng đối tượng
mà có thể bạn đã quen thuộc. **Chương 19** là tài liệu tham khảo về
pattern và pattern matching, những cách mạnh mẽ để diễn đạt ý tưởng
xuyên suốt các chương trình Rust. **Chương 20** chứa một tập hợp phong phú các chủ đề
nâng cao đáng quan tâm, bao gồm unsafe Rust, macro, và thêm về lifetime,
trait, type, hàm và closure.

Trong **Chương 21**, chúng ta sẽ hoàn thành một dự án trong đó chúng ta sẽ implement một
web server đa thread ở mức thấp!

Cuối cùng, một số phụ lục chứa thông tin hữu ích về ngôn ngữ ở định dạng
giống tài liệu tham khảo hơn. **Phụ lục A** đề cập đến các từ khóa của Rust, **Phụ lục
B** đề cập đến các toán tử và ký hiệu của Rust, **Phụ lục C** đề cập đến các trait có thể derive
do thư viện chuẩn cung cấp, **Phụ lục D** đề cập đến một số công cụ phát triển
hữu ích, và **Phụ lục E** giải thích về các edition của Rust. Trong **Phụ lục F**, bạn có thể
tìm thấy các bản dịch của cuốn sách, và trong **Phụ lục G** chúng ta sẽ đề cập đến cách Rust được
tạo ra và nightly Rust là gì.

Không có cách đọc nào là sai với cuốn sách này: Nếu bạn muốn nhảy cóc, cứ thoải mái!
Bạn có thể sẽ phải quay lại các chương trước nếu gặp phải điều gì
khó hiểu. Nhưng hãy làm bất cứ điều gì phù hợp với bạn.

Một phần quan trọng của quá trình học Rust là học cách đọc các
thông báo lỗi mà compiler hiển thị: Chúng sẽ dẫn dắt bạn tới code chạy được.
Vì vậy, chúng tôi sẽ cung cấp nhiều ví dụ không compile được cùng với thông báo
lỗi mà compiler sẽ hiển thị cho bạn trong từng trường hợp. Hãy biết rằng nếu bạn nhập
và chạy một ví dụ ngẫu nhiên, nó có thể không compile được! Hãy chắc chắn rằng bạn đọc
phần văn bản xung quanh để xem ví dụ bạn đang cố chạy có cố ý
gây lỗi hay không. Trong hầu hết các trường hợp, chúng tôi sẽ dẫn bạn đến phiên bản đúng của bất kỳ đoạn code nào
không compile được. Ferris cũng sẽ giúp bạn phân biệt những đoạn code không
được dự định để chạy:

| Ferris | Ý nghĩa |
| --- | --- |
| Ferris với một dấu chấm hỏi | Code này không compile được! |
| Ferris giơ hai tay lên | Code này bị panic! |
| Ferris giơ một càng lên, nhún vai | Code này không tạo ra hành vi mong muốn. |

Trong hầu hết các trường hợp, chúng tôi sẽ dẫn bạn đến phiên bản đúng của bất kỳ đoạn code nào
không compile được.

## Mã nguồn

Các file nguồn dùng để tạo ra cuốn sách này có thể được tìm thấy trên
[GitHub](https://github.com/rust-lang/book/tree/main/src).
