<!-- source: https://doc.rust-lang.org/stable/book/ch06-03-if-let.html -->

## Điều khiển luồng ngắn gọn với `if let` và `let...else`

Cú pháp `if let` cho phép bạn kết hợp `if` và `let` thành một cách ít dài dòng hơn để
xử lý các giá trị khớp với một pattern trong khi bỏ qua phần còn lại. Hãy xem
chương trình trong Listing 6-6 thực hiện match trên một giá trị `Option<u8>` trong
biến `config_max` nhưng chỉ muốn thực thi code nếu giá trị đó là variant `Some`.

```rust
    let config_max = Some(3u8);
    match config_max {
        Some(max) => println!("The maximum is configured to be {max}"),
        _ => (),
    }
```

[Listing 6-6](#listing-6-6): Một `match` chỉ quan tâm tới việc thực thi code khi giá trị là `Some`

Nếu giá trị là `Some`, chúng ta in ra giá trị trong variant `Some` bằng cách bind
giá trị đó với biến `max` trong pattern. Chúng ta không muốn làm gì
với giá trị `None`. Để thỏa mãn biểu thức `match`, chúng ta phải thêm `_ => ()` sau khi xử lý chỉ một variant, đây là đoạn code boilerplate gây phiền phức khi
phải thêm vào.

Thay vào đó, chúng ta có thể viết điều này ngắn gọn hơn bằng `if let`. Đoạn
code sau hoạt động giống hệt `match` trong Listing 6-6:

```rust
    let config_max = Some(3u8);
    if let Some(max) = config_max {
        println!("The maximum is configured to be {max}");
    }
```

Cú pháp `if let` nhận một pattern và một biểu thức được phân tách bởi một dấu
bằng. Nó hoạt động giống như một `match`, trong đó biểu thức được đưa cho
`match` và pattern là arm đầu tiên của nó. Trong trường hợp này, pattern là
`Some(max)`, và `max` bind với giá trị bên trong `Some`. Khi đó chúng ta có thể
dùng `max` trong thân khối `if let` theo cách giống như đã dùng `max` trong
arm `match` tương ứng. Code trong khối `if let` chỉ chạy nếu
giá trị khớp với pattern.

Dùng `if let` nghĩa là gõ ít hơn, thụt lề ít hơn và ít code boilerplate hơn.
Tuy nhiên, bạn mất đi việc kiểm tra exhaustive mà `match` áp đặt, vốn đảm bảo rằng
bạn không quên xử lý trường hợp nào. Việc chọn giữa `match` và `if let` phụ thuộc vào việc bạn đang làm gì trong tình huống cụ thể và liệu
việc có được sự ngắn gọn có đáng để đánh đổi việc mất kiểm tra exhaustive hay không.

Nói cách khác, bạn có thể nghĩ về `if let` như syntax sugar cho một `match`
chạy code khi giá trị khớp với một pattern rồi bỏ qua mọi giá trị khác.

Chúng ta có thể kèm một `else` với `if let`. Khối code đi kèm với
`else` giống như khối code sẽ đi kèm với trường hợp `_` trong
biểu thức `match` tương đương với `if let` và `else`. Hãy nhớ lại
định nghĩa enum `Coin` trong Listing 6-4, nơi variant `Quarter` cũng chứa một
giá trị `UsState`. Nếu muốn đếm tất cả các đồng xu không phải quarter mà chúng ta thấy, đồng thời
thông báo bang của các đồng quarter, chúng ta có thể làm điều đó với một biểu thức `match`,
như sau:

```rust
    let mut count = 0;
    match coin {
        Coin::Quarter(state) => println!("State quarter from {state:?}!"),
        _ => count += 1,
    }
```

Hoặc chúng ta có thể dùng một biểu thức `if let` và `else`, như sau:

```rust
    let mut count = 0;
    if let Coin::Quarter(state) = coin {
        println!("State quarter from {state:?}!");
    } else {
        count += 1;
    }
```

## Đi trên “con đường suôn sẻ” (Happy Path) với `let...else`

Một pattern phổ biến là thực hiện một phép tính nào đó khi có giá trị và
trả về một giá trị mặc định trong trường hợp ngược lại. Tiếp tục với ví dụ về đồng xu có
giá trị `UsState`, nếu muốn nói điều gì đó hài hước tùy theo độ lâu đời của
bang trên đồng quarter, chúng ta có thể thêm một method vào `UsState` để kiểm tra
tuổi của một bang, như sau:

```rust
impl UsState {
    fn existed_in(&self, year: u16) -> bool {
        match self {
            UsState::Alabama => year >= 1819,
            UsState::Alaska => year >= 1959,
            // -- snip --
        }
    }
}
```

Sau đó, chúng ta có thể dùng `if let` để match trên loại đồng xu, tạo ra một biến `state`
bên trong thân của điều kiện, như trong Listing 6-7.

```rust
fn describe_state_quarter(coin: Coin) -> Option<String> {
    if let Coin::Quarter(state) = coin {
        if state.existed_in(1900) {
            Some(format!("{state:?} is pretty old, for America!"))
        } else {
            Some(format!("{state:?} is relatively new."))
        }
    } else {
        None
    }
}
```

[Listing 6-7](#listing-6-7): Kiểm tra xem một bang đã tồn tại vào năm 1900 hay chưa bằng cách dùng các điều kiện lồng bên trong một `if let`

Cách đó hoàn thành được công việc, nhưng nó đã đẩy công việc vào trong thân của câu lệnh `if let`, và nếu công việc cần làm phức tạp hơn, có thể
khó theo dõi chính xác các nhánh ở cấp cao nhất liên quan với nhau như thế nào. Chúng ta cũng có thể
tận dụng việc biểu thức tạo ra một giá trị, để hoặc tạo ra
`state` từ `if let`, hoặc trả về sớm, như trong Listing 6-8. (Bạn cũng có thể làm
điều tương tự với `match`.)

```rust
fn describe_state_quarter(coin: Coin) -> Option<String> {
    let state = if let Coin::Quarter(state) = coin {
        state
    } else {
        return None;
    };

    if state.existed_in(1900) {
        Some(format!("{state:?} is pretty old, for America!"))
    } else {
        Some(format!("{state:?} is relatively new."))
    }
}
```

[Listing 6-8](#listing-6-8): Dùng `if let` để tạo ra một giá trị hoặc trả về sớm

Tuy vậy, cách này cũng hơi khó theo dõi theo kiểu riêng của nó! Một nhánh của `if let` tạo ra một giá trị, còn nhánh kia thì thoát hẳn khỏi hàm.

Để pattern phổ biến này được diễn đạt gọn gàng hơn, Rust có `let...else`. Cú pháp
`let...else` nhận một pattern ở bên trái và một biểu thức ở bên
phải, rất giống `if let`, nhưng nó không có nhánh `if`, chỉ có nhánh
`else`. Nếu pattern khớp, nó sẽ bind giá trị từ pattern
vào scope bên ngoài. Nếu pattern *không* khớp, chương trình sẽ đi vào
arm `else`, vốn phải trả về (return) khỏi hàm.

Trong Listing 6-9, bạn có thể thấy Listing 6-8 trông như thế nào khi dùng `let...else` thay
cho `if let`.

```rust
fn describe_state_quarter(coin: Coin) -> Option<String> {
    let Coin::Quarter(state) = coin else {
        return None;
    };

    if state.existed_in(1900) {
        Some(format!("{state:?} is pretty old, for America!"))
    } else {
        Some(format!("{state:?} is relatively new."))
    }
}
```

[Listing 6-9](#listing-6-9): Dùng `let...else` để làm rõ luồng đi qua hàm

Hãy để ý rằng theo cách này, code vẫn ở trên “con đường suôn sẻ” trong thân chính của hàm,
mà không có luồng điều khiển khác biệt đáng kể cho hai nhánh như
cách `if let` đã làm.

Nếu bạn gặp tình huống mà chương trình có logic quá dài dòng khi
diễn đạt bằng `match`, hãy nhớ rằng `if let` và `let...else` cũng có trong
hộp đồ nghề Rust của bạn.

## Tóm tắt

Giờ chúng ta đã tìm hiểu cách dùng enum để tạo các kiểu tùy chỉnh có thể là một trong
một tập các giá trị được liệt kê. Chúng ta đã cho thấy kiểu `Option<T>` của thư viện chuẩn
giúp bạn dùng hệ thống kiểu để ngăn lỗi như thế nào. Khi giá trị enum có
dữ liệu bên trong, bạn có thể dùng `match` hoặc `if let` để trích xuất và dùng những
giá trị đó, tùy thuộc vào số lượng trường hợp bạn cần xử lý.

Giờ các chương trình Rust của bạn có thể diễn đạt các khái niệm trong domain của bạn bằng struct và
enum. Tạo các kiểu tùy chỉnh để dùng trong API giúp đảm bảo an toàn kiểu (type safety): Compiler
sẽ đảm bảo các hàm của bạn chỉ nhận giá trị thuộc kiểu mà mỗi
hàm mong đợi.

Để cung cấp cho người dùng một API được tổ chức tốt, dễ
dùng và chỉ để lộ chính xác những gì người dùng cần, giờ hãy chuyển sang
module của Rust.
