<!-- source: https://doc.rust-lang.org/stable/book/ch18-01-what-is-oo.html -->

## Đặc điểm của các ngôn ngữ hướng đối tượng

Cộng đồng lập trình không có sự đồng thuận nào về việc một ngôn ngữ phải có những
tính năng gì để được coi là hướng đối tượng. Rust chịu ảnh hưởng của nhiều mô hình
lập trình (paradigm), trong đó có OOP; ví dụ, chúng ta đã khám phá các tính năng đến
từ lập trình hàm (functional programming) ở Chương 13. Có thể nói, các ngôn ngữ OOP
chia sẻ một số đặc điểm chung—cụ thể là đối tượng (object), tính đóng gói
(encapsulation) và kế thừa (inheritance). Hãy cùng xem mỗi đặc điểm đó có ý nghĩa gì
và liệu Rust có hỗ trợ nó hay không.

### Đối tượng chứa dữ liệu và hành vi

Cuốn sách *Design Patterns: Elements of Reusable Object-Oriented Software* của
Erich Gamma, Richard Helm, Ralph Johnson và John Vlissides (Addison-Wesley, 1994),
thường được gọi thân mật là cuốn sách của *The Gang of Four* (Nhóm Bốn người), là
một danh mục các design pattern hướng đối tượng. Cuốn sách định nghĩa OOP như sau:

> Chương trình hướng đối tượng được tạo thành từ các đối tượng. Một **đối tượng**
> (object) đóng gói cả dữ liệu lẫn các thủ tục thao tác trên dữ liệu đó. Các thủ tục
> này thường được gọi là **method** hoặc **operation** (thao tác).

Theo định nghĩa này, Rust là hướng đối tượng: struct và enum có dữ liệu, và các block
`impl` cung cấp method trên struct và enum. Mặc dù struct và enum có method không
được *gọi là* đối tượng, chúng cung cấp cùng chức năng đó, theo định nghĩa về đối
tượng của Gang of Four.

### Tính đóng gói che giấu chi tiết implementation

Một khía cạnh khác thường gắn liền với OOP là ý tưởng về *tính đóng gói*
(encapsulation), nghĩa là các chi tiết implementation của một đối tượng không thể
được truy cập bởi code sử dụng đối tượng đó. Do đó, cách duy nhất để tương tác với
một đối tượng là thông qua API public của nó; code sử dụng đối tượng không nên có khả
năng chạm vào phần bên trong của đối tượng để thay đổi trực tiếp dữ liệu hay hành vi.
Điều này cho phép lập trình viên thay đổi và refactor phần bên trong của một đối tượng
mà không cần thay đổi code sử dụng đối tượng đó.

Chúng ta đã thảo luận cách kiểm soát tính đóng gói ở Chương 7: chúng ta có thể dùng
từ khóa `pub` để quyết định module, type, hàm và method nào trong code của mình nên là
public, và theo mặc định mọi thứ khác đều là private. Ví dụ, chúng ta có thể định
nghĩa một struct `AveragedCollection` có một field chứa một vector các giá trị `i32`.
Struct này cũng có thể có một field chứa giá trị trung bình của các giá trị trong
vector, nghĩa là giá trị trung bình không cần được tính lại mỗi khi có ai đó cần đến
nó. Nói cách khác, `AveragedCollection` sẽ cache giá trị trung bình đã tính cho chúng
ta. Listing 18-1 chứa định nghĩa của struct `AveragedCollection`.

Tên file: src/lib.rs

```rust
pub struct AveragedCollection {
    list: Vec<i32>,
    average: f64,
}
```

