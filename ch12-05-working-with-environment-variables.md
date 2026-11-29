<!-- source: https://doc.rust-lang.org/stable/book/ch12-05-working-with-environment-variables.html -->

## Làm việc với biến môi trường

Chúng ta sẽ cải thiện binary `minigrep` bằng cách thêm một tính năng bổ sung: một
tùy chọn tìm kiếm không phân biệt chữ hoa chữ thường (case-insensitive) mà người
dùng có thể bật thông qua một biến môi trường. Ta có thể biến tính năng này thành
một tùy chọn dòng lệnh và yêu cầu người dùng nhập nó mỗi lần muốn áp dụng, nhưng
bằng cách biến nó thành một biến môi trường, ta cho phép người dùng thiết lập biến
môi trường một lần và mọi lần tìm kiếm của họ đều không phân biệt hoa thường trong
phiên terminal đó.

### Viết một test thất bại cho tìm kiếm không phân biệt hoa thường

Đầu tiên, chúng ta thêm một hàm mới `search_case_insensitive` vào thư viện
`minigrep`, hàm này sẽ được gọi khi biến môi trường có giá trị. Ta sẽ tiếp tục theo
quy trình TDD, vì vậy bước đầu tiên lại là viết một test thất bại. Ta sẽ thêm một
test mới cho hàm mới `search_case_insensitive` và đổi tên test cũ từ `one_result`
thành `case_sensitive` để làm rõ sự khác biệt giữa hai test, như trong Listing
12-20.

Tên file: src/lib.rs

```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn case_sensitive() {
        let query = "duct";
        let contents = "\
Rust:
safe, fast, productive.
Pick three.
Duct tape.";

        assert_eq!(vec!["safe, fast, productive."], search(query, contents));
    }

    #[test]
    fn case_insensitive() {
        let query = "rUsT";
        let contents = "\
Rust:
safe, fast, productive.
Pick three.
Trust me.";

        assert_eq!(
            vec!["Rust:", "Trust me."],
            search_case_insensitive(query, contents)
        );
    }
}
```

