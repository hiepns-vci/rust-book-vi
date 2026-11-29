<!-- source: https://doc.rust-lang.org/stable/book/ch13-01-closures.html -->

## Closure

Closure của Rust là các hàm ẩn danh mà bạn có thể lưu trong một biến hoặc truyền làm
đối số cho các hàm khác. Bạn có thể tạo closure ở một chỗ rồi gọi closure ở nơi khác
để thực thi nó trong một ngữ cảnh khác. Không giống hàm, closure có thể capture
(bắt giữ) giá trị từ scope nơi chúng được định nghĩa. Chúng ta sẽ minh họa cách các
tính năng này của closure cho phép tái sử dụng code và tùy biến hành vi.

### Capture môi trường

Trước tiên, chúng ta sẽ xem xét cách dùng closure để capture giá trị từ môi trường
nơi chúng được định nghĩa để dùng sau. Kịch bản như sau: thỉnh thoảng, công ty áo
thun của chúng ta tặng một chiếc áo phiên bản giới hạn, độc quyền cho một người trong
danh sách gửi thư (mailing list) như một chương trình khuyến mãi. Những người trong
danh sách gửi thư có thể tùy chọn thêm màu yêu thích vào hồ sơ của mình. Nếu người
được chọn nhận áo miễn phí đã đặt màu yêu thích, họ sẽ nhận được áo màu đó. Nếu người
đó chưa chỉ định màu yêu thích, họ sẽ nhận được màu nào mà công ty hiện đang có nhiều
nhất.

Có nhiều cách để triển khai việc này. Với ví dụ này, chúng ta sẽ dùng một enum tên
`ShirtColor` có các variant `Red` và `Blue` (giới hạn số màu có sẵn cho đơn giản).
Ta biểu diễn kho hàng của công ty bằng một struct `Inventory` có một field tên
`shirts` chứa một `Vec<ShirtColor>` biểu diễn các màu áo hiện còn trong kho. Method
`giveaway` được định nghĩa trên `Inventory` nhận tùy chọn màu áo ưa thích (có thể có
hoặc không) của người thắng áo miễn phí, và trả về màu áo mà người đó sẽ nhận. Thiết
lập này được trình bày trong Listing 13-1.

Tên file: src/main.rs

```rust
#[derive(Debug, PartialEq, Copy, Clone)]
enum ShirtColor {
    Red,
    Blue,
}

struct Inventory {
    shirts: Vec<ShirtColor>,
}

impl Inventory {
    fn giveaway(&self, user_preference: Option<ShirtColor>) -> ShirtColor {
        user_preference.unwrap_or_else(|| self.most_stocked())
    }

    fn most_stocked(&self) -> ShirtColor {
        let mut num_red = 0;
        let mut num_blue = 0;

        for color in &self.shirts {
            match color {
                ShirtColor::Red => num_red += 1,
                ShirtColor::Blue => num_blue += 1,
            }
        }
        if num_red > num_blue {
            ShirtColor::Red
        } else {
            ShirtColor::Blue
        }
    }
}

fn main() {
    let store = Inventory {
        shirts: vec![ShirtColor::Blue, ShirtColor::Red, ShirtColor::Blue],
    };

    let user_pref1 = Some(ShirtColor::Red);
    let giveaway1 = store.giveaway(user_pref1);
    println!(
        "The user with preference {:?} gets {:?}",
        user_pref1, giveaway1
    );

    let user_pref2 = None;
    let giveaway2 = store.giveaway(user_pref2);
    println!(
        "The user with preference {:?} gets {:?}",
        user_pref2, giveaway2
    );
}
```

