<!-- source: https://doc.rust-lang.org/stable/book/ch03-05-control-flow.html -->

## Luồng điều khiển (Control Flow)

Khả năng chạy một đoạn code tùy thuộc vào việc một điều kiện có `true` hay không, và khả năng chạy lặp lại một đoạn code trong khi một điều kiện còn `true`, là những khối xây dựng cơ bản trong hầu hết các ngôn ngữ lập trình. Những cấu trúc phổ biến nhất cho phép bạn điều khiển luồng thực thi của code Rust là biểu thức `if` và vòng lặp.

### Biểu thức `if` (`if` Expressions)

Một biểu thức `if` cho phép bạn rẽ nhánh code tùy theo điều kiện. Bạn đưa ra một điều kiện và rồi phát biểu: “Nếu điều kiện này được thỏa mãn, hãy chạy khối code này. Nếu điều kiện không được thỏa mãn, đừng chạy khối code này.”

Hãy tạo một dự án mới tên là *branches* trong thư mục *projects* của bạn để tìm hiểu biểu thức `if`. Trong file *src/main.rs*, nhập nội dung sau:

Tên file: src/main.rs

```rust
fn main() {
    let number = 3;

    if number < 5 {
        println!("condition was true");
    } else {
        println!("condition was false");
    }
}
```

