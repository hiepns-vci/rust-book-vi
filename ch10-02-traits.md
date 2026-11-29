<!-- source: https://doc.rust-lang.org/stable/book/ch10-02-traits.html -->

## Định nghĩa hành vi chung với trait

Một *trait* định nghĩa chức năng mà một type cụ thể có và có thể chia sẻ với các type khác. Chúng ta có thể dùng trait để định nghĩa hành vi chung theo cách trừu tượng. Chúng ta có thể dùng *trait bound* để chỉ định rằng một type generic có thể là bất kỳ type nào có một hành vi nhất định.

Lưu ý: Trait tương tự như một tính năng thường được gọi là *interface* trong các ngôn ngữ khác, mặc dù có một số điểm khác biệt.

### Định nghĩa một trait

Hành vi của một type bao gồm các method mà chúng ta có thể gọi trên type đó. Các type khác nhau chia sẻ cùng một hành vi nếu chúng ta có thể gọi cùng các method trên tất cả các type đó. Định nghĩa trait là một cách để nhóm các signature của method lại với nhau nhằm định nghĩa một tập hợp các hành vi cần thiết để hoàn thành một mục đích nào đó.

Ví dụ, giả sử chúng ta có nhiều struct chứa các loại và lượng văn bản khác nhau: một struct `NewsArticle` chứa một bản tin được đăng tại một địa điểm cụ thể và một `SocialPost` có thể có tối đa 280 ký tự cùng với metadata cho biết đó là một bài đăng mới, một bài đăng lại (repost), hay một câu trả lời cho một bài đăng khác.

Chúng ta muốn tạo một library crate tổng hợp tin tức (media aggregator) tên là `aggregator`, có thể hiển thị bản tóm tắt của dữ liệu có thể được lưu trong một instance `NewsArticle` hoặc `SocialPost`. Để làm điều này, chúng ta cần một bản tóm tắt từ mỗi type, và chúng ta sẽ yêu cầu bản tóm tắt đó bằng cách gọi method `summarize` trên một instance. Listing 10-12 cho thấy định nghĩa của một trait public `Summary` diễn đạt hành vi này.

Tên file: src/lib.rs

```rust
pub trait Summary {
    fn summarize(&self) -> String;
}
```

