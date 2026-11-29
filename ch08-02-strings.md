<!-- source: https://doc.rust-lang.org/stable/book/ch08-02-strings.html -->

## Lưu văn bản mã hoá UTF-8 bằng string

Chúng ta đã nói về string trong Chương 4, nhưng bây giờ chúng ta sẽ xem xét chúng sâu hơn. Những người mới học Rust (Rustacean mới) thường bị mắc kẹt với string vì sự kết hợp của ba lý do: xu hướng của Rust là để lộ ra các lỗi có thể xảy ra, string là một cấu trúc dữ liệu phức tạp hơn so với những gì nhiều lập trình viên vẫn nghĩ, và UTF-8. Những yếu tố này kết hợp lại theo cách có thể khiến mọi thứ có vẻ khó khăn khi bạn đến từ các ngôn ngữ lập trình khác.

Chúng ta bàn về string trong ngữ cảnh collection vì string được triển khai như một collection các byte, cộng thêm một số method để cung cấp các chức năng hữu ích khi những byte đó được diễn giải thành văn bản. Trong phần này, chúng ta sẽ nói về các thao tác trên `String` mà mọi type collection đều có, chẳng hạn như tạo, cập nhật và đọc. Chúng ta cũng sẽ bàn về những điểm mà `String` khác với các collection khác, cụ thể là việc indexing vào một `String` trở nên phức tạp như thế nào do sự khác biệt giữa cách con người và máy tính diễn giải dữ liệu `String`.

### Định nghĩa string

Trước tiên, chúng ta sẽ định nghĩa ý nghĩa của thuật ngữ *string*. Rust chỉ có một type string trong phần ngôn ngữ lõi, đó là string slice `str`, thường được thấy ở dạng được borrow của nó, `&str`. Trong Chương 4, chúng ta đã nói về string slice, tức là các reference đến một số dữ liệu string được mã hoá UTF-8 được lưu ở nơi khác. Ví dụ, các string literal được lưu trong file binary của chương trình và do đó là các string slice.

Type `String`, được cung cấp bởi thư viện chuẩn của Rust chứ không phải được viết sẵn trong ngôn ngữ lõi, là một type string có thể tăng kích thước, mutable, có ownership và được mã hoá UTF-8. Khi các Rustacean nói đến “string” trong Rust, họ có thể đang nói đến type `String` hoặc type string slice `&str`, chứ không chỉ một trong hai type đó. Mặc dù phần này chủ yếu nói về `String`, cả hai type đều được dùng rất nhiều trong thư viện chuẩn của Rust, và cả `String` lẫn string slice đều được mã hoá UTF-8.

### Tạo một string mới

Nhiều thao tác có sẵn với `Vec<T>` cũng có sẵn với `String`, vì `String` thực ra được triển khai như một lớp bao (wrapper) quanh một vector các byte với một số đảm bảo, giới hạn và khả năng bổ sung. Một ví dụ về hàm hoạt động giống nhau với `Vec<T>` và `String` là hàm `new` để tạo một instance, như trong Listing 8-11.

```rust
    let mut s = String::new();
```