Mọi biểu thức `if` đều bắt đầu bằng từ khóa `if`, theo sau là một điều kiện. Trong trường hợp này, điều kiện kiểm tra xem biến `number` có giá trị nhỏ hơn 5 hay không. Chúng ta đặt khối code sẽ thực thi nếu điều kiện là `true` ngay sau điều kiện, bên trong cặp ngoặc nhọn. Các khối code gắn với điều kiện trong biểu thức `if` đôi khi được gọi là *arm* (nhánh), giống như các arm trong biểu thức `match` mà chúng ta đã thảo luận trong phần [“So sánh số đoán với số bí mật”](ch02-00-guessing-game-tutorial.md#comparing-the-guess-to-the-secret-number) ở Chương 2.

Tùy chọn, chúng ta cũng có thể thêm một biểu thức `else` — ở đây chúng ta đã chọn làm vậy — để cung cấp cho chương trình một khối code thay thế để thực thi nếu điều kiện được tính ra `false`. Nếu bạn không cung cấp biểu thức `else` và điều kiện là `false`, chương trình sẽ đơn giản bỏ qua khối `if` và chuyển sang đoạn code tiếp theo.

Hãy thử chạy đoạn code này; bạn sẽ thấy output sau:

```console
$ cargo run
   Compiling branches v0.1.0 (file:///projects/branches)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.31s
     Running `target/debug/branches`
condition was true
```

Hãy thử thay đổi giá trị của `number` thành một giá trị khiến điều kiện là `false` để xem điều gì xảy ra:

```rust
    let number = 7;
```

Chạy lại chương trình và xem output:

```console
$ cargo run
   Compiling branches v0.1.0 (file:///projects/branches)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.31s
     Running `target/debug/branches`
condition was false
```

Cũng cần lưu ý rằng điều kiện trong đoạn code này *bắt buộc* phải là một `bool`. Nếu điều kiện không phải là `bool`, chúng ta sẽ gặp lỗi. Ví dụ, hãy thử chạy đoạn code sau:

Tên file: src/main.rs

```rust
fn main() {
    let number = 3;

    if number {
        println!("number was three");
    }
}
```

Lần này điều kiện `if` được tính ra giá trị `3`, và Rust báo lỗi:

```console
$ cargo run
   Compiling branches v0.1.0 (file:///projects/branches)
error[E0308]: mismatched types
 --> src/main.rs:4:8
  |
4 |     if number {
  |        ^^^^^^ expected `bool`, found integer

For more information about this error, try `rustc --explain E0308`.
error: could not compile `branches` (bin "branches") due to 1 previous error
```

Lỗi này cho biết Rust mong đợi một `bool` nhưng lại nhận được một số nguyên. Không giống các ngôn ngữ như Ruby và JavaScript, Rust sẽ không tự động cố chuyển các kiểu không phải Boolean sang Boolean. Bạn phải viết tường minh và luôn cung cấp cho `if` một Boolean làm điều kiện. Ví dụ, nếu chúng ta muốn khối code `if` chỉ chạy khi một số khác `0`, chúng ta có thể đổi biểu thức `if` thành như sau:

Tên file: src/main.rs

```rust
fn main() {
    let number = 3;

    if number != 0 {
        println!("number was something other than zero");
    }
}
```

Chạy đoạn code này sẽ in ra `number was something other than zero`.

#### Xử lý nhiều điều kiện với `else if` (Handling Multiple Conditions with `else if`)

Bạn có thể dùng nhiều điều kiện bằng cách kết hợp `if` và `else` trong một biểu thức `else if`. Ví dụ:

Tên file: src/main.rs

```rust
fn main() {
    let number = 6;

    if number % 4 == 0 {
        println!("number is divisible by 4");
    } else if number % 3 == 0 {
        println!("number is divisible by 3");
    } else if number % 2 == 0 {
        println!("number is divisible by 2");
    } else {
        println!("number is not divisible by 4, 3, or 2");
    }
}
```

Chương trình này có bốn nhánh khả dĩ có thể đi vào. Sau khi chạy nó, bạn sẽ thấy output sau:

```console
$ cargo run
   Compiling branches v0.1.0 (file:///projects/branches)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.31s
     Running `target/debug/branches`
number is divisible by 3
```

Khi chương trình này thực thi, nó lần lượt kiểm tra từng biểu thức `if` và thực thi thân đầu tiên có điều kiện được tính ra `true`. Lưu ý rằng mặc dù 6 chia hết cho 2, chúng ta không thấy output `number is divisible by 2`, cũng không thấy dòng chữ `number is not divisible by 4, 3, or 2` từ khối `else`. Đó là vì Rust chỉ thực thi khối ứng với điều kiện `true` đầu tiên, và một khi đã tìm thấy, nó thậm chí không kiểm tra các điều kiện còn lại.

Dùng quá nhiều biểu thức `else if` có thể làm code của bạn rối rắm, vì vậy nếu bạn có nhiều hơn một, có lẽ bạn nên refactor code. Chương 6 mô tả một cấu trúc rẽ nhánh mạnh mẽ của Rust tên là `match` dành cho những trường hợp này.

#### Dùng `if` trong câu lệnh `let` (Using `if` in a `let` Statement)

Vì `if` là một biểu thức, chúng ta có thể dùng nó ở vế phải của câu lệnh `let` để gán kết quả cho một biến, như trong Listing 3-2.

Tên file: src/main.rs

```rust
fn main() {
    let condition = true;
    let number = if condition { 5 } else { 6 };

    println!("The value of number is: {number}");
}
```

[Listing 3-2](#listing-3-2): Gán kết quả của một biểu thức `if` cho một biến

Biến `number` sẽ được gán một giá trị dựa trên kết quả của biểu thức `if`. Hãy chạy đoạn code này để xem điều gì xảy ra:

```console
$ cargo run
   Compiling branches v0.1.0 (file:///projects/branches)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.30s
     Running `target/debug/branches`
The value of number is: 5
```

Hãy nhớ rằng các khối code được tính ra giá trị của biểu thức cuối cùng bên trong chúng, và bản thân các con số cũng là biểu thức. Trong trường hợp này, giá trị của toàn bộ biểu thức `if` phụ thuộc vào khối code nào được thực thi. Điều này có nghĩa là các giá trị có khả năng là kết quả từ mỗi arm của `if` phải cùng kiểu; trong Listing 3-2, kết quả của cả arm `if` lẫn arm `else` đều là số nguyên `i32`. Nếu các kiểu không khớp nhau, như trong ví dụ sau, chúng ta sẽ gặp lỗi:

Tên file: src/main.rs

```rust
fn main() {
    let condition = true;

    let number = if condition { 5 } else { "six" };

    println!("The value of number is: {number}");
}
```

Khi chúng ta cố biên dịch đoạn code này, chúng ta sẽ gặp lỗi. Các arm `if` và `else` có kiểu giá trị không tương thích với nhau, và Rust chỉ ra chính xác chỗ có vấn đề trong chương trình:

```console
$ cargo run
   Compiling branches v0.1.0 (file:///projects/branches)
error[E0308]: `if` and `else` have incompatible types
 --> src/main.rs:4:44
  |
4 |     let number = if condition { 5 } else { "six" };
  |                                 -          ^^^^^ expected integer, found `&str`
  |                                 |
  |                                 expected because of this

For more information about this error, try `rustc --explain E0308`.
error: could not compile `branches` (bin "branches") due to 1 previous error
```

Biểu thức trong khối `if` được tính ra một số nguyên, còn biểu thức trong khối `else` được tính ra một chuỗi. Điều này sẽ không hoạt động, vì biến phải có một kiểu duy nhất, và Rust cần biết chắc chắn tại compile time biến `number` có kiểu gì. Biết kiểu của `number` cho phép compiler xác minh rằng kiểu đó hợp lệ ở mọi nơi chúng ta dùng `number`. Rust sẽ không thể làm vậy nếu kiểu của `number` chỉ được xác định tại runtime; compiler sẽ phức tạp hơn và đưa ra ít đảm bảo hơn về code nếu nó phải theo dõi nhiều kiểu giả định cho bất kỳ biến nào.

### Lặp lại với vòng lặp (Repetition with Loops)

Việc thực thi một khối code nhiều hơn một lần thường rất hữu ích. Cho nhiệm vụ này, Rust cung cấp một số loại *vòng lặp* (loop), sẽ chạy qua đoạn code bên trong thân vòng lặp đến cuối rồi lập tức quay lại bắt đầu từ đầu. Để thử nghiệm với vòng lặp, hãy tạo một dự án mới tên là *loops*.

Rust có ba loại vòng lặp: `loop`, `while` và `for`. Hãy thử từng loại một.

#### Lặp lại code với `loop` (Repeating Code with `loop`)

Từ khóa `loop` bảo Rust thực thi một khối code lặp đi lặp lại mãi mãi hoặc cho đến khi bạn ra lệnh tường minh cho nó dừng lại.

Ví dụ, hãy sửa file *src/main.rs* trong thư mục *loops* của bạn thành như sau:

Tên file: src/main.rs

```rust
fn main() {
    loop {
        println!("again!");
    }
}
```

Khi chạy chương trình này, chúng ta sẽ thấy `again!` được in ra liên tục cho đến khi chúng ta dừng chương trình một cách thủ công. Hầu hết các terminal hỗ trợ phím tắt
`ctrl`-`C` để ngắt một chương trình bị kẹt trong vòng lặp vô tận. Hãy thử xem:

```console
$ cargo run
   Compiling loops v0.1.0 (file:///projects/loops)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.08s
     Running `target/debug/loops`
again!
again!
again!
again!
^Cagain!
```

Ký hiệu `^C` biểu thị vị trí bạn đã nhấn `ctrl`-`C`.

Bạn có thể thấy hoặc không thấy chữ `again!` được in ra sau `^C`, tùy thuộc vào việc code đang ở đâu trong vòng lặp khi nó nhận được tín hiệu ngắt.

May mắn thay, Rust cũng cung cấp một cách để thoát khỏi vòng lặp bằng code. Bạn có thể đặt từ khóa `break` bên trong vòng lặp để báo cho chương trình biết khi nào dừng thực thi vòng lặp. Hãy nhớ lại rằng chúng ta đã làm điều này trong trò chơi đoán số ở phần [“Thoát sau khi đoán đúng”](ch02-00-guessing-game-tutorial.md#quitting-after-a-correct-guess) của Chương 2 để thoát chương trình khi người dùng thắng trò chơi bằng cách đoán đúng số.

Chúng ta cũng đã dùng `continue` trong trò chơi đoán số; trong một vòng lặp, nó bảo chương trình bỏ qua phần code còn lại trong lần lặp hiện tại và chuyển sang lần lặp tiếp theo.

#### Trả về giá trị từ vòng lặp (Returning Values from Loops)

Một trong những công dụng của `loop` là thử lại một thao tác mà bạn biết có thể thất bại, chẳng hạn như kiểm tra xem một thread đã hoàn thành công việc của nó chưa. Bạn cũng có thể cần truyền kết quả của thao tác đó ra khỏi vòng lặp cho phần code còn lại. Để làm vậy, bạn có thể thêm giá trị muốn trả về sau biểu thức `break` mà bạn dùng để dừng vòng lặp; giá trị đó sẽ được trả về ra khỏi vòng lặp để bạn có thể sử dụng, như ở đây:

```rust
fn main() {
    let mut counter = 0;

    let result = loop {
        counter += 1;

        if counter == 10 {
            break counter * 2;
        }
    };

    println!("The result is {result}");
}
```

Trước vòng lặp, chúng ta khai báo một biến tên là `counter` và khởi tạo nó bằng `0`. Sau đó, chúng ta khai báo một biến tên là `result` để giữ giá trị được trả về từ vòng lặp. Ở mỗi lần lặp, chúng ta cộng `1` vào biến `counter`, rồi kiểm tra xem `counter` có bằng `10` không. Khi bằng, chúng ta dùng từ khóa `break` với giá trị `counter * 2`. Sau vòng lặp, chúng ta dùng dấu chấm phẩy để kết thúc câu lệnh gán giá trị cho `result`. Cuối cùng, chúng ta in ra giá trị trong `result`, trong trường hợp này là `20`.

Bạn cũng có thể `return` từ bên trong một vòng lặp. Trong khi `break` chỉ thoát khỏi vòng lặp hiện tại, `return` luôn thoát khỏi hàm hiện tại.

#### Phân biệt bằng nhãn vòng lặp (Disambiguating with Loop Labels)

Nếu bạn có vòng lặp lồng trong vòng lặp, `break` và `continue` áp dụng cho vòng lặp trong cùng tại vị trí đó. Bạn có thể tùy chọn chỉ định một *loop label* (nhãn vòng lặp) cho một vòng lặp, rồi dùng nó với `break` hoặc `continue` để chỉ định rằng các từ khóa đó áp dụng cho vòng lặp được gắn nhãn thay vì vòng lặp trong cùng. Loop label phải bắt đầu bằng một dấu nháy đơn. Đây là một ví dụ với hai vòng lặp lồng nhau:

```rust
fn main() {
    let mut count = 0;
    'counting_up: loop {
        println!("count = {count}");
        let mut remaining = 10;

        loop {
            println!("remaining = {remaining}");
            if remaining == 9 {
                break;
            }
            if count == 2 {
                break 'counting_up;
            }
            remaining -= 1;
        }

        count += 1;
    }
    println!("End count = {count}");
}
```

Vòng lặp ngoài có nhãn `'counting_up`, và nó sẽ đếm tăng từ 0 đến 2. Vòng lặp trong không có nhãn đếm giảm từ 10 xuống 9. Lệnh `break` đầu tiên không chỉ định nhãn sẽ chỉ thoát khỏi vòng lặp trong. Câu lệnh `break 'counting_up;` sẽ thoát khỏi vòng lặp ngoài. Đoạn code này in ra:

```console
$ cargo run
   Compiling loops v0.1.0 (file:///projects/loops)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.58s
     Running `target/debug/loops`
count = 0
remaining = 10
remaining = 9
count = 1
remaining = 10
remaining = 9
count = 2
remaining = 10
End count = 2
```

#### Đơn giản hóa vòng lặp có điều kiện với while (Streamlining Conditional Loops with while)

Một chương trình thường cần đánh giá một điều kiện bên trong vòng lặp. Trong khi điều kiện còn `true`, vòng lặp tiếp tục chạy. Khi điều kiện không còn `true` nữa, chương trình gọi `break`, dừng vòng lặp. Có thể triển khai hành vi như vậy bằng cách kết hợp `loop`, `if`, `else` và `break`; bạn có thể thử làm điều đó ngay bây giờ trong một chương trình, nếu muốn. Tuy nhiên, pattern này phổ biến đến mức Rust có sẵn một cấu trúc ngôn ngữ dành cho nó, gọi là vòng lặp `while`. Trong Listing 3-3, chúng ta dùng `while` để lặp chương trình ba lần, mỗi lần đếm ngược một, và sau vòng lặp thì in ra một thông điệp rồi thoát.

Tên file: src/main.rs

```rust
fn main() {
    let mut number = 3;

    while number != 0 {
        println!("{number}!");

        number -= 1;
    }

    println!("LIFTOFF!!!");
}
```

[Listing 3-3](#listing-3-3): Dùng vòng lặp `while` để chạy code trong khi một điều kiện được tính ra `true`

Cấu trúc này loại bỏ rất nhiều lớp lồng nhau vốn cần thiết nếu bạn dùng `loop`, `if`, `else` và `break`, đồng thời nó rõ ràng hơn. Trong khi điều kiện được tính ra `true`, code sẽ chạy; ngược lại, nó thoát khỏi vòng lặp.

#### Lặp qua một collection với `for` (Looping Through a Collection with `for`)

Bạn có thể chọn dùng cấu trúc `while` để lặp qua các phần tử của một collection, chẳng hạn một array. Ví dụ, vòng lặp trong Listing 3-4 in ra từng phần tử trong array `a`.

Tên file: src/main.rs

```rust
fn main() {
    let a = [10, 20, 30, 40, 50];
    let mut index = 0;

    while index < 5 {
        println!("the value is: {}", a[index]);

        index += 1;
    }
}
```

[Listing 3-4](#listing-3-4): Lặp qua từng phần tử của một collection bằng vòng lặp `while`

Ở đây, code đếm tăng dần qua các phần tử trong array. Nó bắt đầu tại chỉ số `0` rồi lặp cho đến khi đạt tới chỉ số cuối cùng trong array (tức là khi `index < 5` không còn `true` nữa). Chạy đoạn code này sẽ in ra mọi phần tử trong array:

```console
$ cargo run
   Compiling loops v0.1.0 (file:///projects/loops)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.32s
     Running `target/debug/loops`
the value is: 10
the value is: 20
the value is: 30
the value is: 40
the value is: 50
```

Cả năm giá trị của array đều xuất hiện trong terminal, đúng như mong đợi. Mặc dù `index` sẽ đạt tới giá trị `5` vào một thời điểm nào đó, vòng lặp dừng thực thi trước khi cố lấy giá trị thứ sáu từ array.

Tuy nhiên, cách tiếp cận này dễ gây lỗi; chúng ta có thể khiến chương trình panic nếu giá trị chỉ số hoặc điều kiện kiểm tra không đúng. Ví dụ, nếu bạn sửa định nghĩa của array `a` để có bốn phần tử nhưng quên cập nhật điều kiện thành `while index < 4`, code sẽ panic. Nó cũng chậm, vì compiler thêm code runtime để thực hiện kiểm tra điều kiện xem chỉ số có nằm trong giới hạn của array hay không ở mỗi lần lặp.

Một lựa chọn ngắn gọn hơn là bạn có thể dùng vòng lặp `for` và thực thi một đoạn code cho mỗi phần tử trong collection. Một vòng lặp `for` trông giống như code trong Listing 3-5.

Tên file: src/main.rs

```rust
fn main() {
    let a = [10, 20, 30, 40, 50];

    for element in a {
        println!("the value is: {element}");
    }
}
```

[Listing 3-5](#listing-3-5): Lặp qua từng phần tử của một collection bằng vòng lặp `for`

Khi chạy đoạn code này, chúng ta sẽ thấy output giống như trong Listing 3-4. Quan trọng hơn, giờ đây chúng ta đã tăng độ an toàn của code và loại bỏ khả năng xảy ra bug do vượt quá phần cuối của array hoặc không đi đủ xa và bỏ sót một số phần tử. Mã máy được sinh ra từ vòng lặp `for` cũng có thể hiệu quả hơn vì chỉ số không cần phải so sánh với độ dài của array ở mỗi lần lặp.

Khi dùng vòng lặp `for`, bạn sẽ không cần nhớ phải sửa bất kỳ đoạn code nào khác nếu bạn thay đổi số lượng giá trị trong array, như bạn phải làm với cách được dùng trong Listing 3-4.

Sự an toàn và ngắn gọn của vòng lặp `for` khiến nó trở thành cấu trúc vòng lặp được dùng phổ biến nhất trong Rust. Ngay cả trong những tình huống bạn muốn chạy một đoạn code một số lần nhất định, như ví dụ đếm ngược dùng vòng lặp `while` trong Listing 3-3, hầu hết các Rustacean sẽ dùng vòng lặp `for`. Cách làm điều đó là dùng một `Range` do thư viện chuẩn cung cấp, sinh ra tất cả các số theo thứ tự bắt đầu từ một số và kết thúc trước một số khác.

Đây là cách ví dụ đếm ngược trông như thế nào khi dùng vòng lặp `for` và một method khác mà chúng ta chưa nói tới, `rev`, để đảo ngược range:

Tên file: src/main.rs

```rust
fn main() {
    for number in (1..4).rev() {
        println!("{number}!");
    }
    println!("LIFTOFF!!!");
}
```

Đoạn code này đẹp hơn một chút, phải không?

## Tổng kết (Summary)

Bạn đã làm được! Đây là một chương khá dài: Bạn đã học về biến, các kiểu dữ liệu scalar và compound, hàm, chú thích, biểu thức `if` và vòng lặp! Để thực hành các khái niệm đã thảo luận trong chương này, hãy thử viết các chương trình làm những việc sau:

- Chuyển đổi nhiệt độ giữa độ Fahrenheit và độ Celsius.
- Sinh số Fibonacci thứ *n*.
- In ra lời bài hát mừng Giáng sinh “The Twelve Days of Christmas”, tận dụng sự lặp lại trong bài hát.

Khi bạn đã sẵn sàng đi tiếp, chúng ta sẽ nói về một khái niệm trong Rust mà *thường không* tồn tại trong các ngôn ngữ lập trình khác: ownership.
