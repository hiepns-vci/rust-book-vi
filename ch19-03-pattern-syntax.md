<!-- source: https://doc.rust-lang.org/stable/book/ch19-03-pattern-syntax.html -->

## Cú pháp pattern

Trong phần này, chúng ta tập hợp tất cả cú pháp hợp lệ trong pattern và thảo luận lý do cũng như thời điểm bạn có thể muốn dùng từng loại.

### So khớp literal

Như bạn đã thấy ở Chương 6, bạn có thể so khớp pattern trực tiếp với các literal. Đoạn code sau đưa ra một số ví dụ:

```rust
    let x = 1;

    match x {
        1 => println!("one"),
        2 => println!("two"),
        3 => println!("three"),
        _ => println!("anything"),
    }
```

Code này in ra `one` vì giá trị trong `x` là `1`. Cú pháp này hữu ích khi bạn muốn code thực hiện một hành động nếu nó nhận được một giá trị cụ thể nhất định.

### So khớp biến có tên

Biến có tên (named variable) là các pattern irrefutable khớp với mọi giá trị, và chúng ta đã dùng chúng rất nhiều lần trong cuốn sách này. Tuy nhiên, có một điểm phức tạp khi bạn dùng biến có tên trong các biểu thức `match`, `if let`, hoặc `while let`. Vì mỗi loại biểu thức này bắt đầu một scope mới, các biến được khai báo như một phần của pattern bên trong những biểu thức này sẽ shadow các biến cùng tên ở bên ngoài cấu trúc đó, giống như với mọi biến khác. Trong Listing 19-11, chúng ta khai báo một biến tên `x` với giá trị `Some(5)` và một biến `y` với giá trị `10`. Sau đó chúng ta tạo một biểu thức `match` trên giá trị `x`. Hãy nhìn vào các pattern trong các nhánh match và `println!` ở cuối, rồi thử đoán xem code sẽ in ra gì trước khi chạy code này hoặc đọc tiếp.

Tên file: src/main.rs

```rust
    let x = Some(5);
    let y = 10;

    match x {
        Some(50) => println!("Got 50"),
        Some(y) => println!("Matched, y = {y}"),
        _ => println!("Default case, x = {x:?}"),
    }

    println!("at the end: x = {x:?}, y = {y}");
```

