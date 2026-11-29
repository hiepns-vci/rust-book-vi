<!-- source: https://doc.rust-lang.org/stable/book/ch19-01-all-the-places-for-patterns.html -->

## Tất cả những nơi có thể dùng pattern

Pattern xuất hiện ở khá nhiều nơi trong Rust, và bạn đã dùng chúng rất nhiều mà không hề nhận ra! Phần này thảo luận tất cả những nơi mà pattern hợp lệ.

### Các nhánh `match`

Như đã thảo luận ở Chương 6, chúng ta dùng pattern trong các nhánh (arm) của biểu thức `match`. Về mặt hình thức, biểu thức `match` được định nghĩa gồm từ khóa `match`, một giá trị để so khớp, và một hoặc nhiều nhánh match, mỗi nhánh gồm một pattern và một biểu thức sẽ chạy nếu giá trị khớp với pattern của nhánh đó, như sau:

```
match VALUE {
    PATTERN => EXPRESSION,
    PATTERN => EXPRESSION,
    PATTERN => EXPRESSION,
}
```

Ví dụ, đây là biểu thức `match` từ Listing 6-5 so khớp trên một giá trị `Option<i32>` trong biến `x`:

```rust
match x {
    None => None,
    Some(i) => Some(i + 1),
}
```

Các pattern trong biểu thức `match` này là `None` và `Some(i)` ở bên trái mỗi mũi tên.

Một yêu cầu đối với biểu thức `match` là chúng phải vét cạn (exhaustive), theo nghĩa là mọi khả năng của giá trị trong biểu thức `match` đều phải được xử lý. Một cách để đảm bảo bạn đã bao phủ mọi khả năng là đặt một pattern bắt-tất-cả (catch-all) ở nhánh cuối cùng: ví dụ, một tên biến khớp với bất kỳ giá trị nào thì không bao giờ thất bại và do đó bao phủ mọi trường hợp còn lại.

