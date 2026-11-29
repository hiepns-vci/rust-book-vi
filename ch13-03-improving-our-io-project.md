<!-- source: https://doc.rust-lang.org/stable/book/ch13-03-improving-our-io-project.html -->

## Cải thiện dự án I/O của chúng ta

Với kiến thức mới về iterator này, chúng ta có thể cải thiện dự án I/O ở Chương 12 bằng cách dùng iterator để làm cho nhiều chỗ trong code rõ ràng và ngắn gọn hơn. Hãy xem iterator có thể cải thiện phần implementation của hàm `Config::build` và hàm `search` như thế nào.

### Loại bỏ `clone` bằng cách dùng iterator

Trong Listing 12-6, chúng ta đã thêm code nhận một slice các giá trị `String` và tạo một instance của struct `Config` bằng cách truy cập slice theo chỉ số và clone các giá trị, cho phép struct `Config` sở hữu các giá trị đó. Trong Listing 13-17, chúng ta tái hiện lại implementation của hàm `Config::build` như nó đã có trong Listing 12-23.

Tên file: src/main.rs

```rust
impl Config {
    fn build(args: &[String]) -> Result<Config, &'static str> {
        if args.len() < 3 {
            return Err("not enough arguments");
        }

        let query = args[1].clone();
        let file_path = args[2].clone();

        let ignore_case = env::var("IGNORE_CASE").is_ok();

        Ok(Config {
            query,
            file_path,
            ignore_case,
        })
    }
}
```