[Listing 10-12](#listing-10-12): Một trait `Summary` bao gồm hành vi được cung cấp bởi method `summarize`

Ở đây, chúng ta khai báo một trait bằng từ khóa `trait` rồi đến tên của trait, trong trường hợp này là `Summary`. Chúng ta cũng khai báo trait là `pub` để các crate phụ thuộc vào crate này cũng có thể sử dụng trait này, như chúng ta sẽ thấy trong một vài ví dụ. Bên trong cặp dấu ngoặc nhọn, chúng ta khai báo các signature của method mô tả hành vi của các type implement trait này, trong trường hợp này là `fn summarize(&self) -> String`.

Sau signature của method, thay vì cung cấp implementation bên trong cặp dấu ngoặc nhọn, chúng ta dùng một dấu chấm phẩy. Mỗi type implement trait này phải cung cấp hành vi tùy chỉnh của riêng nó cho thân của method. Compiler sẽ bắt buộc rằng bất kỳ type nào có trait `Summary` đều sẽ có method `summarize` được định nghĩa với chính xác signature này.

Một trait có thể có nhiều method trong thân của nó: các signature của method được liệt kê mỗi cái một dòng, và mỗi dòng kết thúc bằng một dấu chấm phẩy.

### Implement một trait trên một type

Giờ chúng ta đã định nghĩa các signature mong muốn cho các method của trait `Summary`, chúng ta có thể implement nó trên các type trong media aggregator của mình. Listing 10-13 cho thấy một implementation của trait `Summary` trên struct `NewsArticle`, dùng tiêu đề, tác giả và địa điểm để tạo giá trị trả về của `summarize`. Với struct `SocialPost`, chúng ta định nghĩa `summarize` là username theo sau bởi toàn bộ văn bản của bài đăng, giả sử rằng nội dung bài đăng đã được giới hạn trong 280 ký tự.

Tên file: src/lib.rs

```rust
pub struct NewsArticle {
    pub headline: String,
    pub location: String,
    pub author: String,
    pub content: String,
}

impl Summary for NewsArticle {
    fn summarize(&self) -> String {
        format!("{}, by {} ({})", self.headline, self.author, self.location)
    }
}

pub struct SocialPost {
    pub username: String,
    pub content: String,
    pub reply: bool,
    pub repost: bool,
}

impl Summary for SocialPost {
    fn summarize(&self) -> String {
        format!("{}: {}", self.username, self.content)
    }
}
```

[Listing 10-13](#listing-10-13): Implement trait `Summary` trên các type `NewsArticle` và `SocialPost`

Implement một trait trên một type tương tự như implement các method thông thường. Điểm khác biệt là sau `impl`, chúng ta đặt tên trait mà chúng ta muốn implement, rồi dùng từ khóa `for`, sau đó chỉ định tên của type mà chúng ta muốn implement trait cho nó. Bên trong khối `impl`, chúng ta đặt các signature của method mà định nghĩa trait đã định nghĩa. Thay vì thêm dấu chấm phẩy sau mỗi signature, chúng ta dùng cặp dấu ngoặc nhọn và điền vào thân method với hành vi cụ thể mà chúng ta muốn các method của trait có đối với type cụ thể đó.

Giờ thư viện đã implement trait `Summary` trên `NewsArticle` và `SocialPost`, người dùng crate có thể gọi các method của trait trên các instance của `NewsArticle` và `SocialPost` theo cùng cách chúng ta gọi các method thông thường. Điểm khác biệt duy nhất là người dùng phải đưa trait vào scope cũng như các type. Đây là một ví dụ về cách một binary crate có thể sử dụng library crate `aggregator` của chúng ta:

```rust
use aggregator::{SocialPost, Summary};

fn main() {
    let post = SocialPost {
        username: String::from("horse_ebooks"),
        content: String::from(
            "of course, as you probably already know, people",
        ),
        reply: false,
        repost: false,
    };

    println!("1 new post: {}", post.summarize());
}
```

Đoạn code này in ra `1 new post: horse_ebooks: of course, as you probably already know, people`.

Các crate khác phụ thuộc vào crate `aggregator` cũng có thể đưa trait `Summary` vào scope để implement `Summary` trên các type của riêng chúng. Một hạn chế cần lưu ý là chúng ta chỉ có thể implement một trait trên một type nếu trait, hoặc type, hoặc cả hai, là cục bộ (local) đối với crate của chúng ta. Ví dụ, chúng ta có thể implement các trait của thư viện chuẩn như `Display` trên một type tùy chỉnh như `SocialPost` như một phần chức năng của crate `aggregator`, vì type `SocialPost` là cục bộ đối với crate `aggregator` của chúng ta. Chúng ta cũng có thể implement `Summary` trên `Vec<T>` trong crate `aggregator` vì trait `Summary` là cục bộ đối với crate `aggregator` của chúng ta.

Nhưng chúng ta không thể implement các trait bên ngoài trên các type bên ngoài. Ví dụ, chúng ta không thể implement trait `Display` trên `Vec<T>` bên trong crate `aggregator`, vì `Display` và `Vec<T>` đều được định nghĩa trong thư viện chuẩn và không phải là cục bộ đối với crate `aggregator` của chúng ta. Hạn chế này là một phần của một thuộc tính gọi là *coherence* (tính nhất quán), và cụ thể hơn là *orphan rule* (quy tắc mồ côi), được đặt tên như vậy vì type cha không có mặt. Quy tắc này đảm bảo rằng code của người khác không thể làm hỏng code của bạn và ngược lại. Nếu không có quy tắc này, hai crate có thể cùng implement một trait cho cùng một type, và Rust sẽ không biết nên dùng implementation nào.

### Dùng implementation mặc định

Đôi khi sẽ hữu ích nếu có hành vi mặc định cho một số hoặc tất cả các method trong một trait thay vì yêu cầu implementation cho tất cả các method trên mọi type. Sau đó, khi implement trait trên một type cụ thể, chúng ta có thể giữ nguyên hoặc override (ghi đè) hành vi mặc định của từng method.

Trong Listing 10-14, chúng ta chỉ định một string mặc định cho method `summarize` của trait `Summary` thay vì chỉ định nghĩa signature của method, như chúng ta đã làm trong Listing 10-12.

Tên file: src/lib.rs

```rust
pub trait Summary {
    fn summarize(&self) -> String {
        String::from("(Read more...)")
    }
}
```

[Listing 10-14](#listing-10-14): Định nghĩa trait `Summary` với một implementation mặc định cho method `summarize`

Để dùng implementation mặc định nhằm tóm tắt các instance của `NewsArticle`, chúng ta chỉ định một khối `impl` rỗng với `impl Summary for NewsArticle {}`.

Mặc dù chúng ta không còn định nghĩa method `summarize` trực tiếp trên `NewsArticle` nữa, chúng ta đã cung cấp một implementation mặc định và chỉ định rằng `NewsArticle` implement trait `Summary`. Kết quả là, chúng ta vẫn có thể gọi method `summarize` trên một instance của `NewsArticle`, như sau:

```rust
    let article = NewsArticle {
        headline: String::from("Penguins win the Stanley Cup Championship!"),
        location: String::from("Pittsburgh, PA, USA"),
        author: String::from("Iceburgh"),
        content: String::from(
            "The Pittsburgh Penguins once again are the best \
             hockey team in the NHL.",
        ),
    };

    println!("New article available! {}", article.summarize());
```

Đoạn code này in ra `New article available! (Read more...)`.

Việc tạo một implementation mặc định không yêu cầu chúng ta thay đổi bất cứ điều gì trong implementation của `Summary` trên `SocialPost` ở Listing 10-13. Lý do là cú pháp để override một implementation mặc định giống với cú pháp để implement một method của trait không có implementation mặc định.

Các implementation mặc định có thể gọi các method khác trong cùng trait, kể cả khi các method khác đó không có implementation mặc định. Bằng cách này, một trait có thể cung cấp rất nhiều chức năng hữu ích và chỉ yêu cầu bên implement chỉ định một phần nhỏ của nó. Ví dụ, chúng ta có thể định nghĩa trait `Summary` có một method `summarize_author` bắt buộc phải implement, rồi định nghĩa một method `summarize` có implementation mặc định gọi method `summarize_author`:

```rust
pub trait Summary {
    fn summarize_author(&self) -> String;

    fn summarize(&self) -> String {
        format!("(Read more from {}...)", self.summarize_author())
    }
}
```

Để dùng phiên bản này của `Summary`, chúng ta chỉ cần định nghĩa `summarize_author` khi implement trait trên một type:

```rust
impl Summary for SocialPost {
    fn summarize_author(&self) -> String {
        format!("@{}", self.username)
    }
}
```

Sau khi định nghĩa `summarize_author`, chúng ta có thể gọi `summarize` trên các instance của struct `SocialPost`, và implementation mặc định của `summarize` sẽ gọi định nghĩa của `summarize_author` mà chúng ta đã cung cấp. Vì chúng ta đã implement `summarize_author`, trait `Summary` đã cho chúng ta hành vi của method `summarize` mà không yêu cầu chúng ta viết thêm bất kỳ code nào. Nó trông như sau:

```rust
    let post = SocialPost {
        username: String::from("horse_ebooks"),
        content: String::from(
            "of course, as you probably already know, people",
        ),
        reply: false,
        repost: false,
    };

    println!("1 new post: {}", post.summarize());
```

Đoạn code này in ra `1 new post: (Read more from @horse_ebooks...)`.

Lưu ý rằng không thể gọi implementation mặc định từ một implementation override của chính method đó.

### Dùng trait làm tham số

Giờ bạn đã biết cách định nghĩa và implement trait, chúng ta có thể khám phá cách dùng trait để định nghĩa các hàm chấp nhận nhiều type khác nhau. Chúng ta sẽ dùng trait `Summary` mà chúng ta đã implement trên các type `NewsArticle` và `SocialPost` trong Listing 10-13 để định nghĩa một hàm `notify` gọi method `summarize` trên tham số `item` của nó, tham số này có một type nào đó implement trait `Summary`. Để làm điều này, chúng ta dùng cú pháp `impl Trait`, như sau:

```rust
pub fn notify(item: &impl Summary) {
    println!("Breaking news! {}", item.summarize());
}
```

Thay vì một type cụ thể cho tham số `item`, chúng ta chỉ định từ khóa `impl` và tên trait. Tham số này chấp nhận bất kỳ type nào implement trait được chỉ định. Trong thân của `notify`, chúng ta có thể gọi bất kỳ method nào trên `item` đến từ trait `Summary`, chẳng hạn như `summarize`. Chúng ta có thể gọi `notify` và truyền vào bất kỳ instance nào của `NewsArticle` hoặc `SocialPost`. Code gọi hàm với bất kỳ type nào khác, chẳng hạn như `String` hoặc `i32`, sẽ không compile được, vì những type đó không implement `Summary`.

#### Cú pháp trait bound

Cú pháp `impl Trait` hoạt động tốt cho các trường hợp đơn giản nhưng thực ra là syntax sugar (cú pháp rút gọn) cho một dạng dài hơn được gọi là *trait bound*; nó trông như sau:

```rust
pub fn notify<T: Summary>(item: &T) {
    println!("Breaking news! {}", item.summarize());
}
```

Dạng dài hơn này tương đương với ví dụ trong phần trước nhưng dài dòng hơn. Chúng ta đặt trait bound cùng với khai báo tham số kiểu generic, sau một dấu hai chấm và bên trong cặp dấu ngoặc nhọn `<>`.

Cú pháp `impl Trait` tiện lợi và giúp code ngắn gọn hơn trong các trường hợp đơn giản, trong khi cú pháp trait bound đầy đủ có thể diễn đạt độ phức tạp cao hơn trong các trường hợp khác. Ví dụ, chúng ta có thể có hai tham số implement `Summary`. Làm điều đó bằng cú pháp `impl Trait` trông như sau:

```rust
pub fn notify(item1: &impl Summary, item2: &impl Summary) {
```

Dùng `impl Trait` là phù hợp nếu chúng ta muốn hàm này cho phép `item1` và `item2` có các type khác nhau (miễn là cả hai type đều implement `Summary`). Tuy nhiên, nếu chúng ta muốn buộc cả hai tham số có cùng một type, chúng ta phải dùng trait bound, như sau:

```rust
pub fn notify<T: Summary>(item1: &T, item2: &T) {
```

Type generic `T` được chỉ định làm type của các tham số `item1` và `item2` ràng buộc hàm sao cho type cụ thể của giá trị được truyền làm đối số cho `item1` và `item2` phải giống nhau.

#### Nhiều trait bound với cú pháp `+`

Chúng ta cũng có thể chỉ định nhiều hơn một trait bound. Giả sử chúng ta muốn `notify` dùng định dạng hiển thị (display formatting) cũng như `summarize` trên `item`: chúng ta chỉ định trong định nghĩa `notify` rằng `item` phải implement cả `Display` và `Summary`. Chúng ta có thể làm vậy bằng cú pháp `+`:

```rust
pub fn notify(item: &(impl Summary + Display)) {
```

Cú pháp `+` cũng hợp lệ với trait bound trên các type generic:

```rust
pub fn notify<T: Summary + Display>(item: &T) {
```

Với hai trait bound được chỉ định, thân của `notify` có thể gọi `summarize` và dùng `{}` để định dạng `item`.

#### Trait bound rõ ràng hơn với mệnh đề `where`

Dùng quá nhiều trait bound cũng có những nhược điểm. Mỗi generic có các trait bound riêng của nó, vì vậy các hàm có nhiều tham số kiểu generic có thể chứa rất nhiều thông tin trait bound giữa tên hàm và danh sách tham số, khiến signature của hàm khó đọc. Vì lý do này, Rust có cú pháp thay thế để chỉ định trait bound bên trong một mệnh đề `where` sau signature của hàm. Vì vậy, thay vì viết như sau:

```rust
fn some_function<T: Display + Clone, U: Clone + Debug>(t: &T, u: &U) -> i32 {
```

chúng ta có thể dùng một mệnh đề `where`, như sau:

```rust
fn some_function<T, U>(t: &T, u: &U) -> i32
where
    T: Display + Clone,
    U: Clone + Debug,
{
```

Signature của hàm này bớt rối mắt hơn: tên hàm, danh sách tham số và kiểu trả về nằm gần nhau, tương tự như một hàm không có nhiều trait bound.

### Trả về các type implement trait

Chúng ta cũng có thể dùng cú pháp `impl Trait` ở vị trí trả về để trả về một giá trị có type nào đó implement một trait, như ở đây:

```rust
fn returns_summarizable() -> impl Summary {
    SocialPost {
        username: String::from("horse_ebooks"),
        content: String::from(
            "of course, as you probably already know, people",
        ),
        reply: false,
        repost: false,
    }
}
```

Bằng cách dùng `impl Summary` cho kiểu trả về, chúng ta chỉ định rằng hàm `returns_summarizable` trả về một type nào đó implement trait `Summary` mà không cần nêu tên type cụ thể. Trong trường hợp này, `returns_summarizable` trả về một `SocialPost`, nhưng code gọi hàm này không cần biết điều đó.

Khả năng chỉ định kiểu trả về chỉ bằng trait mà nó implement đặc biệt hữu ích trong ngữ cảnh của closure và iterator, những thứ chúng ta sẽ đề cập trong Chương 13. Closure và iterator tạo ra các type mà chỉ compiler biết, hoặc các type rất dài để viết ra. Cú pháp `impl Trait` cho phép bạn chỉ định ngắn gọn rằng một hàm trả về một type nào đó implement trait `Iterator` mà không cần viết ra một type rất dài.

Tuy nhiên, bạn chỉ có thể dùng `impl Trait` nếu bạn trả về một type duy nhất. Ví dụ, đoạn code sau trả về hoặc một `NewsArticle` hoặc một `SocialPost` với kiểu trả về được chỉ định là `impl Summary` sẽ không hoạt động:

```rust
fn returns_summarizable(switch: bool) -> impl Summary {
    if switch {
        NewsArticle {
            headline: String::from(
                "Penguins win the Stanley Cup Championship!",
            ),
            location: String::from("Pittsburgh, PA, USA"),
            author: String::from("Iceburgh"),
            content: String::from(
                "The Pittsburgh Penguins once again are the best \
                 hockey team in the NHL.",
            ),
        }
    } else {
        SocialPost {
            username: String::from("horse_ebooks"),
            content: String::from(
                "of course, as you probably already know, people",
            ),
            reply: false,
            repost: false,
        }
    }
}
```

Việc trả về hoặc một `NewsArticle` hoặc một `SocialPost` là không được phép do các hạn chế xung quanh cách cú pháp `impl Trait` được implement trong compiler. Chúng ta sẽ đề cập cách viết một hàm có hành vi này trong phần [“Dùng trait object để trừu tượng hóa hành vi chung”](ch18-02-trait-objects.md#using-trait-objects-to-abstract-over-shared-behavior) của Chương 18.

### Dùng trait bound để implement method có điều kiện

Bằng cách dùng trait bound với một khối `impl` sử dụng tham số kiểu generic, chúng ta có thể implement method một cách có điều kiện cho các type implement các trait được chỉ định. Ví dụ, type `Pair<T>` trong Listing 10-15 luôn implement hàm `new` để trả về một instance mới của `Pair<T>` (hãy nhớ lại từ phần [“Cú pháp method”](ch05-03-method-syntax.md#method-syntax) của Chương 5 rằng `Self` là một type alias cho type của khối `impl`, trong trường hợp này là `Pair<T>`). Nhưng trong khối `impl` tiếp theo, `Pair<T>` chỉ implement method `cmp_display` nếu type bên trong `T` của nó implement trait `PartialOrd` cho phép so sánh *và* trait `Display` cho phép in ra.

Tên file: src/lib.rs

```rust
use std::fmt::Display;

struct Pair<T> {
    x: T,
    y: T,
}

impl<T> Pair<T> {
    fn new(x: T, y: T) -> Self {
        Self { x, y }
    }
}

impl<T: Display + PartialOrd> Pair<T> {
    fn cmp_display(&self) {
        if self.x >= self.y {
            println!("The largest member is x = {}", self.x);
        } else {
            println!("The largest member is y = {}", self.y);
        }
    }
}
```

[Listing 10-15](#listing-10-15): Implement method có điều kiện trên một type generic tùy thuộc vào trait bound

Chúng ta cũng có thể implement một trait có điều kiện cho bất kỳ type nào implement một trait khác. Các implementation của một trait trên bất kỳ type nào thỏa mãn trait bound được gọi là *blanket implementation* (implementation phủ rộng) và được sử dụng rộng rãi trong thư viện chuẩn của Rust. Ví dụ, thư viện chuẩn implement trait `ToString` trên bất kỳ type nào implement trait `Display`. Khối `impl` trong thư viện chuẩn trông tương tự như đoạn code sau:

```rust
impl<T: Display> ToString for T {
    // --snip--
}
```

Vì thư viện chuẩn có blanket implementation này, chúng ta có thể gọi method `to_string` được định nghĩa bởi trait `ToString` trên bất kỳ type nào implement trait `Display`. Ví dụ, chúng ta có thể biến các số nguyên thành giá trị `String` tương ứng như sau, vì các số nguyên implement `Display`:

```rust
let s = 3.to_string();
```

Các blanket implementation xuất hiện trong tài liệu của trait ở phần “Implementors”.

Trait và trait bound cho phép chúng ta viết code sử dụng tham số kiểu generic để giảm trùng lặp, đồng thời chỉ định cho compiler biết rằng chúng ta muốn type generic có hành vi cụ thể. Sau đó compiler có thể dùng thông tin trait bound để kiểm tra rằng tất cả các type cụ thể được dùng với code của chúng ta đều cung cấp đúng hành vi. Trong các ngôn ngữ kiểu động (dynamically typed), chúng ta sẽ gặp lỗi tại runtime nếu gọi một method trên một type không định nghĩa method đó. Nhưng Rust chuyển các lỗi này sang compile time để chúng ta bị buộc phải sửa các vấn đề trước khi code của chúng ta thậm chí có thể chạy. Ngoài ra, chúng ta không phải viết code kiểm tra hành vi tại runtime, vì chúng ta đã kiểm tra tại compile time. Làm như vậy giúp cải thiện hiệu năng mà không phải từ bỏ tính linh hoạt của generics.
