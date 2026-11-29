<!-- source: https://doc.rust-lang.org/stable/book/ch17-01-futures-and-syntax.html -->

## Future và cú pháp Async

Các yếu tố then chốt của lập trình bất đồng bộ trong Rust là *future* và các từ khóa `async` và `await` của Rust.

Một *future* là một giá trị có thể chưa sẵn sàng ngay bây giờ nhưng sẽ sẵn sàng vào một thời điểm nào đó trong tương lai. (Khái niệm này xuất hiện trong nhiều ngôn ngữ, đôi khi dưới những tên gọi khác như *task* hay *promise*.) Rust cung cấp trait `Future` như một khối xây dựng để các thao tác async khác nhau có thể được implement bằng các cấu trúc dữ liệu khác nhau nhưng với một interface chung. Trong Rust, future là các type implement trait `Future`. Mỗi future giữ thông tin riêng của nó về tiến độ đã đạt được và ý nghĩa của “sẵn sàng”.

Bạn có thể áp dụng từ khóa `async` cho các block và hàm để chỉ định rằng chúng có thể bị ngắt và tiếp tục lại. Bên trong một async block hoặc async function, bạn có thể dùng từ khóa `await` để *await một future* (tức là chờ nó trở nên sẵn sàng). Bất kỳ điểm nào mà bạn await một future bên trong một async block hoặc hàm đều là một vị trí tiềm năng để block hoặc hàm đó tạm dừng và tiếp tục. Quá trình kiểm tra với một future xem giá trị của nó đã có sẵn chưa được gọi là *polling*.

Một số ngôn ngữ khác, như C# và JavaScript, cũng dùng các từ khóa `async` và `await` cho lập trình async. Nếu bạn quen thuộc với các ngôn ngữ đó, bạn có thể nhận thấy một số khác biệt đáng kể trong cách Rust xử lý cú pháp này. Điều đó có lý do chính đáng, như chúng ta sẽ thấy!

Khi viết Rust async, phần lớn thời gian chúng ta dùng các từ khóa `async` và `await`. Rust biên dịch chúng thành code tương đương dùng trait `Future`, giống như cách nó biên dịch vòng lặp `for` thành code tương đương dùng trait `Iterator`. Tuy nhiên, vì Rust cung cấp trait `Future`, bạn cũng có thể implement nó cho các kiểu dữ liệu của riêng mình khi cần. Nhiều hàm mà chúng ta sẽ thấy trong suốt chương này trả về các type có implementation `Future` riêng. Chúng ta sẽ quay lại định nghĩa của trait này ở cuối chương và đào sâu hơn vào cách nó hoạt động, nhưng chừng này chi tiết là đủ để chúng ta tiếp tục.

Tất cả những điều này có thể hơi trừu tượng, vậy hãy viết chương trình async đầu tiên của chúng ta: một web scraper nhỏ. Chúng ta sẽ truyền vào hai URL từ dòng lệnh, tải cả hai một cách concurrent, và trả về kết quả của cái nào hoàn thành trước. Ví dụ này sẽ có khá nhiều cú pháp mới, nhưng đừng lo—chúng ta sẽ giải thích mọi thứ bạn cần biết trong quá trình đi.

## Chương trình Async đầu tiên của chúng ta