[Listing 13-1](#listing-13-1): Tình huống tặng áo của công ty áo thun

`store` được định nghĩa trong `main` còn hai áo xanh và một áo đỏ để phân phát cho
chương trình khuyến mãi phiên bản giới hạn này. Chúng ta gọi method `giveaway` cho
một người dùng thích áo đỏ và một người dùng không có ưu tiên nào.

Một lần nữa, code này có thể được triển khai theo nhiều cách, và ở đây, để tập trung
vào closure, chúng ta chỉ dùng các khái niệm bạn đã học, ngoại trừ phần thân của
method `giveaway` có dùng closure. Trong method `giveaway`, ta nhận ưu tiên của người
dùng làm tham số có type `Option<ShirtColor>` và gọi method `unwrap_or_else` trên
`user_preference`. [Method `unwrap_or_else` trên
`Option<T>`](https://doc.rust-lang.org/stable/std/option/enum.Option.html#method.unwrap_or_else) được định nghĩa bởi thư viện chuẩn.
Nó nhận một đối số: một closure không có đối số nào và trả về một giá trị `T` (cùng
type được lưu trong variant `Some` của `Option<T>`, trong trường hợp này là
`ShirtColor`). Nếu `Option<T>` là variant `Some`, `unwrap_or_else` trả về giá trị
bên trong `Some`. Nếu `Option<T>` là variant `None`, `unwrap_or_else` gọi closure và
trả về giá trị mà closure trả về.

Chúng ta chỉ định biểu thức closure `|| self.most_stocked()` làm đối số cho
`unwrap_or_else`. Đây là một closure không nhận tham số nào (nếu closure có tham số,
chúng sẽ xuất hiện giữa hai dấu gạch đứng). Thân của closure gọi
`self.most_stocked()`. Chúng ta đang định nghĩa closure ở đây, và phần triển khai
của `unwrap_or_else` sẽ thực thi closure sau đó nếu cần đến kết quả.

Chạy code này sẽ in ra như sau:

```console
$ cargo run
   Compiling shirt-company v0.1.0 (file:///projects/shirt-company)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.27s
     Running `target/debug/shirt-company`
The user with preference Some(Red) gets Red
The user with preference None gets Blue
```

Một điểm thú vị ở đây là chúng ta đã truyền một closure gọi `self.most_stocked()`
trên instance `Inventory` hiện tại. Thư viện chuẩn không cần biết gì về các type
`Inventory` hay `ShirtColor` mà ta đã định nghĩa, hay logic mà ta muốn dùng trong kịch
bản này. Closure capture một immutable reference tới instance `Inventory` `self` và
truyền nó cùng với đoạn code ta chỉ định cho method `unwrap_or_else`. Ngược lại, hàm
không thể capture môi trường của chúng theo cách này.

### Suy luận và chú thích type của closure

Giữa hàm và closure còn nhiều khác biệt nữa. Closure thường không yêu cầu bạn chú
thích type của các tham số hay giá trị trả về như các hàm `fn`. Chú thích type là bắt
buộc với hàm vì type là một phần của interface tường minh được công khai cho người
dùng của bạn. Định nghĩa interface này một cách chặt chẽ là quan trọng để đảm bảo mọi
người đều thống nhất về type của các giá trị mà một hàm dùng và trả về. Ngược lại,
closure không được dùng trong một interface công khai như vậy: chúng được lưu trong
biến, và được dùng mà không cần đặt tên hay công khai cho người dùng thư viện của
chúng ta.

Closure thường ngắn và chỉ liên quan trong một ngữ cảnh hẹp thay vì trong bất kỳ kịch
bản tùy ý nào. Trong những ngữ cảnh giới hạn này, compiler có thể suy luận type của
các tham số và kiểu trả về, tương tự như cách nó có thể suy luận type của hầu hết các
biến (có một số trường hợp hiếm mà compiler cũng cần chú thích type cho closure).

Giống như với biến, chúng ta có thể thêm chú thích type nếu muốn tăng tính tường minh
và rõ ràng, với cái giá là dài dòng hơn mức thực sự cần thiết. Việc chú thích type
cho một closure sẽ trông giống như định nghĩa trong Listing 13-2. Trong ví dụ này,
chúng ta định nghĩa một closure và lưu nó trong một biến thay vì định nghĩa closure
ngay tại chỗ truyền nó làm đối số, như đã làm trong Listing 13-1.

Tên file: src/main.rs

```rust
    let expensive_closure = |num: u32| -> u32 {
        println!("calculating slowly...");
        thread::sleep(Duration::from_secs(2));
        num
    };
```

[Listing 13-2](#listing-13-2): Thêm chú thích type tùy chọn cho tham số và giá trị trả về trong closure

Khi thêm chú thích type, cú pháp của closure trông giống cú pháp của hàm hơn. Ở đây,
để so sánh, chúng ta định nghĩa một hàm cộng 1 vào tham số của nó và một closure có
cùng hành vi. Chúng ta đã thêm một vài khoảng trắng để căn thẳng các phần tương ứng.
Điều này minh họa cú pháp closure giống cú pháp hàm như thế nào, ngoại trừ việc dùng
dấu gạch đứng và lượng cú pháp có thể lược bỏ:

```rust
fn  add_one_v1   (x: u32) -> u32 { x + 1 }
let add_one_v2 = |x: u32| -> u32 { x + 1 };
let add_one_v3 = |x|             { x + 1 };
let add_one_v4 = |x|               x + 1  ;
```

Dòng đầu tiên là một định nghĩa hàm và dòng thứ hai là một định nghĩa closure được
chú thích đầy đủ. Ở dòng thứ ba, chúng ta bỏ chú thích type khỏi định nghĩa closure.
Ở dòng thứ tư, chúng ta bỏ cặp ngoặc nhọn, vốn là tùy chọn vì thân closure chỉ có
một biểu thức. Tất cả đều là những định nghĩa hợp lệ và sẽ tạo ra cùng một hành vi
khi được gọi. Các dòng `add_one_v3` và `add_one_v4` yêu cầu closure phải được gọi
thì mới compile được, vì type sẽ được suy luận từ cách chúng được dùng. Điều này
tương tự việc `let v = Vec::new();` cần hoặc chú thích type hoặc các giá trị của một
type nào đó được chèn vào `Vec` để Rust có thể suy luận type.

Với định nghĩa closure, compiler sẽ suy luận một type cụ thể cho mỗi tham số và cho
giá trị trả về của chúng. Ví dụ, Listing 13-3 cho thấy định nghĩa của một closure
ngắn chỉ trả về giá trị mà nó nhận làm tham số. Closure này không hữu ích lắm ngoài
mục đích của ví dụ này. Lưu ý rằng chúng ta không thêm chú thích type nào vào định
nghĩa. Vì không có chú thích type, ta có thể gọi closure với bất kỳ type nào, và ở
đây lần đầu tiên ta đã gọi với `String`. Nếu sau đó ta thử gọi `example_closure` với
một số nguyên, ta sẽ nhận được lỗi.

Tên file: src/main.rs

```rust
    let example_closure = |x| x;

    let s = example_closure(String::from("hello"));
    let n = example_closure(5);
```

[Listing 13-3](#listing-13-3): Thử gọi một closure có type được suy luận với hai type khác nhau

Compiler đưa ra lỗi sau:

```console
$ cargo run
   Compiling closure-example v0.1.0 (file:///projects/closure-example)
error[E0308]: mismatched types
 --> src/main.rs:5:29
  |
5 |     let n = example_closure(5);
  |             --------------- ^ expected `String`, found integer
  |             |
  |             arguments to this function are incorrect
  |
note: expected because the closure was earlier called with an argument of type `String`
 --> src/main.rs:4:29
  |
4 |     let s = example_closure(String::from("hello"));
  |             --------------- ^^^^^^^^^^^^^^^^^^^^^ expected because this argument is of type `String`
  |             |
  |             in this closure call
note: closure parameter defined here
 --> src/main.rs:2:28
  |
2 |     let example_closure = |x| x;
  |                            ^
help: try using a conversion method
  |
5 |     let n = example_closure(5.to_string());
  |                              ++++++++++++

For more information about this error, try `rustc --explain E0308`.
error: could not compile `closure-example` (bin "closure-example") due to 1 previous error
```

Lần đầu tiên chúng ta gọi `example_closure` với giá trị `String`, compiler suy luận
type của `x` và kiểu trả về của closure là `String`. Các type đó sau đó bị khóa cứng
vào closure trong `example_closure`, và ta nhận được lỗi type khi lần tiếp theo thử
dùng một type khác với cùng closure đó.

### Capture reference hoặc chuyển ownership

Closure có thể capture giá trị từ môi trường theo ba cách, tương ứng trực tiếp với ba
cách mà một hàm có thể nhận tham số: borrow bất biến (immutable), borrow khả biến
(mutable), và lấy ownership. Closure sẽ quyết định dùng cách nào dựa trên việc thân
hàm làm gì với các giá trị được capture.

Trong Listing 13-4, chúng ta định nghĩa một closure capture một immutable reference
tới vector tên `list` vì nó chỉ cần một immutable reference để in giá trị ra.

Tên file: src/main.rs

```rust
fn main() {
    let list = vec![1, 2, 3];
    println!("Before defining closure: {list:?}");

    let only_borrows = || println!("From closure: {list:?}");

    println!("Before calling closure: {list:?}");
    only_borrows();
    println!("After calling closure: {list:?}");
}
```

[Listing 13-4](#listing-13-4): Định nghĩa và gọi một closure capture một immutable reference

Ví dụ này cũng minh họa rằng một biến có thể bind tới một định nghĩa closure, và sau
đó ta có thể gọi closure bằng cách dùng tên biến kèm cặp ngoặc tròn như thể tên biến
là tên một hàm.

Vì chúng ta có thể có nhiều immutable reference tới `list` cùng lúc, `list` vẫn có
thể truy cập được từ code trước định nghĩa closure, sau định nghĩa closure nhưng
trước khi closure được gọi, và sau khi closure được gọi. Code này compile, chạy, và
in ra:

```console
$ cargo run
   Compiling closure-example v0.1.0 (file:///projects/closure-example)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.43s
     Running `target/debug/closure-example`
Before defining closure: [1, 2, 3]
Before calling closure: [1, 2, 3]
From closure: [1, 2, 3]
After calling closure: [1, 2, 3]
```

Tiếp theo, trong Listing 13-5, chúng ta thay đổi thân closure để nó thêm một phần tử
vào vector `list`. Giờ closure capture một mutable reference.

Tên file: src/main.rs

```rust
fn main() {
    let mut list = vec![1, 2, 3];
    println!("Before defining closure: {list:?}");

    let mut borrows_mutably = || list.push(7);

    borrows_mutably();
    println!("After calling closure: {list:?}");
}
```

[Listing 13-5](#listing-13-5): Định nghĩa và gọi một closure capture một mutable reference

Code này compile, chạy, và in ra:

```console
$ cargo run
   Compiling closure-example v0.1.0 (file:///projects/closure-example)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.43s
     Running `target/debug/closure-example`
Before defining closure: [1, 2, 3]
After calling closure: [1, 2, 3, 7]
```

Lưu ý rằng không còn `println!` nào giữa định nghĩa và lời gọi closure
`borrows_mutably`: khi `borrows_mutably` được định nghĩa, nó capture một mutable
reference tới `list`. Chúng ta không dùng lại closure sau khi closure được gọi, nên
mutable borrow kết thúc. Giữa định nghĩa closure và lời gọi closure, một immutable
borrow để in ra là không được phép, vì không borrow nào khác được phép khi đang có
một mutable borrow. Hãy thử thêm một `println!` vào đó để xem bạn nhận được thông báo
lỗi gì!

Nếu bạn muốn buộc closure lấy ownership của các giá trị mà nó dùng trong môi trường
dù thân closure không thực sự cần ownership, bạn có thể dùng từ khóa `move` trước
danh sách tham số.

Kỹ thuật này chủ yếu hữu ích khi truyền một closure cho một thread mới để chuyển dữ
liệu sang, sao cho nó được sở hữu bởi thread mới. Chúng ta sẽ thảo luận chi tiết về
thread và lý do bạn muốn dùng chúng ở Chương 16 khi nói về concurrency (lập trình
đồng thời), nhưng hiện tại, hãy khám phá ngắn gọn việc tạo (spawn) một thread mới
bằng một closure cần từ khóa `move`. Listing 13-6 cho thấy Listing 13-4 được sửa đổi
để in vector trong một thread mới thay vì trong thread chính.

Tên file: src/main.rs

```rust
use std::thread;

fn main() {
    let list = vec![1, 2, 3];
    println!("Before defining closure: {list:?}");

    thread::spawn(move || println!("From thread: {list:?}"))
        .join()
        .unwrap();
}
```

[Listing 13-6](#listing-13-6): Dùng `move` để buộc closure của thread lấy ownership của `list`

Chúng ta spawn một thread mới, đưa cho thread một closure để chạy làm đối số. Thân
closure in ra list. Trong Listing 13-4, closure chỉ capture `list` bằng một immutable
reference vì đó là mức truy cập ít nhất tới `list` cần để in nó ra. Trong ví dụ này,
dù thân closure vẫn chỉ cần một immutable reference, ta cần chỉ định rằng `list` nên
được move vào closure bằng cách đặt từ khóa `move` ở đầu định nghĩa closure. Nếu
thread chính thực hiện thêm các thao tác khác trước khi gọi `join` trên thread mới,
thread mới có thể kết thúc trước khi phần còn lại của thread chính kết thúc, hoặc
thread chính có thể kết thúc trước. Nếu thread chính giữ ownership của `list` nhưng
kết thúc trước thread mới và drop `list`, immutable reference trong thread sẽ trở nên
không hợp lệ. Vì vậy, compiler yêu cầu `list` phải được move vào closure được đưa cho
thread mới để reference luôn hợp lệ. Hãy thử bỏ từ khóa `move` hoặc dùng `list` trong
thread chính sau khi closure được định nghĩa để xem bạn nhận được lỗi compiler gì!

### Move giá trị đã capture ra khỏi closure

Một khi closure đã capture một reference hoặc capture ownership của một giá trị từ môi
trường nơi closure được định nghĩa (từ đó ảnh hưởng đến việc cái gì, nếu có, được
move *vào* closure), đoạn code trong thân closure sẽ định nghĩa điều gì xảy ra với các
reference hoặc giá trị khi closure được thực thi sau đó (từ đó ảnh hưởng đến việc cái
gì, nếu có, được move *ra khỏi* closure).

Thân của một closure có thể làm bất kỳ điều nào sau đây: move một giá trị đã capture
ra khỏi closure, thay đổi (mutate) giá trị đã capture, không move cũng không thay đổi
giá trị, hoặc ngay từ đầu không capture gì từ môi trường.

Cách một closure capture và xử lý giá trị từ môi trường ảnh hưởng đến việc closure
triển khai những trait nào, và trait là cách để hàm và struct chỉ định loại closure
nào chúng có thể dùng. Closure sẽ tự động triển khai một, hai, hoặc cả ba trait `Fn`
này, theo kiểu cộng dồn, tùy thuộc vào cách thân closure xử lý các giá trị:

- `FnOnce` áp dụng cho những closure có thể được gọi một lần. Mọi closure đều triển
  khai ít nhất trait này vì mọi closure đều có thể được gọi. Một closure move các giá
  trị đã capture ra khỏi thân của nó sẽ chỉ triển khai `FnOnce` mà không triển khai
  trait `Fn` nào khác, vì nó chỉ có thể được gọi một lần.
- `FnMut` áp dụng cho những closure không move các giá trị đã capture ra khỏi thân
  của chúng nhưng có thể thay đổi các giá trị đã capture. Những closure này có thể
  được gọi nhiều hơn một lần.
- `Fn` áp dụng cho những closure không move các giá trị đã capture ra khỏi thân của
  chúng và không thay đổi các giá trị đã capture, cũng như những closure không capture
  gì từ môi trường. Những closure này có thể được gọi nhiều hơn một lần mà không thay
  đổi môi trường của chúng, điều này quan trọng trong những trường hợp như gọi một
  closure nhiều lần đồng thời.

Hãy xem định nghĩa của method `unwrap_or_else` trên `Option<T>` mà chúng ta đã dùng
trong Listing 13-1:

```rust
impl<T> Option<T> {
    pub fn unwrap_or_else<F>(self, f: F) -> T
    where
        F: FnOnce() -> T
    {
        match self {
            Some(x) => x,
            None => f(),
        }
    }
}
```

Hãy nhớ rằng `T` là generic type đại diện cho type của giá trị trong variant `Some`
của một `Option`. Type `T` đó cũng là kiểu trả về của hàm `unwrap_or_else`: ví dụ,
code gọi `unwrap_or_else` trên một `Option<String>` sẽ nhận được một `String`.

Tiếp theo, hãy để ý rằng hàm `unwrap_or_else` có thêm tham số generic type `F`. Type
`F` là type của tham số tên `f`, chính là closure mà ta cung cấp khi gọi
`unwrap_or_else`.

Trait bound được chỉ định trên generic type `F` là `FnOnce() -> T`, nghĩa là `F` phải
có thể được gọi một lần, không nhận đối số nào, và trả về một `T`. Dùng `FnOnce`
trong trait bound thể hiện ràng buộc rằng `unwrap_or_else` sẽ không gọi `f` nhiều hơn
một lần. Trong thân của `unwrap_or_else`, ta có thể thấy rằng nếu `Option` là `Some`,
`f` sẽ không được gọi. Nếu `Option` là `None`, `f` sẽ được gọi một lần. Vì mọi
closure đều triển khai `FnOnce`, `unwrap_or_else` chấp nhận cả ba loại closure và
linh hoạt hết mức có thể.

Lưu ý: nếu việc ta muốn làm không yêu cầu capture giá trị từ môi trường, ta có thể
dùng tên của một hàm thay vì một closure ở những chỗ cần thứ gì đó triển khai một
trong các trait `Fn`. Ví dụ, trên một giá trị `Option<Vec<T>>`, ta có thể gọi
`unwrap_or_else(Vec::new)` để nhận một vector mới, rỗng nếu giá trị là `None`.
Compiler tự động triển khai bất kỳ trait `Fn` nào phù hợp cho một định nghĩa hàm.

Bây giờ hãy xem method `sort_by_key` của thư viện chuẩn, được định nghĩa trên slice,
để thấy nó khác `unwrap_or_else` như thế nào và tại sao `sort_by_key` dùng `FnMut`
thay vì `FnOnce` cho trait bound. Closure nhận một đối số dưới dạng một reference tới
phần tử hiện tại đang được xét trong slice, và trả về một giá trị có type `K` có thể
sắp thứ tự được. Hàm này hữu ích khi bạn muốn sắp xếp một slice theo một thuộc tính
cụ thể của từng phần tử. Trong Listing 13-7, chúng ta có một danh sách các instance
`Rectangle`, và ta dùng `sort_by_key` để sắp xếp chúng theo thuộc tính `width` từ
thấp đến cao.

Tên file: src/main.rs

```rust
#[derive(Debug)]
struct Rectangle {
    width: u32,
    height: u32,
}

fn main() {
    let mut list = [
        Rectangle { width: 10, height: 1 },
        Rectangle { width: 3, height: 5 },
        Rectangle { width: 7, height: 12 },
    ];

    list.sort_by_key(|r| r.width);
    println!("{list:#?}");
}
```

[Listing 13-7](#listing-13-7): Dùng `sort_by_key` để sắp xếp các hình chữ nhật theo chiều rộng

Code này in ra:

```console
$ cargo run
   Compiling rectangles v0.1.0 (file:///projects/rectangles)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.41s
     Running `target/debug/rectangles`
[
    Rectangle {
        width: 3,
        height: 5,
    },
    Rectangle {
        width: 7,
        height: 12,
    },
    Rectangle {
        width: 10,
        height: 1,
    },
]
```

Lý do `sort_by_key` được định nghĩa để nhận một closure `FnMut` là vì nó gọi closure
nhiều lần: một lần cho mỗi phần tử trong slice. Closure `|r| r.width` không capture,
không thay đổi, và không move bất cứ thứ gì ra khỏi môi trường của nó, nên nó thỏa
mãn các yêu cầu của trait bound.

Ngược lại, Listing 13-8 cho thấy một ví dụ về closure chỉ triển khai trait `FnOnce`,
vì nó move một giá trị ra khỏi môi trường. Compiler sẽ không cho phép ta dùng closure
này với `sort_by_key`.

Tên file: src/main.rs

```rust
#[derive(Debug)]
struct Rectangle {
    width: u32,
    height: u32,
}

fn main() {
    let mut list = [
        Rectangle { width: 10, height: 1 },
        Rectangle { width: 3, height: 5 },
        Rectangle { width: 7, height: 12 },
    ];

    let mut sort_operations = vec![];
    let value = String::from("closure called");

    list.sort_by_key(|r| {
        sort_operations.push(value);
        r.width
    });
    println!("{list:#?}");
}
```

[Listing 13-8](#listing-13-8): Thử dùng một closure `FnOnce` với `sort_by_key`

Đây là một cách gượng ép, rối rắm (và không hoạt động) để cố đếm số lần `sort_by_key`
gọi closure khi sắp xếp `list`. Code này cố gắng đếm bằng cách push `value`—một
`String` từ môi trường của closure—vào vector `sort_operations`. Closure capture
`value` rồi move `value` ra khỏi closure bằng cách chuyển ownership của `value` cho
vector `sort_operations`. Closure này chỉ có thể được gọi một lần; cố gọi nó lần thứ
hai sẽ không được, vì `value` sẽ không còn trong môi trường để được push vào
`sort_operations` lần nữa! Vì vậy, closure này chỉ triển khai `FnOnce`. Khi ta thử
compile code này, ta nhận được lỗi rằng `value` không thể bị move ra khỏi closure vì
closure phải triển khai `FnMut`:

```console
$ cargo run
   Compiling rectangles v0.1.0 (file:///projects/rectangles)
error[E0507]: cannot move out of `value`, a captured variable in an `FnMut` closure
  --> src/main.rs:18:30
   |
15 |     let value = String::from("closure called");
   |         -----   ------------------------------ move occurs because `value` has type `String`, which does not implement the `Copy` trait
   |         |
   |         captured outer variable
16 |
17 |     list.sort_by_key(|r| {
   |                      --- captured by this `FnMut` closure
18 |         sort_operations.push(value);
   |                              ^^^^^ `value` is moved here
   |
help: `Fn` and `FnMut` closures require captured values to be able to be consumed multiple times, but `FnOnce` closures may consume them only once
  --> /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/alloc/src/slice.rs:249:11
help: consider cloning the value if the performance cost is acceptable
   |
18 |         sort_operations.push(value.clone());
   |                                   ++++++++

For more information about this error, try `rustc --explain E0507`.
error: could not compile `rectangles` (bin "rectangles") due to 1 previous error
```

Lỗi chỉ tới dòng trong thân closure move `value` ra khỏi môi trường. Để sửa, ta cần
thay đổi thân closure sao cho nó không move giá trị ra khỏi môi trường. Giữ một bộ
đếm trong môi trường và tăng giá trị của nó trong thân closure là một cách đơn giản
hơn để đếm số lần closure được gọi. Closure trong Listing 13-9 hoạt động với
`sort_by_key` vì nó chỉ capture một mutable reference tới bộ đếm
`num_sort_operations` và do đó có thể được gọi nhiều hơn một lần.

Tên file: src/main.rs

```rust
#[derive(Debug)]
struct Rectangle {
    width: u32,
    height: u32,
}

fn main() {
    let mut list = [
        Rectangle { width: 10, height: 1 },
        Rectangle { width: 3, height: 5 },
        Rectangle { width: 7, height: 12 },
    ];

    let mut num_sort_operations = 0;
    list.sort_by_key(|r| {
        num_sort_operations += 1;
        r.width
    });
    println!("{list:#?}, sorted in {num_sort_operations} operations");
}
```

[Listing 13-9](#listing-13-9): Dùng một closure `FnMut` với `sort_by_key` là được phép.

Các trait `Fn` rất quan trọng khi định nghĩa hoặc sử dụng các hàm hay type có dùng
closure. Trong phần tiếp theo, chúng ta sẽ thảo luận về iterator. Nhiều method của
iterator nhận đối số là closure, vì vậy hãy ghi nhớ những chi tiết này về closure khi
chúng ta tiếp tục!
