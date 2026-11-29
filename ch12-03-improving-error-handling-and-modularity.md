<!-- source: https://doc.rust-lang.org/stable/book/ch12-03-improving-error-handling-and-modularity.html -->

## Refactor để cải thiện tính module hóa và xử lý lỗi

Để cải thiện chương trình, chúng ta sẽ sửa bốn vấn đề liên quan đến cấu trúc của
chương trình và cách nó xử lý các lỗi tiềm ẩn. Thứ nhất, hàm `main` hiện đang
thực hiện hai nhiệm vụ: nó phân tích (parse) đối số và đọc file. Khi chương trình
lớn dần, số lượng nhiệm vụ riêng biệt mà hàm `main` đảm nhận sẽ tăng lên. Khi một
hàm gánh thêm trách nhiệm, việc suy luận về nó trở nên khó khăn hơn, khó test hơn,
và khó thay đổi hơn mà không làm hỏng một phần nào đó của nó. Tốt nhất là tách
chức năng ra để mỗi hàm chỉ chịu trách nhiệm cho một nhiệm vụ.

Vấn đề này cũng gắn với vấn đề thứ hai: mặc dù `query` và `file_path` là các biến
cấu hình của chương trình, những biến như `contents` lại được dùng để thực hiện
logic của chương trình. `main` càng dài, ta càng cần đưa nhiều biến vào scope; càng
có nhiều biến trong scope, càng khó theo dõi mục đích của từng biến. Tốt nhất là
gom các biến cấu hình vào một cấu trúc để làm rõ mục đích của chúng.

Vấn đề thứ ba là chúng ta đã dùng `expect` để in thông báo lỗi khi đọc file thất
bại, nhưng thông báo lỗi chỉ in ra `Should have been able to read the file`. Việc
đọc file có thể thất bại theo nhiều cách: ví dụ, file có thể không tồn tại, hoặc
ta có thể không có quyền mở nó. Hiện tại, bất kể tình huống nào, chúng ta cũng in
cùng một thông báo lỗi cho mọi trường hợp, điều này chẳng cung cấp cho người dùng
thông tin gì cả!

Thứ tư, chúng ta dùng `expect` để xử lý lỗi, và nếu người dùng chạy chương trình
mà không chỉ định đủ đối số, họ sẽ nhận được lỗi `index out of bounds` từ Rust,
một lỗi không giải thích rõ vấn đề. Tốt nhất là toàn bộ code xử lý lỗi nằm ở một
chỗ, để những người bảo trì sau này chỉ cần tham khảo một nơi duy nhất nếu logic
xử lý lỗi cần thay đổi. Đặt toàn bộ code xử lý lỗi ở một chỗ cũng giúp đảm bảo
rằng chúng ta in ra các thông báo có ý nghĩa với người dùng cuối.

Hãy giải quyết bốn vấn đề này bằng cách refactor dự án.

### Tách biệt các mối quan tâm (Separation of Concerns) trong dự án binary

Vấn đề tổ chức khi dồn trách nhiệm của nhiều nhiệm vụ vào hàm `main` là điều
phổ biến ở nhiều dự án binary. Vì vậy, nhiều lập trình viên Rust thấy hữu ích khi
tách các mối quan tâm riêng biệt của một chương trình binary khi hàm `main` bắt
đầu trở nên lớn. Quá trình này gồm các bước sau:

- Tách chương trình thành một file *main.rs* và một file *lib.rs*, rồi chuyển
  logic của chương trình sang *lib.rs*.
- Chừng nào logic parse dòng lệnh còn nhỏ, nó có thể ở lại trong hàm `main`.
- Khi logic parse dòng lệnh bắt đầu phức tạp, hãy tách nó ra khỏi hàm `main`
  vào các hàm hoặc type khác.

Các trách nhiệm còn lại trong hàm `main` sau quá trình này nên được giới hạn ở
những việc sau:

- Gọi logic parse dòng lệnh với các giá trị đối số
- Thiết lập mọi cấu hình khác
- Gọi một hàm `run` trong *lib.rs*
- Xử lý lỗi nếu `run` trả về lỗi

