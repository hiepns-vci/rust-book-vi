<!-- source: https://doc.rust-lang.org/stable/book/ch20-05-macros.html -->

## Macro

Chúng ta đã dùng các macro như `println!` xuyên suốt cuốn sách này, nhưng chưa
khám phá đầy đủ macro là gì và hoạt động ra sao. Thuật ngữ *macro* chỉ một họ
các tính năng trong Rust — declarative macro (macro khai báo) với `macro_rules!`
và ba loại procedural macro (macro thủ tục):

- Custom macro `#[derive]` chỉ định code được thêm vào thông qua attribute
  `derive` dùng trên struct và enum
- Attribute-like macro (macro dạng attribute) định nghĩa các attribute tùy chỉnh
  có thể dùng trên bất kỳ item nào
- Function-like macro (macro dạng hàm) trông giống lời gọi hàm nhưng thao tác
  trên các token được chỉ định làm đối số của chúng

Chúng ta sẽ lần lượt nói về từng loại, nhưng trước hết, hãy xem vì sao chúng ta
lại cần macro khi đã có hàm.

### Sự khác biệt giữa macro và hàm

Về cơ bản, macro là một cách viết code để sinh ra code khác, điều được gọi là
*metaprogramming* (siêu lập trình). Trong Phụ lục C, chúng ta bàn về attribute
`derive`, thứ sinh ra implementation của nhiều trait khác nhau cho bạn. Chúng ta
cũng đã dùng các macro `println!` và `vec!` xuyên suốt cuốn sách. Tất cả các
macro này đều *mở rộng* (expand) để tạo ra nhiều code hơn code mà bạn đã viết
thủ công.

Metaprogramming hữu ích để giảm lượng code bạn phải viết và bảo trì, đó cũng là
một trong những vai trò của hàm. Tuy nhiên, macro có một số khả năng bổ sung mà
hàm không có.

Signature của một hàm phải khai báo số lượng và type của các tham số mà hàm có.
Ngược lại, macro có thể nhận số lượng tham số thay đổi: Chúng ta có thể gọi
`println!("hello")` với một đối số hoặc `println!("hello {}", name)` với hai đối
số. Ngoài ra, macro được mở rộng trước khi compiler diễn giải ý nghĩa của code,
nên một macro có thể, chẳng hạn, implement một trait trên một type cho trước. Hàm
thì không thể, vì nó được gọi lúc runtime trong khi trait cần được implement ở
compile time.

Nhược điểm của việc implement một macro thay vì một hàm là định nghĩa macro phức
tạp hơn định nghĩa hàm vì bạn đang viết code Rust để sinh ra code Rust. Do sự
gián tiếp này, định nghĩa macro thường khó đọc, khó hiểu và khó bảo trì hơn định
nghĩa hàm.

Một khác biệt quan trọng khác giữa macro và hàm là bạn phải định nghĩa macro
hoặc đưa chúng vào scope *trước khi* gọi chúng trong một file, trái ngược với hàm
mà bạn có thể định nghĩa ở bất kỳ đâu và gọi ở bất kỳ đâu.

### Declarative macro cho metaprogramming tổng quát

Dạng macro được dùng rộng rãi nhất trong Rust là *declarative macro*. Chúng đôi
khi cũng được gọi là “macro by example” (macro theo ví dụ), “macro
`macro_rules!`,” hoặc đơn giản là “macro.” Về cốt lõi, declarative macro cho
phép bạn viết thứ gì đó tương tự một biểu thức `match` của Rust. Như đã bàn ở
Chương 6, biểu thức `match` là cấu trúc điều khiển nhận một biểu thức, so sánh
giá trị kết quả của biểu thức với các pattern, rồi chạy code gắn với pattern khớp.
Macro cũng so sánh một giá trị với các pattern gắn với code cụ thể: Trong tình
huống này, giá trị là chính mã nguồn Rust dạng literal được truyền vào macro;
các pattern được so sánh với cấu trúc của mã nguồn đó; và code gắn với mỗi
pattern, khi khớp, sẽ thay thế code được truyền vào macro. Tất cả điều này diễn
ra trong quá trình biên dịch.