[Listing 19-11](#listing-19-11): Một biểu thức `match` với một nhánh tạo ra biến mới shadow biến `y` hiện có

Hãy cùng xem điều gì xảy ra khi biểu thức `match` chạy. Pattern trong nhánh match đầu tiên không khớp với giá trị đã định nghĩa của `x`, nên code tiếp tục.

Pattern trong nhánh match thứ hai tạo ra một biến mới tên `y` sẽ khớp với bất kỳ giá trị nào bên trong một giá trị `Some`. Vì chúng ta đang ở trong một scope mới bên trong biểu thức `match`, đây là một biến `y` mới, không phải biến `y` mà chúng ta khai báo ở đầu với giá trị `10`. Binding `y` mới này sẽ khớp với bất kỳ giá trị nào bên trong một `Some`, đúng là thứ chúng ta có trong `x`. Do đó, `y` mới này bind vào giá trị bên trong của `Some` trong `x`. Giá trị đó là `5`, nên biểu thức của nhánh đó được thực thi và in ra `Matched, y = 5`.

Nếu `x` là một giá trị `None` thay vì `Some(5)`, các pattern trong hai nhánh đầu sẽ không khớp, nên giá trị sẽ khớp với dấu gạch dưới. Chúng ta không tạo ra biến `x` trong pattern của nhánh gạch dưới, nên `x` trong biểu thức vẫn là `x` bên ngoài chưa bị shadow. Trong trường hợp giả định này, `match` sẽ in ra `Default case, x = None`.

Khi biểu thức `match` kết thúc, scope của nó kết thúc, và scope của `y` bên trong cũng vậy. Câu `println!` cuối cùng tạo ra `at the end: x = Some(5), y = 10`.

Để tạo một biểu thức `match` so sánh giá trị của `x` và `y` bên ngoài, thay vì tạo ra một biến mới shadow biến `y` hiện có, chúng ta sẽ cần dùng một điều kiện match guard. Chúng ta sẽ nói về match guard sau trong phần [“Thêm điều kiện với match guard”](#adding-conditionals-with-match-guards).

### So khớp nhiều pattern

Trong biểu thức `match`, bạn có thể so khớp nhiều pattern bằng cú pháp `|`, chính là toán tử *or* của pattern. Ví dụ, trong đoạn code sau, chúng ta so khớp giá trị của `x` với các nhánh match, nhánh đầu tiên có một lựa chọn *or*, nghĩa là nếu giá trị của `x` khớp với một trong hai giá trị trong nhánh đó, code của nhánh đó sẽ chạy:

```rust
    let x = 1;

    match x {
        1 | 2 => println!("one or two"),
        3 => println!("three"),
        _ => println!("anything"),
    }
```

Code này in ra `one or two`.

### So khớp một khoảng giá trị với `..=`

Cú pháp `..=` cho phép chúng ta so khớp với một khoảng giá trị bao gồm cả hai đầu (inclusive range). Trong đoạn code sau, khi một pattern khớp với bất kỳ giá trị nào nằm trong khoảng đã cho, nhánh đó sẽ được thực thi:

```rust
    let x = 5;

    match x {
        1..=5 => println!("one through five"),
        _ => println!("something else"),
    }
```

Nếu `x` là `1`, `2`, `3`, `4`, hoặc `5`, nhánh đầu tiên sẽ khớp. Cú pháp này tiện lợi hơn cho nhiều giá trị so khớp so với việc dùng toán tử `|` để diễn đạt cùng ý tưởng; nếu dùng `|`, chúng ta sẽ phải chỉ định `1 | 2 | 3 | 4 | 5`. Chỉ định một khoảng thì ngắn gọn hơn nhiều, đặc biệt nếu chúng ta muốn khớp, chẳng hạn, bất kỳ số nào trong khoảng từ 1 đến 1.000!

Compiler kiểm tra rằng khoảng không rỗng tại compile time, và vì các type duy nhất mà Rust có thể biết một khoảng có rỗng hay không là `char` và các giá trị số, nên khoảng chỉ được phép dùng với giá trị số hoặc `char`.

Đây là một ví dụ dùng khoảng các giá trị `char`:

```rust
    let x = 'c';

    match x {
        'a'..='j' => println!("early ASCII letter"),
        'k'..='z' => println!("late ASCII letter"),
        _ => println!("something else"),
    }
```

Rust có thể biết rằng `'c'` nằm trong khoảng của pattern đầu tiên và in ra `early ASCII letter`.

### Destructure để tách rời giá trị

Chúng ta cũng có thể dùng pattern để destructure struct, enum, và tuple nhằm sử dụng các phần khác nhau của những giá trị này. Hãy cùng xem qua từng loại giá trị.

#### Struct

Listing 19-12 cho thấy một struct `Point` với hai field, `x` và `y`, mà chúng ta có thể tách rời bằng một pattern với câu lệnh `let`.

Tên file: src/main.rs

```rust
struct Point {
    x: i32,
    y: i32,
}

fn main() {
    let p = Point { x: 0, y: 7 };

    let Point { x: a, y: b } = p;
    assert_eq!(0, a);
    assert_eq!(7, b);
}
```

[Listing 19-12](#listing-19-12): Destructure các field của một struct thành các biến riêng biệt

Code này tạo ra các biến `a` và `b` khớp với giá trị của các field `x` và `y` của struct `p`. Ví dụ này cho thấy tên của các biến trong pattern không nhất thiết phải trùng với tên field của struct. Tuy nhiên, việc đặt tên biến trùng với tên field là phổ biến để dễ nhớ biến nào đến từ field nào. Vì cách dùng phổ biến này, và vì viết `let Point { x: x, y: y } = p;` chứa rất nhiều sự lặp lại, Rust có một cách viết tắt cho các pattern khớp với field của struct: bạn chỉ cần liệt kê tên của field struct, và các biến được tạo ra từ pattern sẽ có cùng tên. Listing 19-13 hoạt động giống hệt code trong Listing 19-12, nhưng các biến được tạo ra trong pattern `let` là `x` và `y` thay vì `a` và `b`.

Tên file: src/main.rs

```rust
struct Point {
    x: i32,
    y: i32,
}

fn main() {
    let p = Point { x: 0, y: 7 };

    let Point { x, y } = p;
    assert_eq!(0, x);
    assert_eq!(7, y);
}
```

[Listing 19-13](#listing-19-13): Destructure các field của struct bằng cách viết tắt field struct

Code này tạo ra các biến `x` và `y` khớp với các field `x` và `y` của biến `p`. Kết quả là các biến `x` và `y` chứa các giá trị từ struct `p`.

Chúng ta cũng có thể destructure với các giá trị literal như một phần của pattern struct thay vì tạo biến cho tất cả các field. Làm như vậy cho phép chúng ta kiểm tra một số field có giá trị cụ thể hay không, đồng thời tạo biến để destructure các field còn lại.

Trong Listing 19-14, chúng ta có một biểu thức `match` chia các giá trị `Point` thành ba trường hợp: các điểm nằm ngay trên trục `x` (đúng khi `y = 0`), trên trục `y` (`x = 0`), hoặc không nằm trên trục nào.

Tên file: src/main.rs

```rust
fn main() {
    let p = Point { x: 0, y: 7 };

    match p {
        Point { x, y: 0 } => println!("On the x axis at {x}"),
        Point { x: 0, y } => println!("On the y axis at {y}"),
        Point { x, y } => {
            println!("On neither axis: ({x}, {y})");
        }
    }
}
```

[Listing 19-14](#listing-19-14): Destructure và so khớp giá trị literal trong cùng một pattern

Nhánh đầu tiên sẽ khớp với bất kỳ điểm nào nằm trên trục `x` bằng cách chỉ định rằng field `y` khớp nếu giá trị của nó khớp với literal `0`. Pattern này vẫn tạo ra một biến `x` mà chúng ta có thể dùng trong code của nhánh này.

Tương tự, nhánh thứ hai khớp với bất kỳ điểm nào trên trục `y` bằng cách chỉ định rằng field `x` khớp nếu giá trị của nó là `0`, và tạo ra một biến `y` cho giá trị của field `y`. Nhánh thứ ba không chỉ định literal nào, nên nó khớp với bất kỳ `Point` nào khác và tạo biến cho cả hai field `x` và `y`.

Trong ví dụ này, giá trị `p` khớp với nhánh thứ hai nhờ `x` chứa `0`, nên code này sẽ in ra `On the y axis at 7`.

Hãy nhớ rằng một biểu thức `match` sẽ ngừng kiểm tra các nhánh khi nó đã tìm thấy pattern khớp đầu tiên, nên mặc dù `Point { x: 0, y: 0 }` nằm trên cả trục `x` lẫn trục `y`, code này sẽ chỉ in ra `On the x axis at 0`.

#### Enum

Chúng ta đã destructure enum trong cuốn sách này (ví dụ, Listing 6-5 ở Chương 6), nhưng chưa thảo luận một cách rõ ràng rằng pattern để destructure một enum tương ứng với cách dữ liệu được lưu bên trong enum đó được định nghĩa. Ví dụ, trong Listing 19-15, chúng ta dùng enum `Message` từ Listing 6-2 và viết một `match` với các pattern sẽ destructure từng giá trị bên trong.

Tên file: src/main.rs

```rust
enum Message {
    Quit,
    Move { x: i32, y: i32 },
    Write(String),
    ChangeColor(i32, i32, i32),
}

fn main() {
    let msg = Message::ChangeColor(0, 160, 255);

    match msg {
        Message::Quit => {
            println!("The Quit variant has no data to destructure.");
        }
        Message::Move { x, y } => {
            println!("Move in the x direction {x} and in the y direction {y}");
        }
        Message::Write(text) => {
            println!("Text message: {text}");
        }
        Message::ChangeColor(r, g, b) => {
            println!("Change color to red {r}, green {g}, and blue {b}");
        }
    }
}
```

[Listing 19-15](#listing-19-15): Destructure các variant của enum chứa các loại giá trị khác nhau

Code này sẽ in ra `Change color to red 0, green 160, and blue 255`. Hãy thử thay đổi giá trị của `msg` để thấy code từ các nhánh khác chạy.

Với các variant của enum không có dữ liệu, như `Message::Quit`, chúng ta không thể destructure giá trị thêm nữa. Chúng ta chỉ có thể so khớp với giá trị literal `Message::Quit`, và không có biến nào trong pattern đó.

Với các variant của enum dạng struct, chẳng hạn `Message::Move`, chúng ta có thể dùng một pattern tương tự như pattern chúng ta chỉ định để so khớp struct. Sau tên variant, chúng ta đặt cặp ngoặc nhọn rồi liệt kê các field cùng biến để tách rời các phần nhằm sử dụng trong code của nhánh này. Ở đây chúng ta dùng dạng viết tắt như đã làm trong Listing 19-13.

Với các variant của enum dạng tuple, như `Message::Write` chứa một tuple có một phần tử và `Message::ChangeColor` chứa một tuple có ba phần tử, pattern tương tự như pattern chúng ta chỉ định để so khớp tuple. Số biến trong pattern phải bằng số phần tử trong variant mà chúng ta đang so khớp.

#### Struct và enum lồng nhau

Cho đến giờ, các ví dụ của chúng ta đều so khớp struct hoặc enum ở độ sâu một cấp, nhưng việc so khớp cũng có thể hoạt động trên các phần tử lồng nhau! Ví dụ, chúng ta có thể refactor code trong Listing 19-15 để hỗ trợ màu RGB và HSV trong message `ChangeColor`, như trong Listing 19-16.

```rust
enum Color {
    Rgb(i32, i32, i32),
    Hsv(i32, i32, i32),
}

enum Message {
    Quit,
    Move { x: i32, y: i32 },
    Write(String),
    ChangeColor(Color),
}

fn main() {
    let msg = Message::ChangeColor(Color::Hsv(0, 160, 255));

    match msg {
        Message::ChangeColor(Color::Rgb(r, g, b)) => {
            println!("Change color to red {r}, green {g}, and blue {b}");
        }
        Message::ChangeColor(Color::Hsv(h, s, v)) => {
            println!("Change color to hue {h}, saturation {s}, value {v}");
        }
        _ => (),
    }
}
```

[Listing 19-16](#listing-19-16): So khớp trên các enum lồng nhau

Pattern của nhánh đầu tiên trong biểu thức `match` khớp với variant `Message::ChangeColor` của enum có chứa variant `Color::Rgb`; sau đó, pattern bind vào ba giá trị `i32` bên trong. Pattern của nhánh thứ hai cũng khớp với variant `Message::ChangeColor`, nhưng enum bên trong lại khớp với `Color::Hsv`. Chúng ta có thể chỉ định những điều kiện phức tạp này trong một biểu thức `match`, dù có hai enum tham gia.

#### Struct và tuple

Chúng ta có thể kết hợp, so khớp, và lồng các pattern destructure theo những cách còn phức tạp hơn nữa. Ví dụ sau cho thấy một phép destructure phức tạp, trong đó chúng ta lồng struct và tuple bên trong một tuple rồi destructure tất cả các giá trị nguyên thủy ra:

```rust
    let ((feet, inches), Point { x, y }) = ((3, 10), Point { x: 3, y: -10 });
```

Code này cho phép chúng ta tách các type phức tạp thành các phần cấu thành để có thể dùng riêng rẽ những giá trị mà chúng ta quan tâm.

Destructure với pattern là một cách tiện lợi để dùng các phần của giá trị, chẳng hạn như giá trị từ mỗi field trong một struct, một cách tách biệt với nhau.

### Bỏ qua giá trị trong một pattern

Bạn đã thấy rằng đôi khi việc bỏ qua giá trị trong một pattern là hữu ích, chẳng hạn ở nhánh cuối cùng của một `match`, để có một nhánh bắt-tất-cả không thực sự làm gì nhưng vẫn tính đến mọi giá trị khả dĩ còn lại. Có một vài cách để bỏ qua toàn bộ giá trị hoặc một phần giá trị trong một pattern: dùng pattern `_` (bạn đã thấy), dùng pattern `_` bên trong một pattern khác, dùng một tên bắt đầu bằng dấu gạch dưới, hoặc dùng `..` để bỏ qua các phần còn lại của một giá trị. Hãy cùng khám phá cách dùng và lý do dùng từng pattern này.

#### Toàn bộ giá trị với `_`

Chúng ta đã dùng dấu gạch dưới như một pattern wildcard sẽ khớp với mọi giá trị nhưng không bind vào giá trị đó. Điều này đặc biệt hữu ích ở nhánh cuối cùng trong một biểu thức `match`, nhưng chúng ta cũng có thể dùng nó trong bất kỳ pattern nào, kể cả tham số hàm, như trong Listing 19-17.

Tên file: src/main.rs

```rust
fn foo(_: i32, y: i32) {
    println!("This code only uses the y parameter: {y}");
}

fn main() {
    foo(3, 4);
}
```

[Listing 19-17](#listing-19-17): Dùng `_` trong chữ ký hàm

Code này sẽ hoàn toàn bỏ qua giá trị `3` được truyền làm đối số đầu tiên, và sẽ in ra `This code only uses the y parameter: 4`.

Trong hầu hết các trường hợp khi bạn không còn cần một tham số hàm cụ thể nào đó, bạn sẽ thay đổi chữ ký để nó không bao gồm tham số không được dùng. Việc bỏ qua một tham số hàm có thể đặc biệt hữu ích trong những trường hợp như, chẳng hạn, khi bạn đang implement một trait mà cần một chữ ký type nhất định nhưng thân hàm trong phần implementation của bạn không cần một trong các tham số. Khi đó bạn tránh được cảnh báo của compiler về tham số hàm không được dùng, điều sẽ xảy ra nếu bạn dùng một cái tên.

#### Một phần giá trị với `_` lồng nhau

Chúng ta cũng có thể dùng `_` bên trong một pattern khác để chỉ bỏ qua một phần của giá trị, ví dụ, khi chúng ta chỉ muốn kiểm tra một phần của giá trị nhưng không cần dùng đến các phần khác trong đoạn code tương ứng mà chúng ta muốn chạy. Listing 19-18 cho thấy code chịu trách nhiệm quản lý giá trị của một thiết lập (setting). Yêu cầu nghiệp vụ là người dùng không được phép ghi đè một tùy chỉnh đã có của một thiết lập, nhưng có thể bỏ thiết lập và gán cho nó một giá trị nếu hiện tại nó chưa được thiết lập.

```rust
    let mut setting_value = Some(5);
    let new_setting_value = Some(10);

    match (setting_value, new_setting_value) {
        (Some(_), Some(_)) => {
            println!("Can't overwrite an existing customized value");
        }
        _ => {
            setting_value = new_setting_value;
        }
    }

    println!("setting is {setting_value:?}");
```

[Listing 19-18](#listing-19-18): Dùng dấu gạch dưới bên trong các pattern khớp với variant `Some` khi chúng ta không cần dùng giá trị bên trong `Some`

Code này sẽ in ra `Can't overwrite an existing customized value` rồi đến `setting is Some(5)`. Ở nhánh match đầu tiên, chúng ta không cần so khớp hay dùng các giá trị bên trong variant `Some` nào trong hai variant đó, nhưng chúng ta cần kiểm tra trường hợp khi `setting_value` và `new_setting_value` đều là variant `Some`. Trong trường hợp đó, chúng ta in ra lý do không thay đổi `setting_value`, và nó không bị thay đổi.

Trong mọi trường hợp khác (nếu `setting_value` hoặc `new_setting_value` là `None`), được biểu diễn bằng pattern `_` ở nhánh thứ hai, chúng ta muốn cho phép `new_setting_value` trở thành `setting_value`.

Chúng ta cũng có thể dùng dấu gạch dưới ở nhiều chỗ trong cùng một pattern để bỏ qua các giá trị cụ thể. Listing 19-19 cho thấy một ví dụ bỏ qua giá trị thứ hai và thứ tư trong một tuple gồm năm phần tử.

```rust
    let numbers = (2, 4, 8, 16, 32);

    match numbers {
        (first, _, third, _, fifth) => {
            println!("Some numbers: {first}, {third}, {fifth}");
        }
    }
```

[Listing 19-19](#listing-19-19): Bỏ qua nhiều phần của một tuple

Code này sẽ in ra `Some numbers: 2, 8, 32`, và các giá trị `4` và `16` sẽ bị bỏ qua.

#### Biến không được dùng bằng cách bắt đầu tên với `_`

Nếu bạn tạo một biến nhưng không dùng nó ở đâu cả, Rust thường sẽ đưa ra cảnh báo vì một biến không được dùng có thể là một bug. Tuy nhiên, đôi khi việc có thể tạo một biến mà bạn chưa dùng đến lại hữu ích, chẳng hạn khi bạn đang làm prototype hoặc mới bắt đầu một dự án. Trong tình huống này, bạn có thể bảo Rust đừng cảnh báo về biến không được dùng bằng cách bắt đầu tên biến với một dấu gạch dưới. Trong Listing 19-20, chúng ta tạo hai biến không được dùng, nhưng khi biên dịch code này, chúng ta chỉ nhận được cảnh báo về một trong hai biến.

Tên file: src/main.rs

```rust
fn main() {
    let _x = 5;
    let y = 10;
}
```

[Listing 19-20](#listing-19-20): Bắt đầu tên biến bằng dấu gạch dưới để tránh nhận cảnh báo biến không được dùng

Ở đây, chúng ta nhận được cảnh báo về việc không dùng biến `y`, nhưng không nhận được cảnh báo về việc không dùng `_x`.

Lưu ý rằng có một khác biệt tinh tế giữa việc chỉ dùng `_` và việc dùng một tên bắt đầu bằng dấu gạch dưới. Cú pháp `_x` vẫn bind giá trị vào biến, trong khi `_` hoàn toàn không bind. Để minh họa một trường hợp mà sự khác biệt này có ý nghĩa, Listing 19-21 sẽ cho chúng ta một lỗi.

```rust
    let s = Some(String::from("Hello!"));

    if let Some(_s) = s {
        println!("found a string");
    }

    println!("{s:?}");
```

[Listing 19-21](#listing-19-21): Một biến không được dùng bắt đầu bằng dấu gạch dưới vẫn bind giá trị, điều này có thể lấy ownership của giá trị.

Chúng ta sẽ nhận một lỗi vì giá trị `s` vẫn sẽ bị move vào `_s`, điều này ngăn chúng ta dùng lại `s`. Tuy nhiên, dùng riêng dấu gạch dưới thì không bao giờ bind vào giá trị. Listing 19-22 sẽ biên dịch mà không có lỗi nào vì `s` không bị move vào `_`.

```rust
    let s = Some(String::from("Hello!"));

    if let Some(_) = s {
        println!("found a string");
    }

    println!("{s:?}");
```

[Listing 19-22](#listing-19-22): Dùng dấu gạch dưới không bind giá trị.

Code này hoạt động hoàn toàn bình thường vì chúng ta không bao giờ bind `s` vào thứ gì; nó không bị move.

#### Các phần còn lại của giá trị với `..`

Với các giá trị có nhiều phần, chúng ta có thể dùng cú pháp `..` để dùng các phần cụ thể và bỏ qua phần còn lại, tránh việc phải liệt kê dấu gạch dưới cho từng giá trị bị bỏ qua. Pattern `..` bỏ qua mọi phần của một giá trị mà chúng ta chưa so khớp một cách rõ ràng trong phần còn lại của pattern. Trong Listing 19-23, chúng ta có một struct `Point` chứa một tọa độ trong không gian ba chiều. Trong biểu thức `match`, chúng ta chỉ muốn thao tác trên tọa độ `x` và bỏ qua các giá trị trong các field `y` và `z`.

```rust
    struct Point {
        x: i32,
        y: i32,
        z: i32,
    }

    let origin = Point { x: 0, y: 0, z: 0 };

    match origin {
        Point { x, .. } => println!("x is {x}"),
    }
```

[Listing 19-23](#listing-19-23): Bỏ qua tất cả các field của một `Point` ngoại trừ `x` bằng cách dùng `..`

Chúng ta liệt kê giá trị `x` rồi chỉ cần thêm pattern `..`. Cách này nhanh hơn so với việc phải liệt kê `y: _` và `z: _`, đặc biệt khi chúng ta làm việc với các struct có nhiều field trong những tình huống mà chỉ một hoặc hai field là có liên quan.

Cú pháp `..` sẽ mở rộng ra thành bao nhiêu giá trị tùy theo nhu cầu. Listing 19-24 cho thấy cách dùng `..` với một tuple.

Tên file: src/main.rs

```rust
fn main() {
    let numbers = (2, 4, 8, 16, 32);

    match numbers {
        (first, .., last) => {
            println!("Some numbers: {first}, {last}");
        }
    }
}
```

[Listing 19-24](#listing-19-24): Chỉ so khớp giá trị đầu và cuối trong một tuple và bỏ qua tất cả các giá trị khác

Trong code này, giá trị đầu và giá trị cuối được so khớp với `first` và `last`. `..` sẽ khớp và bỏ qua mọi thứ ở giữa.

Tuy nhiên, việc dùng `..` phải không được mơ hồ. Nếu không rõ giá trị nào được dự định để so khớp và giá trị nào nên bị bỏ qua, Rust sẽ báo lỗi cho chúng ta. Listing 19-25 cho thấy một ví dụ dùng `..` một cách mơ hồ, vì vậy nó sẽ không biên dịch được.

Tên file: src/main.rs

```rust
fn main() {
    let numbers = (2, 4, 8, 16, 32);

    match numbers {
        (.., second, ..) => {
            println!("Some numbers: {second}")
        },
    }
}
```

[Listing 19-25](#listing-19-25): Một nỗ lực dùng `..` theo cách mơ hồ

Khi biên dịch ví dụ này, chúng ta nhận được lỗi sau:

```console
$ cargo run
   Compiling patterns v0.1.0 (file:///projects/patterns)
error: `..` can only be used once per tuple pattern
 --> src/main.rs:5:22
  |
5 |         (.., second, ..) => {
  |          --          ^^ can only be used once per tuple pattern
  |          |
  |          previously used here

error: could not compile `patterns` (bin "patterns") due to 1 previous error
```

Rust không thể xác định được cần bỏ qua bao nhiêu giá trị trong tuple trước khi so khớp một giá trị với `second`, rồi sau đó cần bỏ qua thêm bao nhiêu giá trị nữa. Code này có thể có nghĩa là chúng ta muốn bỏ qua `2`, bind `second` vào `4`, rồi bỏ qua `8`, `16`, và `32`; hoặc chúng ta muốn bỏ qua `2` và `4`, bind `second` vào `8`, rồi bỏ qua `16` và `32`; và cứ thế. Tên biến `second` không có ý nghĩa gì đặc biệt với Rust, nên chúng ta nhận lỗi compiler vì dùng `..` ở hai chỗ như thế này là mơ hồ.

### Thêm điều kiện với match guard

Một *match guard* là một điều kiện `if` bổ sung, được chỉ định sau pattern trong một nhánh `match`, cũng phải thỏa mãn thì nhánh đó mới được chọn. Match guard hữu ích để diễn đạt những ý tưởng phức tạp hơn mức mà riêng một pattern cho phép. Tuy nhiên, lưu ý rằng chúng chỉ khả dụng trong biểu thức `match`, không có trong biểu thức `if let` hay `while let`.

Điều kiện có thể dùng các biến được tạo ra trong pattern. Listing 19-26 cho thấy một `match` trong đó nhánh đầu tiên có pattern `Some(x)` và đồng thời có một match guard `if x % 2 == 0` (sẽ là `true` nếu số đó là số chẵn).

```rust
    let num = Some(4);

    match num {
        Some(x) if x % 2 == 0 => println!("The number {x} is even"),
        Some(x) => println!("The number {x} is odd"),
        None => (),
    }
```

[Listing 19-26](#listing-19-26): Thêm một match guard vào một pattern

Ví dụ này sẽ in ra `The number 4 is even`. Khi `num` được so sánh với pattern ở nhánh đầu tiên, nó khớp vì `Some(4)` khớp với `Some(x)`. Sau đó, match guard kiểm tra xem phần dư của phép chia `x` cho 2 có bằng 0 hay không, và vì đúng là vậy, nhánh đầu tiên được chọn.

Nếu thay vào đó `num` là `Some(5)`, match guard ở nhánh đầu tiên sẽ là `false` vì phần dư của 5 chia 2 là 1, không bằng 0. Khi đó Rust sẽ chuyển sang nhánh thứ hai, nhánh này sẽ khớp vì nhánh thứ hai không có match guard và do đó khớp với mọi variant `Some`.

Không có cách nào để diễn đạt điều kiện `if x % 2 == 0` bên trong một pattern, nên match guard cho chúng ta khả năng diễn đạt logic này. Nhược điểm của khả năng diễn đạt bổ sung này là compiler không cố kiểm tra tính vét cạn khi có biểu thức match guard tham gia.

Khi thảo luận Listing 19-11, chúng ta đã đề cập rằng có thể dùng match guard để giải quyết vấn đề shadow trong pattern. Hãy nhớ lại rằng chúng ta đã tạo một biến mới bên trong pattern của biểu thức `match` thay vì dùng biến bên ngoài `match`. Biến mới đó khiến chúng ta không thể kiểm tra với giá trị của biến bên ngoài. Listing 19-27 cho thấy cách chúng ta có thể dùng match guard để sửa vấn đề này.

Tên file: src/main.rs

```rust
fn main() {
    let x = Some(5);
    let y = 10;

    match x {
        Some(50) => println!("Got 50"),
        Some(n) if n == y => println!("Matched, n = {n}"),
        _ => println!("Default case, x = {x:?}"),
    }

    println!("at the end: x = {x:?}, y = {y}");
}
```

[Listing 19-27](#listing-19-27): Dùng match guard để kiểm tra bằng nhau với một biến bên ngoài

Code này giờ sẽ in ra `Default case, x = Some(5)`. Pattern ở nhánh match thứ hai không tạo ra biến `y` mới có thể shadow `y` bên ngoài, nghĩa là chúng ta có thể dùng `y` bên ngoài trong match guard. Thay vì chỉ định pattern là `Some(y)`, thứ sẽ shadow `y` bên ngoài, chúng ta chỉ định `Some(n)`. Điều này tạo ra một biến mới `n` không shadow thứ gì cả vì không có biến `n` nào bên ngoài `match`.

Match guard `if n == y` không phải là một pattern và do đó không tạo ra biến mới. `y` này *chính là* `y` bên ngoài chứ không phải một `y` mới shadow nó, và chúng ta có thể tìm một giá trị có cùng giá trị với `y` bên ngoài bằng cách so sánh `n` với `y`.

Bạn cũng có thể dùng toán tử *or* `|` trong một match guard để chỉ định nhiều pattern; điều kiện match guard sẽ áp dụng cho tất cả các pattern. Listing 19-28 cho thấy thứ tự ưu tiên khi kết hợp một pattern dùng `|` với một match guard. Phần quan trọng của ví dụ này là match guard `if y` áp dụng cho `4`, `5`, *và* `6`, dù trông có vẻ như `if y` chỉ áp dụng cho `6`.

```rust
    let x = 4;
    let y = false;

    match x {
        4 | 5 | 6 if y => println!("yes"),
        _ => println!("no"),
    }
```

[Listing 19-28](#listing-19-28): Kết hợp nhiều pattern với một match guard

Điều kiện match nói rằng nhánh chỉ khớp nếu giá trị của `x` bằng `4`, `5`, hoặc `6` *và* nếu `y` là `true`. Khi code này chạy, pattern của nhánh đầu tiên khớp vì `x` là `4`, nhưng match guard `if y` là `false`, nên nhánh đầu tiên không được chọn. Code chuyển sang nhánh thứ hai, nhánh này có khớp, và chương trình in ra `no`. Lý do là điều kiện `if` áp dụng cho toàn bộ pattern `4 | 5 | 6`, chứ không chỉ cho giá trị cuối cùng `6`. Nói cách khác, thứ tự ưu tiên của một match guard so với một pattern hoạt động như thế này:

```text
(4 | 5 | 6) if y => ...
```

chứ không phải như thế này:

```text
4 | 5 | (6 if y) => ...
```

Sau khi chạy code, hành vi về thứ tự ưu tiên trở nên rõ ràng: nếu match guard chỉ được áp dụng cho giá trị cuối cùng trong danh sách các giá trị được chỉ định bằng toán tử `|`, thì nhánh đó đã khớp, và chương trình sẽ in ra `yes`.

### Dùng binding `@`

Toán tử *at* `@` cho phép chúng ta tạo một biến lưu giữ một giá trị đồng thời với việc kiểm tra giá trị đó có khớp pattern hay không. Trong Listing 19-29, chúng ta muốn kiểm tra rằng field `id` của `Message::Hello` nằm trong khoảng `3..=7`. Chúng ta cũng muốn bind giá trị vào biến `id` để có thể dùng nó trong code gắn với nhánh đó.

```rust
    enum Message {
        Hello { id: i32 },
    }

    let msg = Message::Hello { id: 5 };

    match msg {
        Message::Hello { id: id @ 3..=7 } => {
            println!("Found an id in range: {id}")
        }
        Message::Hello { id: 10..=12 } => {
            println!("Found an id in another range")
        }
        Message::Hello { id } => println!("Found some other id: {id}"),
    }
```

[Listing 19-29](#listing-19-29): Dùng `@` để bind vào một giá trị trong pattern đồng thời kiểm tra nó

Ví dụ này sẽ in ra `Found an id in range: 5`. Bằng cách chỉ định `id @` trước khoảng `3..=7`, chúng ta đang bắt bất kỳ giá trị nào khớp với khoảng đó vào một biến tên `id`, đồng thời kiểm tra rằng giá trị đó khớp với pattern khoảng.

Ở nhánh thứ hai, nơi chúng ta chỉ có một khoảng được chỉ định trong pattern, code gắn với nhánh này không có biến nào chứa giá trị thực sự của field `id`. Giá trị của field `id` có thể là 10, 11, hoặc 12, nhưng code đi kèm pattern đó không biết đó là giá trị nào. Code của pattern không thể dùng giá trị từ field `id` vì chúng ta chưa lưu giá trị `id` vào một biến.

Ở nhánh cuối cùng, nơi chúng ta đã chỉ định một biến không kèm khoảng, chúng ta có sẵn giá trị để dùng trong code của nhánh trong một biến tên `id`. Lý do là chúng ta đã dùng cú pháp viết tắt field struct. Nhưng ở nhánh này chúng ta không áp dụng bất kỳ phép kiểm tra nào lên giá trị trong field `id`, như đã làm với hai nhánh đầu: bất kỳ giá trị nào cũng sẽ khớp với pattern này.

Dùng `@` cho phép chúng ta kiểm tra một giá trị và lưu nó vào một biến trong cùng một pattern.

## Tóm tắt

Pattern của Rust rất hữu ích trong việc phân biệt giữa các loại dữ liệu khác nhau. Khi được dùng trong biểu thức `match`, Rust đảm bảo các pattern của bạn bao phủ mọi giá trị khả dĩ, nếu không chương trình của bạn sẽ không biên dịch được. Pattern trong câu lệnh `let` và tham số hàm khiến những cấu trúc đó hữu ích hơn, cho phép destructure giá trị thành các phần nhỏ hơn và gán những phần đó cho các biến. Chúng ta có thể tạo các pattern đơn giản hoặc phức tạp tùy theo nhu cầu.

Tiếp theo, ở chương áp chót của cuốn sách, chúng ta sẽ xem xét một số khía cạnh nâng cao của nhiều tính năng khác nhau trong Rust.
