<!-- source: https://doc.rust-lang.org/stable/book/ch09-02-recoverable-errors-with-result.html -->

## Lỗi có thể phục hồi với `Result`

Hầu hết các lỗi không nghiêm trọng đến mức đòi hỏi chương trình phải dừng hẳn. Đôi khi một hàm thất bại vì một lý do mà bạn có thể dễ dàng hiểu và phản hồi lại. Ví dụ, nếu bạn cố mở một file và thao tác đó thất bại vì file không tồn tại, có thể bạn sẽ muốn tạo file đó thay vì kết thúc tiến trình.

Hãy nhớ lại từ phần [“Xử lý khả năng thất bại với `Result`”](ch02-00-guessing-game-tutorial.md#handling-potential-failure-with-result) trong Chương 2 rằng enum `Result` được định nghĩa với hai variant, `Ok` và `Err`, như sau:

```rust
enum Result<T, E> {
    Ok(T),
    Err(E),
}
```

`T` và `E` là các tham số kiểu generic (generic type parameter): chúng ta sẽ thảo luận chi tiết hơn về generics trong Chương 10. Điều bạn cần biết ngay bây giờ là `T` đại diện cho type của giá trị sẽ được trả về trong trường hợp thành công bên trong variant `Ok`, còn `E` đại diện cho type của lỗi sẽ được trả về trong trường hợp thất bại bên trong variant `Err`. Vì `Result` có các tham số kiểu generic này, chúng ta có thể dùng type `Result` và các hàm được định nghĩa trên nó trong rất nhiều tình huống khác nhau, nơi giá trị thành công và giá trị lỗi mà chúng ta muốn trả về có thể khác nhau.

Hãy gọi một hàm trả về giá trị `Result` vì hàm đó có thể thất bại. Trong Listing 9-3, chúng ta thử mở một file.

Tên file: src/main.rs

```rust
use std::fs::File;

fn main() {
    let greeting_file_result = File::open("hello.txt");
}
```

[Listing 9-3](#listing-9-3): Mở một file

Kiểu trả về của `File::open` là `Result<T, E>`. Tham số generic `T` đã được implementation của `File::open` điền vào bằng type của giá trị thành công, `std::fs::File`, tức là một file handle. Type của `E` dùng trong giá trị lỗi là `std::io::Error`. Kiểu trả về này có nghĩa là lời gọi `File::open` có thể thành công và trả về một file handle mà chúng ta có thể đọc hoặc ghi. Lời gọi hàm cũng có thể thất bại: ví dụ, file có thể không tồn tại, hoặc chúng ta có thể không có quyền truy cập file. Hàm `File::open` cần có cách để cho chúng ta biết nó thành công hay thất bại, đồng thời đưa cho chúng ta hoặc file handle, hoặc thông tin lỗi. Thông tin này chính xác là những gì enum `Result` truyền tải.

Trong trường hợp `File::open` thành công, giá trị trong biến `greeting_file_result` sẽ là một instance của `Ok` chứa file handle. Trong trường hợp thất bại, giá trị trong `greeting_file_result` sẽ là một instance của `Err` chứa thêm thông tin về loại lỗi đã xảy ra.

Chúng ta cần bổ sung vào code trong Listing 9-3 để thực hiện các hành động khác nhau tùy thuộc vào giá trị mà `File::open` trả về. Listing 9-4 cho thấy một cách xử lý `Result` bằng một công cụ cơ bản, biểu thức `match` mà chúng ta đã thảo luận trong Chương 6.

Tên file: src/main.rs

```rust
use std::fs::File;

fn main() {
    let greeting_file_result = File::open("hello.txt");

    let greeting_file = match greeting_file_result {
        Ok(file) => file,
        Err(error) => panic!("Problem opening the file: {error:?}"),
    };
}
```

[Listing 9-4](#listing-9-4): Dùng biểu thức `match` để xử lý các variant `Result` có thể được trả về

Lưu ý rằng, giống như enum `Option`, enum `Result` và các variant của nó đã được đưa vào scope bởi prelude, nên chúng ta không cần chỉ định `Result::` trước các variant `Ok` và `Err` trong các nhánh (arm) của `match`.

Khi kết quả là `Ok`, đoạn code này sẽ trả về giá trị `file` bên trong variant `Ok`, rồi chúng ta gán giá trị file handle đó cho biến `greeting_file`. Sau `match`, chúng ta có thể dùng file handle để đọc hoặc ghi.

Nhánh còn lại của `match` xử lý trường hợp chúng ta nhận được giá trị `Err` từ `File::open`. Trong ví dụ này, chúng ta đã chọn gọi macro `panic!`. Nếu không có file nào tên là *hello.txt* trong thư mục hiện tại và chúng ta chạy đoạn code này, chúng ta sẽ thấy output sau từ macro `panic!`:

```console
$ cargo run
   Compiling error-handling v0.1.0 (file:///projects/error-handling)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.73s
     Running `target/debug/error-handling`

thread 'main' (6018048) panicked at src/main.rs:8:23:
Problem opening the file: Os { code: 2, kind: NotFound, message: "No such file or directory" }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Như thường lệ, output này cho chúng ta biết chính xác điều gì đã sai.

### Match trên các lỗi khác nhau

Code trong Listing 9-4 sẽ `panic!` bất kể vì sao `File::open` thất bại. Tuy nhiên, chúng ta muốn thực hiện các hành động khác nhau cho các lý do thất bại khác nhau. Nếu `File::open` thất bại vì file không tồn tại, chúng ta muốn tạo file đó và trả về handle tới file mới. Nếu `File::open` thất bại vì bất kỳ lý do nào khác—ví dụ, vì chúng ta không có quyền mở file—chúng ta vẫn muốn code `panic!` giống như cách nó đã làm trong Listing 9-4. Để làm điều này, chúng ta thêm một biểu thức `match` lồng bên trong, như trong Listing 9-5.

Tên file: src/main.rs

```rust
use std::fs::File;
use std::io::ErrorKind;

fn main() {
    let greeting_file_result = File::open("hello.txt");

    let greeting_file = match greeting_file_result {
        Ok(file) => file,
        Err(error) => match error.kind() {
            ErrorKind::NotFound => match File::create("hello.txt") {
                Ok(fc) => fc,
                Err(e) => panic!("Problem creating the file: {e:?}"),
            },
            _ => {
                panic!("Problem opening the file: {error:?}");
            }
        },
    };
}
```

[Listing 9-5](#listing-9-5): Xử lý các loại lỗi khác nhau theo những cách khác nhau

Type của giá trị mà `File::open` trả về bên trong variant `Err` là `io::Error`, một struct do thư viện chuẩn cung cấp. Struct này có một method, `kind`, mà chúng ta có thể gọi để lấy một giá trị `io::ErrorKind`. Enum `io::ErrorKind` được thư viện chuẩn cung cấp và có các variant đại diện cho các loại lỗi khác nhau có thể phát sinh từ một thao tác `io`. Variant mà chúng ta muốn dùng là `ErrorKind::NotFound`, cho biết file mà chúng ta đang cố mở chưa tồn tại. Vì vậy, chúng ta match trên `greeting_file_result`, nhưng chúng ta cũng có một match lồng bên trong trên `error.kind()`.

Điều kiện mà chúng ta muốn kiểm tra trong match bên trong là liệu giá trị được trả về bởi `error.kind()` có phải là variant `NotFound` của enum `ErrorKind` hay không. Nếu đúng, chúng ta thử tạo file bằng `File::create`. Tuy nhiên, vì `File::create` cũng có thể thất bại, chúng ta cần một nhánh thứ hai trong biểu thức `match` bên trong. Khi không thể tạo file, một thông báo lỗi khác sẽ được in ra. Nhánh thứ hai của `match` bên ngoài vẫn giữ nguyên, nên chương trình sẽ panic với bất kỳ lỗi nào ngoài lỗi thiếu file.

#### Các cách thay thế cho việc dùng `match` với `Result<T, E>`

Thật nhiều `match`! Biểu thức `match` rất hữu ích nhưng cũng rất thô sơ (primitive). Trong Chương 13, bạn sẽ học về closure, thứ được dùng với nhiều method được định nghĩa trên `Result<T, E>`. Các method này có thể ngắn gọn hơn so với việc dùng `match` khi xử lý các giá trị `Result<T, E>` trong code của bạn.

Ví dụ, đây là một cách khác để viết cùng logic như trong Listing 9-5, lần này dùng closure và method `unwrap_or_else`:

```rust
use std::fs::File;
use std::io::ErrorKind;

fn main() {
    let greeting_file = File::open("hello.txt").unwrap_or_else(|error| {
        if error.kind() == ErrorKind::NotFound {
            File::create("hello.txt").unwrap_or_else(|error| {
                panic!("Problem creating the file: {error:?}");
            })
        } else {
            panic!("Problem opening the file: {error:?}");
        }
    });
}
```

Mặc dù đoạn code này có cùng hành vi như Listing 9-5, nó không chứa bất kỳ biểu thức `match` nào và dễ đọc hơn. Hãy quay lại ví dụ này sau khi bạn đã đọc Chương 13 và tra cứu method `unwrap_or_else` trong tài liệu thư viện chuẩn. Còn rất nhiều method như vậy có thể giúp dọn dẹp những biểu thức `match` lồng nhau đồ sộ khi bạn xử lý lỗi.

#### Lối tắt để panic khi có lỗi

Dùng `match` hoạt động đủ tốt, nhưng nó có thể hơi dài dòng và không phải lúc nào cũng truyền đạt rõ ý định. Type `Result<T, E>` có nhiều method hỗ trợ được định nghĩa trên nó để thực hiện các tác vụ khác nhau, cụ thể hơn. Method `unwrap` là một method lối tắt được implement giống hệt biểu thức `match` mà chúng ta đã viết trong Listing 9-4. Nếu giá trị `Result` là variant `Ok`, `unwrap` sẽ trả về giá trị bên trong `Ok`. Nếu `Result` là variant `Err`, `unwrap` sẽ gọi macro `panic!` cho chúng ta. Đây là một ví dụ về `unwrap` khi hoạt động:

Tên file: src/main.rs

```rust
use std::fs::File;

fn main() {
    let greeting_file = File::open("hello.txt").unwrap();
}
```

Nếu chúng ta chạy đoạn code này mà không có file *hello.txt*, chúng ta sẽ thấy một thông báo lỗi từ lời gọi `panic!` mà method `unwrap` thực hiện:

```text
thread 'main' panicked at src/main.rs:4:49:
called `Result::unwrap()` on an `Err` value: Os { code: 2, kind: NotFound, message: "No such file or directory" }
```

Tương tự, method `expect` cũng cho phép chúng ta chọn thông báo lỗi của `panic!`. Dùng `expect` thay vì `unwrap` và cung cấp thông báo lỗi tốt có thể truyền đạt ý định của bạn và giúp việc truy tìm nguồn gốc của panic dễ dàng hơn. Cú pháp của `expect` trông như sau:

Tên file: src/main.rs

```rust
use std::fs::File;

fn main() {
    let greeting_file = File::open("hello.txt")
        .expect("hello.txt should be included in this project");
}
```

Chúng ta dùng `expect` theo cùng cách với `unwrap`: để trả về file handle hoặc gọi macro `panic!`. Thông báo lỗi mà `expect` dùng trong lời gọi `panic!` sẽ là tham số mà chúng ta truyền cho `expect`, thay vì thông báo `panic!` mặc định mà `unwrap` sử dụng. Nó trông như sau:

```text
thread 'main' panicked at src/main.rs:5:10:
hello.txt should be included in this project: Os { code: 2, kind: NotFound, message: "No such file or directory" }
```

Trong code chất lượng production, hầu hết các Rustacean chọn `expect` thay vì `unwrap` và đưa thêm ngữ cảnh về lý do vì sao thao tác được kỳ vọng sẽ luôn thành công. Bằng cách đó, nếu các giả định của bạn có lúc bị chứng minh là sai, bạn sẽ có nhiều thông tin hơn để dùng khi debug.

### Lan truyền lỗi (propagating errors)

Khi implementation của một hàm gọi đến thứ gì đó có thể thất bại, thay vì xử lý lỗi ngay bên trong hàm, bạn có thể trả lỗi về cho code gọi hàm để nó tự quyết định phải làm gì. Việc này được gọi là *propagating* (lan truyền) lỗi và trao nhiều quyền kiểm soát hơn cho code gọi hàm, nơi có thể có nhiều thông tin hoặc logic quyết định cách xử lý lỗi hơn so với những gì bạn có trong ngữ cảnh code của mình.

Ví dụ, Listing 9-6 cho thấy một hàm đọc username từ một file. Nếu file không tồn tại hoặc không thể đọc được, hàm này sẽ trả các lỗi đó về cho code đã gọi hàm.

Tên file: src/main.rs

```rust
use std::fs::File;
use std::io::{self, Read};

fn read_username_from_file() -> Result<String, io::Error> {
    let username_file_result = File::open("hello.txt");

    let mut username_file = match username_file_result {
        Ok(file) => file,
        Err(e) => return Err(e),
    };

    let mut username = String::new();

    match username_file.read_to_string(&mut username) {
        Ok(_) => Ok(username),
        Err(e) => Err(e),
    }
}
```

[Listing 9-6](#listing-9-6): Một hàm trả lỗi về cho code gọi hàm bằng `match`

Hàm này có thể được viết theo cách ngắn hơn nhiều, nhưng chúng ta sẽ bắt đầu bằng cách làm thủ công phần lớn để khám phá việc xử lý lỗi; cuối cùng, chúng ta sẽ trình bày cách ngắn hơn. Trước tiên hãy xem kiểu trả về của hàm: `Result<String, io::Error>`. Điều này có nghĩa là hàm đang trả về một giá trị có type `Result<T, E>`, trong đó tham số generic `T` đã được điền bằng type cụ thể `String` và type generic `E` đã được điền bằng type cụ thể `io::Error`.

Nếu hàm này thành công mà không gặp vấn đề gì, code gọi hàm này sẽ nhận được một giá trị `Ok` chứa một `String`—chính là `username` mà hàm này đã đọc từ file. Nếu hàm này gặp bất kỳ vấn đề nào, code gọi hàm sẽ nhận được một giá trị `Err` chứa một instance của `io::Error`, trong đó có thêm thông tin về vấn đề là gì. Chúng ta chọn `io::Error` làm kiểu trả về của hàm này vì nó tình cờ là type của giá trị lỗi được trả về từ cả hai thao tác có thể thất bại mà chúng ta gọi trong thân hàm: hàm `File::open` và method `read_to_string`.

Thân hàm bắt đầu bằng việc gọi hàm `File::open`. Sau đó, chúng ta xử lý giá trị `Result` bằng một `match` tương tự `match` trong Listing 9-4. Nếu `File::open` thành công, file handle trong biến pattern `file` trở thành giá trị trong biến mutable `username_file` và hàm tiếp tục chạy. Trong trường hợp `Err`, thay vì gọi `panic!`, chúng ta dùng từ khóa `return` để thoát sớm ra khỏi toàn bộ hàm và chuyển giá trị lỗi từ `File::open`, lúc này nằm trong biến pattern `e`, về lại cho code gọi hàm như là giá trị lỗi của hàm này.

Vậy nếu chúng ta có một file handle trong `username_file`, hàm sẽ tạo một `String` mới trong biến `username` và gọi method `read_to_string` trên file handle trong `username_file` để đọc nội dung file vào `username`. Method `read_to_string` cũng trả về một `Result` vì nó có thể thất bại, kể cả khi `File::open` đã thành công. Vì vậy chúng ta cần một `match` khác để xử lý `Result` đó: nếu `read_to_string` thành công, thì hàm của chúng ta đã thành công, và chúng ta trả về username từ file, lúc này nằm trong `username`, được bọc trong một `Ok`. Nếu `read_to_string` thất bại, chúng ta trả về giá trị lỗi theo cùng cách mà chúng ta đã trả về giá trị lỗi trong `match` xử lý giá trị trả về của `File::open`. Tuy nhiên, chúng ta không cần viết tường minh `return`, vì đây là biểu thức cuối cùng trong hàm.

Code gọi đoạn code này khi đó sẽ xử lý việc nhận được hoặc một giá trị `Ok` chứa username, hoặc một giá trị `Err` chứa một `io::Error`. Việc quyết định làm gì với các giá trị đó là tùy thuộc vào code gọi hàm. Ví dụ, nếu code gọi hàm nhận được một giá trị `Err`, nó có thể gọi `panic!` và làm chương trình crash, dùng một username mặc định, hoặc tìm username từ một nơi nào khác ngoài file. Chúng ta không có đủ thông tin về việc code gọi hàm thực sự đang cố làm gì, nên chúng ta lan truyền toàn bộ thông tin thành công hoặc lỗi lên phía trên để nó xử lý một cách thích hợp.

Pattern lan truyền lỗi này phổ biến đến mức Rust cung cấp toán tử dấu chấm hỏi `?` để làm việc này dễ dàng hơn.

#### Lối tắt với toán tử `?`

Listing 9-7 cho thấy một implementation của `read_username_from_file` có cùng chức năng như trong Listing 9-6, nhưng implementation này dùng toán tử `?`.

Tên file: src/main.rs

```rust
use std::fs::File;
use std::io::{self, Read};

fn read_username_from_file() -> Result<String, io::Error> {
    let mut username_file = File::open("hello.txt")?;
    let mut username = String::new();
    username_file.read_to_string(&mut username)?;
    Ok(username)
}
```

[Listing 9-7](#listing-9-7): Một hàm trả lỗi về cho code gọi hàm bằng toán tử `?`

Dấu `?` đặt sau một giá trị `Result` được định nghĩa để hoạt động gần như giống hệt các biểu thức `match` mà chúng ta đã định nghĩa để xử lý các giá trị `Result` trong Listing 9-6. Nếu giá trị của `Result` là `Ok`, giá trị bên trong `Ok` sẽ được trả về từ biểu thức này, và chương trình sẽ tiếp tục. Nếu giá trị là `Err`, `Err` sẽ được trả về từ toàn bộ hàm như thể chúng ta đã dùng từ khóa `return`, để giá trị lỗi được lan truyền tới code gọi hàm.

Có một điểm khác biệt giữa những gì biểu thức `match` trong Listing 9-6 làm và những gì toán tử `?` làm: các giá trị lỗi mà toán tử `?` được gọi trên chúng sẽ đi qua hàm `from`, được định nghĩa trong trait `From` của thư viện chuẩn, vốn được dùng để chuyển đổi giá trị từ type này sang type khác. Khi toán tử `?` gọi hàm `from`, type lỗi nhận được sẽ được chuyển đổi thành type lỗi được định nghĩa trong kiểu trả về của hàm hiện tại. Điều này hữu ích khi một hàm trả về một type lỗi duy nhất để đại diện cho tất cả các cách mà hàm có thể thất bại, kể cả khi các phần khác nhau có thể thất bại vì nhiều lý do khác nhau.

Ví dụ, chúng ta có thể thay đổi hàm `read_username_from_file` trong Listing 9-7 để trả về một type lỗi tùy chỉnh tên là `OurError` do chúng ta định nghĩa. Nếu chúng ta cũng định nghĩa `impl From<io::Error> for OurError` để tạo một instance của `OurError` từ một `io::Error`, thì các lời gọi toán tử `?` trong thân hàm `read_username_from_file` sẽ gọi `from` và chuyển đổi các type lỗi mà không cần thêm bất kỳ code nào vào hàm.

Trong ngữ cảnh của Listing 9-7, dấu `?` ở cuối lời gọi `File::open` sẽ trả giá trị bên trong một `Ok` cho biến `username_file`. Nếu có lỗi xảy ra, toán tử `?` sẽ thoát sớm ra khỏi toàn bộ hàm và đưa bất kỳ giá trị `Err` nào cho code gọi hàm. Điều tương tự cũng áp dụng cho dấu `?` ở cuối lời gọi `read_to_string`.

Toán tử `?` loại bỏ rất nhiều boilerplate và làm cho implementation của hàm này đơn giản hơn. Chúng ta thậm chí có thể rút ngắn đoạn code này hơn nữa bằng cách nối chuỗi (chaining) các lời gọi method ngay sau dấu `?`, như trong Listing 9-8.

Tên file: src/main.rs

```rust
use std::fs::File;
use std::io::{self, Read};

fn read_username_from_file() -> Result<String, io::Error> {
    let mut username = String::new();

    File::open("hello.txt")?.read_to_string(&mut username)?;

    Ok(username)
}
```

[Listing 9-8](#listing-9-8): Nối chuỗi các lời gọi method sau toán tử `?`

Chúng ta đã chuyển việc tạo `String` mới trong `username` lên đầu hàm; phần đó không thay đổi. Thay vì tạo biến `username_file`, chúng ta đã nối lời gọi `read_to_string` trực tiếp vào kết quả của `File::open("hello.txt")?`. Chúng ta vẫn có một dấu `?` ở cuối lời gọi `read_to_string`, và chúng ta vẫn trả về một giá trị `Ok` chứa `username` khi cả `File::open` và `read_to_string` đều thành công thay vì trả về lỗi. Chức năng một lần nữa vẫn giống như trong Listing 9-6 và Listing 9-7; đây chỉ là một cách viết khác, thuận tiện hơn.

Listing 9-9 cho thấy một cách để làm nó ngắn hơn nữa bằng cách dùng `fs::read_to_string`.

Tên file: src/main.rs

```rust
use std::fs;
use std::io;

fn read_username_from_file() -> Result<String, io::Error> {
    fs::read_to_string("hello.txt")
}
```

[Listing 9-9](#listing-9-9): Dùng `fs::read_to_string` thay vì mở rồi mới đọc file

Đọc một file vào một string là một thao tác khá phổ biến, vì vậy thư viện chuẩn cung cấp hàm tiện lợi `fs::read_to_string`, hàm này mở file, tạo một `String` mới, đọc nội dung của file, đặt nội dung đó vào `String`, và trả nó về. Tất nhiên, việc dùng `fs::read_to_string` không cho chúng ta cơ hội giải thích toàn bộ cách xử lý lỗi, nên chúng ta đã làm theo cách dài hơn trước.

#### Nơi có thể dùng toán tử `?`

Toán tử `?` chỉ có thể được dùng trong các hàm có kiểu trả về tương thích với giá trị mà `?` được dùng trên đó. Đó là vì toán tử `?` được định nghĩa để thực hiện việc trả về sớm một giá trị ra khỏi hàm, theo cùng cách với biểu thức `match` mà chúng ta đã định nghĩa trong Listing 9-6. Trong Listing 9-6, `match` đang dùng một giá trị `Result`, và nhánh trả về sớm đã trả về một giá trị `Err(e)`. Kiểu trả về của hàm phải là `Result` để nó tương thích với `return` này.

Trong Listing 9-10, hãy xem lỗi mà chúng ta sẽ gặp nếu dùng toán tử `?` trong một hàm `main` có kiểu trả về không tương thích với type của giá trị mà chúng ta dùng `?` lên.

Tên file: src/main.rs

```rust
use std::fs::File;

fn main() {
    let greeting_file = File::open("hello.txt")?;
}
```

[Listing 9-10](#listing-9-10): Cố gắng dùng `?` trong hàm `main` trả về `()` sẽ không compile được.

Đoạn code này mở một file, việc này có thể thất bại. Toán tử `?` theo sau giá trị `Result` được trả về bởi `File::open`, nhưng hàm `main` này có kiểu trả về là `()`, không phải `Result`. Khi compile đoạn code này, chúng ta nhận được thông báo lỗi sau:

```console
$ cargo run
   Compiling error-handling v0.1.0 (file:///projects/error-handling)
error[E0277]: the `?` operator can only be used in a function that returns `Result` or `Option` (or another type that implements `FromResidual`)
 --> src/main.rs:4:48
  |
3 | fn main() {
  | --------- this function should return `Result` or `Option` to accept `?`
4 |     let greeting_file = File::open("hello.txt")?;
  |                                                ^ cannot use the `?` operator in a function that returns `()`
  |
help: consider adding return type
  |
3 ~ fn main() -> Result<(), Box<dyn std::error::Error>> {
4 |     let greeting_file = File::open("hello.txt")?;
5 +     Ok(())
  |

For more information about this error, try `rustc --explain E0277`.
error: could not compile `error-handling` (bin "error-handling") due to 1 previous error
```

Lỗi này chỉ ra rằng chúng ta chỉ được phép dùng toán tử `?` trong một hàm trả về `Result`, `Option`, hoặc một type khác có implement `FromResidual`.

Để sửa lỗi, bạn có hai lựa chọn. Lựa chọn thứ nhất là thay đổi kiểu trả về của hàm sao cho tương thích với giá trị mà bạn đang dùng toán tử `?` lên, miễn là bạn không có ràng buộc nào ngăn cản điều đó. Lựa chọn còn lại là dùng một `match` hoặc một trong các method của `Result<T, E>` để xử lý `Result<T, E>` theo bất kỳ cách nào phù hợp.

Thông báo lỗi cũng đề cập rằng `?` có thể được dùng với các giá trị `Option<T>` nữa. Giống như việc dùng `?` trên `Result`, bạn chỉ có thể dùng `?` trên `Option` trong một hàm trả về `Option`. Hành vi của toán tử `?` khi được gọi trên một `Option<T>` tương tự như hành vi của nó khi được gọi trên một `Result<T, E>`: nếu giá trị là `None`, `None` sẽ được trả về sớm từ hàm tại thời điểm đó. Nếu giá trị là `Some`, giá trị bên trong `Some` là giá trị kết quả của biểu thức, và hàm tiếp tục chạy. Listing 9-11 có một ví dụ về một hàm tìm ký tự cuối cùng của dòng đầu tiên trong đoạn văn bản được đưa vào.

```rust
fn last_char_of_first_line(text: &str) -> Option<char> {
    text.lines().next()?.chars().last()
}
```

[Listing 9-11](#listing-9-11): Dùng toán tử `?` trên một giá trị `Option<T>`

Hàm này trả về `Option<char>` vì có khả năng là có một ký tự ở đó, nhưng cũng có khả năng là không có. Đoạn code này nhận đối số string slice `text` và gọi method `lines` trên nó, method này trả về một iterator duyệt qua các dòng trong string. Vì hàm này muốn xem xét dòng đầu tiên, nó gọi `next` trên iterator để lấy giá trị đầu tiên từ iterator. Nếu `text` là string rỗng, lời gọi `next` này sẽ trả về `None`, trong trường hợp đó chúng ta dùng `?` để dừng lại và trả về `None` từ `last_char_of_first_line`. Nếu `text` không phải là string rỗng, `next` sẽ trả về một giá trị `Some` chứa một string slice của dòng đầu tiên trong `text`.

Dấu `?` trích xuất string slice, và chúng ta có thể gọi `chars` trên string slice đó để lấy một iterator duyệt qua các ký tự của nó. Chúng ta quan tâm đến ký tự cuối cùng trong dòng đầu tiên này, nên chúng ta gọi `last` để trả về phần tử cuối cùng trong iterator. Đây là một `Option` vì có khả năng dòng đầu tiên là string rỗng; ví dụ, nếu `text` bắt đầu bằng một dòng trống nhưng có ký tự ở các dòng khác, như trong `"\nhi"`. Tuy nhiên, nếu có một ký tự cuối cùng ở dòng đầu tiên, nó sẽ được trả về trong variant `Some`. Toán tử `?` ở giữa cho chúng ta một cách ngắn gọn để diễn đạt logic này, cho phép chúng ta implement hàm chỉ trong một dòng. Nếu không thể dùng toán tử `?` trên `Option`, chúng ta sẽ phải implement logic này bằng nhiều lời gọi method hơn hoặc bằng một biểu thức `match`.

Lưu ý rằng bạn có thể dùng toán tử `?` trên một `Result` trong một hàm trả về `Result`, và bạn có thể dùng toán tử `?` trên một `Option` trong một hàm trả về `Option`, nhưng bạn không thể trộn lẫn chúng. Toán tử `?` sẽ không tự động chuyển đổi một `Result` thành một `Option` hoặc ngược lại; trong những trường hợp đó, bạn có thể dùng các method như method `ok` trên `Result` hoặc method `ok_or` trên `Option` để thực hiện chuyển đổi một cách tường minh.

Cho đến giờ, tất cả các hàm `main` mà chúng ta đã dùng đều trả về `()`. Hàm `main` đặc biệt vì nó là điểm vào và điểm ra của một chương trình thực thi, và có những ràng buộc về kiểu trả về của nó để chương trình hoạt động như mong đợi.

May mắn thay, `main` cũng có thể trả về một `Result<(), E>`. Listing 9-12 có code từ Listing 9-10, nhưng chúng ta đã thay đổi kiểu trả về của `main` thành `Result<(), Box<dyn Error>>` và thêm giá trị trả về `Ok(())` vào cuối. Đoạn code này giờ sẽ compile được.

Tên file: src/main.rs

```rust
use std::error::Error;
use std::fs::File;

fn main() -> Result<(), Box<dyn Error>> {
    let greeting_file = File::open("hello.txt")?;

    Ok(())
}
```

[Listing 9-12](#listing-9-12): Thay đổi `main` để trả về `Result<(), E>` cho phép dùng toán tử `?` trên các giá trị `Result`.

Type `Box<dyn Error>` là một trait object, thứ mà chúng ta sẽ nói đến trong phần [“Dùng trait object để trừu tượng hóa hành vi chung”](ch18-02-trait-objects.md#using-trait-objects-to-abstract-over-shared-behavior) ở Chương 18. Hiện tại, bạn có thể hiểu `Box<dyn Error>` nghĩa là “bất kỳ loại lỗi nào.” Việc dùng `?` trên một giá trị `Result` trong một hàm `main` có type lỗi `Box<dyn Error>` là được phép, vì nó cho phép bất kỳ giá trị `Err` nào được trả về sớm. Mặc dù thân của hàm `main` này chỉ có thể trả về các lỗi có type `std::io::Error`, nhưng bằng cách chỉ định `Box<dyn Error>`, signature này sẽ vẫn đúng kể cả khi có thêm code trả về các lỗi khác được thêm vào thân của `main`.

Khi một hàm `main` trả về một `Result<(), E>`, file thực thi sẽ thoát với giá trị `0` nếu `main` trả về `Ok(())` và sẽ thoát với một giá trị khác 0 nếu `main` trả về một giá trị `Err`. Các file thực thi viết bằng C trả về số nguyên khi chúng thoát: các chương trình thoát thành công trả về số nguyên `0`, và các chương trình gặp lỗi trả về một số nguyên nào đó khác `0`. Rust cũng trả về số nguyên từ các file thực thi để tương thích với quy ước này.

Hàm `main` có thể trả về bất kỳ type nào implement [trait `std::process::Termination`](https://doc.rust-lang.org/stable/std/process/trait.Termination.html), trait này chứa một hàm `report` trả về một `ExitCode`. Hãy tham khảo tài liệu thư viện chuẩn để biết thêm thông tin về việc implement trait `Termination` cho các type của riêng bạn.

Giờ chúng ta đã thảo luận chi tiết về việc gọi `panic!` hay trả về `Result`, hãy quay lại chủ đề làm thế nào để quyết định cái nào phù hợp để dùng trong những trường hợp nào.
