<!-- source: https://doc.rust-lang.org/stable/book/ch18-03-oo-design-patterns.html -->

## Implement một design pattern hướng đối tượng

*State pattern* là một design pattern hướng đối tượng. Điểm mấu chốt của pattern này
là chúng ta định nghĩa một tập các trạng thái (state) mà một giá trị có thể có ở bên
trong. Các trạng thái được biểu diễn bởi một tập các *state object*, và hành vi của
giá trị thay đổi dựa trên trạng thái của nó. Chúng ta sẽ đi qua một ví dụ về struct
bài viết blog có một field để lưu trạng thái của nó, vốn sẽ là một state object thuộc
tập “draft” (bản nháp), “review” (đang duyệt) hoặc “published” (đã xuất bản).

Các state object chia sẻ chức năng: tất nhiên, trong Rust chúng ta dùng struct và
trait thay vì đối tượng và kế thừa. Mỗi state object chịu trách nhiệm cho hành vi của
chính nó và cho việc quyết định khi nào nó nên chuyển sang một trạng thái khác. Giá trị
giữ state object không biết gì về các hành vi khác nhau của các trạng thái hay khi nào
cần chuyển đổi giữa các trạng thái.

Ưu điểm của việc dùng state pattern là khi các yêu cầu nghiệp vụ của chương trình thay
đổi, chúng ta sẽ không cần thay đổi code của giá trị đang giữ trạng thái hay code sử
dụng giá trị đó. Chúng ta sẽ chỉ cần cập nhật code bên trong một trong các state object
để thay đổi quy tắc của nó, hoặc có thể thêm các state object khác.

Đầu tiên, chúng ta sẽ implement state pattern theo cách hướng đối tượng truyền thống
hơn. Sau đó, chúng ta sẽ dùng một cách tiếp cận tự nhiên hơn một chút trong Rust. Hãy
cùng đi sâu vào việc implement từng bước một quy trình bài viết blog bằng state
pattern.

Chức năng cuối cùng sẽ trông như sau:

1. Một bài viết blog bắt đầu là một bản nháp trống.
2. Khi bản nháp đã xong, bài viết được yêu cầu duyệt (review).
3. Khi bài viết được phê duyệt, nó sẽ được xuất bản.
4. Chỉ những bài viết blog đã xuất bản mới trả về nội dung để in ra, nhằm tránh việc
   các bài viết chưa được phê duyệt vô tình bị xuất bản.

Mọi thay đổi khác được thực hiện trên một bài viết đều không có tác dụng. Ví dụ, nếu
chúng ta thử phê duyệt một bài viết blog đang là bản nháp trước khi yêu cầu duyệt, bài
viết đó vẫn phải là một bản nháp chưa xuất bản.

### Thử theo phong cách hướng đối tượng truyền thống

Có vô số cách để cấu trúc code nhằm giải quyết cùng một vấn đề, mỗi cách có những đánh
đổi khác nhau. Implementation trong phần này mang phong cách hướng đối tượng truyền
thống hơn, có thể viết được trong Rust nhưng không tận dụng một số thế mạnh của Rust.
Sau đó, chúng ta sẽ trình bày một giải pháp khác vẫn dùng design pattern hướng đối
tượng nhưng được cấu trúc theo cách có thể trông ít quen thuộc hơn với những lập trình
viên có kinh nghiệm hướng đối tượng. Chúng ta sẽ so sánh hai giải pháp để trải nghiệm
những đánh đổi khi thiết kế code Rust khác với code trong các ngôn ngữ khác.

Listing 18-11 thể hiện quy trình này dưới dạng code: đây là một ví dụ sử dụng API mà
chúng ta sẽ implement trong một library crate tên là `blog`. Code này chưa compile được
vì chúng ta chưa implement crate `blog`.

Tên file: src/main.rs

```rust
use blog::Post;

fn main() {
    let mut post = Post::new();

    post.add_text("I ate a salad for lunch today");
    assert_eq!("", post.content());

    post.request_review();
    assert_eq!("", post.content());

    post.approve();
    assert_eq!("I ate a salad for lunch today", post.content());
}
```