Để giữ trọng tâm của chương này vào việc học async thay vì loay hoay với các phần của hệ sinh thái, chúng tôi đã tạo crate `trpl` (`trpl` là viết tắt của “The Rust Programming Language”). Nó re-export tất cả các type, trait và hàm bạn sẽ cần, chủ yếu từ các crate [`futures`](https://crates.io/crates/futures) và [`tokio`](https://tokio.rs). Crate `futures` là nơi chính thức để thử nghiệm code async của Rust, và thực ra đó chính là nơi trait `Future` được thiết kế ban đầu. Tokio là async runtime được dùng rộng rãi nhất trong Rust hiện nay, đặc biệt cho các ứng dụng web. Ngoài kia còn có những runtime tuyệt vời khác, và chúng có thể phù hợp hơn với mục đích của bạn. Chúng tôi dùng crate `tokio` ở bên dưới cho `trpl` vì nó đã được kiểm thử kỹ và được dùng rộng rãi.

Trong một số trường hợp, `trpl` cũng đổi tên hoặc bọc các API gốc để giúp bạn tập trung vào những chi tiết liên quan đến chương này. Nếu bạn muốn hiểu crate này làm gì, chúng tôi khuyến khích bạn xem [mã nguồn của nó](https://github.com/rust-lang/book/tree/main/packages/trpl). Bạn sẽ có thể thấy mỗi re-export đến từ crate nào, và chúng tôi đã để lại nhiều comment giải thích những gì crate làm.

Hãy tạo một dự án binary mới tên là `hello-async` và thêm crate `trpl` làm dependency:

```console
$ cargo new hello-async
$ cd hello-async
$ cargo add trpl
```

Giờ chúng ta có thể dùng các thành phần khác nhau mà `trpl` cung cấp để viết chương trình async đầu tiên. Chúng ta sẽ xây dựng một công cụ dòng lệnh nhỏ tải hai trang web, lấy phần tử `<title>` từ mỗi trang, và in ra tiêu đề của trang nào hoàn thành toàn bộ quá trình đó trước.

### Định nghĩa hàm page\_title

Hãy bắt đầu bằng việc viết một hàm nhận một URL trang làm tham số, gửi request tới nó, và trả về nội dung văn bản của phần tử `<title>` (xem Listing 17-1).

Tên file: src/main.rs

```rust
use trpl::Html;

async fn page_title(url: &str) -> Option<String> {
    let response = trpl::get(url).await;
    let response_text = response.text().await;
    Html::parse(&response_text)
        .select_first("title")
        .map(|title| title.inner_html())
}
```

[Listing 17-1](#listing-17-1): Định nghĩa một async function để lấy phần tử title từ một trang HTML

Đầu tiên, chúng ta định nghĩa một hàm tên `page_title` và đánh dấu nó bằng từ khóa `async`. Sau đó chúng ta dùng hàm `trpl::get` để tải URL bất kỳ được truyền vào và thêm từ khóa `await` để await response. Để lấy nội dung văn bản của `response`, chúng ta gọi method `text` của nó và một lần nữa await nó bằng từ khóa `await`. Cả hai bước này đều là bất đồng bộ. Với hàm `get`, chúng ta phải chờ server gửi về phần đầu tiên của response, bao gồm HTTP header, cookie, v.v. và có thể được gửi tách biệt với phần thân response. Đặc biệt nếu phần thân rất lớn, có thể mất một khoảng thời gian để tất cả đến nơi. Vì chúng ta phải chờ *toàn bộ* response đến nơi, method `text` cũng là async.

Chúng ta phải await tường minh cả hai future này, bởi vì future trong Rust là *lazy* (lười): chúng không làm gì cho đến khi bạn yêu cầu bằng từ khóa `await`. (Thực tế, Rust sẽ hiển thị một cảnh báo của compiler nếu bạn không dùng một future.) Điều này có thể khiến bạn nhớ đến phần thảo luận về iterator trong phần [“Xử lý một chuỗi phần tử với Iterator”](ch13-02-iterators.md) ở Chương 13. Iterator không làm gì trừ khi bạn gọi method `next` của chúng—dù là trực tiếp hay thông qua vòng lặp `for` hoặc các method như `map` dùng `next` ở bên dưới. Tương tự, future không làm gì trừ khi bạn yêu cầu chúng một cách tường minh. Sự lười biếng này cho phép Rust tránh chạy code async cho đến khi nó thực sự cần thiết.

Lưu ý: Điều này khác với hành vi chúng ta đã thấy khi dùng `thread::spawn` trong phần [“Tạo một Thread mới với spawn”](ch16-01-threads.md#creating-a-new-thread-with-spawn) ở Chương 16, nơi closure mà chúng ta truyền cho một thread khác bắt đầu chạy ngay lập tức. Nó cũng khác với cách nhiều ngôn ngữ khác tiếp cận async. Nhưng điều này quan trọng để Rust có thể cung cấp các đảm bảo về hiệu năng của nó, giống như với iterator.

Một khi đã có `response_text`, chúng ta có thể parse nó thành một instance của type `Html` bằng `Html::parse`. Thay vì một chuỗi thô, giờ chúng ta có một kiểu dữ liệu có thể dùng để làm việc với HTML như một cấu trúc dữ liệu phong phú hơn. Cụ thể, chúng ta có thể dùng method `select_first` để tìm instance đầu tiên của một CSS selector cho trước. Bằng cách truyền chuỗi `"title"`, chúng ta sẽ lấy được phần tử `<title>` đầu tiên trong tài liệu, nếu có. Vì có thể không có phần tử nào khớp, `select_first` trả về một `Option<ElementRef>`. Cuối cùng, chúng ta dùng method `Option::map`, cho phép làm việc với phần tử trong `Option` nếu nó có mặt, và không làm gì nếu không có. (Chúng ta cũng có thể dùng biểu thức `match` ở đây, nhưng `map` thì đúng phong cách hơn.) Trong thân hàm mà chúng ta truyền cho `map`, chúng ta gọi `inner_html` trên `title` để lấy nội dung của nó, là một `String`. Rốt cuộc, chúng ta có một `Option<String>`.

Hãy để ý rằng từ khóa `await` của Rust đứng *sau* biểu thức mà bạn đang await, chứ không phải đứng trước. Tức là, nó là một từ khóa *hậu tố* (postfix). Điều này có thể khác với những gì bạn quen nếu đã dùng `async` trong các ngôn ngữ khác, nhưng trong Rust nó giúp các chuỗi method dễ làm việc hơn nhiều. Nhờ vậy, chúng ta có thể đổi thân của `page_title` để nối chuỗi các lời gọi hàm `trpl::get` và `text` với nhau, với `await` ở giữa chúng, như trong Listing 17-2.

Tên file: src/main.rs

```rust
    let response_text = trpl::get(url).await.text().await;
```

[Listing 17-2](#listing-17-2): Nối chuỗi với từ khóa `await`

Vậy là chúng ta đã viết thành công async function đầu tiên! Trước khi thêm code vào `main` để gọi nó, hãy nói thêm một chút về những gì chúng ta đã viết và ý nghĩa của nó.

Khi Rust thấy một *block* được đánh dấu bằng từ khóa `async`, nó biên dịch block đó thành một kiểu dữ liệu ẩn danh, duy nhất implement trait `Future`. Khi Rust thấy một *hàm* được đánh dấu `async`, nó biên dịch hàm đó thành một hàm không async có thân là một async block. Kiểu trả về của một async function là type của kiểu dữ liệu ẩn danh mà compiler tạo ra cho async block đó.

Do đó, viết `async fn` tương đương với việc viết một hàm trả về một *future* của kiểu trả về. Đối với compiler, một định nghĩa hàm như `async fn page_title` trong Listing 17-1 gần tương đương với một hàm không async được định nghĩa như sau:

```rust
use std::future::Future;
use trpl::Html;

fn page_title(url: &str) -> impl Future<Output = Option<String>> {
    async move {
        let text = trpl::get(url).await.text().await;
        Html::parse(&text)
            .select_first("title")
            .map(|title| title.inner_html())
    }
}
```

Hãy cùng đi qua từng phần của phiên bản đã biến đổi:

- Nó dùng cú pháp `impl Trait` mà chúng ta đã thảo luận ở Chương 10 trong phần [“Trait làm tham số”](ch10-02-traits.md#traits-as-parameters).
- Giá trị trả về implement trait `Future` với một associated type là `Output`. Hãy để ý rằng type `Output` là `Option<String>`, giống với kiểu trả về gốc từ phiên bản `async fn` của `page_title`.
- Toàn bộ code được gọi trong thân hàm gốc được bọc trong một block `async move`. Hãy nhớ rằng block là biểu thức. Toàn bộ block này là biểu thức được trả về từ hàm.
- Async block này tạo ra một giá trị có type `Option<String>`, như vừa mô tả. Giá trị đó khớp với type `Output` trong kiểu trả về. Điều này giống hệt các block khác mà bạn đã thấy.
- Thân hàm mới là một block `async move` vì cách nó dùng tham số `url`. (Chúng ta sẽ nói nhiều hơn về `async` so với `async move` ở phần sau của chương.)

Giờ chúng ta có thể gọi `page_title` trong `main`.

### Thực thi một Async Function với Runtime

Để bắt đầu, chúng ta sẽ lấy tiêu đề cho một trang duy nhất, như trong Listing 17-3. Đáng tiếc là code này chưa compile được.

Tên file: src/main.rs

```rust
async fn main() {
    let args: Vec<String> = std::env::args().collect();
    let url = &args[1];
    match page_title(url).await {
        Some(title) => println!("The title for {url} was {title}"),
        None => println!("{url} had no title"),
    }
}
```

[Listing 17-3](#listing-17-3): Gọi hàm `page_title` từ `main` với một đối số do người dùng cung cấp

Chúng ta làm theo cùng pattern đã dùng để lấy đối số dòng lệnh trong phần [“Nhận đối số dòng lệnh”](ch12-01-accepting-command-line-arguments.md) ở Chương 12. Sau đó chúng ta truyền đối số URL cho `page_title` và await kết quả. Vì giá trị do future tạo ra là một `Option<String>`, chúng ta dùng một biểu thức `match` để in ra các thông điệp khác nhau tùy vào việc trang có `<title>` hay không.

Nơi duy nhất chúng ta có thể dùng từ khóa `await` là trong các async function hoặc block, và Rust sẽ không cho phép chúng ta đánh dấu hàm đặc biệt `main` là `async`.

```text
error[E0752]: `main` function is not allowed to be `async`
 --> src/main.rs:6:1
  |
6 | async fn main() {
  | ^^^^^^^^^^^^^^^ `main` function is not allowed to be `async`
```

Lý do `main` không thể được đánh dấu `async` là vì code async cần một *runtime*: một crate Rust quản lý các chi tiết của việc thực thi code bất đồng bộ. Hàm `main` của một chương trình có thể *khởi tạo* một runtime, nhưng *bản thân* nó không phải là một runtime. (Chúng ta sẽ thấy rõ hơn vì sao lại như vậy sau đây.) Mọi chương trình Rust thực thi code async đều có ít nhất một nơi thiết lập một runtime để thực thi các future.

Hầu hết các ngôn ngữ hỗ trợ async đều đi kèm một runtime, nhưng Rust thì không. Thay vào đó, có nhiều async runtime khác nhau, mỗi cái đưa ra những đánh đổi khác nhau phù hợp với trường hợp sử dụng mà nó nhắm tới. Ví dụ, một web server có thông lượng cao với nhiều nhân CPU và lượng RAM lớn có những nhu cầu rất khác so với một vi điều khiển chỉ có một nhân, ít RAM, và không có khả năng cấp phát heap. Các crate cung cấp những runtime đó cũng thường cung cấp các phiên bản async của những chức năng phổ biến như I/O file hoặc mạng.

Ở đây, và trong suốt phần còn lại của chương này, chúng ta sẽ dùng hàm `block_on` từ crate `trpl`, hàm này nhận một future làm đối số và chặn thread hiện tại cho đến khi future này chạy xong. Ở hậu trường, việc gọi `block_on` thiết lập một runtime dùng crate `tokio` để chạy future được truyền vào (hành vi `block_on` của crate `trpl` tương tự như các hàm `block_on` của các crate runtime khác). Khi future hoàn thành, `block_on` trả về giá trị bất kỳ mà future đã tạo ra.

Chúng ta có thể truyền trực tiếp future do `page_title` trả về cho `block_on` và, khi nó hoàn thành, chúng ta có thể match trên `Option<String>` thu được như đã thử làm ở Listing 17-3. Tuy nhiên, với hầu hết các ví dụ trong chương (và hầu hết code async trong thế giới thực), chúng ta sẽ làm nhiều hơn chỉ một lời gọi async function, nên thay vào đó chúng ta sẽ truyền một block `async` và await tường minh kết quả của lời gọi `page_title`, như trong Listing 17-4.

Tên file: src/main.rs

```rust
fn main() {
    let args: Vec<String> = std::env::args().collect();

    trpl::block_on(async {
        let url = &args[1];
        match page_title(url).await {
            Some(title) => println!("The title for {url} was {title}"),
            None => println!("{url} had no title"),
        }
    })
}
```

[Listing 17-4](#listing-17-4): Await một async block với `trpl::block_on`

Khi chạy code này, chúng ta nhận được hành vi như mong đợi ban đầu:

```console
$ cargo run -- "https://www.rust-lang.org"
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.05s
     Running `target/debug/async_await 'https://www.rust-lang.org'`
The title for https://www.rust-lang.org was
            Rust Programming Language
```

Phù—cuối cùng chúng ta cũng có một ít code async chạy được! Nhưng trước khi thêm code để cho hai trang đua với nhau, hãy quay lại xem qua cách future hoạt động.

Mỗi *await point* (điểm await)—tức là mọi nơi mà code dùng từ khóa `await`—đại diện cho một nơi mà quyền điều khiển được trao trả lại cho runtime. Để điều đó hoạt động, Rust cần theo dõi trạng thái liên quan trong async block để runtime có thể khởi động một công việc khác rồi quay lại khi sẵn sàng thử tiến triển cái đầu tiên một lần nữa. Đây là một state machine (máy trạng thái) vô hình, như thể bạn đã viết một enum như thế này để lưu trạng thái hiện tại tại mỗi await point:

```rust
enum PageTitleFuture<'a> {
    Initial { url: &'a str },
    GetAwaitPoint { url: &'a str },
    TextAwaitPoint { response: trpl::Response },
}
```

Tuy nhiên, viết tay code để chuyển đổi giữa từng trạng thái sẽ tẻ nhạt và dễ sai, đặc biệt khi bạn cần thêm chức năng và nhiều trạng thái hơn vào code sau này. May mắn thay, compiler Rust tự động tạo và quản lý các cấu trúc dữ liệu state machine cho code async. Các quy tắc borrowing và ownership thông thường xung quanh cấu trúc dữ liệu vẫn được áp dụng, và thật vui là compiler cũng lo việc kiểm tra những quy tắc đó cho chúng ta và cung cấp các thông báo lỗi hữu ích. Chúng ta sẽ xử lý một vài trường hợp như vậy ở phần sau của chương.

Rốt cuộc, phải có thứ gì đó thực thi state machine này, và thứ đó là một runtime. (Đây là lý do bạn có thể bắt gặp nhắc đến *executor* khi tìm hiểu về runtime: executor là phần của runtime chịu trách nhiệm thực thi code async.)

Giờ bạn có thể thấy vì sao compiler đã ngăn chúng ta biến chính `main` thành một async function ở Listing 17-3. Nếu `main` là một async function, sẽ cần có thứ gì đó khác quản lý state machine cho future mà `main` trả về, nhưng `main` lại là điểm bắt đầu của chương trình! Thay vào đó, chúng ta đã gọi hàm `trpl::block_on` trong `main` để thiết lập một runtime và chạy future do block `async` trả về cho đến khi nó xong.

Lưu ý: Một số runtime cung cấp macro để bạn *có thể* viết một hàm `main` async. Những macro đó viết lại `async fn main() { ... }` thành một `fn main` bình thường, làm cùng điều mà chúng ta đã làm thủ công ở Listing 17-4: gọi một hàm chạy một future cho đến khi hoàn thành theo cách mà `trpl::block_on` làm.

Giờ hãy ghép các mảnh này lại với nhau và xem chúng ta có thể viết code concurrent như thế nào.

### Cho hai URL đua với nhau một cách concurrent

Trong Listing 17-5, chúng ta gọi `page_title` với hai URL khác nhau được truyền vào từ dòng lệnh và cho chúng đua bằng cách chọn future nào hoàn thành trước.

Tên file: src/main.rs

```rust
use trpl::{Either, Html};

fn main() {
    let args: Vec<String> = std::env::args().collect();

    trpl::block_on(async {
        let title_fut_1 = page_title(&args[1]);
        let title_fut_2 = page_title(&args[2]);

        let (url, maybe_title) =
            match trpl::select(title_fut_1, title_fut_2).await {
                Either::Left(left) => left,
                Either::Right(right) => right,
            };

        println!("{url} returned first");
        match maybe_title {
            Some(title) => println!("Its page title was: '{title}'"),
            None => println!("It had no title."),
        }
    })
}

async fn page_title(url: &str) -> (&str, Option<String>) {
    let response_text = trpl::get(url).await.text().await;
    let title = Html::parse(&response_text)
        .select_first("title")
        .map(|title| title.inner_html());
    (url, title)
}
```

[Listing 17-5](#listing-17-5): Gọi `page_title` cho hai URL để xem cái nào trả về trước

Chúng ta bắt đầu bằng việc gọi `page_title` cho mỗi URL do người dùng cung cấp. Chúng ta lưu các future thu được thành `title_fut_1` và `title_fut_2`. Hãy nhớ rằng chúng chưa làm gì cả, vì future là lazy và chúng ta chưa await chúng. Sau đó chúng ta truyền các future cho `trpl::select`, hàm này trả về một giá trị cho biết future nào được truyền vào đã hoàn thành trước.

Lưu ý: Ở bên dưới, `trpl::select` được xây dựng dựa trên một hàm `select` tổng quát hơn được định nghĩa trong crate `futures`. Hàm `select` của crate `futures` có thể làm nhiều điều mà hàm `trpl::select` không làm được, nhưng nó cũng có thêm một số độ phức tạp mà hiện giờ chúng ta có thể bỏ qua.

Future nào cũng có thể “thắng” một cách hợp lệ, nên việc trả về một `Result` là không hợp lý. Thay vào đó, `trpl::select` trả về một type mà chúng ta chưa gặp trước đây, `trpl::Either`. Type `Either` có phần giống với `Result` ở chỗ nó có hai trường hợp. Tuy nhiên, khác với `Result`, không có khái niệm thành công hay thất bại nào được gắn sẵn trong `Either`. Thay vào đó, nó dùng `Left` và `Right` để chỉ “cái này hoặc cái kia”:

```rust
enum Either<A, B> {
    Left(A),
    Right(B),
}
```

Hàm `select` trả về `Left` cùng output của future đó nếu đối số thứ nhất thắng, và `Right` cùng output của đối số future thứ hai nếu *cái đó* thắng. Điều này khớp với thứ tự các đối số xuất hiện khi gọi hàm: đối số thứ nhất nằm bên trái đối số thứ hai.

Chúng ta cũng cập nhật `page_title` để trả về chính URL được truyền vào. Bằng cách đó, nếu trang trả về trước không có `<title>` mà chúng ta có thể lấy được, chúng ta vẫn có thể in ra một thông điệp có ý nghĩa. Với thông tin đó, chúng ta kết thúc bằng việc cập nhật output `println!` để cho biết cả URL nào đã hoàn thành trước lẫn `<title>` (nếu có) của trang web tại URL đó.

Giờ bạn đã xây dựng được một web scraper nhỏ chạy được! Hãy chọn một vài URL và chạy công cụ dòng lệnh này. Bạn có thể phát hiện rằng một số trang luôn nhanh hơn các trang khác, trong khi ở các trường hợp khác thì trang nhanh hơn thay đổi giữa các lần chạy. Quan trọng hơn, bạn đã học được những điều cơ bản về làm việc với future, nên giờ chúng ta có thể đào sâu hơn vào những gì có thể làm với async.
