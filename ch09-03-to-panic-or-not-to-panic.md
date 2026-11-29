<!-- source: https://doc.rust-lang.org/stable/book/ch09-03-to-panic-or-not-to-panic.html -->

## `panic!` hay không `panic!`

Vậy, làm thế nào để bạn quyết định khi nào nên gọi `panic!` và khi nào nên trả về `Result`? Khi code panic, không có cách nào để phục hồi. Bạn có thể gọi `panic!` cho bất kỳ tình huống lỗi nào, dù có cách phục hồi hay không, nhưng khi đó bạn đang thay mặt code gọi hàm đưa ra quyết định rằng tình huống đó là không thể phục hồi. Khi bạn chọn trả về một giá trị `Result`, bạn trao cho code gọi hàm các lựa chọn. Code gọi hàm có thể chọn cố gắng phục hồi theo cách phù hợp với tình huống của nó, hoặc nó có thể quyết định rằng giá trị `Err` trong trường hợp này là không thể phục hồi, khi đó nó có thể gọi `panic!` và biến lỗi có thể phục hồi của bạn thành lỗi không thể phục hồi. Vì vậy, trả về `Result` là một lựa chọn mặc định tốt khi bạn định nghĩa một hàm có thể thất bại.

Trong các tình huống như ví dụ minh họa, code prototype và test, việc viết code panic thay vì trả về `Result` là phù hợp hơn. Hãy cùng khám phá lý do, sau đó thảo luận về các tình huống mà compiler không thể biết được rằng việc thất bại là không thể xảy ra, nhưng bạn, với tư cách là con người, thì có thể. Chương này sẽ kết thúc với một số hướng dẫn chung về cách quyết định có nên panic trong code thư viện hay không.

### Ví dụ minh họa, code prototype và test

Khi bạn viết một ví dụ để minh họa một khái niệm nào đó, việc đưa thêm code xử lý lỗi chặt chẽ có thể làm ví dụ kém rõ ràng hơn. Trong các ví dụ, người ta hiểu rằng một lời gọi tới method như `unwrap` vốn có thể panic chỉ là một chỗ giữ chỗ (placeholder) cho cách mà bạn muốn ứng dụng của mình xử lý lỗi, điều này có thể khác nhau tùy theo phần còn lại của code đang làm gì.

Tương tự, các method `unwrap` và `expect` rất tiện dụng khi bạn đang làm prototype và chưa sẵn sàng quyết định cách xử lý lỗi. Chúng để lại những dấu hiệu rõ ràng trong code của bạn cho lúc bạn sẵn sàng làm cho chương trình chặt chẽ hơn.

Nếu một lời gọi method thất bại trong một test, bạn sẽ muốn toàn bộ test thất bại, kể cả khi method đó không phải là chức năng đang được test. Vì `panic!` là cách một test được đánh dấu là thất bại, việc gọi `unwrap` hoặc `expect` chính xác là điều nên xảy ra.

### Khi bạn có nhiều thông tin hơn compiler

Việc gọi `expect` cũng sẽ phù hợp khi bạn có một logic nào đó đảm bảo rằng `Result` sẽ có giá trị `Ok`, nhưng logic đó không phải là thứ mà compiler hiểu được. Bạn vẫn sẽ có một giá trị `Result` cần xử lý: bất kể thao tác nào bạn đang gọi, về tổng quát nó vẫn có khả năng thất bại, mặc dù trong tình huống cụ thể của bạn điều đó là bất khả thi về mặt logic. Nếu bằng cách tự kiểm tra code mà bạn có thể đảm bảo rằng mình sẽ không bao giờ gặp variant `Err`, thì hoàn toàn chấp nhận được việc gọi `expect` và ghi lại lý do vì sao bạn nghĩ mình sẽ không bao giờ gặp variant `Err` trong nội dung đối số. Đây là một ví dụ:

```rust
    use std::net::IpAddr;

    let home: IpAddr = "127.0.0.1"
        .parse()
        .expect("Hardcoded IP address should be valid");
```