Để định nghĩa một macro, bạn dùng cấu trúc `macro_rules!`. Hãy khám phá cách dùng
`macro_rules!` bằng cách xem macro `vec!` được định nghĩa thế nào. Chương 8 đã
trình bày cách chúng ta có thể dùng macro `vec!` để tạo một vector mới với các
giá trị cụ thể. Ví dụ, macro sau tạo một vector mới chứa ba số nguyên:

```rust
let v: Vec<u32> = vec![1, 2, 3];
```

Chúng ta cũng có thể dùng macro `vec!` để tạo một vector gồm hai số nguyên hoặc
một vector gồm năm string slice. Chúng ta sẽ không thể dùng hàm để làm điều tương
tự vì không biết trước số lượng hay type của các giá trị.

Listing 20-35 cho thấy một định nghĩa hơi được đơn giản hóa của macro `vec!`.

Tên file: src/lib.rs

```rust
#[macro_export]
macro_rules! vec {
    ( $( $x:expr ),* ) => {
        {
            let mut temp_vec = Vec::new();
            $(
                temp_vec.push($x);
            )*
            temp_vec
        }
    };
}
```

[Listing 20-35](#listing-20-35): Phiên bản đơn giản hóa của định nghĩa macro `vec!`

Lưu ý: Định nghĩa thực tế của macro `vec!` trong thư viện chuẩn có bao gồm code
để cấp phát trước đúng lượng bộ nhớ cần thiết. Đoạn code đó là một tối ưu hóa mà
chúng tôi không đưa vào đây, để ví dụ đơn giản hơn.

Chú thích `#[macro_export]` cho biết macro này nên được cung cấp mỗi khi crate
định nghĩa macro được đưa vào scope. Nếu không có chú thích này, macro không thể
được đưa vào scope.

Sau đó chúng ta bắt đầu định nghĩa macro bằng `macro_rules!` và tên của macro
đang định nghĩa, *không có* dấu chấm than. Tên, trong trường hợp này là `vec`,
được theo sau bởi cặp ngoặc nhọn biểu thị thân của định nghĩa macro.

Cấu trúc trong thân `vec!` tương tự cấu trúc của một biểu thức `match`. Ở đây
chúng ta có một nhánh với pattern `( $( $x:expr ),* )`, theo sau là `=>` và khối
code gắn với pattern này. Nếu pattern khớp, khối code tương ứng sẽ được sinh ra.
Vì đây là pattern duy nhất trong macro này, chỉ có một cách khớp hợp lệ; bất kỳ
pattern nào khác sẽ dẫn đến lỗi. Các macro phức tạp hơn sẽ có nhiều hơn một
nhánh.

Cú pháp pattern hợp lệ trong định nghĩa macro khác với cú pháp pattern đã trình
bày ở Chương 19 vì pattern của macro được so khớp với cấu trúc code Rust chứ
không phải với giá trị. Hãy cùng điểm qua ý nghĩa của các thành phần pattern
trong Listing 20-29; để xem đầy đủ cú pháp pattern của macro, hãy xem [Rust
Reference](https://doc.rust-lang.org/stable/reference/macros-by-example.html).

Đầu tiên, chúng ta dùng một cặp ngoặc tròn để bao toàn bộ pattern. Chúng ta dùng
dấu đô-la (`$`) để khai báo một biến trong hệ thống macro, biến này sẽ chứa code
Rust khớp với pattern. Dấu đô-la cho thấy rõ đây là một biến macro chứ không phải
một biến Rust thông thường. Tiếp theo là một cặp ngoặc tròn capture các giá trị
khớp với pattern bên trong ngoặc để dùng trong code thay thế. Bên trong `$()` là
`$x:expr`, khớp với bất kỳ biểu thức Rust nào và đặt tên cho biểu thức đó là
`$x`.

Dấu phẩy theo sau `$()` cho biết một ký tự phân cách dấu phẩy literal phải xuất
hiện giữa mỗi lần xuất hiện của code khớp với code trong `$()`. Dấu `*` chỉ định
rằng pattern khớp với không hoặc nhiều lần những gì đứng trước `*`.

Khi gọi macro này với `vec![1, 2, 3];`, pattern `$x` khớp ba lần với ba biểu thức
`1`, `2`, và `3`.

Giờ hãy xem pattern trong phần thân code gắn với nhánh này: `temp_vec.push()` bên
trong `$()*` được sinh ra cho mỗi phần khớp với `$()` trong pattern, không hoặc
nhiều lần tùy theo pattern khớp bao nhiêu lần. `$x` được thay bằng mỗi biểu thức
đã khớp. Khi gọi macro này với `vec![1, 2, 3];`, code được sinh ra thay thế lời
gọi macro này sẽ như sau:

```rust
{
    let mut temp_vec = Vec::new();
    temp_vec.push(1);
    temp_vec.push(2);
    temp_vec.push(3);
    temp_vec
}
```

Chúng ta đã định nghĩa một macro có thể nhận bất kỳ số lượng đối số nào thuộc
bất kỳ type nào và có thể sinh code để tạo một vector chứa các phần tử được chỉ
định.

Để tìm hiểu thêm về cách viết macro, hãy tham khảo tài liệu trực tuyến hoặc các
nguồn khác, chẳng hạn [“The Little Book of Rust
Macros”](https://veykril.github.io/tlborm/) do Daniel Keep khởi xướng và Lukas
Wirth tiếp tục phát triển.

### Procedural macro để sinh code từ attribute

Dạng macro thứ hai là procedural macro, hoạt động giống hàm hơn (và là một loại
thủ tục). *Procedural macro* nhận một đoạn code làm đầu vào, thao tác trên code
đó, và tạo ra một đoạn code làm đầu ra, thay vì so khớp với pattern và thay thế
code bằng code khác như declarative macro. Ba loại procedural macro là custom
`derive`, attribute-like và function-like, và tất cả đều hoạt động theo cách
tương tự nhau.

Khi tạo procedural macro, các định nghĩa phải nằm trong crate riêng của chúng với
một loại crate đặc biệt. Điều này là do những lý do kỹ thuật phức tạp mà chúng
tôi hy vọng sẽ loại bỏ được trong tương lai. Trong Listing 20-36, chúng tôi cho
thấy cách định nghĩa một procedural macro, trong đó `some_attribute` là phần giữ
chỗ (placeholder) cho việc dùng một loại macro cụ thể.

Tên file: src/lib.rs

```rust
use proc_macro::TokenStream;

#[some_attribute]
pub fn some_name(input: TokenStream) -> TokenStream {
}
```

[Listing 20-36](#listing-20-36): Một ví dụ về định nghĩa procedural macro

Hàm định nghĩa một procedural macro nhận một `TokenStream` làm đầu vào và tạo ra
một `TokenStream` làm đầu ra. Type `TokenStream` được định nghĩa bởi crate
`proc_macro` đi kèm với Rust và biểu diễn một chuỗi các token. Đây là cốt lõi
của macro: Mã nguồn mà macro thao tác tạo thành `TokenStream` đầu vào, và code mà
macro tạo ra là `TokenStream` đầu ra. Hàm này cũng có một attribute gắn vào, chỉ
định loại procedural macro mà chúng ta đang tạo. Chúng ta có thể có nhiều loại
procedural macro trong cùng một crate.

Hãy xem các loại procedural macro khác nhau. Chúng ta sẽ bắt đầu với custom macro
`derive` rồi giải thích những điểm khác biệt nhỏ làm nên sự khác nhau của các
dạng còn lại.

### Custom macro `derive`

Hãy tạo một crate tên `hello_macro` định nghĩa một trait tên `HelloMacro` với
một associated function tên `hello_macro`. Thay vì bắt người dùng implement trait
`HelloMacro` cho từng type của họ, chúng ta sẽ cung cấp một procedural macro để
người dùng có thể chú thích type của mình bằng `#[derive(HelloMacro)]` và có
được implementation mặc định của hàm `hello_macro`. Implementation mặc định sẽ
in ra `Hello, Macro! My name is TypeName!` trong đó `TypeName` là tên của type
mà trait này được định nghĩa trên đó. Nói cách khác, chúng ta sẽ viết một crate
cho phép một lập trình viên khác viết code như Listing 20-37 bằng crate của chúng
ta.

Tên file: src/main.rs

```rust
use hello_macro::HelloMacro;
use hello_macro_derive::HelloMacro;

#[derive(HelloMacro)]
struct Pancakes;

fn main() {
    Pancakes::hello_macro();
}
```

[Listing 20-37](#listing-20-37): Code mà người dùng crate của chúng ta có thể viết khi dùng procedural macro của chúng ta

Khi hoàn thành, đoạn code này sẽ in ra `Hello, Macro! My name is Pancakes!`. Bước
đầu tiên là tạo một library crate mới, như sau:

```console
$ cargo new hello_macro --lib
```

Tiếp theo, trong Listing 20-38, chúng ta sẽ định nghĩa trait `HelloMacro` và
associated function của nó.

Tên file: src/lib.rs

```rust
pub trait HelloMacro {
    fn hello_macro();
}
```

[Listing 20-38](#listing-20-38): Một trait đơn giản mà chúng ta sẽ dùng với macro `derive`

Chúng ta có một trait và hàm của nó. Tại thời điểm này, người dùng crate có thể
implement trait để đạt được chức năng mong muốn, như trong Listing 20-39.

Tên file: src/main.rs

```rust
use hello_macro::HelloMacro;

struct Pancakes;

impl HelloMacro for Pancakes {
    fn hello_macro() {
        println!("Hello, Macro! My name is Pancakes!");
    }
}

fn main() {
    Pancakes::hello_macro();
}
```

[Listing 20-39](#listing-20-39): Trông sẽ thế nào nếu người dùng tự viết implementation thủ công cho trait `HelloMacro`

Tuy nhiên, họ sẽ cần viết khối implementation cho từng type mà họ muốn dùng với
`hello_macro`; chúng ta muốn giúp họ khỏi phải làm công việc này.

Ngoài ra, chúng ta chưa thể cung cấp cho hàm `hello_macro` một implementation
mặc định in ra tên của type mà trait được implement trên đó: Rust không có khả
năng reflection, nên nó không thể tra cứu tên của type lúc runtime. Chúng ta cần
một macro để sinh code ở compile time.

Bước tiếp theo là định nghĩa procedural macro. Tại thời điểm viết sách này,
procedural macro cần nằm trong crate riêng của chúng. Về sau, giới hạn này có
thể được dỡ bỏ. Quy ước để tổ chức crate và macro crate như sau: Với một crate
tên `foo`, một crate custom procedural macro `derive` được gọi là `foo_derive`.
Hãy tạo một crate mới tên `hello_macro_derive` bên trong dự án `hello_macro` của
chúng ta:

```console
$ cargo new hello_macro_derive --lib
```

Hai crate của chúng ta liên quan chặt chẽ với nhau, nên chúng ta tạo crate
procedural macro bên trong thư mục của crate `hello_macro`. Nếu thay đổi định
nghĩa trait trong `hello_macro`, chúng ta cũng sẽ phải thay đổi implementation
của procedural macro trong `hello_macro_derive`. Hai crate sẽ cần được publish
riêng, và lập trình viên dùng các crate này sẽ cần thêm cả hai làm dependency và
đưa cả hai vào scope. Thay vào đó, chúng ta có thể cho crate `hello_macro` dùng
`hello_macro_derive` làm dependency và re-export code của procedural macro. Tuy
nhiên, cách chúng ta tổ chức dự án giúp lập trình viên có thể dùng `hello_macro`
ngay cả khi họ không muốn chức năng `derive`.

Chúng ta cần khai báo crate `hello_macro_derive` là một crate procedural macro.
Chúng ta cũng sẽ cần chức năng từ các crate `syn` và `quote`, như bạn sẽ thấy
ngay sau đây, nên cần thêm chúng làm dependency. Thêm nội dung sau vào file
*Cargo.toml* của `hello_macro_derive`:

Tên file: hello\_macro\_derive/Cargo.toml

```toml
[lib]
proc-macro = true

[dependencies]
syn = "2.0"
quote = "1.0"
```

Để bắt đầu định nghĩa procedural macro, đặt đoạn code trong Listing 20-40 vào
file *src/lib.rs* của crate `hello_macro_derive`. Lưu ý rằng đoạn code này sẽ
không biên dịch được cho đến khi chúng ta thêm định nghĩa cho hàm
`impl_hello_macro`.

Tên file: hello\_macro\_derive/src/lib.rs

```rust
use proc_macro::TokenStream;
use quote::quote;

#[proc_macro_derive(HelloMacro)]
pub fn hello_macro_derive(input: TokenStream) -> TokenStream {
    // Construct a representation of Rust code as a syntax tree
    // that we can manipulate.
    let ast = syn::parse(input).unwrap();

    // Build the trait implementation.
    impl_hello_macro(&ast)
}
```

[Listing 20-40](#listing-20-40): Code mà hầu hết các crate procedural macro sẽ cần để xử lý code Rust

Hãy để ý rằng chúng ta đã tách code thành hàm `hello_macro_derive`, chịu trách
nhiệm parse `TokenStream`, và hàm `impl_hello_macro`, chịu trách nhiệm biến đổi
cây cú pháp (syntax tree): Điều này giúp việc viết procedural macro thuận tiện
hơn. Code trong hàm bên ngoài (`hello_macro_derive` trong trường hợp này) sẽ
giống nhau cho hầu hết mọi crate procedural macro mà bạn thấy hoặc tạo ra. Code
bạn viết trong thân của hàm bên trong (`impl_hello_macro` trong trường hợp này)
sẽ khác nhau tùy theo mục đích của procedural macro.

Chúng ta đã giới thiệu ba crate mới: `proc_macro`,
[`syn`](https://crates.io/crates/syn), và [`quote`](https://crates.io/crates/quote).
Crate `proc_macro` đi kèm với Rust, nên chúng ta không cần thêm nó vào các
dependency trong *Cargo.toml*. Crate `proc_macro` là API của compiler cho phép
chúng ta đọc và thao tác code Rust từ code của mình.

Crate `syn` parse code Rust từ một chuỗi thành một cấu trúc dữ liệu mà chúng ta
có thể thực hiện các thao tác trên đó. Crate `quote` biến các cấu trúc dữ liệu
`syn` trở lại thành code Rust. Những crate này giúp việc parse bất kỳ loại code
Rust nào mà chúng ta muốn xử lý trở nên đơn giản hơn nhiều: Viết một parser đầy
đủ cho code Rust không phải là việc đơn giản.

Hàm `hello_macro_derive` sẽ được gọi khi người dùng thư viện của chúng ta chỉ
định `#[derive(HelloMacro)]` trên một type. Điều này khả thi vì chúng ta đã chú
thích hàm `hello_macro_derive` ở đây bằng `proc_macro_derive` và chỉ định tên
`HelloMacro`, khớp với tên trait của chúng ta; đây là quy ước mà hầu hết các
procedural macro tuân theo.

Hàm `hello_macro_derive` trước tiên chuyển `input` từ một `TokenStream` thành
một cấu trúc dữ liệu mà sau đó chúng ta có thể diễn giải và thực hiện thao tác
trên đó. Đây là lúc `syn` phát huy tác dụng. Hàm `parse` trong `syn` nhận một
`TokenStream` và trả về một struct `DeriveInput` biểu diễn code Rust đã được
parse. Listing 20-41 cho thấy các phần liên quan của struct `DeriveInput` mà
chúng ta nhận được từ việc parse chuỗi `struct Pancakes;`.

```rust
DeriveInput {
    // --snip--

    ident: Ident {
        ident: "Pancakes",
        span: #0 bytes(95..103)
    },
    data: Struct(
        DataStruct {
            struct_token: Struct,
            fields: Unit,
            semi_token: Some(
                Semi
            )
        }
    )
}
```

[Listing 20-41](#listing-20-41): Instance `DeriveInput` mà chúng ta nhận được khi parse đoạn code có attribute của macro trong Listing 20-37

Các field của struct này cho thấy code Rust mà chúng ta đã parse là một unit
struct với `ident` (*identifier*, nghĩa là tên) là `Pancakes`. Struct này còn
nhiều field khác để mô tả đủ loại code Rust; hãy xem [tài liệu `syn` về
`DeriveInput`](https://docs.rs/syn/2.0/syn/struct.DeriveInput.html) để biết thêm
thông tin.

Chúng ta sẽ sớm định nghĩa hàm `impl_hello_macro`, nơi chúng ta sẽ xây dựng code
Rust mới muốn đưa vào. Nhưng trước khi làm vậy, hãy lưu ý rằng đầu ra của macro
`derive` cũng là một `TokenStream`. `TokenStream` được trả về sẽ được thêm vào
code mà người dùng crate của chúng ta viết, nên khi họ biên dịch crate của mình,
họ sẽ có được chức năng bổ sung mà chúng ta cung cấp trong `TokenStream` đã được
chỉnh sửa.

Bạn có thể đã để ý rằng chúng ta gọi `unwrap` để khiến hàm `hello_macro_derive`
panic nếu lời gọi hàm `syn::parse` thất bại ở đây. Procedural macro của chúng ta
cần panic khi gặp lỗi vì các hàm `proc_macro_derive` phải trả về `TokenStream`
chứ không phải `Result` để tuân theo API của procedural macro. Chúng ta đã đơn
giản hóa ví dụ này bằng cách dùng `unwrap`; trong code production, bạn nên cung
cấp thông báo lỗi cụ thể hơn về điều gì đã sai bằng cách dùng `panic!` hoặc
`expect`.

Giờ khi đã có code để biến code Rust được chú thích từ một `TokenStream` thành
một instance `DeriveInput`, hãy sinh code implement trait `HelloMacro` trên type
được chú thích, như trong Listing 20-42.

Tên file: hello\_macro\_derive/src/lib.rs

```rust
fn impl_hello_macro(ast: &syn::DeriveInput) -> TokenStream {
    let name = &ast.ident;
    let generated = quote! {
        impl HelloMacro for #name {
            fn hello_macro() {
                println!("Hello, Macro! My name is {}!", stringify!(#name));
            }
        }
    };
    generated.into()
}
```

[Listing 20-42](#listing-20-42): Implement trait `HelloMacro` bằng code Rust đã được parse

Chúng ta lấy một instance struct `Ident` chứa tên (identifier) của type được chú
thích bằng `ast.ident`. Struct trong Listing 20-41 cho thấy khi chạy hàm
`impl_hello_macro` trên code trong Listing 20-37, `ident` mà chúng ta nhận được
sẽ có field `ident` với giá trị `"Pancakes"`. Vì vậy, biến `name` trong Listing
20-42 sẽ chứa một instance struct `Ident` mà khi in ra sẽ là chuỗi `"Pancakes"`,
tên của struct trong Listing 20-37.

Macro `quote!` cho phép chúng ta định nghĩa code Rust muốn trả về. Compiler mong
đợi một thứ khác với kết quả trực tiếp của việc thực thi macro `quote!`, nên
chúng ta cần chuyển nó thành một `TokenStream`. Chúng ta làm điều này bằng cách
gọi method `into`, method này tiêu thụ biểu diễn trung gian này và trả về một giá
trị thuộc type `TokenStream` cần thiết.

Macro `quote!` cũng cung cấp một số cơ chế tạo template rất hay: Chúng ta có thể
nhập `#name`, và `quote!` sẽ thay nó bằng giá trị trong biến `name`. Bạn thậm chí
có thể thực hiện một số kiểu lặp tương tự cách macro thông thường hoạt động. Hãy
xem [tài liệu của crate `quote`](https://docs.rs/quote) để có phần giới thiệu kỹ
lưỡng.

Chúng ta muốn procedural macro sinh ra một implementation của trait `HelloMacro`
cho type mà người dùng đã chú thích, thứ mà chúng ta có thể lấy bằng `#name`.
Implementation của trait có một hàm `hello_macro`, với thân chứa chức năng mà
chúng ta muốn cung cấp: in ra `Hello, Macro! My name is` rồi đến tên của type được
chú thích.

Macro `stringify!` được dùng ở đây là macro có sẵn trong Rust. Nó nhận một biểu
thức Rust, chẳng hạn `1 + 2`, và ở compile time biến biểu thức đó thành một
string literal, chẳng hạn `"1 + 2"`. Điều này khác với `format!` hay `println!`,
là những macro tính giá trị biểu thức rồi biến kết quả thành một `String`. Có khả
năng đầu vào `#name` là một biểu thức cần in nguyên văn, nên chúng ta dùng
`stringify!`. Dùng `stringify!` cũng tiết kiệm một lần cấp phát bằng cách chuyển
`#name` thành string literal ở compile time.

Đến đây, `cargo build` sẽ hoàn thành thành công ở cả `hello_macro` và
`hello_macro_derive`. Hãy kết nối các crate này với code trong Listing 20-37 để
xem procedural macro hoạt động! Tạo một dự án binary mới trong thư mục
*projects* của bạn bằng `cargo new pancakes`. Chúng ta cần thêm `hello_macro` và
`hello_macro_derive` làm dependency trong *Cargo.toml* của crate `pancakes`. Nếu
bạn publish phiên bản `hello_macro` và `hello_macro_derive` của mình lên
[crates.io](https://crates.io/), chúng sẽ là dependency thông thường; nếu không,
bạn có thể chỉ định chúng là dependency dạng `path` như sau:

```toml
[dependencies]
hello_macro = { path = "../hello_macro" }
hello_macro_derive = { path = "../hello_macro/hello_macro_derive" }
```

Đặt code trong Listing 20-37 vào *src/main.rs*, và chạy `cargo run`: Nó sẽ in ra
`Hello, Macro! My name is Pancakes!`. Implementation của trait `HelloMacro` từ
procedural macro đã được đưa vào mà crate `pancakes` không cần tự implement;
`#[derive(HelloMacro)]` đã thêm implementation của trait.

Tiếp theo, hãy khám phá các loại procedural macro khác khác với custom macro
`derive` như thế nào.

### Attribute-like macro

Attribute-like macro tương tự custom macro `derive`, nhưng thay vì sinh code cho
attribute `derive`, chúng cho phép bạn tạo các attribute mới. Chúng cũng linh
hoạt hơn: `derive` chỉ hoạt động với struct và enum; còn attribute có thể được áp
dụng cho các item khác nữa, chẳng hạn hàm. Đây là một ví dụ dùng attribute-like
macro. Giả sử bạn có một attribute tên `route` dùng để chú thích các hàm khi dùng
một web application framework:

```rust
#[route(GET, "/")]
fn index() {
```

Attribute `#[route]` này sẽ được framework định nghĩa như một procedural macro.
Signature của hàm định nghĩa macro sẽ trông như sau:

```rust
#[proc_macro_attribute]
pub fn route(attr: TokenStream, item: TokenStream) -> TokenStream {
```

Ở đây, chúng ta có hai tham số type `TokenStream`. Tham số đầu tiên dành cho nội
dung của attribute: phần `GET, "/"`. Tham số thứ hai là thân của item mà
attribute được gắn vào: trong trường hợp này là `fn index() {}` và phần còn lại
của thân hàm.

Ngoài điều đó ra, attribute-like macro hoạt động giống như custom macro `derive`:
Bạn tạo một crate với loại crate `proc-macro` và implement một hàm sinh ra code
bạn muốn!

### Function-like macro

Function-like macro định nghĩa các macro trông giống lời gọi hàm. Tương tự macro
`macro_rules!`, chúng linh hoạt hơn hàm; ví dụ, chúng có thể nhận số lượng đối
số không xác định. Tuy nhiên, macro `macro_rules!` chỉ có thể được định nghĩa
bằng cú pháp giống match mà chúng ta đã bàn trong phần [“Declarative macro cho
metaprogramming
tổng quát”](#declarative-macros-with-macro_rules-for-general-metaprogramming)
trước đó. Function-like macro nhận một tham số `TokenStream`, và định nghĩa của
chúng thao tác trên `TokenStream` đó bằng code Rust giống như hai loại procedural
macro còn lại. Một ví dụ về function-like macro là macro `sql!` có thể được gọi
như sau:

```rust
let sql = sql!(SELECT * FROM posts WHERE id=1);
```

Macro này sẽ parse câu lệnh SQL bên trong nó và kiểm tra rằng câu lệnh đúng cú
pháp, đây là một xử lý phức tạp hơn nhiều so với những gì một macro
`macro_rules!` có thể làm. Macro `sql!` sẽ được định nghĩa như sau:

```rust
#[proc_macro]
pub fn sql(input: TokenStream) -> TokenStream {
```

Định nghĩa này tương tự signature của custom macro `derive`: Chúng ta nhận các
token bên trong cặp ngoặc tròn và trả về code mà chúng ta muốn sinh ra.

## Tổng kết

Phù! Giờ bạn đã có trong hộp đồ nghề một số tính năng Rust mà có lẽ bạn sẽ không
dùng thường xuyên, nhưng bạn sẽ biết rằng chúng có sẵn trong những tình huống rất
đặc thù. Chúng tôi đã giới thiệu một số chủ đề phức tạp để khi gặp chúng trong
các gợi ý của thông báo lỗi hoặc trong code của người khác, bạn sẽ có thể nhận ra
các khái niệm và cú pháp này. Hãy dùng chương này làm tài liệu tham khảo để dẫn
bạn đến các giải pháp.

Tiếp theo, chúng ta sẽ đưa mọi thứ đã bàn trong cuốn sách vào thực hành và làm
thêm một dự án nữa!
