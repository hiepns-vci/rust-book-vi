<!-- source: https://doc.rust-lang.org/stable/book/ch17-05-traits-for-async.html -->

## Xem kỹ hơn các trait dành cho async

Xuyên suốt chương này, chúng ta đã dùng các trait `Future`, `Stream` và `StreamExt`
theo nhiều cách khác nhau. Tuy vậy, cho đến giờ chúng ta vẫn tránh đi quá sâu vào
chi tiết cách chúng hoạt động hay cách chúng ăn khớp với nhau, và điều đó hầu như
không sao cả đối với công việc Rust hằng ngày của bạn. Dù vậy, đôi khi bạn sẽ gặp
những tình huống cần hiểu thêm một vài chi tiết về các trait này, cùng với type `Pin`
và trait `Unpin`. Trong phần này, chúng ta sẽ đào sâu vừa đủ để giúp bạn trong những
tình huống đó, còn phần tìm hiểu *thật sự* chuyên sâu thì để dành cho các tài liệu khác.

### Trait `Future`

Hãy bắt đầu bằng việc xem kỹ hơn cách trait `Future` hoạt động. Đây là cách
Rust định nghĩa nó:

```rust
use std::pin::Pin;
use std::task::{Context, Poll};

pub trait Future {
    type Output;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>;
}
```

Định nghĩa trait đó chứa khá nhiều type mới và cả một số cú pháp mà chúng ta
chưa từng thấy, nên hãy cùng đi qua từng phần của định nghĩa.

Thứ nhất, associated type `Output` của `Future` cho biết future sẽ cho ra giá trị gì
khi hoàn tất. Điều này tương tự associated type `Item` của trait `Iterator`.
Thứ hai, `Future` có method `poll`, nhận một reference `Pin` đặc biệt cho tham số
`self` và một mutable reference tới type `Context`, rồi trả về một
`Poll<Self::Output>`. Chúng ta sẽ nói thêm về `Pin` và `Context` ngay sau đây.
Bây giờ, hãy tập trung vào thứ mà method trả về, type `Poll`:

```rust
pub enum Poll<T> {
    Ready(T),
    Pending,
}
```

Type `Poll` này giống với `Option`. Nó có một variant mang giá trị, `Ready(T)`,
và một variant không mang giá trị, `Pending`. Tuy nhiên, `Poll` mang ý nghĩa khá
khác so với `Option`! Variant `Pending` cho biết future vẫn còn việc phải làm,
nên bên gọi sẽ cần kiểm tra lại sau. Variant `Ready` cho biết `Future` đã hoàn
thành công việc của nó và giá trị `T` đã sẵn sàng.

Lưu ý: Hiếm khi bạn cần gọi `poll` trực tiếp, nhưng nếu cần, hãy nhớ rằng với
hầu hết các future, bên gọi không nên gọi `poll` thêm lần nữa sau khi future đã
trả về `Ready`. Nhiều future sẽ panic nếu bị poll lại sau khi đã sẵn sàng. Những
future an toàn khi poll lại sẽ nói rõ điều đó trong tài liệu của chúng. Điều này
tương tự cách `Iterator::next` hoạt động.

Khi bạn thấy code dùng `await`, ở bên dưới Rust biên dịch nó thành code gọi `poll`.
Nếu bạn xem lại Listing 17-4, nơi chúng ta in ra tiêu đề trang của một URL duy nhất
sau khi nó hoàn tất, Rust sẽ biên dịch nó thành thứ gì đó đại loại (dù không hoàn
toàn chính xác) như sau:

```rust
match page_title(url).poll() {
    Ready(page_title) => match page_title {
        Some(title) => println!("The title for {url} was {title}"),
        None => println!("{url} had no title"),
    }
    Pending => {
        // But what goes here?
    }
}
```

Chúng ta nên làm gì khi future vẫn còn `Pending`? Chúng ta cần một cách nào đó để
thử lại, thử lại, và thử lại nữa, cho đến khi future cuối cùng sẵn sàng. Nói cách
khác, chúng ta cần một vòng lặp:

```rust
let mut page_title_fut = page_title(url);
loop {
    match page_title_fut.poll() {
        Ready(value) => match page_title {
            Some(title) => println!("The title for {url} was {title}"),
            None => println!("{url} had no title"),
        }
        Pending => {
            // continue
        }
    }
}
```