Chúng ta đang tạo một instance `IpAddr` bằng cách parse một string được hardcode. Chúng ta có thể thấy rằng `127.0.0.1` là một địa chỉ IP hợp lệ, nên việc dùng `expect` ở đây là chấp nhận được. Tuy nhiên, việc có một string hợp lệ được hardcode không làm thay đổi kiểu trả về của method `parse`: chúng ta vẫn nhận được một giá trị `Result`, và compiler vẫn sẽ bắt chúng ta xử lý `Result` như thể variant `Err` là một khả năng có thể xảy ra, vì compiler không đủ thông minh để thấy rằng string này luôn là một địa chỉ IP hợp lệ. Nếu string địa chỉ IP đến từ người dùng thay vì được hardcode trong chương trình, và do đó *thực sự* có khả năng thất bại, chắc chắn chúng ta sẽ muốn xử lý `Result` theo cách chặt chẽ hơn. Việc nhắc đến giả định rằng địa chỉ IP này được hardcode sẽ nhắc nhở chúng ta đổi `expect` thành code xử lý lỗi tốt hơn nếu trong tương lai chúng ta cần lấy địa chỉ IP từ một nguồn khác.

### Hướng dẫn xử lý lỗi

Bạn nên để code của mình panic khi có khả năng code rơi vào một trạng thái xấu. Trong ngữ cảnh này, một *trạng thái xấu* (bad state) là khi một giả định, đảm bảo, hợp đồng (contract), hoặc bất biến (invariant) nào đó đã bị phá vỡ, chẳng hạn như khi các giá trị không hợp lệ, các giá trị mâu thuẫn, hoặc các giá trị bị thiếu được truyền vào code của bạn—cộng thêm một hoặc nhiều điều sau đây:

