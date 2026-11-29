<!-- source: https://doc.rust-lang.org/stable/book/ch06-02-match.html -->

## Cấu trúc điều khiển luồng `match`

Rust có một cấu trúc điều khiển luồng cực kỳ mạnh mẽ gọi là `match`,
cho phép bạn so sánh một giá trị với một chuỗi các pattern rồi thực thi
code dựa trên pattern nào khớp. Pattern có thể được tạo thành từ giá trị literal,
tên biến, wildcard và nhiều thứ khác; [Chương
19](ch19-00-patterns.md) đề cập tất cả các loại pattern khác nhau
và chức năng của chúng. Sức mạnh của `match` đến từ khả năng diễn đạt của
pattern và việc compiler xác nhận rằng mọi trường hợp có thể xảy ra đều được
xử lý.

Hãy nghĩ về biểu thức `match` giống như một chiếc máy phân loại đồng xu: Các đồng xu trượt
xuống một đường ray có các lỗ với kích thước khác nhau dọc theo nó, và mỗi đồng xu rơi qua
lỗ đầu tiên mà nó gặp và lọt vừa. Tương tự như vậy, các giá trị đi
qua từng pattern trong một `match`, và tại pattern đầu tiên mà giá trị “vừa”,
giá trị sẽ rơi vào khối code tương ứng để được dùng khi thực thi.

Nói về đồng xu, hãy dùng chúng làm ví dụ cho `match`! Chúng ta có thể viết một
hàm nhận một đồng xu Mỹ chưa biết và, theo cách tương tự như chiếc máy
đếm tiền, xác định đó là đồng xu nào và trả về giá trị của nó tính bằng cent, như trong
Listing 6-3.

```rust
enum Coin {
    Penny,
    Nickel,
    Dime,
    Quarter,
}

fn value_in_cents(coin: Coin) -> u8 {
    match coin {
        Coin::Penny => 1,
        Coin::Nickel => 5,
        Coin::Dime => 10,
        Coin::Quarter => 25,
    }
}
```