[Listing 12-20](#listing-12-20): Thêm một test thất bại mới cho hàm không phân biệt hoa thường mà ta sắp thêm

Lưu ý rằng chúng ta cũng đã sửa `contents` của test cũ. Ta đã thêm một dòng mới với
văn bản `"Duct tape."` dùng chữ *D* viết hoa, dòng này không nên khớp với truy vấn
`"duct"` khi ta tìm kiếm theo cách phân biệt hoa thường. Thay đổi test cũ theo cách
này giúp đảm bảo rằng ta không vô tình làm hỏng chức năng tìm kiếm phân biệt hoa
thường mà ta đã triển khai. Test này giờ sẽ pass và nên tiếp tục pass trong khi ta
làm việc với tìm kiếm không phân biệt hoa thường.

Test mới cho tìm kiếm *không* phân biệt hoa thường dùng `"rUsT"` làm truy vấn.
Trong hàm `search_case_insensitive` mà ta sắp thêm, truy vấn `"rUsT"` nên khớp với
dòng chứa `"Rust:"` với chữ *R* viết hoa và khớp với dòng `"Trust me."` mặc dù cả
hai có cách viết hoa thường khác với truy vấn. Đây là test thất bại của chúng ta,
và nó sẽ không compile được vì ta chưa định nghĩa hàm `search_case_insensitive`.
Bạn có thể thoải mái thêm một bản triển khai khung (skeleton) luôn trả về một vector
rỗng, tương tự cách ta đã làm với hàm `search` trong Listing 12-16, để thấy test
compile được và thất bại.

### Triển khai hàm `search_case_insensitive`

Hàm `search_case_insensitive`, được trình bày trong Listing 12-21, sẽ gần như giống
hệt hàm `search`. Khác biệt duy nhất là ta sẽ chuyển `query` và từng `line` về chữ
thường, để bất kể đối số đầu vào viết hoa hay thường thế nào, chúng sẽ có cùng dạng
chữ khi ta kiểm tra xem dòng có chứa truy vấn hay không.

Tên file: src/lib.rs

```rust
pub fn search_case_insensitive<'a>(
    query: &str,
    contents: &'a str,
) -> Vec<&'a str> {
    let query = query.to_lowercase();
    let mut results = Vec::new();

    for line in contents.lines() {
        if line.to_lowercase().contains(&query) {
            results.push(line);
        }
    }

    results
}
```

[Listing 12-21](#listing-12-21): Định nghĩa hàm `search_case_insensitive` để chuyển truy vấn và dòng về chữ thường trước khi so sánh

Đầu tiên, chúng ta chuyển chuỗi `query` về chữ thường và lưu nó vào một biến mới
cùng tên, shadowing `query` ban đầu. Gọi `to_lowercase` trên truy vấn là cần thiết
để dù truy vấn của người dùng là `"rust"`, `"RUST"`, `"Rust"`, hay `"rUsT"`, ta đều
xử lý truy vấn như thể nó là `"rust"` và không phân biệt hoa thường. Mặc dù
`to_lowercase` sẽ xử lý được Unicode cơ bản, nó sẽ không chính xác 100%. Nếu đang
viết một ứng dụng thực tế, ta sẽ muốn làm thêm một chút việc ở đây, nhưng phần này
nói về biến môi trường chứ không phải Unicode, nên ta sẽ dừng ở đây.

Lưu ý rằng `query` giờ là một `String` thay vì một string slice, vì gọi
`to_lowercase` tạo ra dữ liệu mới thay vì tham chiếu tới dữ liệu có sẵn. Lấy ví dụ
truy vấn là `"rUsT"`: string slice đó không chứa chữ `u` hay `t` viết thường để ta
dùng, nên ta phải cấp phát một `String` mới chứa `"rust"`. Khi truyền `query` làm
đối số cho method `contains` lúc này, ta cần thêm dấu `&` vì signature của
`contains` được định nghĩa để nhận một string slice.

Tiếp theo, chúng ta thêm một lời gọi `to_lowercase` trên từng `line` để chuyển mọi
ký tự về chữ thường. Giờ khi đã chuyển `line` và `query` về chữ thường, ta sẽ tìm
thấy các kết quả khớp bất kể truy vấn viết hoa hay thường thế nào.

Hãy xem bản triển khai này có pass các test hay không:

```console
$ cargo test
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.33s
     Running unittests src/lib.rs (target/debug/deps/minigrep-9cd200e5fac0fc94)

running 2 tests
test tests::case_insensitive ... ok
test tests::case_sensitive ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running unittests src/main.rs (target/debug/deps/minigrep-9cd200e5fac0fc94)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests minigrep

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Tuyệt! Chúng đã pass. Giờ hãy gọi hàm mới `search_case_insensitive` từ hàm `run`.
Đầu tiên, ta sẽ thêm một tùy chọn cấu hình vào struct `Config` để chuyển đổi giữa
tìm kiếm phân biệt và không phân biệt hoa thường. Việc thêm field này sẽ gây ra lỗi
compiler vì ta chưa khởi tạo field này ở đâu cả:

Tên file: src/main.rs

```rust
pub struct Config {
    pub query: String,
    pub file_path: String,
    pub ignore_case: bool,
}
```

Chúng ta đã thêm field `ignore_case` giữ một giá trị Boolean. Tiếp theo, ta cần hàm
`run` kiểm tra giá trị của field `ignore_case` và dùng nó để quyết định gọi hàm
`search` hay hàm `search_case_insensitive`, như trong Listing 12-22. Code này vẫn
chưa compile được.

Tên file: src/main.rs

```rust
use minigrep::{search, search_case_insensitive};

// --snip--

fn run(config: Config) -> Result<(), Box<dyn Error>> {
    let contents = fs::read_to_string(config.file_path)?;

    let results = if config.ignore_case {
        search_case_insensitive(&config.query, &contents)
    } else {
        search(&config.query, &contents)
    };

    for line in results {
        println!("{line}");
    }

    Ok(())
}
```

[Listing 12-22](#listing-12-22): Gọi `search` hoặc `search_case_insensitive` dựa trên giá trị trong `config.ignore_case`

Cuối cùng, chúng ta cần kiểm tra biến môi trường. Các hàm để làm việc với biến môi
trường nằm trong module `env` của thư viện chuẩn, module này đã có trong scope ở đầu
*src/main.rs*. Ta sẽ dùng hàm `var` từ module `env` để kiểm tra xem có giá trị nào
được thiết lập cho biến môi trường tên `IGNORE_CASE` hay không, như trong Listing
12-23.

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

[Listing 12-23](#listing-12-23): Kiểm tra bất kỳ giá trị nào trong biến môi trường tên `IGNORE_CASE`

Ở đây, chúng ta tạo một biến mới, `ignore_case`. Để đặt giá trị cho nó, ta gọi hàm
`env::var` và truyền cho nó tên của biến môi trường `IGNORE_CASE`. Hàm `env::var`
trả về một `Result`, sẽ là variant thành công `Ok` chứa giá trị của biến môi trường
nếu biến môi trường được đặt bất kỳ giá trị nào. Nó sẽ trả về variant `Err` nếu
biến môi trường chưa được đặt.

Chúng ta dùng method `is_ok` trên `Result` để kiểm tra xem biến môi trường đã được
đặt hay chưa, điều đó có nghĩa là chương trình nên tìm kiếm không phân biệt hoa
thường. Nếu biến môi trường `IGNORE_CASE` không được đặt giá trị gì, `is_ok` sẽ trả
về `false` và chương trình sẽ thực hiện tìm kiếm phân biệt hoa thường. Ta không
quan tâm đến *giá trị* của biến môi trường, chỉ quan tâm nó đã được đặt hay chưa,
nên ta kiểm tra `is_ok` thay vì dùng `unwrap`, `expect`, hay bất kỳ method nào khác
mà ta đã thấy trên `Result`.

Chúng ta truyền giá trị trong biến `ignore_case` cho instance `Config` để hàm `run`
có thể đọc giá trị đó và quyết định gọi `search_case_insensitive` hay `search`, như
ta đã triển khai trong Listing 12-22.

Hãy thử xem! Đầu tiên, ta sẽ chạy chương trình khi chưa đặt biến môi trường và với
truy vấn `to`, truy vấn này sẽ khớp với mọi dòng chứa từ *to* viết thường hoàn
toàn:

```console
$ cargo run -- to poem.txt
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.0s
     Running `target/debug/minigrep to poem.txt`
Are you nobody, too?
How dreary to be somebody!
```

Có vẻ vẫn hoạt động! Giờ hãy chạy chương trình với `IGNORE_CASE` được đặt thành `1`
nhưng với cùng truy vấn `to`:

```console
$ IGNORE_CASE=1 cargo run -- to poem.txt
```

Nếu bạn đang dùng PowerShell, bạn sẽ cần đặt biến môi trường và chạy chương trình
như những lệnh riêng biệt:

```console
PS> $Env:IGNORE_CASE=1; cargo run -- to poem.txt
```

Việc này sẽ làm `IGNORE_CASE` tồn tại trong suốt phần còn lại của phiên shell. Có
thể bỏ đặt nó bằng cmdlet `Remove-Item`:

```console
PS> Remove-Item Env:IGNORE_CASE
```

Chúng ta sẽ nhận được những dòng chứa *to* có thể có chữ viết hoa:

```console
Are you nobody, too?
How dreary to be somebody!
To tell your name the livelong day
To an admiring bog!
```

Xuất sắc, ta cũng nhận được các dòng chứa *To*! Chương trình `minigrep` giờ có thể
tìm kiếm không phân biệt hoa thường, được điều khiển bởi một biến môi trường. Giờ
bạn đã biết cách quản lý các tùy chọn được đặt bằng đối số dòng lệnh hoặc biến môi
trường.

Một số chương trình cho phép dùng đối số *và* biến môi trường cho cùng một cấu hình.
Trong những trường hợp đó, chương trình sẽ quyết định cái nào được ưu tiên hơn. Như
một bài tập tự làm khác, hãy thử điều khiển việc phân biệt hoa thường thông qua
hoặc một đối số dòng lệnh hoặc một biến môi trường. Hãy quyết định đối số dòng lệnh
hay biến môi trường nên được ưu tiên nếu chương trình được chạy với một cái đặt là
phân biệt hoa thường và cái kia đặt là bỏ qua hoa thường.

Module `std::env` chứa nhiều tính năng hữu ích khác để làm việc với biến môi trường:
hãy xem tài liệu của nó để biết những gì có sẵn.