[Listing 8-11](#listing-8-11): Tạo một `String` mới, rỗng

Dòng này tạo một string mới, rỗng tên là `s`, mà sau đó chúng ta có thể nạp dữ liệu vào. Thường thì chúng ta sẽ có một số dữ liệu ban đầu muốn dùng để khởi tạo string. Để làm điều đó, chúng ta dùng method `to_string`, method này có sẵn trên mọi type triển khai trait `Display`, như string literal chẳng hạn. Listing 8-12 cho thấy hai ví dụ.

```rust
    let data = "initial contents";

    let s = data.to_string();

    // The method also works on a literal directly:
    let s = "initial contents".to_string();
```

[Listing 8-12](#listing-8-12): Dùng method `to_string` để tạo một `String` từ một string literal

Code này tạo một string chứa `initial contents`.

Chúng ta cũng có thể dùng hàm `String::from` để tạo một `String` từ một string literal. Code trong Listing 8-13 tương đương với code trong Listing 8-12 dùng `to_string`.

```rust
    let s = String::from("initial contents");
```

[Listing 8-13](#listing-8-13): Dùng hàm `String::from` để tạo một `String` từ một string literal

Vì string được dùng cho rất nhiều việc, chúng ta có thể dùng nhiều API generic khác nhau cho string, mang lại cho chúng ta rất nhiều lựa chọn. Một số trong đó có vẻ thừa thãi, nhưng tất cả chúng đều có chỗ đứng riêng! Trong trường hợp này, `String::from` và `to_string` làm cùng một việc, nên việc bạn chọn cái nào là vấn đề về phong cách và khả năng dễ đọc.

Hãy nhớ rằng string được mã hoá UTF-8, nên chúng ta có thể đưa bất kỳ dữ liệu nào được mã hoá đúng cách vào chúng, như trong Listing 8-14.

```rust
    let hello = String::from("السلام عليكم");
    let hello = String::from("Dobrý den");
    let hello = String::from("Hello");
    let hello = String::from("שלום");
    let hello = String::from("नमस्ते");
    let hello = String::from("こんにちは");
    let hello = String::from("안녕하세요");
    let hello = String::from("你好");
    let hello = String::from("Olá");
    let hello = String::from("Здравствуйте");
    let hello = String::from("Hola");
```

[Listing 8-14](#listing-8-14): Lưu lời chào bằng nhiều ngôn ngữ khác nhau trong string

Tất cả những giá trị này đều là giá trị `String` hợp lệ.

### Cập nhật một string

Một `String` có thể tăng kích thước và nội dung của nó có thể thay đổi, giống như nội dung của một `Vec<T>`, nếu bạn đẩy thêm dữ liệu vào nó. Ngoài ra, bạn có thể dễ dàng dùng toán tử `+` hoặc macro `format!` để nối các giá trị `String`.

#### Nối thêm bằng `push_str` hoặc `push`

Chúng ta có thể làm một `String` dài thêm bằng cách dùng method `push_str` để nối thêm một string slice, như trong Listing 8-15.

```rust
    let mut s = String::from("foo");
    s.push_str("bar");
```

[Listing 8-15](#listing-8-15): Nối thêm một string slice vào một `String` bằng method `push_str`

Sau hai dòng này, `s` sẽ chứa `foobar`. Method `push_str` nhận một string slice vì chúng ta không nhất thiết muốn lấy ownership của tham số. Ví dụ, trong code ở Listing 8-16, chúng ta muốn vẫn có thể dùng `s2` sau khi nối nội dung của nó vào `s1`.

```rust
    let mut s1 = String::from("foo");
    let s2 = "bar";
    s1.push_str(s2);
    println!("s2 is {s2}");
```

[Listing 8-16](#listing-8-16): Dùng một string slice sau khi đã nối nội dung của nó vào một `String`

Nếu method `push_str` lấy ownership của `s2`, chúng ta sẽ không thể in giá trị của nó ở dòng cuối. Tuy nhiên, code này hoạt động đúng như chúng ta mong đợi!

Method `push` nhận một ký tự duy nhất làm tham số và thêm nó vào `String`. Listing 8-17 thêm chữ cái *l* vào một `String` bằng method `push`.

```rust
    let mut s = String::from("lo");
    s.push('l');
```

[Listing 8-17](#listing-8-17): Thêm một ký tự vào một giá trị `String` bằng `push`

Kết quả là `s` sẽ chứa `lol`.

#### Nối chuỗi bằng `+` hoặc `format!`

Thường thì bạn sẽ muốn kết hợp hai string đã có. Một cách để làm điều đó là dùng toán tử `+`, như trong Listing 8-18.

```rust
    let s1 = String::from("Hello, ");
    let s2 = String::from("world!");
    let s3 = s1 + &s2; // note s1 has been moved here and can no longer be used
```

[Listing 8-18](#listing-8-18): Dùng toán tử `+` để kết hợp hai giá trị `String` thành một giá trị `String` mới

String `s3` sẽ chứa `Hello, world!`. Lý do `s1` không còn hợp lệ sau phép cộng, và lý do chúng ta dùng một reference đến `s2`, có liên quan đến signature của method được gọi khi chúng ta dùng toán tử `+`. Toán tử `+` dùng method `add`, có signature trông giống như sau:

```rust
fn add(self, s: &str) -> String {
```

Trong thư viện chuẩn, bạn sẽ thấy `add` được định nghĩa bằng generic và associated type. Ở đây, chúng tôi đã thay vào các type cụ thể, đó là những gì xảy ra khi chúng ta gọi method này với các giá trị `String`. Chúng ta sẽ bàn về generic trong Chương 10. Signature này cho chúng ta những manh mối cần thiết để hiểu những điểm khó nắm bắt của toán tử `+`.

Thứ nhất, `s2` có một `&`, nghĩa là chúng ta đang cộng một reference của string thứ hai vào string thứ nhất. Đó là do tham số `s` trong hàm `add`: Chúng ta chỉ có thể cộng một string slice vào một `String`; chúng ta không thể cộng hai giá trị `String` với nhau. Nhưng khoan đã—type của `&s2` là `&String`, chứ không phải `&str` như được chỉ định trong tham số thứ hai của `add`. Vậy tại sao Listing 8-18 lại biên dịch được?

Lý do chúng ta có thể dùng `&s2` trong lời gọi `add` là compiler có thể ép kiểu (coerce) đối số `&String` thành `&str`. Khi chúng ta gọi method `add`, Rust dùng một deref coercion, ở đây biến `&s2` thành `&s2[..]`. Chúng ta sẽ bàn về deref coercion sâu hơn trong Chương 15. Vì `add` không lấy ownership của tham số `s`, `s2` vẫn sẽ là một `String` hợp lệ sau thao tác này.

Thứ hai, chúng ta có thể thấy trong signature rằng `add` lấy ownership của `self` vì `self` *không* có `&`. Điều này có nghĩa là `s1` trong Listing 8-18 sẽ bị move vào lời gọi `add` và sẽ không còn hợp lệ sau đó. Vì vậy, mặc dù `let s3 = s1 + &s2;` trông có vẻ như sẽ sao chép cả hai string và tạo ra một string mới, câu lệnh này thực ra lấy ownership của `s1`, nối thêm một bản sao nội dung của `s2`, rồi trả lại ownership của kết quả. Nói cách khác, nó trông có vẻ như đang tạo ra rất nhiều bản sao, nhưng thực ra không phải vậy; cách triển khai này hiệu quả hơn so với việc sao chép.

Nếu cần nối nhiều string, hành vi của toán tử `+` trở nên cồng kềnh:

```rust
    let s1 = String::from("tic");
    let s2 = String::from("tac");
    let s3 = String::from("toe");

    let s = s1 + "-" + &s2 + "-" + &s3;
```

Lúc này, `s` sẽ là `tic-tac-toe`. Với tất cả các ký tự `+` và `"`, thật khó để thấy chuyện gì đang diễn ra. Để kết hợp string theo những cách phức tạp hơn, thay vào đó chúng ta có thể dùng macro `format!`:

```rust
    let s1 = String::from("tic");
    let s2 = String::from("tac");
    let s3 = String::from("toe");

    let s = format!("{s1}-{s2}-{s3}");
```

Code này cũng gán `s` thành `tic-tac-toe`. Macro `format!` hoạt động giống như `println!`, nhưng thay vì in kết quả ra màn hình, nó trả về một `String` chứa nội dung đó. Phiên bản code dùng `format!` dễ đọc hơn nhiều, và code được sinh ra bởi macro `format!` dùng reference, nên lời gọi này không lấy ownership của bất kỳ tham số nào.

### Indexing vào string

Trong nhiều ngôn ngữ lập trình khác, việc truy cập từng ký tự riêng lẻ trong một string bằng cách tham chiếu đến chúng theo chỉ số là một thao tác hợp lệ và phổ biến. Tuy nhiên, nếu bạn cố truy cập các phần của một `String` bằng cú pháp indexing trong Rust, bạn sẽ nhận được lỗi. Hãy xem xét đoạn code không hợp lệ trong Listing 8-19.

```rust
    let s1 = String::from("hi");
    let h = s1[0];
```

[Listing 8-19](#listing-8-19): Cố dùng cú pháp indexing với một `String`

Code này sẽ dẫn đến lỗi sau:

```console
$ cargo run
   Compiling collections v0.1.0 (file:///projects/collections)
error[E0277]: the type `str` cannot be indexed by `{integer}`
 --> src/main.rs:3:16
  |
3 |     let h = s1[0];
  |                ^ string indices are ranges of `usize`
  |
  = help: the trait `SliceIndex<str>` is not implemented for `{integer}`
  = note: you can use `.chars().nth()` or `.bytes().nth()`
          for more information, see chapter 8 in The Book: <https://doc.rust-lang.org/book/ch08-02-strings.html#indexing-into-strings>
help: `usize` implements trait `SliceIndex<T>`
 --> /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/slice/index.rs:179:0
  |
  = note: `SliceIndex<[T]>`
 --> /rustc/88d9e12ae178fab0fb5cc050a94da85685d449ea/library/core/src/bstr/traits.rs:197:0
  |
  = note: `SliceIndex<ByteStr>`
  = note: required for `String` to implement `Index<{integer}>`

For more information about this error, try `rustc --explain E0277`.
error: could not compile `collections` (bin "collections") due to 1 previous error
```

Thông báo lỗi đã nói lên tất cả: String của Rust không hỗ trợ indexing. Nhưng tại sao lại không? Để trả lời câu hỏi đó, chúng ta cần bàn về cách Rust lưu string trong bộ nhớ.

#### Biểu diễn bên trong

Một `String` là một wrapper bao quanh một `Vec<u8>`. Hãy xem một số string ví dụ được mã hoá UTF-8 đúng cách từ Listing 8-14. Đầu tiên là string này:

```rust
    let hello = String::from("Hola");
```

Trong trường hợp này, `len` sẽ là `4`, nghĩa là vector lưu string `"Hola"` dài 4 byte. Mỗi chữ cái này chiếm 1 byte khi được mã hoá UTF-8. Tuy nhiên, dòng sau đây có thể khiến bạn ngạc nhiên (lưu ý rằng string này bắt đầu bằng chữ cái Kirin viết hoa *Ze*, không phải số 3):

```rust
    let hello = String::from("Здравствуйте");
```

Nếu được hỏi string này dài bao nhiêu, có thể bạn sẽ nói là 12. Thực tế, câu trả lời của Rust là 24: Đó là số byte cần để mã hoá “Здравствуйте” theo UTF-8, vì mỗi Unicode scalar value trong string đó chiếm 2 byte bộ nhớ. Do đó, một chỉ số vào các byte của string không phải lúc nào cũng tương ứng với một Unicode scalar value hợp lệ. Để minh họa, hãy xem đoạn code Rust không hợp lệ sau:

```rust
let hello = "Здравствуйте";
let answer = &hello[0];
```

Bạn đã biết rằng `answer` sẽ không phải là `З`, chữ cái đầu tiên. Khi được mã hoá UTF-8, byte đầu tiên của `З` là `208` và byte thứ hai là `151`, nên có vẻ như `answer` thực ra phải là `208`, nhưng bản thân `208` không phải là một ký tự hợp lệ. Trả về `208` có lẽ không phải là điều người dùng muốn nếu họ hỏi chữ cái đầu tiên của string này; tuy nhiên, đó là dữ liệu duy nhất mà Rust có tại chỉ số byte 0. Người dùng nhìn chung không muốn nhận về giá trị byte, ngay cả khi string chỉ chứa các chữ cái Latin: Nếu `&"hi"[0]` là code hợp lệ trả về giá trị byte, nó sẽ trả về `104`, chứ không phải `h`.

Vậy câu trả lời là, để tránh trả về một giá trị không mong đợi và gây ra những bug có thể không được phát hiện ngay lập tức, Rust hoàn toàn không biên dịch đoạn code này và ngăn chặn những hiểu lầm ngay từ sớm trong quá trình phát triển.

#### Byte, scalar value và grapheme cluster

Một điểm khác về UTF-8 là thực ra có ba cách liên quan để nhìn nhận string từ góc độ của Rust: dưới dạng byte, scalar value, và grapheme cluster (thứ gần nhất với cái mà chúng ta gọi là *chữ cái*).

Nếu nhìn vào từ tiếng Hindi “नमस्ते” được viết bằng chữ Devanagari, nó được lưu dưới dạng một vector các giá trị `u8` trông như sau:

```text
[224, 164, 168, 224, 164, 174, 224, 164, 184, 224, 165, 141, 224, 164, 164,
224, 165, 135]
```

Đó là 18 byte và là cách mà máy tính rốt cuộc lưu dữ liệu này. Nếu nhìn chúng dưới dạng Unicode scalar value, tức là thứ mà type `char` của Rust biểu diễn, những byte đó trông như sau:

```text
['न', 'म', 'स', '्', 'त', 'े']
```

Có sáu giá trị `char` ở đây, nhưng giá trị thứ tư và thứ sáu không phải là chữ cái: Chúng là các dấu phụ (diacritic) không có nghĩa khi đứng một mình. Cuối cùng, nếu nhìn chúng dưới dạng grapheme cluster, chúng ta sẽ nhận được thứ mà một người sẽ gọi là bốn chữ cái tạo nên từ tiếng Hindi đó:

```text
["न", "म", "स्", "ते"]
```

Rust cung cấp nhiều cách khác nhau để diễn giải dữ liệu string thô mà máy tính lưu trữ, để mỗi chương trình có thể chọn cách diễn giải mà nó cần, bất kể dữ liệu thuộc ngôn ngữ nào của con người.

Lý do cuối cùng khiến Rust không cho phép chúng ta indexing vào một `String` để lấy một ký tự là các thao tác indexing được kỳ vọng luôn mất thời gian hằng số (O(1)). Nhưng không thể đảm bảo hiệu năng đó với một `String`, vì Rust sẽ phải duyệt qua nội dung từ đầu đến chỉ số đó để xác định có bao nhiêu ký tự hợp lệ.

### Cắt string (slicing)

Indexing vào một string thường là một ý tưởng tồi vì không rõ type trả về của thao tác indexing string nên là gì: một giá trị byte, một ký tự, một grapheme cluster, hay một string slice. Vì vậy, nếu bạn thực sự cần dùng chỉ số để tạo string slice, Rust yêu cầu bạn phải cụ thể hơn.

Thay vì indexing bằng `[]` với một con số duy nhất, bạn có thể dùng `[]` với một range để tạo một string slice chứa các byte cụ thể:

```rust
let hello = "Здравствуйте";

let s = &hello[0..4];
```

Ở đây, `s` sẽ là một `&str` chứa 4 byte đầu tiên của string. Trước đó, chúng ta đã đề cập rằng mỗi ký tự này chiếm 2 byte, nghĩa là `s` sẽ là `Зд`.

Nếu chúng ta cố cắt chỉ một phần các byte của một ký tự với thứ gì đó như `&hello[0..1]`, Rust sẽ panic tại runtime giống như khi truy cập một chỉ số không hợp lệ trong vector:

```console
$ cargo run
   Compiling collections v0.1.0 (file:///projects/collections)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.43s
     Running `target/debug/collections`

thread 'main' (6017738) panicked at src/main.rs:4:19:
end byte index 1 is not a char boundary; it is inside 'З' (bytes 0..2 of string)
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Bạn nên thận trọng khi tạo string slice bằng range, vì làm như vậy có thể làm chương trình crash.

### Duyệt qua string

Cách tốt nhất để thao tác trên các phần của string là nói rõ bạn muốn ký tự hay byte. Với từng Unicode scalar value riêng lẻ, hãy dùng method `chars`. Gọi `chars` trên “Зд” sẽ tách ra và trả về hai giá trị có type `char`, và bạn có thể duyệt qua kết quả để truy cập từng phần tử:

```rust
for c in "Зд".chars() {
    println!("{c}");
}
```

Code này sẽ in ra như sau:

```text
З
д
```

Một cách khác, method `bytes` trả về từng byte thô, điều này có thể phù hợp với miền bài toán của bạn:

```rust
for b in "Зд".bytes() {
    println!("{b}");
}
```

Code này sẽ in ra 4 byte tạo nên string này:

```text
208
151
208
180
```

Nhưng hãy nhớ rằng các Unicode scalar value hợp lệ có thể được tạo thành từ nhiều hơn 1 byte.

Việc lấy grapheme cluster từ string, như với chữ Devanagari, là phức tạp, nên chức năng này không được thư viện chuẩn cung cấp. Có các crate sẵn có trên [crates.io](https://crates.io/) nếu đây là chức năng mà bạn cần.

### Xử lý sự phức tạp của string

Tóm lại, string rất phức tạp. Các ngôn ngữ lập trình khác nhau đưa ra những lựa chọn khác nhau về cách trình bày sự phức tạp này cho lập trình viên. Rust đã chọn biến việc xử lý đúng dữ liệu `String` thành hành vi mặc định cho mọi chương trình Rust, điều đó có nghĩa là lập trình viên phải suy nghĩ kỹ hơn về việc xử lý dữ liệu UTF-8 ngay từ đầu. Sự đánh đổi này để lộ ra nhiều sự phức tạp của string hơn so với những gì thấy được trong các ngôn ngữ lập trình khác, nhưng nó giúp bạn không phải xử lý các lỗi liên quan đến ký tự không phải ASCII ở giai đoạn sau trong vòng đời phát triển.

Tin tốt là thư viện chuẩn cung cấp rất nhiều chức năng được xây dựng dựa trên các type `String` và `&str` để giúp xử lý đúng những tình huống phức tạp này. Hãy nhớ xem tài liệu để biết các method hữu ích như `contains` để tìm kiếm trong một string và `replace` để thay thế các phần của một string bằng một string khác.

Hãy chuyển sang thứ gì đó bớt phức tạp hơn một chút: hash map!