- Trạng thái xấu là điều không lường trước được, trái ngược với điều có khả năng thỉnh thoảng xảy ra, như việc người dùng nhập dữ liệu sai định dạng.
- Code của bạn sau điểm này cần dựa vào việc không ở trong trạng thái xấu này, thay vì kiểm tra vấn đề ở mỗi bước.
- Không có cách tốt nào để mã hóa thông tin này vào các type mà bạn sử dụng. Chúng ta sẽ đi qua một ví dụ về ý này trong phần [“Mã hóa trạng thái và hành vi thành type”](ch18-03-oo-design-patterns.md#encoding-states-and-behavior-as-types) ở Chương 18.

Nếu ai đó gọi code của bạn và truyền vào các giá trị vô nghĩa, tốt nhất là trả về một lỗi nếu có thể để người dùng thư viện có thể quyết định họ muốn làm gì trong trường hợp đó. Tuy nhiên, trong những trường hợp mà việc tiếp tục có thể không an toàn hoặc gây hại, lựa chọn tốt nhất có thể là gọi `panic!` và cảnh báo người đang dùng thư viện của bạn về bug trong code của họ để họ có thể sửa nó trong quá trình phát triển. Tương tự, `panic!` thường phù hợp nếu bạn đang gọi code bên ngoài nằm ngoài tầm kiểm soát của bạn và nó trả về một trạng thái không hợp lệ mà bạn không có cách nào sửa được.

Tuy nhiên, khi việc thất bại là điều được lường trước, trả về một `Result` sẽ phù hợp hơn là gọi `panic!`. Ví dụ bao gồm một parser nhận được dữ liệu sai định dạng, hoặc một HTTP request trả về một status cho biết bạn đã chạm đến giới hạn rate limit. Trong những trường hợp này, việc trả về `Result` cho thấy thất bại là một khả năng được lường trước mà code gọi hàm phải quyết định cách xử lý.

Khi code của bạn thực hiện một thao tác có thể khiến người dùng gặp rủi ro nếu nó được gọi với các giá trị không hợp lệ, code của bạn nên xác minh các giá trị là hợp lệ trước, và panic nếu các giá trị không hợp lệ. Điều này chủ yếu vì lý do an toàn: cố gắng thao tác trên dữ liệu không hợp lệ có thể khiến code của bạn bị lộ ra các lỗ hổng. Đây là lý do chính khiến thư viện chuẩn sẽ gọi `panic!` nếu bạn cố truy cập bộ nhớ ngoài giới hạn: cố truy cập bộ nhớ không thuộc về cấu trúc dữ liệu hiện tại là một vấn đề bảo mật phổ biến. Các hàm thường có *hợp đồng* (contract): hành vi của chúng chỉ được đảm bảo nếu đầu vào đáp ứng các yêu cầu cụ thể. Panic khi hợp đồng bị vi phạm là hợp lý, vì việc vi phạm hợp đồng luôn cho thấy có bug ở phía người gọi, và đó không phải là loại lỗi mà bạn muốn code gọi hàm phải xử lý một cách tường minh. Thực tế, không có cách hợp lý nào để code gọi hàm phục hồi; chính các *lập trình viên* gọi hàm cần sửa code. Hợp đồng của một hàm, đặc biệt khi việc vi phạm sẽ gây ra panic, nên được giải thích trong tài liệu API của hàm đó.

Tuy nhiên, việc có rất nhiều bước kiểm tra lỗi trong tất cả các hàm của bạn sẽ dài dòng và phiền phức. May mắn thay, bạn có thể dùng hệ thống type của Rust (và do đó là việc kiểm tra type mà compiler thực hiện) để làm nhiều bước kiểm tra thay cho bạn. Nếu hàm của bạn có một type cụ thể làm tham số, bạn có thể tiếp tục với logic của code khi biết rằng compiler đã đảm bảo bạn có một giá trị hợp lệ. Ví dụ, nếu bạn có một type thay vì một `Option`, chương trình của bạn kỳ vọng sẽ có *một thứ gì đó* chứ không phải *không có gì*. Khi đó code của bạn không cần xử lý hai trường hợp cho các variant `Some` và `None`: nó sẽ chỉ có một trường hợp là chắc chắn có giá trị. Code cố truyền "không có gì" vào hàm của bạn thậm chí sẽ không compile được, nên hàm của bạn không cần kiểm tra trường hợp đó ở runtime. Một ví dụ khác là dùng một type số nguyên không dấu như `u32`, type này đảm bảo tham số không bao giờ âm.

### Type tùy chỉnh để kiểm tra tính hợp lệ

Hãy đưa ý tưởng dùng hệ thống type của Rust để đảm bảo chúng ta có một giá trị hợp lệ tiến thêm một bước nữa và xem xét việc tạo một type tùy chỉnh để kiểm tra tính hợp lệ (validation). Hãy nhớ lại trò chơi đoán số trong Chương 2, trong đó code của chúng ta yêu cầu người dùng đoán một số từ 1 đến 100. Chúng ta chưa bao giờ kiểm tra rằng số người dùng đoán có nằm trong khoảng đó hay không trước khi so sánh nó với số bí mật; chúng ta chỉ kiểm tra rằng số đoán là số dương. Trong trường hợp này, hậu quả không quá nghiêm trọng: output “Too high” hoặc “Too low” của chúng ta vẫn sẽ đúng. Nhưng sẽ là một cải tiến hữu ích nếu hướng dẫn người dùng đoán các số hợp lệ và có hành vi khác nhau khi người dùng đoán một số nằm ngoài phạm vi so với khi người dùng gõ, chẳng hạn, các chữ cái.

Một cách để làm điều này là parse số đoán thành `i32` thay vì chỉ `u32` để cho phép các số có thể âm, rồi thêm một bước kiểm tra số đó có nằm trong phạm vi hay không, như sau:

Tên file: src/main.rs

```rust
    loop {
        // --snip--

        let guess: i32 = match guess.trim().parse() {
            Ok(num) => num,
            Err(_) => continue,
        };

        if guess < 1 || guess > 100 {
            println!("The secret number will be between 1 and 100.");
            continue;
        }

        match guess.cmp(&secret_number) {
            // --snip--
    }
```

Biểu thức `if` kiểm tra xem giá trị của chúng ta có nằm ngoài phạm vi hay không, thông báo cho người dùng về vấn đề, và gọi `continue` để bắt đầu vòng lặp kế tiếp và yêu cầu một lần đoán khác. Sau biểu thức `if`, chúng ta có thể tiếp tục với các phép so sánh giữa `guess` và số bí mật khi biết rằng `guess` nằm trong khoảng từ 1 đến 100.

Tuy nhiên, đây không phải là một giải pháp lý tưởng: nếu việc chương trình chỉ thao tác trên các giá trị từ 1 đến 100 là cực kỳ quan trọng, và nó có nhiều hàm với yêu cầu này, thì việc có một bước kiểm tra như thế này trong mỗi hàm sẽ rất tẻ nhạt (và có thể ảnh hưởng đến hiệu năng).

Thay vào đó, chúng ta có thể tạo một type mới trong một module riêng và đặt các bước kiểm tra vào một hàm để tạo instance của type đó, thay vì lặp lại các bước kiểm tra ở khắp nơi. Bằng cách đó, các hàm có thể an toàn dùng type mới trong signature của chúng và tự tin sử dụng các giá trị mà chúng nhận được. Listing 9-13 cho thấy một cách định nghĩa type `Guess` mà chỉ tạo instance của `Guess` nếu hàm `new` nhận được một giá trị từ 1 đến 100.

Tên file: src/guessing\_game.rs

```rust
pub struct Guess {
    value: i32,
}

impl Guess {
    pub fn new(value: i32) -> Guess {
        if value < 1 || value > 100 {
            panic!("Guess value must be between 1 and 100, got {value}.");
        }

        Guess { value }
    }

    pub fn value(&self) -> i32 {
        self.value
    }
}
```

[Listing 9-13](#listing-9-13): Một type `Guess` chỉ tiếp tục với các giá trị từ 1 đến 100

Lưu ý rằng code này trong *src/guessing\_game.rs* phụ thuộc vào việc thêm một khai báo module `mod guessing_game;` trong *src/lib.rs* mà chúng ta không trình bày ở đây. Trong file của module mới này, chúng ta định nghĩa một struct tên là `Guess` có một field tên là `value` chứa một `i32`. Đây là nơi con số sẽ được lưu trữ.

Sau đó, chúng ta implement một associated function tên là `new` trên `Guess` để tạo các instance của giá trị `Guess`. Hàm `new` được định nghĩa có một tham số tên là `value` với type `i32` và trả về một `Guess`. Code trong thân hàm `new` kiểm tra `value` để đảm bảo nó nằm trong khoảng từ 1 đến 100. Nếu `value` không vượt qua bước kiểm tra này, chúng ta gọi `panic!`, điều này sẽ cảnh báo lập trình viên đang viết code gọi hàm rằng họ có một bug cần sửa, vì việc tạo một `Guess` với `value` nằm ngoài phạm vi này sẽ vi phạm hợp đồng mà `Guess::new` đang dựa vào. Các điều kiện mà `Guess::new` có thể panic nên được thảo luận trong tài liệu API công khai của nó; chúng ta sẽ đề cập đến các quy ước tài liệu chỉ ra khả năng xảy ra `panic!` trong tài liệu API mà bạn tạo ở Chương 14. Nếu `value` vượt qua bước kiểm tra, chúng ta tạo một `Guess` mới với field `value` được đặt bằng tham số `value` và trả về `Guess` đó.

Tiếp theo, chúng ta implement một method tên là `value` borrow `self`, không có tham số nào khác, và trả về một `i32`. Loại method này đôi khi được gọi là *getter* vì mục đích của nó là lấy một số dữ liệu từ các field và trả về. Method public này là cần thiết vì field `value` của struct `Guess` là private. Điều quan trọng là field `value` phải là private để code sử dụng struct `Guess` không được phép đặt `value` trực tiếp: code bên ngoài module `guessing_game` *bắt buộc* phải dùng hàm `Guess::new` để tạo một instance của `Guess`, qua đó đảm bảo không có cách nào để một `Guess` có `value` chưa được kiểm tra bởi các điều kiện trong hàm `Guess::new`.

Một hàm có tham số hoặc giá trị trả về chỉ được phép là các số từ 1 đến 100 khi đó có thể khai báo trong signature của nó rằng nó nhận vào hoặc trả về một `Guess` thay vì một `i32`, và sẽ không cần thực hiện thêm bất kỳ bước kiểm tra nào trong thân hàm.

## Tóm tắt

Các tính năng xử lý lỗi của Rust được thiết kế để giúp bạn viết code chặt chẽ hơn. Macro `panic!` báo hiệu rằng chương trình của bạn đang ở trong một trạng thái mà nó không thể xử lý, và cho phép bạn yêu cầu tiến trình dừng lại thay vì cố tiếp tục với các giá trị không hợp lệ hoặc không đúng. Enum `Result` sử dụng hệ thống type của Rust để chỉ ra rằng các thao tác có thể thất bại theo cách mà code của bạn có thể phục hồi được. Bạn cũng có thể dùng `Result` để báo cho code gọi code của bạn rằng nó cần xử lý khả năng thành công hoặc thất bại. Sử dụng `panic!` và `Result` trong những tình huống thích hợp sẽ làm code của bạn đáng tin cậy hơn khi đối mặt với những vấn đề không thể tránh khỏi.

Giờ bạn đã thấy những cách hữu ích mà thư viện chuẩn sử dụng generics với các enum `Option` và `Result`, chúng ta sẽ nói về cách generics hoạt động và cách bạn có thể dùng chúng trong code của mình.