Pattern đặc biệt `_` sẽ khớp với mọi thứ, nhưng nó không bao giờ bind vào một biến, nên nó thường được dùng ở nhánh match cuối cùng. Pattern `_` có thể hữu ích khi, chẳng hạn, bạn muốn bỏ qua mọi giá trị không được chỉ định. Chúng ta sẽ tìm hiểu pattern `_` chi tiết hơn trong phần [“Bỏ qua giá trị trong một pattern”](ch19-03-pattern-syntax.md#ignoring-values-in-a-pattern) ở phía sau chương này.

### Câu lệnh `let`

Trước chương này, chúng ta mới chỉ thảo luận rõ ràng về việc dùng pattern với `match` và `if let`, nhưng thực tế chúng ta cũng đã dùng pattern ở những nơi khác, bao gồm trong câu lệnh `let`. Ví dụ, hãy xem phép gán biến đơn giản này với `let`:

```rust
let x = 5;
```

Mỗi lần bạn dùng một câu lệnh `let` như thế này là bạn đang dùng pattern, dù có thể bạn không nhận ra! Nói một cách hình thức hơn, một câu lệnh `let` trông như sau:

```
let PATTERN = EXPRESSION;
```

Trong những câu lệnh như `let x = 5;` với một tên biến ở vị trí PATTERN, tên biến đó chỉ là một dạng pattern đặc biệt đơn giản. Rust so sánh biểu thức với pattern và gán bất kỳ tên nào nó tìm thấy. Vì vậy, trong ví dụ `let x = 5;`, `x` là một pattern có nghĩa là “bind thứ khớp ở đây vào biến `x`.” Vì tên `x` là toàn bộ pattern, pattern này thực chất có nghĩa là “bind mọi thứ vào biến `x`, bất kể giá trị là gì.”

Để thấy rõ hơn khía cạnh so khớp pattern của `let`, hãy xem Listing 19-1, sử dụng một pattern với `let` để destructure (phân rã) một tuple.

```rust
    let (x, y, z) = (1, 2, 3);
```

[Listing 19-1](#listing-19-1): Dùng một pattern để destructure một tuple và tạo ba biến cùng lúc

Ở đây, chúng ta so khớp một tuple với một pattern. Rust so sánh giá trị `(1, 2, 3)` với pattern `(x, y, z)` và thấy rằng giá trị khớp với pattern—tức là, nó thấy số phần tử ở cả hai bên bằng nhau—nên Rust bind `1` vào `x`, `2` vào `y`, và `3` vào `z`. Bạn có thể coi pattern tuple này như việc lồng ba pattern biến riêng lẻ bên trong nó.

Nếu số phần tử trong pattern không khớp với số phần tử trong tuple, type tổng thể sẽ không khớp và chúng ta sẽ gặp lỗi compiler. Ví dụ, Listing 19-2 cho thấy một nỗ lực destructure một tuple có ba phần tử vào hai biến, điều này sẽ không hoạt động.

```rust
    let (x, y) = (1, 2, 3);
```

[Listing 19-2](#listing-19-2): Xây dựng sai một pattern có số biến không khớp với số phần tử trong tuple

Cố gắng biên dịch đoạn code này sẽ dẫn đến lỗi type sau:

```console
$ cargo run
   Compiling patterns v0.1.0 (file:///projects/patterns)
error[E0308]: mismatched types
 --> src/main.rs:2:9
  |
2 |     let (x, y) = (1, 2, 3);
  |         ^^^^^^   --------- this expression has type `({integer}, {integer}, {integer})`
  |         |
  |         expected a tuple with 3 elements, found one with 2 elements
  |
  = note: expected tuple `({integer}, {integer}, {integer})`
             found tuple `(_, _)`

For more information about this error, try `rustc --explain E0308`.
error: could not compile `patterns` (bin "patterns") due to 1 previous error
```

Để sửa lỗi, chúng ta có thể bỏ qua một hoặc nhiều giá trị trong tuple bằng `_` hoặc `..`, như bạn sẽ thấy trong phần [“Bỏ qua giá trị trong một pattern”](ch19-03-pattern-syntax.md#ignoring-values-in-a-pattern). Nếu vấn đề là chúng ta có quá nhiều biến trong pattern, giải pháp là làm cho các type khớp nhau bằng cách bỏ bớt biến sao cho số biến bằng số phần tử trong tuple.

### Biểu thức điều kiện `if let`

Ở Chương 6, chúng ta đã thảo luận cách dùng biểu thức `if let` chủ yếu như một cách viết ngắn gọn hơn tương đương với một `match` chỉ khớp một trường hợp. Tùy chọn, `if let` có thể có một `else` tương ứng chứa code để chạy nếu pattern trong `if let` không khớp.

Listing 19-3 cho thấy cũng có thể kết hợp tự do các biểu thức `if let`, `else if`, và `else if let`. Làm như vậy cho chúng ta linh hoạt hơn so với một biểu thức `match`, trong đó chúng ta chỉ có thể biểu đạt một giá trị để so sánh với các pattern. Ngoài ra, Rust không yêu cầu các điều kiện trong một chuỗi các nhánh `if let`, `else if`, và `else if let` phải liên quan đến nhau.

Code trong Listing 19-3 xác định màu nền cho bạn dựa trên một loạt kiểm tra cho nhiều điều kiện. Trong ví dụ này, chúng ta đã tạo các biến với giá trị được hardcode mà một chương trình thực tế có thể nhận từ đầu vào của người dùng.

Tên file: src/main.rs

```rust
fn main() {
    let favorite_color: Option<&str> = None;
    let is_tuesday = false;
    let age: Result<u8, _> = "34".parse();

    if let Some(color) = favorite_color {
        println!("Using your favorite color, {color}, as the background");
    } else if is_tuesday {
        println!("Tuesday is green day!");
    } else if let Ok(age) = age {
        if age > 30 {
            println!("Using purple as the background color");
        } else {
            println!("Using orange as the background color");
        }
    } else {
        println!("Using blue as the background color");
    }
}
```

[Listing 19-3](#listing-19-3): Kết hợp `if let`, `else if`, `else if let`, và `else`

Nếu người dùng chỉ định một màu yêu thích, màu đó được dùng làm màu nền. Nếu không có màu yêu thích nào được chỉ định và hôm nay là thứ Ba, màu nền là xanh lá. Ngược lại, nếu người dùng chỉ định tuổi của họ dưới dạng chuỗi và chúng ta có thể parse nó thành số thành công, màu sẽ là tím hoặc cam tùy theo giá trị của số đó. Nếu không điều kiện nào ở trên áp dụng, màu nền là xanh dương.

Cấu trúc điều kiện này cho phép chúng ta hỗ trợ những yêu cầu phức tạp. Với các giá trị được hardcode ở đây, ví dụ này sẽ in ra `Using purple as the background color`.

Bạn có thể thấy rằng `if let` cũng có thể tạo ra các biến mới shadow (che khuất) các biến hiện có theo cùng cách mà các nhánh `match` làm được: dòng `if let Ok(age) = age` tạo ra một biến `age` mới chứa giá trị bên trong variant `Ok`, shadow biến `age` hiện có. Điều này có nghĩa là chúng ta cần đặt điều kiện `if age > 30` bên trong block đó: chúng ta không thể kết hợp hai điều kiện này thành `if let Ok(age) = age && age > 30`. Biến `age` mới mà chúng ta muốn so sánh với 30 chưa hợp lệ cho đến khi scope mới bắt đầu bằng dấu ngoặc nhọn.

Nhược điểm của việc dùng biểu thức `if let` là compiler không kiểm tra tính vét cạn, trong khi với biểu thức `match` thì có. Nếu chúng ta bỏ block `else` cuối cùng và do đó bỏ sót việc xử lý một số trường hợp, compiler sẽ không cảnh báo chúng ta về lỗi logic có thể xảy ra.

### Vòng lặp điều kiện `while let`

Tương tự về cấu trúc với `if let`, vòng lặp điều kiện `while let` cho phép một vòng lặp `while` chạy chừng nào một pattern còn tiếp tục khớp. Trong Listing 19-4, chúng ta minh họa một vòng lặp `while let` chờ các message được gửi giữa các thread, nhưng trong trường hợp này là kiểm tra một `Result` thay vì một `Option`.

```rust
    let (tx, rx) = std::sync::mpsc::channel();
    std::thread::spawn(move || {
        for val in [1, 2, 3] {
            tx.send(val).unwrap();
        }
    });

    while let Ok(value) = rx.recv() {
        println!("{value}");
    }
```

[Listing 19-4](#listing-19-4): Dùng vòng lặp `while let` để in giá trị chừng nào `rx.recv()` còn trả về `Ok`

Ví dụ này in ra `1`, `2`, rồi `3`. Method `recv` lấy message đầu tiên ra khỏi phía nhận (receiver) của channel và trả về một `Ok(value)`. Khi lần đầu thấy `recv` ở Chương 16, chúng ta đã unwrap lỗi trực tiếp, hoặc tương tác với nó như một iterator bằng vòng lặp `for`. Tuy nhiên, như Listing 19-4 cho thấy, chúng ta cũng có thể dùng `while let`, vì method `recv` trả về một `Ok` mỗi lần có message đến, chừng nào phía gửi (sender) còn tồn tại, và sau đó tạo ra một `Err` khi phía gửi ngắt kết nối.

### Vòng lặp `for`

Trong một vòng lặp `for`, giá trị đứng ngay sau từ khóa `for` là một pattern. Ví dụ, trong `for x in y`, `x` là pattern. Listing 19-5 minh họa cách dùng một pattern trong vòng lặp `for` để destructure, hay tách rời, một tuple như một phần của vòng lặp `for`.

```rust
    let v = vec!['a', 'b', 'c'];

    for (index, value) in v.iter().enumerate() {
        println!("{value} is at index {index}");
    }
```

[Listing 19-5](#listing-19-5): Dùng một pattern trong vòng lặp `for` để destructure một tuple

Code trong Listing 19-5 sẽ in ra như sau:

```console
$ cargo run
   Compiling patterns v0.1.0 (file:///projects/patterns)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.52s
     Running `target/debug/patterns`
a is at index 0
b is at index 1
c is at index 2
```

Chúng ta biến đổi một iterator bằng method `enumerate` để nó tạo ra một giá trị cùng chỉ số (index) của giá trị đó, được đặt vào một tuple. Giá trị đầu tiên được tạo ra là tuple `(0, 'a')`. Khi giá trị này được so khớp với pattern `(index, value)`, index sẽ là `0` và value sẽ là `'a'`, in ra dòng đầu tiên của output.

### Tham số hàm

Tham số hàm cũng có thể là pattern. Code trong Listing 19-6, khai báo một hàm tên `foo` nhận một tham số tên `x` có type `i32`, giờ hẳn đã trông quen thuộc.

```rust
fn foo(x: i32) {
    // code goes here
}
```

[Listing 19-6](#listing-19-6): Một chữ ký hàm sử dụng pattern trong tham số

Phần `x` chính là một pattern! Giống như đã làm với `let`, chúng ta có thể so khớp một tuple trong đối số của hàm với pattern. Listing 19-7 tách các giá trị trong một tuple khi chúng ta truyền nó vào một hàm.

Tên file: src/main.rs

```rust
fn print_coordinates(&(x, y): &(i32, i32)) {
    println!("Current location: ({x}, {y})");
}

fn main() {
    let point = (3, 5);
    print_coordinates(&point);
}
```

[Listing 19-7](#listing-19-7): Một hàm có tham số destructure một tuple

Code này in ra `Current location: (3, 5)`. Các giá trị `&(3, 5)` khớp với pattern `&(x, y)`, nên `x` là giá trị `3` và `y` là giá trị `5`.

Chúng ta cũng có thể dùng pattern trong danh sách tham số của closure giống như trong danh sách tham số của hàm, vì closure tương tự như hàm, như đã thảo luận ở Chương 13.

Đến đây, bạn đã thấy một số cách dùng pattern, nhưng pattern không hoạt động giống nhau ở mọi nơi chúng ta có thể dùng chúng. Ở một số nơi, pattern phải là irrefutable (không thể bác bỏ); trong những trường hợp khác, chúng có thể là refutable (có thể bác bỏ). Chúng ta sẽ thảo luận hai khái niệm này tiếp theo.