[Listing 18-11](#listing-18-11): Code minh họa hành vi mong muốn mà chúng ta muốn crate `blog` có

Chúng ta muốn cho phép người dùng tạo một bài viết blog nháp mới bằng `Post::new`.
Chúng ta muốn cho phép thêm văn bản vào bài viết blog. Nếu chúng ta thử lấy nội dung
của bài viết ngay lập tức, trước khi được phê duyệt, chúng ta sẽ không nhận được văn
bản nào vì bài viết vẫn đang là bản nháp. Chúng ta đã thêm `assert_eq!` vào code nhằm
mục đích minh họa. Một unit test tuyệt vời cho điều này là assert rằng một bài viết
blog nháp trả về một chuỗi rỗng từ method `content`, nhưng chúng ta sẽ không viết test
cho ví dụ này.

Tiếp theo, chúng ta muốn cho phép yêu cầu duyệt bài viết, và chúng ta muốn `content`
trả về một chuỗi rỗng trong khi chờ duyệt. Khi bài viết được phê duyệt, nó sẽ được
xuất bản, nghĩa là văn bản của bài viết sẽ được trả về khi gọi `content`.

Hãy chú ý rằng type duy nhất mà chúng ta tương tác từ crate là type `Post`. Type này sẽ
dùng state pattern và sẽ giữ một giá trị là một trong ba state object biểu diễn các
trạng thái khác nhau mà một bài viết có thể ở—draft, review hoặc published. Việc chuyển
từ trạng thái này sang trạng thái khác sẽ được quản lý nội bộ bên trong type `Post`.
Các trạng thái thay đổi để phản hồi các method được người dùng thư viện của chúng ta
gọi trên instance `Post`, nhưng họ không phải trực tiếp quản lý việc thay đổi trạng
thái. Ngoài ra, người dùng không thể mắc lỗi với các trạng thái, chẳng hạn như xuất bản
một bài viết trước khi nó được duyệt.

#### Định nghĩa `Post` và tạo một instance mới

Hãy bắt đầu implement thư viện! Chúng ta biết mình cần một struct `Post` public chứa
một số nội dung, nên chúng ta sẽ bắt đầu với định nghĩa của struct và một hàm `new`
public đi kèm (associated function) để tạo một instance của `Post`, như trong Listing
18-12. Chúng ta cũng sẽ tạo một trait `State` private, định nghĩa hành vi mà mọi state
object của một `Post` phải có.

Sau đó, `Post` sẽ giữ một trait object `Box<dyn State>` bên trong một `Option<T>` trong
một field private tên là `state` để lưu state object. Lát nữa bạn sẽ thấy tại sao
`Option<T>` lại cần thiết.

Tên file: src/lib.rs

```rust
pub struct Post {
    state: Option<Box<dyn State>>,
    content: String,
}

impl Post {
    pub fn new() -> Post {
        Post {
            state: Some(Box::new(Draft {})),
            content: String::new(),
        }
    }
}

trait State {}

struct Draft {}

impl State for Draft {}
```

[Listing 18-12](#listing-18-12): Định nghĩa của một struct `Post` và một hàm `new` tạo instance `Post` mới, một trait `State` và một struct `Draft`

Trait `State` định nghĩa hành vi được chia sẻ bởi các trạng thái bài viết khác nhau.
Các state object là `Draft`, `PendingReview` và `Published`, và tất cả chúng đều sẽ
implement trait `State`. Hiện tại, trait này chưa có method nào, và chúng ta sẽ bắt
đầu bằng việc chỉ định nghĩa trạng thái `Draft` vì đó là trạng thái mà chúng ta muốn
một bài viết bắt đầu.

Khi tạo một `Post` mới, chúng ta đặt field `state` của nó thành một giá trị `Some` chứa
một `Box`. `Box` này trỏ tới một instance mới của struct `Draft`. Điều này bảo đảm rằng
mỗi khi chúng ta tạo một instance mới của `Post`, nó sẽ bắt đầu là một bản nháp. Vì
field `state` của `Post` là private, không có cách nào tạo một `Post` ở bất kỳ trạng
thái nào khác! Trong hàm `Post::new`, chúng ta đặt field `content` thành một `String`
mới, rỗng.

#### Lưu văn bản của nội dung bài viết

Chúng ta đã thấy ở Listing 18-11 rằng chúng ta muốn có thể gọi một method tên là
`add_text` và truyền cho nó một `&str`, sau đó được thêm vào làm nội dung văn bản của
bài viết blog. Chúng ta implement điều này dưới dạng một method, thay vì để lộ field
`content` dưới dạng `pub`, để sau này có thể implement một method kiểm soát cách dữ
liệu của field `content` được đọc. Method `add_text` khá đơn giản, nên hãy thêm
implementation trong Listing 18-13 vào block `impl Post`.

Tên file: src/lib.rs

```rust
impl Post {
    // --snip--
    pub fn add_text(&mut self, text: &str) {
        self.content.push_str(text);
    }
}
```

[Listing 18-13](#listing-18-13): Implement method `add_text` để thêm văn bản vào `content` của một bài viết

Method `add_text` nhận một mutable reference tới `self` vì chúng ta đang thay đổi
instance `Post` mà mình gọi `add_text` trên đó. Sau đó chúng ta gọi `push_str` trên
`String` trong `content` và truyền đối số `text` để thêm vào `content` đã lưu. Hành vi
này không phụ thuộc vào trạng thái của bài viết, nên nó không phải là một phần của
state pattern. Method `add_text` hoàn toàn không tương tác với field `state`, nhưng nó
là một phần của hành vi mà chúng ta muốn hỗ trợ.

#### Bảo đảm nội dung của bài viết nháp là rỗng

Ngay cả sau khi đã gọi `add_text` và thêm một số nội dung vào bài viết, chúng ta vẫn
muốn method `content` trả về một string slice rỗng vì bài viết vẫn đang ở trạng thái
nháp, như được thể hiện bởi `assert_eq!` đầu tiên trong Listing 18-11. Hiện tại, hãy
implement method `content` bằng cách đơn giản nhất đáp ứng yêu cầu này: luôn trả về
một string slice rỗng. Chúng ta sẽ thay đổi điều này sau khi implement khả năng thay
đổi trạng thái của bài viết để nó có thể được xuất bản. Cho đến giờ, bài viết chỉ có
thể ở trạng thái nháp, nên nội dung bài viết sẽ luôn rỗng. Listing 18-14 cho thấy
implementation tạm thời này.

Tên file: src/lib.rs

```rust
impl Post {
    // --snip--
    pub fn content(&self) -> &str {
        ""
    }
}
```

[Listing 18-14](#listing-18-14): Thêm một implementation tạm thời cho method `content` trên `Post`, luôn trả về một string slice rỗng

Với method `content` vừa thêm này, mọi thứ trong Listing 18-11 cho đến `assert_eq!`
đầu tiên đều hoạt động như mong muốn.

#### Yêu cầu duyệt bài, làm thay đổi trạng thái của bài viết

Tiếp theo, chúng ta cần thêm chức năng yêu cầu duyệt một bài viết, việc này sẽ thay
đổi trạng thái của nó từ `Draft` sang `PendingReview`. Listing 18-15 cho thấy code
này.

Tên file: src/lib.rs

```rust
impl Post {
    // --snip--
    pub fn request_review(&mut self) {
        if let Some(s) = self.state.take() {
            self.state = Some(s.request_review())
        }
    }
}

trait State {
    fn request_review(self: Box<Self>) -> Box<dyn State>;
}

struct Draft {}

impl State for Draft {
    fn request_review(self: Box<Self>) -> Box<dyn State> {
        Box::new(PendingReview {})
    }
}

struct PendingReview {}

impl State for PendingReview {
    fn request_review(self: Box<Self>) -> Box<dyn State> {
        self
    }
}
```

[Listing 18-15](#listing-18-15): Implement các method `request_review` trên `Post` và trait `State`

Chúng ta cho `Post` một method public tên là `request_review` nhận một mutable
reference tới `self`. Sau đó, chúng ta gọi một method `request_review` nội bộ trên
trạng thái hiện tại của `Post`, và method `request_review` thứ hai này consume trạng
thái hiện tại rồi trả về một trạng thái mới.

Chúng ta thêm method `request_review` vào trait `State`; giờ đây mọi type implement
trait này đều sẽ cần implement method `request_review`. Lưu ý rằng thay vì có `self`,
`&self` hay `&mut self` làm tham số đầu tiên của method, chúng ta có
`self: Box<Self>`. Cú pháp này có nghĩa là method chỉ hợp lệ khi được gọi trên một
`Box` chứa type đó. Cú pháp này lấy ownership của `Box<Self>`, làm vô hiệu trạng thái
cũ để giá trị trạng thái của `Post` có thể chuyển thành một trạng thái mới.

Để consume trạng thái cũ, method `request_review` cần lấy ownership của giá trị trạng
thái. Đây là lúc `Option` trong field `state` của `Post` phát huy tác dụng: chúng ta
gọi method `take` để lấy giá trị `Some` ra khỏi field `state` và để lại một `None` ở
vị trí đó, vì Rust không cho phép chúng ta có các field chưa được gán giá trị trong
struct. Điều này cho phép chúng ta move giá trị `state` ra khỏi `Post` thay vì borrow
nó. Sau đó, chúng ta sẽ đặt giá trị `state` của bài viết thành kết quả của thao tác
này.

Chúng ta cần tạm thời đặt `state` thành `None` thay vì đặt trực tiếp bằng code như
`self.state = self.state.request_review();` để lấy ownership của giá trị `state`. Điều
này bảo đảm `Post` không thể dùng giá trị `state` cũ sau khi chúng ta đã chuyển nó
thành một trạng thái mới.

Method `request_review` trên `Draft` trả về một instance mới, được bọc trong box, của
một struct `PendingReview` mới, biểu diễn trạng thái khi một bài viết đang chờ duyệt.
Struct `PendingReview` cũng implement method `request_review` nhưng không thực hiện
chuyển đổi nào. Thay vào đó, nó trả về chính nó, vì khi chúng ta yêu cầu duyệt một bài
viết vốn đã ở trạng thái `PendingReview`, nó nên vẫn ở trạng thái `PendingReview`.

Giờ chúng ta có thể bắt đầu thấy ưu điểm của state pattern: method `request_review`
trên `Post` là như nhau bất kể giá trị `state` của nó là gì. Mỗi trạng thái chịu trách
nhiệm cho các quy tắc của riêng nó.

Chúng ta sẽ giữ nguyên method `content` trên `Post`, trả về một string slice rỗng.
Giờ chúng ta có thể có một `Post` ở trạng thái `PendingReview` cũng như ở trạng thái
`Draft`, nhưng chúng ta muốn cùng một hành vi ở trạng thái `PendingReview`. Listing
18-11 giờ đã hoạt động cho đến lời gọi `assert_eq!` thứ hai!

#### Thêm `approve` để thay đổi hành vi của `content`

Method `approve` sẽ tương tự method `request_review`: nó sẽ đặt `state` thành giá trị
mà trạng thái hiện tại cho biết nó nên có khi trạng thái đó được phê duyệt, như trong
Listing 18-16.

Tên file: src/lib.rs

```rust
impl Post {
    // --snip--
    pub fn approve(&mut self) {
        if let Some(s) = self.state.take() {
            self.state = Some(s.approve())
        }
    }
}

trait State {
    fn request_review(self: Box<Self>) -> Box<dyn State>;
    fn approve(self: Box<Self>) -> Box<dyn State>;
}

struct Draft {}

impl State for Draft {
    // --snip--
    fn approve(self: Box<Self>) -> Box<dyn State> {
        self
    }
}

struct PendingReview {}

impl State for PendingReview {
    // --snip--
    fn approve(self: Box<Self>) -> Box<dyn State> {
        Box::new(Published {})
    }
}

struct Published {}

impl State for Published {
    fn request_review(self: Box<Self>) -> Box<dyn State> {
        self
    }

    fn approve(self: Box<Self>) -> Box<dyn State> {
        self
    }
}
```

[Listing 18-16](#listing-18-16): Implement method `approve` trên `Post` và trait `State`

Chúng ta thêm method `approve` vào trait `State` và thêm một struct mới implement
`State`, đó là trạng thái `Published`.

Tương tự cách `request_review` trên `PendingReview` hoạt động, nếu chúng ta gọi method
`approve` trên một `Draft`, nó sẽ không có tác dụng gì vì `approve` sẽ trả về `self`.
Khi chúng ta gọi `approve` trên `PendingReview`, nó trả về một instance mới, được bọc
trong box, của struct `Published`. Struct `Published` implement trait `State`, và với
cả method `request_review` lẫn method `approve`, nó đều trả về chính nó, vì bài viết nên
vẫn ở trạng thái `Published` trong những trường hợp đó.

Giờ chúng ta cần cập nhật method `content` trên `Post`. Chúng ta muốn giá trị được trả
về từ `content` phụ thuộc vào trạng thái hiện tại của `Post`, nên chúng ta sẽ để
`Post` ủy quyền (delegate) cho một method `content` được định nghĩa trên `state` của
nó, như trong Listing 18-17.

Tên file: src/lib.rs

```rust
impl Post {
    // --snip--
    pub fn content(&self) -> &str {
        self.state.as_ref().unwrap().content(self)
    }
    // --snip--
}
```

[Listing 18-17](#listing-18-17): Cập nhật method `content` trên `Post` để ủy quyền cho một method `content` trên `State`

Vì mục tiêu là giữ tất cả các quy tắc này bên trong các struct implement `State`,
chúng ta gọi một method `content` trên giá trị trong `state` và truyền instance bài viết
(tức là `self`) làm đối số. Sau đó, chúng ta trả về giá trị được trả về từ việc dùng
method `content` trên giá trị `state`.

Chúng ta gọi method `as_ref` trên `Option` vì chúng ta muốn một reference tới giá trị
bên trong `Option` thay vì ownership của giá trị đó. Vì `state` là một
`Option<Box<dyn State>>`, khi chúng ta gọi `as_ref`, một `Option<&Box<dyn State>>`
sẽ được trả về. Nếu không gọi `as_ref`, chúng ta sẽ gặp lỗi vì không thể move `state`
ra khỏi `&self` được borrow của tham số hàm.

Sau đó chúng ta gọi method `unwrap`, mà chúng ta biết sẽ không bao giờ panic, vì chúng
ta biết các method trên `Post` bảo đảm rằng `state` sẽ luôn chứa một giá trị `Some`
khi các method đó hoàn tất. Đây là một trong những trường hợp mà chúng ta đã nói tới
trong phần [“Khi bạn có nhiều thông tin hơn
compiler”](ch09-03-to-panic-or-not-to-panic.md#cases-in-which-you-have-more-information-than-the-compiler) ở Chương 9, khi chúng ta
biết rằng một giá trị `None` không bao giờ có thể xảy ra, mặc dù compiler không thể
hiểu được điều đó.

Tại thời điểm này, khi chúng ta gọi `content` trên `&Box<dyn State>`, deref coercion sẽ
có hiệu lực trên `&` và `Box` để method `content` cuối cùng được gọi trên type
implement trait `State`. Điều đó có nghĩa là chúng ta cần thêm `content` vào định nghĩa
trait `State`, và đó là nơi chúng ta sẽ đặt logic quyết định nội dung nào được trả về
tùy thuộc vào trạng thái hiện có, như trong Listing 18-18.

Tên file: src/lib.rs

```rust
trait State {
    // --snip--
    fn content<'a>(&self, post: &'a Post) -> &'a str {
        ""
    }
}

// --snip--
struct Published {}

impl State for Published {
    // --snip--
    fn content<'a>(&self, post: &'a Post) -> &'a str {
        &post.content
    }
}
```

[Listing 18-18](#listing-18-18): Thêm method `content` vào trait `State`

Chúng ta thêm một default implementation cho method `content` trả về một string slice
rỗng. Điều đó có nghĩa là chúng ta không cần implement `content` trên các struct
`Draft` và `PendingReview`. Struct `Published` sẽ override method `content` và trả về
giá trị trong `post.content`. Dù tiện lợi, việc để method `content` trên `State` quyết
định nội dung của `Post` đang làm mờ ranh giới giữa trách nhiệm của `State` và trách
nhiệm của `Post`.

Lưu ý rằng chúng ta cần lifetime annotation trên method này, như đã thảo luận ở
Chương 10. Chúng ta đang nhận một reference tới một `post` làm đối số và trả về một reference
tới một phần của `post` đó, nên lifetime của reference được trả về có liên quan tới
lifetime của đối số `post`.

Và chúng ta đã xong—toàn bộ Listing 18-11 giờ đã hoạt động! Chúng ta đã implement state
pattern với các quy tắc của quy trình bài viết blog. Logic liên quan tới các quy tắc
nằm trong các state object thay vì nằm rải rác khắp `Post`.

### Tại sao không dùng enum?

Có thể bạn đã thắc mắc tại sao chúng ta không dùng một enum với các trạng thái bài viết
khả dĩ khác nhau làm các variant. Đó chắc chắn là một giải pháp khả thi; hãy thử nó và
so sánh kết quả cuối cùng để xem bạn thích cách nào hơn! Một nhược điểm của việc dùng
enum là mọi nơi kiểm tra giá trị của enum đều sẽ cần một biểu thức `match` hoặc thứ gì
đó tương tự để xử lý mọi variant khả dĩ. Điều này có thể trở nên lặp lại nhiều hơn so
với giải pháp dùng trait object này.

#### Đánh giá state pattern

Chúng ta đã cho thấy Rust có khả năng implement state pattern hướng đối tượng để đóng
gói các loại hành vi khác nhau mà một bài viết nên có ở mỗi trạng thái. Các method trên
`Post` không biết gì về các hành vi khác nhau đó. Nhờ cách chúng ta tổ chức code, chúng
ta chỉ cần xem ở một nơi duy nhất để biết các cách khác nhau mà một bài viết đã xuất bản
có thể hành xử: implementation của trait `State` trên struct `Published`.

Nếu chúng ta tạo một implementation thay thế không dùng state pattern, thay vào đó chúng
ta có thể dùng các biểu thức `match` trong các method trên `Post` hoặc thậm chí trong
code `main` để kiểm tra trạng thái của bài viết và thay đổi hành vi ở những chỗ đó.
Điều đó có nghĩa là chúng ta sẽ phải xem ở nhiều nơi để hiểu hết mọi hệ quả của việc
một bài viết ở trạng thái đã xuất bản.

Với state pattern, các method của `Post` và những nơi chúng ta dùng `Post` không cần
biểu thức `match`, và để thêm một trạng thái mới, chúng ta chỉ cần thêm một struct mới
và implement các method của trait trên struct đó tại một vị trí duy nhất.

Implementation dùng state pattern dễ mở rộng để thêm chức năng. Để thấy sự đơn giản
trong việc bảo trì code dùng state pattern, hãy thử một vài gợi ý sau:

- Thêm một method `reject` chuyển trạng thái của bài viết từ `PendingReview` trở lại
  `Draft`.
- Yêu cầu hai lần gọi `approve` trước khi trạng thái có thể được chuyển sang `Published`.
- Chỉ cho phép người dùng thêm nội dung văn bản khi bài viết đang ở trạng thái `Draft`.
  Gợi ý: để state object chịu trách nhiệm về những gì có thể thay đổi đối với nội dung
  nhưng không chịu trách nhiệm sửa đổi `Post`.

Một nhược điểm của state pattern là, vì các trạng thái implement việc chuyển đổi giữa
các trạng thái, một số trạng thái bị gắn chặt (coupled) với nhau. Nếu chúng ta thêm một
trạng thái khác giữa `PendingReview` và `Published`, chẳng hạn như `Scheduled`, chúng ta
sẽ phải thay đổi code trong `PendingReview` để chuyển sang `Scheduled` thay vào đó. Sẽ ít
việc hơn nếu `PendingReview` không cần thay đổi khi thêm một trạng thái mới, nhưng điều
đó đồng nghĩa với việc chuyển sang một design pattern khác.

Một nhược điểm khác là chúng ta đã lặp lại một số logic. Để loại bỏ một phần sự lặp lại
này, chúng ta có thể thử tạo default implementation cho các method `request_review` và
`approve` trên trait `State` để trả về `self`. Tuy nhiên, điều này sẽ không hoạt động:
khi dùng `State` như một trait object, trait không biết chính xác `self` cụ thể sẽ là
gì, nên kiểu trả về không được biết tại compile time. (Đây là một trong các quy tắc dyn
compatibility đã đề cập trước đó.)

Sự lặp lại khác bao gồm các implementation tương tự nhau của các method
`request_review` và `approve` trên `Post`. Cả hai method đều dùng `Option::take` với
field `state` của `Post`, và nếu `state` là `Some`, chúng ủy quyền cho implementation
của cùng method đó trên giá trị được bọc bên trong, rồi đặt giá trị mới của field
`state` thành kết quả. Nếu có nhiều method trên `Post` theo pattern này, chúng ta có thể
cân nhắc định nghĩa một macro để loại bỏ sự lặp lại (xem phần
[“Macro”](ch20-05-macros.md#macros) ở Chương 20).

Bằng cách implement state pattern đúng như cách nó được định nghĩa cho các ngôn ngữ
hướng đối tượng, chúng ta chưa tận dụng hết thế mạnh của Rust như lẽ ra có thể. Hãy
xem một số thay đổi mà chúng ta có thể thực hiện với crate `blog` để biến các trạng thái
và các chuyển đổi không hợp lệ thành lỗi tại compile time.

### Mã hóa trạng thái và hành vi thành type

Chúng ta sẽ cho bạn thấy cách suy nghĩ lại về state pattern để có được một tập đánh đổi
khác. Thay vì đóng gói hoàn toàn các trạng thái và các chuyển đổi để code bên ngoài
không hề biết về chúng, chúng ta sẽ mã hóa các trạng thái thành các type khác nhau. Nhờ
đó, hệ thống kiểm tra type của Rust sẽ ngăn chặn việc cố dùng bài viết nháp ở những chỗ
chỉ cho phép bài viết đã xuất bản, bằng cách đưa ra lỗi compiler.

Hãy xem xét phần đầu tiên của `main` trong Listing 18-11:

Tên file: src/main.rs

```rust
fn main() {
    let mut post = Post::new();

    post.add_text("I ate a salad for lunch today");
    assert_eq!("", post.content());
}
```

Chúng ta vẫn cho phép tạo bài viết mới ở trạng thái nháp bằng `Post::new` và khả năng
thêm văn bản vào nội dung bài viết. Nhưng thay vì có một method `content` trên bài viết
nháp trả về chuỗi rỗng, chúng ta sẽ làm cho bài viết nháp hoàn toàn không có method
`content`. Bằng cách đó, nếu chúng ta thử lấy nội dung của một bài viết nháp, chúng ta
sẽ nhận được lỗi compiler cho biết method đó không tồn tại. Kết quả là chúng ta sẽ không
thể vô tình hiển thị nội dung bài viết nháp trên production, vì code đó thậm chí sẽ
không compile được. Listing 18-19 cho thấy định nghĩa của một struct `Post` và một
struct `DraftPost`, cũng như các method trên mỗi struct.

Tên file: src/lib.rs

```rust
pub struct Post {
    content: String,
}

pub struct DraftPost {
    content: String,
}

impl Post {
    pub fn new() -> DraftPost {
        DraftPost {
            content: String::new(),
        }
    }

    pub fn content(&self) -> &str {
        &self.content
    }
}

impl DraftPost {
    pub fn add_text(&mut self, text: &str) {
        self.content.push_str(text);
    }
}
```

[Listing 18-19](#listing-18-19): Một `Post` có method `content` và một `DraftPost` không có method `content`

Cả hai struct `Post` và `DraftPost` đều có một field `content` private lưu văn bản của
bài viết blog. Các struct không còn field `state` nữa vì chúng ta đang chuyển việc mã
hóa trạng thái sang type của các struct. Struct `Post` sẽ biểu diễn một bài viết đã xuất
bản, và nó có một method `content` trả về `content`.

Chúng ta vẫn có hàm `Post::new`, nhưng thay vì trả về một instance của `Post`, nó trả về
một instance của `DraftPost`. Vì `content` là private và không có hàm nào trả về
`Post`, hiện tại không thể tạo một instance của `Post`.

Struct `DraftPost` có method `add_text`, nên chúng ta có thể thêm văn bản vào `content`
như trước, nhưng hãy lưu ý rằng `DraftPost` không có method `content` nào được định
nghĩa! Vậy là giờ chương trình bảo đảm rằng mọi bài viết đều bắt đầu là bài viết nháp,
và bài viết nháp không có nội dung sẵn để hiển thị. Mọi nỗ lực lách qua các ràng buộc
này đều sẽ dẫn tới lỗi compiler.

Vậy làm sao để có được một bài viết đã xuất bản? Chúng ta muốn áp đặt quy tắc rằng một
bài viết nháp phải được duyệt và phê duyệt trước khi có thể được xuất bản. Một bài viết
ở trạng thái chờ duyệt vẫn không được hiển thị bất kỳ nội dung nào. Hãy implement các
ràng buộc này bằng cách thêm một struct khác, `PendingReviewPost`, định nghĩa method
`request_review` trên `DraftPost` để trả về một `PendingReviewPost`, và định nghĩa một
method `approve` trên `PendingReviewPost` để trả về một `Post`, như trong Listing 18-20.

Tên file: src/lib.rs

```rust
impl DraftPost {
    // --snip--
    pub fn request_review(self) -> PendingReviewPost {
        PendingReviewPost {
            content: self.content,
        }
    }
}

pub struct PendingReviewPost {
    content: String,
}

impl PendingReviewPost {
    pub fn approve(self) -> Post {
        Post {
            content: self.content,
        }
    }
}
```

[Listing 18-20](#listing-18-20): Một `PendingReviewPost` được tạo ra bằng cách gọi `request_review` trên `DraftPost` và một method `approve` biến một `PendingReviewPost` thành một `Post` đã xuất bản

Các method `request_review` và `approve` lấy ownership của `self`, do đó consume các
instance `DraftPost` và `PendingReviewPost` và chuyển chúng lần lượt thành một
`PendingReviewPost` và một `Post` đã xuất bản. Bằng cách này, chúng ta sẽ không còn bất
kỳ instance `DraftPost` nào sót lại sau khi đã gọi `request_review` trên chúng, và tương
tự với các trường hợp khác. Struct `PendingReviewPost` không có method `content` nào được
định nghĩa trên nó, nên việc cố đọc nội dung của nó sẽ dẫn tới lỗi compiler, giống như
với `DraftPost`. Vì cách duy nhất để có được một instance `Post` đã xuất bản có định
nghĩa method `content` là gọi method `approve` trên một `PendingReviewPost`, và cách
duy nhất để có được một `PendingReviewPost` là gọi method `request_review` trên một
`DraftPost`, giờ chúng ta đã mã hóa quy trình bài viết blog vào hệ thống type.

Nhưng chúng ta cũng phải thực hiện một vài thay đổi nhỏ với `main`. Các method
`request_review` và `approve` trả về các instance mới thay vì sửa đổi struct mà chúng
được gọi trên đó, nên chúng ta cần thêm các phép gán shadowing `let post =` để lưu các
instance được trả về. Chúng ta cũng không thể có các assertion rằng nội dung của bài
viết nháp và bài viết chờ duyệt là chuỗi rỗng, và cũng không cần chúng nữa: chúng ta
không thể compile code cố dùng nội dung của bài viết ở những trạng thái đó nữa. Code đã
cập nhật trong `main` được thể hiện trong Listing 18-21.

Tên file: src/main.rs

```rust
use blog::Post;

fn main() {
    let mut post = Post::new();

    post.add_text("I ate a salad for lunch today");

    let post = post.request_review();

    let post = post.approve();

    assert_eq!("I ate a salad for lunch today", post.content());
}
```

[Listing 18-21](#listing-18-21): Các sửa đổi với `main` để dùng implementation mới của quy trình bài viết blog

Những thay đổi mà chúng ta cần thực hiện với `main` để gán lại `post` có nghĩa là
implementation này không còn hoàn toàn tuân theo state pattern hướng đối tượng nữa:
các chuyển đổi giữa các trạng thái không còn được đóng gói hoàn toàn bên trong
implementation của `Post`. Tuy nhiên, cái chúng ta thu được là các trạng thái không hợp
lệ giờ đây là không thể xảy ra, nhờ hệ thống type và việc kiểm tra type diễn ra tại
compile time! Điều này bảo đảm rằng một số bug nhất định, chẳng hạn như hiển thị nội
dung của một bài viết chưa xuất bản, sẽ được phát hiện trước khi chúng lọt lên
production.

Hãy thử các nhiệm vụ được gợi ý ở đầu phần này trên crate `blog` ở trạng thái sau
Listing 18-21 để xem bạn nghĩ gì về thiết kế của phiên bản code này. Lưu ý rằng một số
nhiệm vụ có thể đã được hoàn thành sẵn trong thiết kế này.

Chúng ta đã thấy rằng mặc dù Rust có khả năng implement các design pattern hướng đối
tượng, những pattern khác, chẳng hạn như mã hóa trạng thái vào hệ thống type, cũng có
sẵn trong Rust. Các pattern này có những đánh đổi khác nhau. Mặc dù bạn có thể rất quen
thuộc với các pattern hướng đối tượng, việc suy nghĩ lại vấn đề để tận dụng các tính
năng của Rust có thể mang lại lợi ích, chẳng hạn như ngăn chặn một số bug tại compile
time. Các pattern hướng đối tượng không phải lúc nào cũng là giải pháp tốt nhất trong
Rust, do một số tính năng nhất định, như ownership, mà các ngôn ngữ hướng đối tượng
không có.

## Tóm tắt

Dù bạn có nghĩ Rust là một ngôn ngữ hướng đối tượng hay không sau khi đọc chương này,
giờ bạn đã biết rằng mình có thể dùng trait object để có được một số tính năng hướng
đối tượng trong Rust. Dynamic dispatch có thể mang lại cho code của bạn một chút linh
hoạt, đổi lại một chút hiệu năng lúc runtime. Bạn có thể dùng sự linh hoạt này để
implement các pattern hướng đối tượng giúp code của bạn dễ bảo trì hơn. Rust cũng có
những tính năng khác, như ownership, mà các ngôn ngữ hướng đối tượng không có. Một
pattern hướng đối tượng không phải lúc nào cũng là cách tốt nhất để tận dụng thế mạnh
của Rust, nhưng nó là một lựa chọn có sẵn.

Tiếp theo, chúng ta sẽ tìm hiểu về pattern, một tính năng khác của Rust mang lại rất
nhiều sự linh hoạt. Chúng ta đã xem qua chúng một cách ngắn gọn xuyên suốt cuốn sách
nhưng chưa thấy hết khả năng của chúng. Bắt đầu thôi!