[Listing 18-1](#listing-18-1): Một struct `AveragedCollection` duy trì một danh sách các số nguyên và giá trị trung bình của các phần tử trong collection

Struct được đánh dấu `pub` để code khác có thể dùng nó, nhưng các field bên trong
struct vẫn là private. Điều này quan trọng trong trường hợp này vì chúng ta muốn bảo
đảm rằng mỗi khi một giá trị được thêm vào hoặc xóa khỏi danh sách, giá trị trung bình
cũng được cập nhật. Chúng ta làm điều này bằng cách implement các method `add`,
`remove` và `average` trên struct, như trong Listing 18-2.

Tên file: src/lib.rs

```rust
impl AveragedCollection {
    pub fn add(&mut self, value: i32) {
        self.list.push(value);
        self.update_average();
    }

    pub fn remove(&mut self) -> Option<i32> {
        let result = self.list.pop();
        match result {
            Some(value) => {
                self.update_average();
                Some(value)
            }
            None => None,
        }
    }

    pub fn average(&self) -> f64 {
        self.average
    }

    fn update_average(&mut self) {
        let total: i32 = self.list.iter().sum();
        self.average = total as f64 / self.list.len() as f64;
    }
}
```

[Listing 18-2](#listing-18-2): Implementation của các method public `add`, `remove` và `average` trên `AveragedCollection`

Các method public `add`, `remove` và `average` là những cách duy nhất để truy cập hoặc
sửa đổi dữ liệu trong một instance của `AveragedCollection`. Khi một phần tử được
thêm vào `list` bằng method `add` hoặc bị xóa bằng method `remove`, implementation của
mỗi method sẽ gọi method private `update_average`, vốn đảm nhận việc cập nhật cả field
`average`.

Chúng ta để các field `list` và `average` là private để code bên ngoài không có cách
nào thêm hoặc xóa phần tử trực tiếp vào hay khỏi field `list`; nếu không, field
`average` có thể bị mất đồng bộ khi `list` thay đổi. Method `average` trả về giá trị
trong field `average`, cho phép code bên ngoài đọc `average` nhưng không thể sửa đổi
nó.

Vì chúng ta đã đóng gói các chi tiết implementation của struct `AveragedCollection`,
chúng ta có thể dễ dàng thay đổi một số khía cạnh, chẳng hạn như cấu trúc dữ liệu,
trong tương lai. Ví dụ, chúng ta có thể dùng một `HashSet<i32>` thay vì một `Vec<i32>`
cho field `list`. Chừng nào signature của các method public `add`, `remove` và
`average` vẫn giữ nguyên, code sử dụng `AveragedCollection` sẽ không cần thay đổi.
Nếu thay vào đó chúng ta đặt `list` là public, điều này sẽ không nhất thiết đúng:
`HashSet<i32>` và `Vec<i32>` có các method khác nhau để thêm và xóa phần tử, nên code
bên ngoài nhiều khả năng sẽ phải thay đổi nếu nó đang sửa đổi trực tiếp `list`.

Nếu tính đóng gói là một khía cạnh bắt buộc để một ngôn ngữ được coi là hướng đối
tượng, thì Rust đáp ứng yêu cầu đó. Khả năng lựa chọn dùng `pub` hay không cho các
phần khác nhau của code cho phép đóng gói các chi tiết implementation.

### Kế thừa với vai trò hệ thống type và chia sẻ code

*Kế thừa* (inheritance) là một cơ chế mà nhờ đó một đối tượng có thể kế thừa các thành
phần từ định nghĩa của một đối tượng khác, qua đó có được dữ liệu và hành vi của đối
tượng cha mà bạn không cần phải định nghĩa lại chúng.

Nếu một ngôn ngữ bắt buộc phải có kế thừa mới được coi là hướng đối tượng, thì Rust
không phải là ngôn ngữ như vậy. Không có cách nào định nghĩa một struct kế thừa các
field và implementation method của struct cha mà không dùng macro.

Tuy nhiên, nếu bạn đã quen có kế thừa trong hộp công cụ lập trình của mình, bạn có thể
dùng các giải pháp khác trong Rust, tùy thuộc vào lý do ban đầu khiến bạn tìm đến kế
thừa.

Bạn sẽ chọn kế thừa vì hai lý do chính. Một là để tái sử dụng code: bạn có thể
implement một hành vi cụ thể cho một type, và kế thừa cho phép bạn tái sử dụng
implementation đó cho một type khác. Bạn có thể làm điều này một cách hạn chế trong
code Rust bằng cách dùng default implementation của method trong trait, mà bạn đã
thấy ở Listing 10-14 khi chúng ta thêm một default implementation của method
`summarize` trên trait `Summary`. Bất kỳ type nào implement trait `Summary` đều sẽ có
sẵn method `summarize` mà không cần thêm code nào. Điều này tương tự việc một lớp cha
có implementation của một method và một lớp con kế thừa cũng có implementation của
method đó. Chúng ta cũng có thể override default implementation của method
`summarize` khi implement trait `Summary`, tương tự việc một lớp con override
implementation của một method được kế thừa từ lớp cha.

Lý do còn lại để dùng kế thừa liên quan tới hệ thống type: để cho phép một type con
được dùng ở cùng những chỗ với type cha. Điều này còn được gọi là *đa hình*
(polymorphism), nghĩa là bạn có thể thay thế các đối tượng cho nhau lúc runtime nếu
chúng có chung một số đặc điểm nhất định.

### Đa hình (Polymorphism)

Với nhiều người, đa hình đồng nghĩa với kế thừa. Nhưng thực ra nó là một khái niệm
tổng quát hơn, chỉ code có thể làm việc với dữ liệu thuộc nhiều type khác nhau. Với kế
thừa, những type đó thường là các lớp con (subclass).

Thay vào đó, Rust dùng generic để trừu tượng hóa trên các type khả dĩ khác nhau và
trait bound để áp đặt ràng buộc về những gì các type đó phải cung cấp. Điều này đôi
khi được gọi là *bounded parametric polymorphism* (đa hình tham số có ràng buộc).

Rust đã chọn một tập đánh đổi khác bằng cách không cung cấp kế thừa. Kế thừa thường có
nguy cơ chia sẻ nhiều code hơn mức cần thiết. Các lớp con không phải lúc nào cũng nên
chia sẻ mọi đặc điểm của lớp cha, nhưng với kế thừa thì chúng sẽ như vậy. Điều này có
thể khiến thiết kế của chương trình kém linh hoạt hơn. Nó cũng tạo ra khả năng gọi các
method trên lớp con vốn không có ý nghĩa hoặc gây lỗi vì các method đó không áp dụng
cho lớp con. Ngoài ra, một số ngôn ngữ chỉ cho phép *đơn kế thừa* (single inheritance,
nghĩa là một lớp con chỉ có thể kế thừa từ một lớp), càng hạn chế thêm tính linh hoạt
trong thiết kế của chương trình.

Vì những lý do này, Rust chọn cách tiếp cận khác là dùng trait object thay vì kế thừa
để đạt được đa hình lúc runtime. Hãy cùng xem trait object hoạt động như thế nào.