Tuy nhiên, nếu Rust biên dịch nó thành chính xác code như vậy, mọi `await` đều sẽ
là blocking—hoàn toàn ngược lại với điều chúng ta muốn! Thay vào đó, Rust bảo đảm
rằng vòng lặp có thể trao quyền điều khiển cho một thứ có khả năng tạm dừng công
việc trên future này để làm việc với các future khác, rồi kiểm tra lại future này
sau. Như chúng ta đã thấy, thứ đó chính là một async runtime, và công việc lập lịch
và điều phối này là một trong những nhiệm vụ chính của nó.

Trong phần [“Gửi dữ liệu giữa hai task bằng message
passing”](ch17-02-concurrency-with-async.md#sending-data-between-two-tasks-using-message-passing), chúng ta đã mô tả việc chờ
`rx.recv`. Lời gọi `recv` trả về một future, và việc await future đó sẽ poll nó.
Chúng ta đã lưu ý rằng runtime sẽ tạm dừng future cho đến khi nó sẵn sàng với
`Some(message)` hoặc `None` khi channel đóng lại. Với hiểu biết sâu hơn về trait
`Future`, và cụ thể là `Future::poll`, giờ chúng ta có thể thấy điều đó hoạt động
như thế nào. Runtime biết future chưa sẵn sàng khi nó trả về `Poll::Pending`.
Ngược lại, runtime biết future *đã* sẵn sàng và tiến hành tiếp khi `poll` trả về
`Poll::Ready(Some(message))` hoặc `Poll::Ready(None)`.

Chi tiết chính xác về cách runtime làm điều đó nằm ngoài phạm vi cuốn sách này,
nhưng điều cốt lõi là nhìn thấy cơ chế cơ bản của future: runtime *poll* từng
future mà nó chịu trách nhiệm, và đưa future trở lại trạng thái ngủ khi nó chưa
sẵn sàng.

### Type `Pin` và trait `Unpin`

Quay lại Listing 17-13, chúng ta đã dùng macro `trpl::join!` để await ba future.
Tuy nhiên, việc có một collection như vector chứa một số lượng future mà chỉ biết
được lúc runtime là chuyện rất phổ biến. Hãy đổi Listing 17-13 thành code trong
Listing 17-23, đặt ba future vào một vector và gọi hàm `trpl::join_all` thay vào
đó; code này hiện vẫn chưa compile được.

Tên file: src/main.rs

```rust
        let tx_fut = async move {
            // --snip--
        };

        let futures: Vec<Box<dyn Future<Output = ()>>> =
            vec![Box::new(tx1_fut), Box::new(rx_fut), Box::new(tx_fut)];

        trpl::join_all(futures).await;
```

[Listing 17-23](#listing-17-23): Await các future nằm trong một collection

Chúng ta đặt mỗi future vào trong một `Box` để biến chúng thành *trait object*,
giống như đã làm trong phần “Trả về lỗi từ `run`” ở Chương 12. (Chúng ta sẽ
trình bày chi tiết về trait object ở Chương 18.) Dùng trait object cho phép chúng
ta coi mỗi future ẩn danh được tạo ra bởi các type này là cùng một type, vì tất
cả chúng đều implement trait `Future`.

Điều này có thể gây ngạc nhiên. Suy cho cùng, không async block nào trả về gì cả,
nên mỗi block đều tạo ra một `Future<Output = ()>`. Tuy nhiên, hãy nhớ rằng
`Future` là một trait, và compiler tạo ra một enum riêng biệt cho từng async block,
ngay cả khi chúng có output type giống hệt nhau. Cũng như bạn không thể đặt hai
struct viết tay khác nhau vào cùng một `Vec`, bạn không thể trộn lẫn các enum do
compiler sinh ra.

Sau đó chúng ta truyền collection các future vào hàm `trpl::join_all` và await kết
quả. Tuy nhiên, code này không compile được; đây là phần liên quan của các thông
báo lỗi.

```text
error[E0277]: `dyn Future<Output = ()>` cannot be unpinned
  --> src/main.rs:48:33
   |
48 |         trpl::join_all(futures).await;
   |                                 ^^^^^ the trait `Unpin` is not implemented for `dyn Future<Output = ()>`
   |
   = note: consider using the `pin!` macro
           consider using `Box::pin` if you need to access the pinned value outside of the current scope
   = note: required for `Box<dyn Future<Output = ()>>` to implement `Future`
note: required by a bound in `futures_util::future::join_all::JoinAll`
  --> file:///home/.cargo/registry/src/index.crates.io-1949cf8c6b5b557f/futures-util-0.3.30/src/future/join_all.rs:29:8
   |
27 | pub struct JoinAll<F>
   |            ------- required by a bound in this struct
28 | where
29 |     F: Future,
   |        ^^^^^^ required by this bound in `JoinAll`
```

Phần note trong thông báo lỗi này cho chúng ta biết rằng nên dùng macro `pin!` để
*pin* các giá trị, nghĩa là đặt chúng vào bên trong type `Pin`, thứ bảo đảm rằng
các giá trị sẽ không bị di chuyển trong bộ nhớ. Thông báo lỗi nói rằng cần pin vì
`dyn Future<Output = ()>` cần implement trait `Unpin` mà hiện tại nó lại không có.

Hàm `trpl::join_all` trả về một struct tên là `JoinAll`. Struct đó là generic theo
một type `F`, vốn bị ràng buộc phải implement trait `Future`. Việc await trực tiếp
một future bằng `await` sẽ ngầm pin future đó. Đó là lý do chúng ta không cần dùng
`pin!` ở mọi nơi mình muốn await future.

Tuy nhiên, ở đây chúng ta không await trực tiếp một future. Thay vào đó, chúng ta
tạo ra một future mới, JoinAll, bằng cách truyền một collection các future vào hàm
`join_all`. Signature của `join_all` yêu cầu type của các phần tử trong collection
đều phải implement trait `Future`, và `Box<T>` chỉ implement `Future` khi `T` mà nó
bọc là một future implement trait `Unpin`.

Có quá nhiều thứ để tiếp thu! Để thật sự hiểu nó, hãy đi sâu thêm một chút vào
cách trait `Future` thực sự hoạt động, đặc biệt là xung quanh việc pin. Hãy xem lại
định nghĩa của trait `Future`:

```rust
use std::pin::Pin;
use std::task::{Context, Poll};

pub trait Future {
    type Output;

    // Required method
    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>;
}
```

Tham số `cx` và type `Context` của nó là chìa khóa giúp runtime thực sự biết khi
nào cần kiểm tra một future nhất định mà vẫn giữ được tính lazy. Một lần nữa, chi
tiết về cách điều đó hoạt động nằm ngoài phạm vi chương này, và nhìn chung bạn chỉ
cần nghĩ tới nó khi viết một implementation `Future` tùy chỉnh. Thay vào đó, chúng
ta sẽ tập trung vào type của `self`, vì đây là lần đầu tiên chúng ta thấy một method
mà `self` có type annotation. Type annotation cho `self` hoạt động giống như type
annotation cho các tham số hàm khác nhưng có hai điểm khác biệt chính:

- Nó cho Rust biết `self` phải có type gì thì method mới được gọi.
- Nó không thể là một type bất kỳ. Nó bị giới hạn ở type mà method được implement
  trên đó, một reference hoặc smart pointer tới type đó, hoặc một `Pin` bọc một
  reference tới type đó.

Chúng ta sẽ thấy thêm về cú pháp này ở [Chương 18](ch18-00-oop.md). Hiện tại,
chỉ cần biết rằng nếu muốn poll một future để kiểm tra xem nó đang `Pending` hay
`Ready(Output)`, chúng ta cần một mutable reference tới type đó được bọc trong `Pin`.

`Pin` là một wrapper cho các type giống con trỏ như `&`, `&mut`, `Box` và `Rc`.
(Về mặt kỹ thuật, `Pin` làm việc với các type implement trait `Deref` hoặc
`DerefMut`, nhưng điều này thực chất tương đương với việc chỉ làm việc với reference
và smart pointer.) Bản thân `Pin` không phải là một con trỏ và không có hành vi
riêng nào như `Rc` và `Arc` có với việc đếm reference; nó thuần túy là một công cụ
mà compiler có thể dùng để áp đặt các ràng buộc lên việc sử dụng con trỏ.

Việc nhớ lại rằng `await` được implement dựa trên các lời gọi `poll` bắt đầu giải
thích được thông báo lỗi mà chúng ta đã thấy trước đó, nhưng lỗi đó lại nói về
`Unpin`, chứ không phải `Pin`. Vậy chính xác thì `Pin` liên quan thế nào đến `Unpin`,
và tại sao `Future` cần `self` nằm trong một type `Pin` để gọi `poll`?

Hãy nhớ lại từ phần trước của chương này rằng một chuỗi các điểm await trong một
future được biên dịch thành một state machine, và compiler bảo đảm state machine đó
tuân theo mọi quy tắc an toàn thông thường của Rust, bao gồm borrowing và ownership.
Để làm được điều đó, Rust xem xét dữ liệu nào cần thiết giữa một điểm await và điểm
await kế tiếp hoặc phần cuối của async block. Sau đó nó tạo ra một variant tương ứng
trong state machine đã biên dịch. Mỗi variant có được quyền truy cập cần thiết tới
dữ liệu sẽ được dùng trong đoạn source code đó, bằng cách lấy ownership của dữ liệu
hoặc bằng cách lấy một mutable hay immutable reference tới nó.

Đến đây thì mọi thứ vẫn ổn: nếu chúng ta làm sai bất cứ điều gì về ownership hay
reference trong một async block nhất định, borrow checker sẽ báo cho chúng ta biết.
Khi chúng ta muốn di chuyển future tương ứng với block đó—chẳng hạn như move nó vào
một `Vec` để truyền cho `join_all`—mọi thứ trở nên phức tạp hơn.

Khi chúng ta move một future—dù bằng cách đẩy nó vào một cấu trúc dữ liệu để dùng
như một iterator với `join_all` hay bằng cách trả nó về từ một hàm—điều đó thực ra
có nghĩa là move state machine mà Rust tạo ra cho chúng ta. Và không giống hầu hết
các type khác trong Rust, các future mà Rust tạo ra cho async block có thể chứa
reference tới chính chúng trong các field của bất kỳ variant nào, như được minh họa
một cách đơn giản trong Hình 17-4.

![Một bảng một cột, ba hàng biểu diễn một future, fut1, có các giá trị dữ liệu 0 và 1 ở hai hàng đầu và một mũi tên trỏ từ hàng thứ ba ngược về hàng thứ hai, biểu diễn một reference nội bộ bên trong future.](https://doc.rust-lang.org/stable/book/img/trpl17-04.svg)

Hình 17-4: Một kiểu dữ liệu tự tham chiếu (self-referential)

Tuy nhiên, theo mặc định, bất kỳ đối tượng nào có reference tới chính nó đều không
an toàn để move, vì reference luôn trỏ tới địa chỉ bộ nhớ thực tế của thứ mà chúng
tham chiếu (xem Hình 17-5). Nếu bạn move chính cấu trúc dữ liệu đó, các reference
nội bộ sẽ vẫn trỏ tới vị trí cũ. Tuy nhiên, vị trí bộ nhớ đó giờ đã không còn hợp
lệ. Một mặt, giá trị của nó sẽ không được cập nhật khi bạn thay đổi cấu trúc dữ
liệu. Mặt khác—và quan trọng hơn—máy tính giờ được tự do tái sử dụng vùng bộ nhớ đó
cho mục đích khác! Về sau bạn có thể sẽ đọc phải dữ liệu hoàn toàn không liên quan.

![Hai bảng, mô tả hai future, fut1 và fut2, mỗi bảng có một cột và ba hàng, biểu diễn kết quả của việc move một future từ fut1 sang fut2. Bảng thứ nhất, fut1, bị tô xám, với một dấu chấm hỏi ở mỗi ô, biểu diễn bộ nhớ không xác định. Bảng thứ hai, fut2, có 0 và 1 ở hàng thứ nhất và thứ hai và một mũi tên trỏ từ hàng thứ ba của nó ngược về hàng thứ hai của fut1, biểu diễn một con trỏ đang tham chiếu tới vị trí bộ nhớ cũ của future trước khi nó bị move.](https://doc.rust-lang.org/stable/book/img/trpl17-05.svg)

Hình 17-5: Kết quả không an toàn của việc move một kiểu dữ liệu tự tham chiếu

Về lý thuyết, compiler Rust có thể cố gắng cập nhật mọi reference tới một đối tượng
mỗi khi nó bị move, nhưng điều đó có thể gây thêm nhiều chi phí hiệu năng, đặc biệt
là khi cả một mạng lưới reference cần được cập nhật. Nếu thay vào đó chúng ta có
thể bảo đảm rằng cấu trúc dữ liệu đang xét *không di chuyển trong bộ nhớ*, chúng ta
sẽ không phải cập nhật bất kỳ reference nào. Đây chính xác là việc mà borrow checker
của Rust được sinh ra để làm: trong code safe, nó ngăn bạn move bất kỳ phần tử nào
đang có reference còn hoạt động trỏ tới nó.

`Pin` xây dựng dựa trên điều đó để cho chúng ta chính xác sự bảo đảm mà mình cần.
Khi chúng ta *pin* một giá trị bằng cách bọc một con trỏ tới giá trị đó trong `Pin`,
giá trị đó không thể di chuyển được nữa. Do đó, nếu bạn có `Pin<Box<SomeType>>`,
thực ra bạn đang pin giá trị `SomeType`, *không phải* con trỏ `Box`. Hình 17-6 minh
họa quá trình này.

![Ba hộp đặt cạnh nhau. Hộp thứ nhất có nhãn “Pin”, hộp thứ hai “b1”, và hộp thứ ba “pinned”. Bên trong “pinned” là một bảng có nhãn “fut”, với một cột duy nhất; nó biểu diễn một future với các ô cho từng phần của cấu trúc dữ liệu. Ô đầu tiên có giá trị “0”, ô thứ hai có một mũi tên đi ra và trỏ tới ô thứ tư, cũng là ô cuối cùng, chứa giá trị “1”, còn ô thứ ba có các đường nét đứt và dấu ba chấm để chỉ ra rằng có thể có các phần khác của cấu trúc dữ liệu. Tổng thể, bảng “fut” biểu diễn một future tự tham chiếu. Một mũi tên rời khỏi hộp có nhãn “Pin”, đi qua hộp có nhãn “b1” và kết thúc bên trong hộp “pinned” tại bảng “fut”.](https://doc.rust-lang.org/stable/book/img/trpl17-06.svg)

Hình 17-6: Pin một `Box` trỏ tới một kiểu future tự tham chiếu

Thực tế, con trỏ `Box` vẫn có thể di chuyển tự do. Hãy nhớ: điều chúng ta quan tâm
là bảo đảm dữ liệu cuối cùng được tham chiếu sẽ nằm yên tại chỗ. Nếu một con trỏ di
chuyển, *nhưng dữ liệu mà nó trỏ tới* vẫn ở nguyên vị trí, như trong Hình 17-7, thì
không có vấn đề tiềm ẩn nào. (Như một bài tập độc lập, hãy xem tài liệu của các type
này cũng như module `std::pin` và thử tìm cách bạn sẽ làm điều này với một `Pin` bọc
một `Box`.) Điều mấu chốt là bản thân type tự tham chiếu không thể di chuyển, vì nó
vẫn đang bị pin.

![Bốn hộp được bố trí thành ba cột tương đối, giống hệt sơ đồ trước nhưng có thay đổi ở cột thứ hai. Giờ có hai hộp ở cột thứ hai, có nhãn “b1” và “b2”, “b1” bị tô xám, và mũi tên từ “Pin” đi qua “b2” thay vì “b1”, cho thấy con trỏ đã di chuyển từ “b1” sang “b2”, nhưng dữ liệu trong “pinned” thì không di chuyển.](https://doc.rust-lang.org/stable/book/img/trpl17-07.svg)

Hình 17-7: Move một `Box` trỏ tới một kiểu future tự tham chiếu

Tuy nhiên, hầu hết các type đều hoàn toàn an toàn khi di chuyển, ngay cả khi chúng
tình cờ nằm sau một con trỏ `Pin`. Chúng ta chỉ cần nghĩ tới việc pin khi các phần
tử có reference nội bộ. Các giá trị nguyên thủy như số và Boolean là an toàn vì hiển
nhiên chúng không có reference nội bộ nào. Hầu hết các type mà bạn thường làm việc
cùng trong Rust cũng vậy. Ví dụ, bạn có thể move một `Vec` mà không cần lo lắng. Với
những gì đã thấy cho đến giờ, nếu bạn có một `Pin<Vec<String>>`, bạn sẽ phải làm mọi
thứ thông qua các API an toàn nhưng hạn chế mà `Pin` cung cấp, mặc dù một
`Vec<String>` luôn an toàn để move nếu không có reference nào khác trỏ tới nó. Chúng
ta cần một cách để nói với compiler rằng việc di chuyển các phần tử trong những
trường hợp như thế này là ổn—và đó là lúc `Unpin` phát huy tác dụng.

`Unpin` là một marker trait, tương tự các trait `Send` và `Sync` mà chúng ta đã thấy
ở Chương 16, và do đó không có chức năng riêng nào. Marker trait tồn tại chỉ để nói
với compiler rằng việc dùng type implement một trait nhất định trong một ngữ cảnh cụ
thể là an toàn. `Unpin` báo cho compiler biết rằng một type nhất định *không* cần
duy trì bất kỳ bảo đảm nào về việc giá trị đang xét có thể được move một cách an
toàn hay không.

Cũng như với `Send` và `Sync`, compiler tự động implement `Unpin` cho mọi type mà nó
có thể chứng minh là an toàn. Một trường hợp đặc biệt, cũng tương tự `Send` và
`Sync`, là khi `Unpin` *không* được implement cho một type. Ký hiệu cho điều này là
`impl !Unpin for SomeType`, trong đó `SomeType` là tên của một type *thực sự* cần
duy trì những bảo đảm đó để an toàn mỗi khi một con trỏ tới type đó được dùng trong
một `Pin`.

Nói cách khác, có hai điều cần ghi nhớ về mối quan hệ giữa `Pin` và `Unpin`. Thứ
nhất, `Unpin` là trường hợp “bình thường”, còn `!Unpin` là trường hợp đặc biệt. Thứ
hai, việc một type implement `Unpin` hay `!Unpin` *chỉ* quan trọng khi bạn đang dùng
một con trỏ đã pin tới type đó, chẳng hạn `Pin<&mut SomeType>`.

Để cụ thể hơn, hãy nghĩ về một `String`: nó có độ dài và các ký tự Unicode tạo nên
nó. Chúng ta có thể bọc một `String` trong `Pin`, như trong Hình 17-8. Tuy nhiên,
`String` tự động implement `Unpin`, cũng như hầu hết các type khác trong Rust.

![Một hộp có nhãn “Pin” ở bên trái với một mũi tên đi từ nó tới một hộp có nhãn “String” ở bên phải. Hộp “String” chứa dữ liệu 5usize, biểu diễn độ dài của chuỗi, và các chữ cái “h”, “e”, “l”, “l” và “o” biểu diễn các ký tự của chuỗi “hello” được lưu trong instance String này. Một hình chữ nhật nét chấm bao quanh hộp “String” và nhãn của nó, nhưng không bao quanh hộp “Pin”.](https://doc.rust-lang.org/stable/book/img/trpl17-08.svg)

Hình 17-8: Pin một `String`; đường nét chấm cho thấy `String` implement trait `Unpin` và do đó không bị pin

Kết quả là chúng ta có thể làm những việc vốn sẽ bất hợp lệ nếu `String` implement
`!Unpin`, chẳng hạn như thay thế một chuỗi bằng một chuỗi khác tại đúng cùng vị trí
trong bộ nhớ như trong Hình 17-9. Điều này không vi phạm hợp đồng của `Pin`, vì
`String` không có reference nội bộ nào khiến việc di chuyển nó trở nên không an toàn.
Đó chính xác là lý do nó implement `Unpin` thay vì `!Unpin`.

![Cùng dữ liệu chuỗi “hello” từ ví dụ trước, giờ có nhãn “s1” và bị tô xám. Hộp “Pin” từ ví dụ trước giờ trỏ tới một instance String khác, có nhãn “s2”, hợp lệ, có độ dài 7usize, và chứa các ký tự của chuỗi “goodbye”. s2 được bao quanh bởi một hình chữ nhật nét chấm vì nó cũng implement trait Unpin.](https://doc.rust-lang.org/stable/book/img/trpl17-09.svg)

Hình 17-9: Thay thế `String` bằng một `String` hoàn toàn khác trong bộ nhớ

Giờ chúng ta đã biết đủ để hiểu các lỗi được báo cho lời gọi `join_all` trong
Listing 17-23. Ban đầu chúng ta đã cố move các future được tạo bởi async block vào
một `Vec<Box<dyn Future<Output = ()>>>`, nhưng như đã thấy, những future đó có thể
có reference nội bộ, nên chúng không tự động implement `Unpin`. Một khi pin chúng,
chúng ta có thể truyền type `Pin` thu được vào `Vec`, với sự tự tin rằng dữ liệu bên
dưới trong các future sẽ *không* bị move. Listing 17-24 cho thấy cách sửa code bằng
cách gọi macro `pin!` tại nơi mỗi future trong ba future được định nghĩa và điều
chỉnh type của trait object.

```rust
use std::pin::{Pin, pin};

// --snip--

        let tx1_fut = pin!(async move {
            // --snip--
        });

        let rx_fut = pin!(async {
            // --snip--
        });

        let tx_fut = pin!(async move {
            // --snip--
        });

        let futures: Vec<Pin<&mut dyn Future<Output = ()>>> =
            vec![tx1_fut, rx_fut, tx_fut];
```

[Listing 17-24](#listing-17-24): Pin các future để có thể move chúng vào vector

Ví dụ này giờ đã compile và chạy được, và chúng ta có thể thêm hoặc bớt future khỏi
vector lúc runtime rồi join tất cả chúng.

`Pin` và `Unpin` chủ yếu quan trọng khi xây dựng các thư viện cấp thấp hơn, hoặc khi
bạn tự xây dựng một runtime, chứ không phải cho code Rust hằng ngày. Tuy vậy, khi bạn
thấy các trait này trong thông báo lỗi, giờ bạn sẽ có ý tưởng tốt hơn về cách sửa
code của mình!

Lưu ý: Sự kết hợp giữa `Pin` và `Unpin` này giúp có thể implement một cách an toàn
cả một lớp các type phức tạp trong Rust, vốn sẽ rất khó khăn nếu không có nó vì chúng
tự tham chiếu. Các type cần `Pin` hiện nay xuất hiện phổ biến nhất trong async Rust,
nhưng thỉnh thoảng bạn cũng có thể thấy chúng trong các ngữ cảnh khác.

Chi tiết về cách `Pin` và `Unpin` hoạt động, cũng như các quy tắc chúng phải tuân
thủ, được trình bày rất kỹ trong tài liệu API của `std::pin`, nên nếu bạn muốn tìm
hiểu thêm, đó là nơi tuyệt vời để bắt đầu.

Nếu bạn muốn hiểu cách mọi thứ hoạt động bên dưới ở mức chi tiết hơn nữa, hãy xem
Chương [2](https://rust-lang.github.io/async-book/02_execution/01_chapter.html) và
[4](https://rust-lang.github.io/async-book/04_pinning/01_chapter.html) của
[*Asynchronous Programming in Rust*](https://rust-lang.github.io/async-book/).

### Trait `Stream`

Giờ bạn đã nắm vững hơn về các trait `Future`, `Pin` và `Unpin`, chúng ta có thể
chuyển sự chú ý sang trait `Stream`. Như bạn đã học ở phần trước của chương, stream
tương tự như iterator bất đồng bộ. Tuy nhiên, không giống `Iterator` và `Future`,
tại thời điểm viết sách này `Stream` chưa có định nghĩa trong thư viện chuẩn, nhưng
*có* một định nghĩa rất phổ biến từ crate `futures` được dùng khắp hệ sinh thái.

Hãy cùng xem lại định nghĩa của các trait `Iterator` và `Future` trước khi xem một
trait `Stream` có thể kết hợp chúng lại như thế nào. Từ `Iterator`, chúng ta có ý
tưởng về một chuỗi tuần tự: method `next` của nó cung cấp một `Option<Self::Item>`.
Từ `Future`, chúng ta có ý tưởng về việc sẵn sàng theo thời gian: method `poll` của
nó cung cấp một `Poll<Self::Output>`. Để biểu diễn một chuỗi các phần tử trở nên sẵn
sàng theo thời gian, chúng ta định nghĩa một trait `Stream` kết hợp các đặc điểm đó
lại với nhau:

```rust
use std::pin::Pin;
use std::task::{Context, Poll};

trait Stream {
    type Item;

    fn poll_next(
        self: Pin<&mut Self>,
        cx: &mut Context<'_>
    ) -> Poll<Option<Self::Item>>;
}
```

Trait `Stream` định nghĩa một associated type tên là `Item` cho type của các phần tử
được stream tạo ra. Điều này tương tự `Iterator`, nơi có thể có từ không đến nhiều
phần tử, và khác với `Future`, nơi luôn có một `Output` duy nhất, ngay cả khi đó là
unit type `()`.

`Stream` cũng định nghĩa một method để lấy các phần tử đó. Chúng ta gọi nó là
`poll_next`, để làm rõ rằng nó poll theo cùng cách `Future::poll` làm và tạo ra một
chuỗi phần tử theo cùng cách `Iterator::next` làm. Kiểu trả về của nó kết hợp `Poll`
với `Option`. Type bên ngoài là `Poll`, vì nó cần được kiểm tra xem đã sẵn sàng chưa,
giống như một future. Type bên trong là `Option`, vì nó cần báo hiệu liệu còn message
nào nữa hay không, giống như một iterator.

Một thứ rất giống với định nghĩa này nhiều khả năng sẽ trở thành một phần của thư
viện chuẩn Rust. Trong lúc chờ đợi, nó là một phần trong bộ công cụ của hầu hết các
runtime, nên bạn có thể dựa vào nó, và mọi thứ chúng ta trình bày tiếp theo nhìn
chung đều sẽ áp dụng được!

Tuy nhiên, trong các ví dụ mà chúng ta đã thấy ở phần [“Stream: Các future theo trình tự”](ch17-04-streams.md),
chúng ta đã không dùng `poll_next` *hay* `Stream`, mà thay vào đó dùng `next` và
`StreamExt`. Tất nhiên, chúng ta *có thể* làm việc trực tiếp với API `poll_next`
bằng cách tự viết tay các state machine `Stream` của riêng mình, cũng như chúng ta
*có thể* làm việc trực tiếp với future thông qua method `poll` của chúng. Tuy nhiên,
dùng `await` dễ chịu hơn nhiều, và trait `StreamExt` cung cấp method `next` để chúng
ta có thể làm đúng như vậy:

```rust
trait StreamExt: Stream {
    async fn next(&mut self) -> Option<Self::Item>
    where
        Self: Unpin;

    // other methods...
}
```

Lưu ý: Định nghĩa thực tế mà chúng ta đã dùng trước đó trong chương trông hơi khác
một chút so với định nghĩa này, vì nó hỗ trợ các phiên bản Rust chưa hỗ trợ việc
dùng async function trong trait. Do đó, nó trông như sau:

```rust
fn next(&mut self) -> Next<'_, Self> where Self: Unpin;
```

Type `Next` đó là một `struct` implement `Future` và cho phép chúng ta đặt tên cho
lifetime của reference tới `self` bằng `Next<'_, Self>`, để `await` có thể làm việc
với method này.

Trait `StreamExt` cũng là nơi chứa tất cả các method thú vị có thể dùng với stream.
`StreamExt` được tự động implement cho mọi type implement `Stream`, nhưng các trait
này được định nghĩa riêng biệt để cộng đồng có thể cải tiến các API tiện ích mà không
ảnh hưởng tới trait nền tảng.

Trong phiên bản `StreamExt` được dùng trong crate `trpl`, trait này không chỉ định
nghĩa method `next` mà còn cung cấp một default implementation của `next` xử lý đúng
các chi tiết của việc gọi `Stream::poll_next`. Điều này có nghĩa là ngay cả khi bạn
cần viết kiểu dữ liệu streaming của riêng mình, bạn *chỉ* cần implement `Stream`, và
sau đó bất kỳ ai dùng kiểu dữ liệu của bạn đều có thể tự động dùng `StreamExt` cùng
các method của nó với kiểu dữ liệu đó.

Đó là tất cả những gì chúng ta sẽ trình bày về các chi tiết cấp thấp của những trait
này. Để kết thúc, hãy cùng xem xét cách future (bao gồm cả stream), task và thread
kết hợp với nhau như thế nào!