[Listing 6-3](#listing-6-3): Một enum và một biểu thức `match` có các variant của enum làm pattern

Hãy phân tích `match` trong hàm `value_in_cents`. Đầu tiên, chúng ta ghi
từ khóa `match` theo sau là một biểu thức, mà trong trường hợp này là giá trị
`coin`. Điều này trông rất giống một biểu thức điều kiện dùng với `if`, nhưng
có một khác biệt lớn: Với `if`, điều kiện cần được đánh giá thành một giá trị
Boolean, còn ở đây nó có thể là bất kỳ kiểu nào. Kiểu của `coin` trong ví dụ này
là enum `Coin` mà chúng ta định nghĩa ở dòng đầu tiên.

Tiếp theo là các nhánh (arm) của `match`. Một arm có hai phần: một pattern và một đoạn code. Arm
đầu tiên ở đây có pattern là giá trị `Coin::Penny`, rồi đến toán tử `=>`
phân tách pattern và code cần chạy. Code trong trường hợp này
chỉ là giá trị `1`. Mỗi arm được phân tách với arm tiếp theo bằng một dấu phẩy.

Khi biểu thức `match` thực thi, nó so sánh giá trị kết quả với
pattern của từng arm, theo thứ tự. Nếu một pattern khớp với giá trị, code
gắn với pattern đó sẽ được thực thi. Nếu pattern đó không khớp với
giá trị, quá trình thực thi tiếp tục tới arm tiếp theo, giống như trong một chiếc máy phân loại đồng xu.
Chúng ta có thể có bao nhiêu arm tùy ý: Trong Listing 6-3, `match` của chúng ta có bốn arm.

Code gắn với mỗi arm là một biểu thức, và giá trị kết quả của
biểu thức trong arm khớp chính là giá trị được trả về cho
toàn bộ biểu thức `match`.

Chúng ta thường không dùng cặp ngoặc nhọn nếu code của match arm ngắn, như
trong Listing 6-3, nơi mỗi arm chỉ trả về một giá trị. Nếu bạn muốn chạy nhiều
dòng code trong một match arm, bạn phải dùng cặp ngoặc nhọn, và khi đó dấu phẩy
theo sau arm là tùy chọn. Ví dụ, đoạn code sau in ra
“Lucky penny!” mỗi lần method được gọi với một `Coin::Penny`, nhưng nó
vẫn trả về giá trị cuối cùng của khối, là `1`:

```rust
fn value_in_cents(coin: Coin) -> u8 {
    match coin {
        Coin::Penny => {
            println!("Lucky penny!");
            1
        }
        Coin::Nickel => 5,
        Coin::Dime => 10,
        Coin::Quarter => 25,
    }
}
```

### Pattern gắn (bind) với giá trị

Một tính năng hữu ích khác của match arm là chúng có thể bind với các phần của
giá trị khớp với pattern. Đây là cách chúng ta có thể trích xuất giá trị ra khỏi các variant
của enum.

Làm ví dụ, hãy thay đổi một trong các variant của enum để chứa dữ liệu bên trong.
Từ năm 1999 đến 2008, Hoa Kỳ đã đúc các đồng quarter với thiết kế
khác nhau cho mỗi bang trong số 50 bang ở một mặt. Không có đồng xu nào khác có thiết kế
theo bang, nên chỉ đồng quarter có giá trị bổ sung này. Chúng ta có thể thêm thông tin này vào
`enum` bằng cách thay đổi variant `Quarter` để chứa một giá trị `UsState`
bên trong, như chúng ta đã làm trong Listing 6-4.

```rust
#[derive(Debug)] // so we can inspect the state in a minute
enum UsState {
    Alabama,
    Alaska,
    // --snip--
}

enum Coin {
    Penny,
    Nickel,
    Dime,
    Quarter(UsState),
}
```

[Listing 6-4](#listing-6-4): Enum `Coin` trong đó variant `Quarter` cũng chứa một giá trị `UsState`

Hãy tưởng tượng rằng một người bạn đang cố sưu tầm đủ đồng quarter của cả 50 bang. Trong khi
phân loại tiền lẻ theo loại đồng xu, chúng ta cũng sẽ đọc to tên của
bang gắn với mỗi đồng quarter, để nếu đó là đồng mà bạn của chúng ta chưa có,
họ có thể thêm nó vào bộ sưu tập.

Trong biểu thức match của đoạn code này, chúng ta thêm một biến tên `state` vào
pattern khớp với các giá trị của variant `Coin::Quarter`. Khi một
`Coin::Quarter` khớp, biến `state` sẽ bind với giá trị bang của
đồng quarter đó. Sau đó, chúng ta có thể dùng `state` trong code của arm đó, như sau:

```rust
fn value_in_cents(coin: Coin) -> u8 {
    match coin {
        Coin::Penny => 1,
        Coin::Nickel => 5,
        Coin::Dime => 10,
        Coin::Quarter(state) => {
            println!("State quarter from {state:?}!");
            25
        }
    }
}
```

Nếu chúng ta gọi `value_in_cents(Coin::Quarter(UsState::Alaska))`, `coin`
sẽ là `Coin::Quarter(UsState::Alaska)`. Khi so sánh giá trị đó với từng
match arm, không arm nào khớp cho đến khi chúng ta tới `Coin::Quarter(state)`. Tại
thời điểm đó, binding của `state` sẽ là giá trị `UsState::Alaska`. Khi đó chúng ta
có thể dùng binding đó trong biểu thức `println!`, nhờ vậy lấy được giá trị bang
bên trong ra khỏi variant `Quarter` của enum `Coin`.

### Pattern `match` với `Option<T>`

Trong phần trước, chúng ta muốn lấy giá trị `T` bên trong ra khỏi trường hợp `Some`
khi dùng `Option<T>`; chúng ta cũng có thể xử lý `Option<T>` bằng `match`, như
đã làm với enum `Coin`! Thay vì so sánh đồng xu, chúng ta sẽ so sánh các
variant của `Option<T>`, nhưng cách biểu thức `match` hoạt động vẫn
như cũ.

Giả sử chúng ta muốn viết một hàm nhận một `Option<i32>` và, nếu
có một giá trị bên trong, cộng 1 vào giá trị đó. Nếu không có giá trị bên trong,
hàm nên trả về giá trị `None` và không cố thực hiện bất kỳ
thao tác nào.

Hàm này rất dễ viết, nhờ có `match`, và sẽ trông như
Listing 6-5.

```rust
    fn plus_one(x: Option<i32>) -> Option<i32> {
        match x {
            None => None,
            Some(i) => Some(i + 1),
        }
    }

    let five = Some(5);
    let six = plus_one(five);
    let none = plus_one(None);
```

[Listing 6-5](#listing-6-5): Một hàm dùng biểu thức `match` trên một `Option<i32>`

Hãy xem xét chi tiết hơn lần thực thi đầu tiên của `plus_one`. Khi chúng ta gọi
`plus_one(five)`, biến `x` trong thân của `plus_one` sẽ có
giá trị `Some(5)`. Sau đó chúng ta so sánh nó với từng match arm:

```rust
            None => None,
```

Giá trị `Some(5)` không khớp với pattern `None`, nên chúng ta tiếp tục tới
arm tiếp theo:

```rust
            Some(i) => Some(i + 1),
```

`Some(5)` có khớp với `Some(i)` không? Có! Chúng ta có cùng variant. `i`
bind với giá trị chứa trong `Some`, nên `i` nhận giá trị `5`. Code trong
match arm sau đó được thực thi, nên chúng ta cộng 1 vào giá trị của `i` và tạo một
giá trị `Some` mới với tổng là `6` bên trong.

Giờ hãy xem lời gọi thứ hai của `plus_one` trong Listing 6-5, nơi `x` là
`None`. Chúng ta đi vào `match` và so sánh với arm đầu tiên:

```rust
            None => None,
```

Nó khớp! Không có giá trị nào để cộng vào, nên chương trình dừng lại và trả về
giá trị `None` ở phía bên phải của `=>`. Vì arm đầu tiên đã khớp, không có
arm nào khác được so sánh nữa.

Kết hợp `match` và enum hữu ích trong rất nhiều tình huống. Bạn sẽ thấy
pattern này rất nhiều trong code Rust: `match` trên một enum, bind một biến với
dữ liệu bên trong, rồi thực thi code dựa trên nó. Ban đầu thì hơi khó, nhưng
một khi đã quen, bạn sẽ ước gì mọi ngôn ngữ đều có nó. Nó
luôn là tính năng được người dùng yêu thích.

### Match phải đầy đủ (exhaustive)

Còn một khía cạnh khác của `match` mà chúng ta cần thảo luận: Pattern của các arm phải
bao phủ mọi khả năng. Hãy xem phiên bản này của hàm `plus_one`,
có một bug và sẽ không compile được:

```rust
    fn plus_one(x: Option<i32>) -> Option<i32> {
        match x {
            Some(i) => Some(i + 1),
        }
    }
```

Chúng ta đã không xử lý trường hợp `None`, nên đoạn code này sẽ gây ra bug. May mắn thay, đó
là một bug mà Rust biết cách bắt. Nếu cố compile đoạn code này, chúng ta sẽ nhận được
lỗi sau:

```console
$ cargo run
   Compiling enums v0.1.0 (file:///projects/enums)
error[E0004]: non-exhaustive patterns: `None` not covered
 --> src/main.rs:3:15
  |
3 |         match x {
  |               ^ pattern `None` not covered
  |
note: `Option<i32>` defined here
 --> /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/option.rs:598:0
 ::: /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/option.rs:602:4
  |
  = note: not covered
  = note: the matched value is of type `Option<i32>`
help: ensure that all possible cases are being handled by adding a match arm with a wildcard pattern or an explicit pattern as shown
  |
4 ~             Some(i) => Some(i + 1),
5 ~             None => todo!(),
  |

For more information about this error, try `rustc --explain E0004`.
error: could not compile `enums` (bin "enums") due to 1 previous error
```

Rust biết rằng chúng ta chưa bao phủ mọi trường hợp có thể xảy ra và thậm chí còn biết
chúng ta đã quên pattern nào! Match trong Rust là *exhaustive* (đầy đủ): Chúng ta phải xử lý hết mọi
khả năng thì code mới hợp lệ. Đặc biệt trong trường hợp
`Option<T>`, khi Rust ngăn chúng ta quên xử lý tường minh trường hợp
`None`, nó bảo vệ chúng ta khỏi việc giả định rằng mình có một giá trị trong khi có thể
là null, nhờ đó khiến sai lầm tỷ đô đã thảo luận trước đó trở nên không thể xảy ra.

### Pattern bắt tất cả (Catch-All) và placeholder `_`

Dùng enum, chúng ta cũng có thể thực hiện hành động đặc biệt cho một vài giá trị cụ thể, nhưng
với tất cả các giá trị khác thì thực hiện một hành động mặc định. Hãy tưởng tượng chúng ta đang implement một trò chơi
mà trong đó, nếu bạn tung xúc xắc được 3, người chơi của bạn không di chuyển mà thay vào đó
được một chiếc mũ mới thật đẹp. Nếu bạn tung được 7, người chơi của bạn mất một chiếc mũ đẹp. Với tất cả
các giá trị khác, người chơi của bạn di chuyển số ô tương ứng trên bàn cờ. Đây là
một `match` implement logic đó, với kết quả tung xúc xắc
được hardcode thay vì là một giá trị ngẫu nhiên, và tất cả logic khác được biểu diễn bằng
các hàm không có thân, vì việc thực sự implement chúng nằm ngoài phạm vi của
ví dụ này:

```rust
    let dice_roll = 9;
    match dice_roll {
        3 => add_fancy_hat(),
        7 => remove_fancy_hat(),
        other => move_player(other),
    }

    fn add_fancy_hat() {}
    fn remove_fancy_hat() {}
    fn move_player(num_spaces: u8) {}
```

Với hai arm đầu tiên, pattern là các giá trị literal `3` và `7`. Với
arm cuối cùng bao phủ mọi giá trị khả dĩ còn lại, pattern là
biến mà chúng ta chọn đặt tên là `other`. Code chạy cho arm `other`
dùng biến đó bằng cách truyền nó vào hàm `move_player`.

Đoạn code này compile được, dù chúng ta chưa liệt kê tất cả các giá trị có thể có của một
`u8`, vì pattern cuối cùng sẽ khớp với mọi giá trị không được liệt kê
cụ thể. Pattern bắt tất cả này đáp ứng yêu cầu rằng `match` phải
exhaustive. Lưu ý rằng chúng ta phải đặt arm bắt tất cả ở cuối cùng vì các
pattern được đánh giá theo thứ tự. Nếu đặt arm bắt tất cả sớm hơn, các
arm khác sẽ không bao giờ chạy, nên Rust sẽ cảnh báo nếu chúng ta thêm arm sau một
arm bắt tất cả!

Rust cũng có một pattern chúng ta có thể dùng khi muốn bắt tất cả nhưng không muốn
*dùng* giá trị trong pattern bắt tất cả: `_` là một pattern đặc biệt khớp với
mọi giá trị và không bind với giá trị đó. Điều này cho Rust biết chúng ta sẽ không
dùng giá trị đó, nên Rust sẽ không cảnh báo về biến không được sử dụng.

Hãy thay đổi luật chơi: Giờ đây, nếu bạn tung được bất kỳ số nào khác 3 hoặc
7, bạn phải tung lại. Chúng ta không còn cần dùng giá trị bắt tất cả nữa, nên
có thể đổi code để dùng `_` thay cho biến tên `other`:

```rust
    let dice_roll = 9;
    match dice_roll {
        3 => add_fancy_hat(),
        7 => remove_fancy_hat(),
        _ => reroll(),
    }

    fn add_fancy_hat() {}
    fn remove_fancy_hat() {}
    fn reroll() {}
```

Ví dụ này cũng đáp ứng yêu cầu exhaustive vì chúng ta đang tường minh
bỏ qua mọi giá trị khác ở arm cuối cùng; chúng ta không quên gì cả.

Cuối cùng, chúng ta sẽ đổi luật chơi thêm một lần nữa để không có gì khác
xảy ra trong lượt của bạn nếu bạn tung được bất kỳ số nào khác 3 hoặc 7. Chúng ta có thể diễn đạt
điều đó bằng cách dùng giá trị unit (kiểu tuple rỗng mà chúng ta đã đề cập trong phần [“Kiểu
Tuple”](ch03-02-data-types.md#the-tuple-type)) làm code đi kèm với arm `_`:

```rust
    let dice_roll = 9;
    match dice_roll {
        3 => add_fancy_hat(),
        7 => remove_fancy_hat(),
        _ => (),
    }

    fn add_fancy_hat() {}
    fn remove_fancy_hat() {}
```

Ở đây, chúng ta đang nói tường minh với Rust rằng chúng ta sẽ không dùng bất kỳ giá trị nào khác
không khớp với pattern ở các arm trước, và chúng ta không muốn chạy
code nào trong trường hợp này.

Còn nhiều điều về pattern và matching mà chúng ta sẽ đề cập trong [Chương
19](ch19-00-patterns.md). Hiện tại, chúng ta sẽ chuyển sang
cú pháp `if let`, có thể hữu ích trong những tình huống mà biểu thức `match`
hơi dài dòng.