Pattern này xoay quanh việc tách biệt các mối quan tâm: *main.rs* lo việc chạy
chương trình và *lib.rs* lo toàn bộ logic của nhiệm vụ cần làm. Vì bạn không thể
test trực tiếp hàm `main`, cấu trúc này cho phép bạn test toàn bộ logic của chương
trình bằng cách chuyển nó ra khỏi hàm `main`. Phần code còn lại trong hàm `main`
sẽ đủ nhỏ để kiểm chứng tính đúng đắn chỉ bằng cách đọc nó. Hãy làm lại chương
trình theo quy trình này.

#### Tách phần parse đối số

Chúng ta sẽ tách chức năng parse đối số vào một hàm mà `main` sẽ gọi. Listing 12-5
cho thấy phần đầu mới của hàm `main`, gọi một hàm mới `parse_config` mà ta sẽ định
nghĩa trong *src/main.rs*.

Tên file: src/main.rs

```rust
fn main() {
    let args: Vec<String> = env::args().collect();

    let (query, file_path) = parse_config(&args);

    // --snip--
}

fn parse_config(args: &[String]) -> (&str, &str) {
    let query = &args[1];
    let file_path = &args[2];

    (query, file_path)
}
```

[Listing 12-5](#listing-12-5): Tách hàm `parse_config` ra khỏi `main`

Chúng ta vẫn gom các đối số dòng lệnh vào một vector, nhưng thay vì gán giá trị
đối số ở chỉ số 1 cho biến `query` và giá trị đối số ở chỉ số 2 cho biến
`file_path` bên trong hàm `main`, ta truyền toàn bộ vector cho hàm `parse_config`.
Hàm `parse_config` khi đó nắm giữ logic xác định đối số nào vào biến nào và trả
các giá trị về lại cho `main`. Chúng ta vẫn tạo các biến `query` và `file_path`
trong `main`, nhưng `main` không còn chịu trách nhiệm xác định sự tương ứng giữa
các đối số dòng lệnh và các biến.

Việc làm lại này có vẻ hơi quá mức với một chương trình nhỏ như của chúng ta,
nhưng ta đang refactor theo từng bước nhỏ, tăng dần. Sau khi thực hiện thay đổi
này, hãy chạy lại chương trình để kiểm tra rằng việc parse đối số vẫn hoạt động.
Kiểm tra tiến độ thường xuyên là điều tốt, giúp xác định nguyên nhân của vấn đề
khi chúng xảy ra.

#### Gom nhóm các giá trị cấu hình

Chúng ta có thể đi thêm một bước nhỏ nữa để cải thiện hàm `parse_config`. Hiện tại,
ta đang trả về một tuple, nhưng rồi ngay lập tức lại tách tuple đó thành từng phần
riêng lẻ. Đây là dấu hiệu cho thấy có lẽ chúng ta chưa có được sự trừu tượng hóa
phù hợp.

Một dấu hiệu khác cho thấy còn chỗ để cải thiện là phần `config` trong
`parse_config`, ngụ ý rằng hai giá trị ta trả về có liên quan với nhau và đều là
một phần của cùng một giá trị cấu hình. Hiện tại chúng ta chưa thể hiện ý nghĩa
này trong cấu trúc dữ liệu, ngoài việc gom hai giá trị vào một tuple; thay vào đó,
ta sẽ đặt hai giá trị vào một struct và đặt cho mỗi field của struct một cái tên
có ý nghĩa. Làm như vậy sẽ giúp những người bảo trì code này sau này dễ hiểu hơn
về việc các giá trị khác nhau liên quan với nhau thế nào và mục đích của chúng là
gì.

Listing 12-6 cho thấy các cải tiến cho hàm `parse_config`.

Tên file: src/main.rs

```rust
fn main() {
    let args: Vec<String> = env::args().collect();

    let config = parse_config(&args);

    println!("Searching for {}", config.query);
    println!("In file {}", config.file_path);

    let contents = fs::read_to_string(config.file_path)
        .expect("Should have been able to read the file");

    // --snip--
}

struct Config {
    query: String,
    file_path: String,
}

fn parse_config(args: &[String]) -> Config {
    let query = args[1].clone();
    let file_path = args[2].clone();

    Config { query, file_path }
}
```

[Listing 12-6](#listing-12-6): Refactor `parse_config` để trả về một instance của struct `Config`

Chúng ta đã thêm một struct tên `Config` được định nghĩa với các field tên `query`
và `file_path`. Signature của `parse_config` giờ cho biết nó trả về một giá trị
`Config`. Trong thân của `parse_config`, nơi trước đây ta trả về các string slice
tham chiếu tới các giá trị `String` trong `args`, giờ ta định nghĩa `Config` chứa
các giá trị `String` được sở hữu (owned). Biến `args` trong `main` là chủ sở hữu
(owner) của các giá trị đối số và chỉ cho phép hàm `parse_config` borrow chúng,
nghĩa là chúng ta sẽ vi phạm quy tắc borrowing của Rust nếu `Config` cố gắng lấy
ownership của các giá trị trong `args`.

Có nhiều cách để quản lý dữ liệu `String`; cách dễ nhất, dù hơi kém hiệu quả, là
gọi method `clone` trên các giá trị. Việc này sẽ tạo một bản sao đầy đủ của dữ
liệu để instance `Config` sở hữu, tốn nhiều thời gian và bộ nhớ hơn so với lưu một
reference tới dữ liệu chuỗi. Tuy nhiên, clone dữ liệu cũng giúp code của chúng ta
rất đơn giản vì ta không phải quản lý lifetime của các reference; trong hoàn cảnh
này, hy sinh một chút hiệu năng để đổi lấy sự đơn giản là một sự đánh đổi đáng
giá.

### Những đánh đổi khi dùng `clone`

Nhiều Rustacean có xu hướng tránh dùng `clone` để sửa các vấn đề ownership vì chi
phí runtime của nó. Trong [Chương 13](ch13-00-functional-features.md), bạn sẽ học
cách dùng những method hiệu quả hơn trong loại tình huống này. Nhưng hiện tại,
sao chép vài chuỗi để tiếp tục tiến lên là hoàn toàn ổn, vì bạn chỉ thực hiện các
bản sao này một lần và đường dẫn file cùng chuỗi truy vấn của bạn rất nhỏ. Có một
chương trình chạy được nhưng hơi kém hiệu quả vẫn tốt hơn là cố tối ưu hóa quá mức
code ngay từ lần viết đầu tiên. Khi bạn có nhiều kinh nghiệm hơn với Rust, sẽ dễ
dàng hơn để bắt đầu với giải pháp hiệu quả nhất, nhưng hiện tại, gọi `clone` là
hoàn toàn chấp nhận được.

Chúng ta đã cập nhật `main` để nó đặt instance của `Config` mà `parse_config` trả
về vào một biến tên `config`, và cập nhật đoạn code trước đây dùng các biến riêng
lẻ `query` và `file_path` để giờ nó dùng các field trên struct `Config` thay thế.

Giờ đây code của chúng ta thể hiện rõ hơn rằng `query` và `file_path` có liên quan
với nhau và mục đích của chúng là cấu hình cách chương trình sẽ hoạt động. Bất kỳ
đoạn code nào dùng các giá trị này đều biết tìm chúng trong instance `config`, ở
các field được đặt tên theo mục đích của chúng.

#### Tạo constructor cho `Config`

Đến giờ, chúng ta đã tách logic chịu trách nhiệm parse các đối số dòng lệnh ra
khỏi `main` và đặt nó vào hàm `parse_config`. Làm vậy giúp ta thấy rằng các giá
trị `query` và `file_path` có liên quan với nhau, và mối quan hệ đó nên được thể
hiện trong code. Sau đó ta thêm struct `Config` để đặt tên cho mục đích chung của
`query` và `file_path`, và để có thể trả về tên của các giá trị dưới dạng tên field
của struct từ hàm `parse_config`.

Vậy, giờ khi mục đích của hàm `parse_config` là tạo một instance `Config`, ta có
thể đổi `parse_config` từ một hàm thông thường thành một hàm tên `new` gắn với
struct `Config`. Thay đổi này sẽ làm code đúng phong cách (idiomatic) hơn. Ta có
thể tạo instance của các type trong thư viện chuẩn, chẳng hạn `String`, bằng cách
gọi `String::new`. Tương tự, bằng cách đổi `parse_config` thành một hàm `new` gắn
với `Config`, ta sẽ có thể tạo instance của `Config` bằng cách gọi `Config::new`.
Listing 12-7 cho thấy những thay đổi cần thực hiện.

Tên file: src/main.rs

```rust
fn main() {
    let args: Vec<String> = env::args().collect();

    let config = Config::new(&args);

    // --snip--
}

// --snip--

impl Config {
    fn new(args: &[String]) -> Config {
        let query = args[1].clone();
        let file_path = args[2].clone();

        Config { query, file_path }
    }
}
```

[Listing 12-7](#listing-12-7): Đổi `parse_config` thành `Config::new`

Chúng ta đã cập nhật `main` ở chỗ trước đây gọi `parse_config` để giờ gọi
`Config::new`. Ta đã đổi tên `parse_config` thành `new` và chuyển nó vào trong một
block `impl`, block này gắn hàm `new` với `Config`. Hãy thử compile lại code này để
đảm bảo nó hoạt động.

### Sửa phần xử lý lỗi

Bây giờ chúng ta sẽ sửa phần xử lý lỗi. Hãy nhớ lại rằng việc cố truy cập các giá
trị trong vector `args` ở chỉ số 1 hoặc chỉ số 2 sẽ khiến chương trình panic nếu
vector chứa ít hơn ba phần tử. Hãy thử chạy chương trình mà không có đối số nào;
kết quả sẽ như sau:

```console
$ cargo run
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.0s
     Running `target/debug/minigrep`

thread 'main' (6023615) panicked at src/main.rs:27:21:
index out of bounds: the len is 1 but the index is 1
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Dòng `index out of bounds: the len is 1 but the index is 1` là một thông báo lỗi
dành cho lập trình viên. Nó sẽ không giúp người dùng cuối hiểu được họ nên làm gì.
Hãy sửa điều đó ngay bây giờ.

#### Cải thiện thông báo lỗi

Trong Listing 12-8, chúng ta thêm một bước kiểm tra trong hàm `new` để xác minh
rằng slice đủ dài trước khi truy cập chỉ số 1 và chỉ số 2. Nếu slice không đủ dài,
chương trình sẽ panic và hiển thị một thông báo lỗi tốt hơn.

Tên file: src/main.rs

```rust
    // --snip--
    fn new(args: &[String]) -> Config {
        if args.len() < 3 {
            panic!("not enough arguments");
        }
        // --snip--
```

[Listing 12-8](#listing-12-8): Thêm bước kiểm tra số lượng đối số

Đoạn code này tương tự [hàm `Guess::new` mà chúng ta đã viết trong Listing
9-13](ch09-03-to-panic-or-not-to-panic.md#creating-custom-types-for-validation), nơi ta gọi `panic!` khi đối số
`value` nằm ngoài khoảng giá trị hợp lệ. Thay vì kiểm tra một khoảng giá trị ở đây,
chúng ta kiểm tra rằng độ dài của `args` ít nhất là `3`, và phần còn lại của hàm có
thể hoạt động với giả định rằng điều kiện này đã được thỏa mãn. Nếu `args` có ít
hơn ba phần tử, điều kiện này sẽ là `true`, và ta gọi macro `panic!` để kết thúc
chương trình ngay lập tức.

Với vài dòng code bổ sung này trong `new`, hãy chạy lại chương trình mà không có
đối số nào để xem lỗi giờ trông như thế nào:

```console
$ cargo run
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.0s
     Running `target/debug/minigrep`

thread 'main' (6023776) panicked at src/main.rs:26:13:
not enough arguments
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Output này tốt hơn: giờ chúng ta có một thông báo lỗi hợp lý. Tuy nhiên, ta cũng
có những thông tin thừa mà ta không muốn đưa cho người dùng. Có lẽ kỹ thuật chúng
ta dùng trong Listing 9-13 không phải là kỹ thuật tốt nhất ở đây: lời gọi `panic!`
phù hợp với vấn đề lập trình hơn là vấn đề sử dụng, [như đã thảo luận ở Chương
9](ch09-03-to-panic-or-not-to-panic.md#guidelines-for-error-handling). Thay vào đó,
chúng ta sẽ dùng kỹ thuật khác mà bạn đã học ở Chương 9—[trả về một
`Result`](ch09-02-recoverable-errors-with-result.md) cho biết hoặc thành công hoặc lỗi.

#### Trả về `Result` thay vì gọi `panic!`

Thay vào đó, chúng ta có thể trả về một giá trị `Result` chứa một instance `Config`
trong trường hợp thành công và mô tả vấn đề trong trường hợp lỗi. Ta cũng sẽ đổi
tên hàm từ `new` thành `build` vì nhiều lập trình viên kỳ vọng các hàm `new` không
bao giờ thất bại. Khi `Config::build` giao tiếp với `main`, ta có thể dùng type
`Result` để báo hiệu rằng đã có vấn đề. Sau đó, ta có thể đổi `main` để chuyển một
variant `Err` thành một lỗi thực tế hơn cho người dùng, không kèm phần văn bản xung
quanh về `thread 'main'` và `RUST_BACKTRACE` mà lời gọi `panic!` gây ra.

Listing 12-9 cho thấy những thay đổi cần thực hiện với giá trị trả về của hàm mà
giờ ta gọi là `Config::build` và phần thân hàm cần thiết để trả về một `Result`.
Lưu ý rằng code này sẽ không compile được cho đến khi ta cập nhật cả `main`, việc
mà chúng ta sẽ làm trong listing tiếp theo.

Tên file: src/main.rs

```rust
impl Config {
    fn build(args: &[String]) -> Result<Config, &'static str> {
        if args.len() < 3 {
            return Err("not enough arguments");
        }

        let query = args[1].clone();
        let file_path = args[2].clone();

        Ok(Config { query, file_path })
    }
}
```

[Listing 12-9](#listing-12-9): Trả về một `Result` từ `Config::build`

Hàm `build` của chúng ta trả về một `Result` với một instance `Config` trong trường
hợp thành công và một string literal trong trường hợp lỗi. Các giá trị lỗi của
chúng ta sẽ luôn là các string literal có lifetime `'static`.

Chúng ta đã thực hiện hai thay đổi trong thân hàm: thay vì gọi `panic!` khi người
dùng không truyền đủ đối số, giờ ta trả về một giá trị `Err`, và ta đã bọc giá trị
trả về `Config` trong một `Ok`. Những thay đổi này làm cho hàm phù hợp với type
signature mới của nó.

Trả về một giá trị `Err` từ `Config::build` cho phép hàm `main` xử lý giá trị
`Result` được trả về từ hàm `build` và thoát tiến trình một cách gọn gàng hơn trong
trường hợp lỗi.

#### Gọi `Config::build` và xử lý lỗi

Để xử lý trường hợp lỗi và in ra một thông báo thân thiện với người dùng, chúng ta
cần cập nhật `main` để xử lý `Result` được trả về bởi `Config::build`, như trong
Listing 12-10. Ta cũng sẽ không giao cho `panic!` trách nhiệm thoát công cụ dòng
lệnh với mã lỗi khác 0 nữa, mà tự triển khai việc đó bằng tay. Trạng thái thoát (exit status)
khác 0 là một quy ước để báo cho tiến trình đã gọi chương trình của chúng ta biết
rằng chương trình đã thoát với trạng thái lỗi.

Tên file: src/main.rs

```rust
use std::process;

fn main() {
    let args: Vec<String> = env::args().collect();

    let config = Config::build(&args).unwrap_or_else(|err| {
        println!("Problem parsing arguments: {err}");
        process::exit(1);
    });

    // --snip--
```

[Listing 12-10](#listing-12-10): Thoát với mã lỗi nếu việc build một `Config` thất bại

Trong listing này, chúng ta đã dùng một method mà ta chưa tìm hiểu chi tiết:
`unwrap_or_else`, được định nghĩa trên `Result<T, E>` bởi thư viện chuẩn. Dùng
`unwrap_or_else` cho phép ta định nghĩa cách xử lý lỗi tùy chỉnh, không dùng
`panic!`. Nếu `Result` là một giá trị `Ok`, hành vi của method này tương tự
`unwrap`: nó trả về giá trị bên trong mà `Ok` đang bọc. Tuy nhiên, nếu giá trị là
một giá trị `Err`, method này sẽ gọi đoạn code trong closure, tức là một hàm ẩn
danh mà ta định nghĩa và truyền làm đối số cho `unwrap_or_else`. Chúng ta sẽ tìm
hiểu closure chi tiết hơn ở [Chương 13](ch13-00-functional-features.md). Hiện tại,
bạn chỉ cần biết rằng `unwrap_or_else` sẽ truyền giá trị bên trong của `Err`, trong
trường hợp này là chuỗi tĩnh `"not enough arguments"` mà ta đã thêm ở Listing 12-9,
cho closure của chúng ta thông qua đối số `err` xuất hiện giữa hai dấu gạch đứng.
Đoạn code trong closure sau đó có thể dùng giá trị `err` khi nó chạy.

Chúng ta đã thêm một dòng `use` mới để đưa `process` từ thư viện chuẩn vào scope.
Đoạn code trong closure sẽ được chạy trong trường hợp lỗi chỉ có hai dòng: ta in
giá trị `err` rồi gọi `process::exit`. Hàm `process::exit` sẽ dừng chương trình
ngay lập tức và trả về con số được truyền vào làm mã trạng thái thoát. Điều này
tương tự cách xử lý dựa trên `panic!` mà ta đã dùng trong Listing 12-8, nhưng giờ
ta không còn nhận toàn bộ output thừa nữa. Hãy thử xem:

```console
$ cargo run
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.48s
     Running `target/debug/minigrep`
Problem parsing arguments: not enough arguments
```

Tuyệt! Output này thân thiện với người dùng hơn nhiều.

### Tách logic ra khỏi `main`

Giờ khi đã refactor xong phần parse cấu hình, hãy chuyển sang logic của chương
trình. Như đã nói trong [“Tách biệt các mối quan tâm trong dự án
binary”](#separation-of-concerns-for-binary-projects), chúng ta sẽ
tách ra một hàm tên `run` chứa toàn bộ logic hiện đang nằm trong hàm `main` mà
không liên quan đến việc thiết lập cấu hình hay xử lý lỗi. Khi xong, hàm `main` sẽ
ngắn gọn và dễ kiểm chứng bằng mắt, và ta sẽ có thể viết test cho toàn bộ phần
logic còn lại.

Listing 12-11 cho thấy cải tiến nhỏ, tăng dần là tách ra hàm `run`.

Tên file: src/main.rs

```rust
fn main() {
    // --snip--

    println!("Searching for {}", config.query);
    println!("In file {}", config.file_path);

    run(config);
}

fn run(config: Config) {
    let contents = fs::read_to_string(config.file_path)
        .expect("Should have been able to read the file");

    println!("With text:\n{contents}");
}

// --snip--
```

[Listing 12-11](#listing-12-11): Tách ra hàm `run` chứa phần logic còn lại của chương trình

Hàm `run` giờ chứa toàn bộ logic còn lại từ `main`, bắt đầu từ việc đọc file. Hàm
`run` nhận instance `Config` làm đối số.

#### Trả về lỗi từ `run`

Với phần logic còn lại của chương trình đã được tách vào hàm `run`, chúng ta có thể
cải thiện việc xử lý lỗi, giống như đã làm với `Config::build` trong Listing 12-9.
Thay vì để chương trình panic bằng cách gọi `expect`, hàm `run` sẽ trả về một
`Result<T, E>` khi có gì đó sai. Điều này sẽ cho phép ta tiếp tục gom logic xử lý
lỗi vào `main` theo cách thân thiện với người dùng. Listing 12-12 cho thấy những
thay đổi cần thực hiện với signature và thân của `run`.

Tên file: src/main.rs

```rust
use std::error::Error;

// --snip--

fn run(config: Config) -> Result<(), Box<dyn Error>> {
    let contents = fs::read_to_string(config.file_path)?;

    println!("With text:\n{contents}");

    Ok(())
}
```

[Listing 12-12](#listing-12-12): Đổi hàm `run` để trả về `Result`

Chúng ta đã thực hiện ba thay đổi quan trọng ở đây. Thứ nhất, ta đổi kiểu trả về
của hàm `run` thành `Result<(), Box<dyn Error>>`. Trước đây hàm này trả về unit
type, `()`, và ta giữ nguyên nó làm giá trị trả về trong trường hợp `Ok`.

Với type của lỗi, chúng ta dùng trait object `Box<dyn Error>` (và đã đưa
`std::error::Error` vào scope bằng một câu lệnh `use` ở đầu file). Chúng ta sẽ tìm
hiểu trait object ở [Chương 18](ch18-00-oop.md). Hiện tại, chỉ cần biết rằng
`Box<dyn Error>` nghĩa là hàm sẽ trả về một type có triển khai trait `Error`,
nhưng ta không phải chỉ định cụ thể giá trị trả về sẽ là type nào. Điều này cho ta
sự linh hoạt để trả về các giá trị lỗi có thể thuộc những type khác nhau trong
những trường hợp lỗi khác nhau. Từ khóa `dyn` là viết tắt của *dynamic* (động).

Thứ hai, chúng ta đã bỏ lời gọi `expect` để dùng toán tử `?`, như đã nói ở
[Chương 9](ch09-02-recoverable-errors-with-result.md#a-shortcut-for-propagating-errors-the--operator).
Thay vì `panic!` khi gặp lỗi, `?` sẽ trả về giá trị lỗi từ hàm hiện tại để bên
gọi xử lý.

Thứ ba, hàm `run` giờ trả về một giá trị `Ok` trong trường hợp thành công. Ta đã
khai báo type thành công của hàm `run` là `()` trong signature, nghĩa là ta cần
bọc giá trị unit type trong giá trị `Ok`. Cú pháp `Ok(())` này thoạt nhìn có thể
hơi lạ. Nhưng dùng `()` như thế này là cách idiomatic để chỉ ra rằng chúng ta gọi
`run` chỉ vì các tác dụng phụ (side effect) của nó; nó không trả về giá trị nào mà
ta cần.

Khi bạn chạy code này, nó sẽ compile được nhưng sẽ hiển thị một cảnh báo:

```console
$ cargo run -- the poem.txt
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
warning: unused `Result` that must be used
  --> src/main.rs:19:5
   |
19 |     run(config);
   |     ^^^^^^^^^^^
   |
   = note: this `Result` may be an `Err` variant, which should be handled
   = note: `#[warn(unused_must_use)]` (part of `#[warn(unused)]`) on by default
help: use `let _ = ...` to ignore the resulting value
   |
19 |     let _ = run(config);
   |     +++++++

warning: `minigrep` (bin "minigrep") generated 1 warning
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.71s
     Running `target/debug/minigrep the poem.txt`
Searching for the
In file poem.txt
With text:
I'm nobody! Who are you?
Are you nobody, too?
Then there's a pair of us - don't tell!
They'd banish us, you know.

How dreary to be somebody!
How public, like a frog
To tell your name the livelong day
To an admiring bog!
```

Rust cho chúng ta biết rằng code đã bỏ qua giá trị `Result` và giá trị `Result` đó
có thể cho biết đã xảy ra lỗi. Nhưng chúng ta không kiểm tra xem có lỗi hay không,
và compiler nhắc ta rằng có lẽ ta đã định có một đoạn code xử lý lỗi ở đây! Hãy
khắc phục vấn đề đó ngay bây giờ.

#### Xử lý lỗi trả về từ `run` trong `main`

Chúng ta sẽ kiểm tra lỗi và xử lý chúng bằng một kỹ thuật tương tự kỹ thuật đã
dùng với `Config::build` trong Listing 12-10, nhưng có một chút khác biệt:

Tên file: src/main.rs

```rust
fn main() {
    // --snip--

    println!("Searching for {}", config.query);
    println!("In file {}", config.file_path);

    if let Err(e) = run(config) {
        println!("Application error: {e}");
        process::exit(1);
    }
}
```

Chúng ta dùng `if let` thay vì `unwrap_or_else` để kiểm tra xem `run` có trả về một
giá trị `Err` hay không và gọi `process::exit(1)` nếu có. Hàm `run` không trả về
một giá trị mà ta muốn `unwrap` theo cách giống như `Config::build` trả về instance
`Config`. Vì `run` trả về `()` trong trường hợp thành công, ta chỉ quan tâm đến
việc phát hiện lỗi, nên không cần `unwrap_or_else` để trả về giá trị đã unwrap, vốn
chỉ là `()`.

Phần thân của `if let` và của hàm `unwrap_or_else` là giống nhau trong cả hai
trường hợp: ta in lỗi ra và thoát.

### Tách code vào một library crate

Dự án `minigrep` của chúng ta đến giờ trông khá ổn! Bây giờ ta sẽ tách file
*src/main.rs* và đặt một phần code vào file *src/lib.rs*. Bằng cách đó, ta có thể
test code và có một file *src/main.rs* với ít trách nhiệm hơn.

Hãy định nghĩa phần code chịu trách nhiệm tìm kiếm văn bản trong *src/lib.rs* thay
vì trong *src/main.rs*, điều này sẽ cho phép chúng ta (hoặc bất kỳ ai khác dùng thư
viện `minigrep` của chúng ta) gọi hàm tìm kiếm từ nhiều ngữ cảnh hơn là chỉ từ
binary `minigrep`.

Trước tiên, hãy định nghĩa signature của hàm `search` trong *src/lib.rs* như trong
Listing 12-13, với phần thân gọi macro `unimplemented!`. Chúng ta sẽ giải thích
signature chi tiết hơn khi điền phần triển khai.

Tên file: src/lib.rs

```rust
pub fn search<'a>(query: &str, contents: &'a str) -> Vec<&'a str> {
    unimplemented!();
}
```

[Listing 12-13](#listing-12-13): Định nghĩa hàm `search` trong *src/lib.rs*

Chúng ta đã dùng từ khóa `pub` trên định nghĩa hàm để chỉ định `search` là một phần
của public API trong library crate của chúng ta. Giờ ta có một library crate có thể
dùng từ binary crate và có thể test!

Bây giờ ta cần đưa phần code được định nghĩa trong *src/lib.rs* vào scope của binary
crate trong *src/main.rs* và gọi nó, như trong Listing 12-14.

Tên file: src/main.rs

```rust
// --snip--
use minigrep::search;

fn main() {
    // --snip--
}

// --snip--

fn run(config: Config) -> Result<(), Box<dyn Error>> {
    let contents = fs::read_to_string(config.file_path)?;

    for line in search(&config.query, &contents) {
        println!("{line}");
    }

    Ok(())
}
```

[Listing 12-14](#listing-12-14): Dùng hàm `search` của library crate `minigrep` trong *src/main.rs*

Chúng ta thêm dòng `use minigrep::search` để đưa hàm `search` từ library crate vào
scope của binary crate. Sau đó, trong hàm `run`, thay vì in ra nội dung của file, ta
gọi hàm `search` và truyền giá trị `config.query` cùng `contents` làm đối số. Rồi
`run` sẽ dùng một vòng lặp `for` để in ra từng dòng mà `search` trả về khớp với
truy vấn. Đây cũng là thời điểm tốt để xóa các lời gọi `println!` trong hàm `main`
vốn hiển thị truy vấn và đường dẫn file, để chương trình chỉ in ra kết quả tìm kiếm
(nếu không có lỗi xảy ra).

Lưu ý rằng hàm search sẽ gom tất cả kết quả vào một vector mà nó trả về trước khi
bất kỳ việc in nào diễn ra. Cách triển khai này có thể hiển thị kết quả chậm khi
tìm trong các file lớn, vì kết quả không được in ra ngay khi được tìm thấy; chúng
ta sẽ thảo luận một cách khả dĩ để khắc phục điều này bằng iterator ở Chương 13.

Phù! Thật nhiều việc, nhưng chúng ta đã chuẩn bị nền tảng để thành công trong tương
lai. Giờ việc xử lý lỗi dễ dàng hơn nhiều, và ta đã làm cho code module hóa hơn.
Từ đây trở đi, gần như toàn bộ công việc của chúng ta sẽ được thực hiện trong
*src/lib.rs*.

Hãy tận dụng tính module hóa mới có này bằng cách làm một việc vốn khó khăn với code
cũ nhưng dễ dàng với code mới: chúng ta sẽ viết vài test!