[Listing 13-17](#listing-13-17): Tái hiện hàm `Config::build` từ Listing 12-23

Khi đó, chúng ta đã nói rằng đừng lo về các lời gọi `clone` kém hiệu quả vì chúng ta sẽ loại bỏ chúng trong tương lai. Và giờ chính là lúc đó!

Chúng ta cần `clone` ở đây vì chúng ta có một slice với các phần tử `String` trong tham số `args`, nhưng hàm `build` không sở hữu `args`. Để trả về ownership của một instance `Config`, chúng ta đã phải clone các giá trị cho các field `query` và `file_path` của `Config` để instance `Config` có thể sở hữu các giá trị của nó.

Với kiến thức mới về iterator, chúng ta có thể thay đổi hàm `build` để nhận ownership của một iterator làm đối số thay vì borrow một slice. Chúng ta sẽ dùng chức năng của iterator thay cho đoạn code kiểm tra độ dài của slice và truy cập theo chỉ số vào các vị trí cụ thể. Điều này sẽ làm rõ hàm `Config::build` đang làm gì, vì iterator sẽ truy cập các giá trị.

Một khi `Config::build` nhận ownership của iterator và không còn dùng các thao tác truy cập theo chỉ số có borrow nữa, chúng ta có thể move các giá trị `String` từ iterator vào `Config` thay vì gọi `clone` và tạo một vùng cấp phát mới.

#### Dùng trực tiếp iterator được trả về

Mở file *src/main.rs* của dự án I/O, file này trông như sau:

Tên file: src/main.rs

```rust
fn main() {
    let args: Vec<String> = env::args().collect();

    let config = Config::build(&args).unwrap_or_else(|err| {
        eprintln!("Problem parsing arguments: {err}");
        process::exit(1);
    });

    // --snip--
}
```

Trước tiên, chúng ta sẽ thay đổi phần đầu của hàm `main` mà chúng ta đã có trong Listing 12-24 thành đoạn code trong Listing 13-18, lần này dùng một iterator. Đoạn code này sẽ không compile được cho đến khi chúng ta cập nhật cả `Config::build`.

Tên file: src/main.rs

```rust
fn main() {
    let config = Config::build(env::args()).unwrap_or_else(|err| {
        eprintln!("Problem parsing arguments: {err}");
        process::exit(1);
    });

    // --snip--
}
```

[Listing 13-18](#listing-13-18): Truyền giá trị trả về của `env::args` cho `Config::build`

Hàm `env::args` trả về một iterator! Thay vì gom các giá trị của iterator vào một vector rồi truyền một slice cho `Config::build`, giờ đây chúng ta truyền trực tiếp ownership của iterator được trả về từ `env::args` cho `Config::build`.

Tiếp theo, chúng ta cần cập nhật định nghĩa của `Config::build`. Hãy thay đổi signature của `Config::build` thành như Listing 13-19. Code này vẫn chưa compile được, vì chúng ta cần cập nhật thân hàm.

Tên file: src/main.rs

```rust
impl Config {
    fn build(
        mut args: impl Iterator<Item = String>,
    ) -> Result<Config, &'static str> {
        // --snip--
```

[Listing 13-19](#listing-13-19): Cập nhật signature của `Config::build` để nhận vào một iterator

Tài liệu thư viện chuẩn cho hàm `env::args` cho thấy type của iterator mà nó trả về là `std::env::Args`, và type đó implement trait `Iterator` và trả về các giá trị `String`.

Chúng ta đã cập nhật signature của hàm `Config::build` để tham số `args` có một generic type với trait bound `impl Iterator<Item = String>` thay vì `&[String]`. Cách dùng cú pháp `impl Trait` mà chúng ta đã thảo luận trong phần [“Dùng trait làm tham số”](ch10-02-traits.md#traits-as-parameters) của Chương 10 có nghĩa là `args` có thể là bất kỳ type nào implement trait `Iterator` và trả về các phần tử `String`.

Vì chúng ta lấy ownership của `args` và sẽ thay đổi (mutate) `args` khi duyệt qua nó, chúng ta có thể thêm từ khóa `mut` vào phần khai báo tham số `args` để biến nó thành mutable.

#### Dùng các method của trait `Iterator`

Tiếp theo, chúng ta sẽ sửa thân hàm `Config::build`. Vì `args` implement trait `Iterator`, chúng ta biết mình có thể gọi method `next` trên nó! Listing 13-20 cập nhật đoạn code từ Listing 12-23 để dùng method `next`.

Tên file: src/main.rs

```rust
impl Config {
    fn build(
        mut args: impl Iterator<Item = String>,
    ) -> Result<Config, &'static str> {
        args.next();

        let query = match args.next() {
            Some(arg) => arg,
            None => return Err("Didn't get a query string"),
        };

        let file_path = match args.next() {
            Some(arg) => arg,
            None => return Err("Didn't get a file path"),
        };

        let ignore_case = env::var("IGNORE_CASE").is_ok();

        Ok(Config {
            query,
            file_path,
            ignore_case,
        })
    }
}
```

[Listing 13-20](#listing-13-20): Thay đổi thân hàm `Config::build` để dùng các method của iterator

Hãy nhớ rằng giá trị đầu tiên trong giá trị trả về của `env::args` là tên của chương trình. Chúng ta muốn bỏ qua giá trị đó và đi tới giá trị tiếp theo, nên trước tiên chúng ta gọi `next` và không làm gì với giá trị trả về. Sau đó, chúng ta gọi `next` để lấy giá trị mà chúng ta muốn đặt vào field `query` của `Config`. Nếu `next` trả về `Some`, chúng ta dùng `match` để trích xuất giá trị. Nếu nó trả về `None`, điều đó có nghĩa là không đủ đối số được truyền vào, và chúng ta return sớm với một giá trị `Err`. Chúng ta làm tương tự với giá trị `file_path`.

### Làm rõ code với iterator adapter

Chúng ta cũng có thể tận dụng iterator trong hàm `search` của dự án I/O, hàm này được tái hiện ở đây trong Listing 13-21 như nó đã có trong Listing 12-19.

Tên file: src/lib.rs

```rust
pub fn search<'a>(query: &str, contents: &'a str) -> Vec<&'a str> {
    let mut results = Vec::new();

    for line in contents.lines() {
        if line.contains(query) {
            results.push(line);
        }
    }

    results
}
```

[Listing 13-21](#listing-13-21): Implementation của hàm `search` từ Listing 12-19

Chúng ta có thể viết đoạn code này ngắn gọn hơn bằng cách dùng các method iterator adapter. Làm như vậy cũng giúp chúng ta tránh phải có một vector trung gian `results` mutable. Phong cách lập trình hàm (functional programming) ưu tiên giảm thiểu lượng trạng thái mutable để code rõ ràng hơn. Việc loại bỏ trạng thái mutable có thể cho phép một cải tiến trong tương lai là thực hiện việc tìm kiếm song song, vì chúng ta sẽ không phải quản lý việc truy cập đồng thời vào vector `results`. Listing 13-22 cho thấy thay đổi này.

Tên file: src/lib.rs

```rust
pub fn search<'a>(query: &str, contents: &'a str) -> Vec<&'a str> {
    contents
        .lines()
        .filter(|line| line.contains(query))
        .collect()
}
```

[Listing 13-22](#listing-13-22): Dùng các method iterator adapter trong implementation của hàm `search`

Nhớ lại rằng mục đích của hàm `search` là trả về tất cả các dòng trong `contents` có chứa `query`. Tương tự như ví dụ `filter` trong Listing 13-16, đoạn code này dùng adapter `filter` để chỉ giữ lại những dòng mà `line.contains(query)` trả về `true`. Sau đó chúng ta gom các dòng khớp vào một vector khác bằng `collect`. Đơn giản hơn nhiều! Bạn cứ thoải mái thực hiện thay đổi tương tự để dùng các method của iterator trong cả hàm `search_case_insensitive`.

Để cải thiện thêm nữa, hãy trả về một iterator từ hàm `search` bằng cách bỏ lời gọi `collect` và thay đổi kiểu trả về thành `impl Iterator<Item = &'a str>` để hàm trở thành một iterator adapter. Lưu ý rằng bạn cũng sẽ cần cập nhật các test! Hãy tìm kiếm trong một file lớn bằng công cụ `minigrep` của bạn trước và sau khi thực hiện thay đổi này để quan sát sự khác biệt về hành vi. Trước thay đổi này, chương trình sẽ không in ra kết quả nào cho đến khi nó gom xong tất cả kết quả, nhưng sau thay đổi, kết quả sẽ được in ra ngay khi tìm thấy từng dòng khớp, vì vòng lặp `for` trong hàm `run` có thể tận dụng tính lazy của iterator.

### Lựa chọn giữa vòng lặp và iterator

Câu hỏi hợp lý tiếp theo là bạn nên chọn phong cách nào trong code của mình và tại sao: implementation ban đầu trong Listing 13-21 hay phiên bản dùng iterator trong Listing 13-22 (giả sử chúng ta gom tất cả kết quả trước khi trả về thay vì trả về iterator). Phần lớn lập trình viên Rust thích dùng phong cách iterator hơn. Lúc đầu sẽ hơi khó làm quen một chút, nhưng một khi bạn đã nắm được các iterator adapter khác nhau và chúng làm gì, iterator có thể dễ hiểu hơn. Thay vì loay hoay với đủ thứ chi tiết của vòng lặp và việc tạo vector mới, code tập trung vào mục tiêu cấp cao của vòng lặp. Điều này trừu tượng hóa đi một phần code thông thường để dễ thấy hơn những khái niệm riêng biệt của đoạn code này, chẳng hạn như điều kiện lọc mà mỗi phần tử trong iterator phải thỏa mãn.

Nhưng liệu hai implementation này có thực sự tương đương không? Giả định theo trực giác có thể là vòng lặp ở cấp thấp hơn sẽ nhanh hơn. Hãy cùng nói về hiệu năng.
