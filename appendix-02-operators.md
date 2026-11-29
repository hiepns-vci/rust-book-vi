<!-- source: https://doc.rust-lang.org/stable/book/appendix-02-operators.html -->

## Phụ lục B: Toán tử và ký hiệu

Phụ lục này chứa bảng thuật ngữ về cú pháp của Rust, bao gồm các toán tử và những ký hiệu khác xuất hiện độc lập hoặc trong ngữ cảnh của đường dẫn (path), generic, trait bound, macro, attribute, comment, tuple và các loại dấu ngoặc.

### Toán tử

Bảng B-1 liệt kê các toán tử trong Rust, một ví dụ về cách toán tử xuất hiện trong ngữ cảnh, giải thích ngắn gọn, và toán tử đó có thể overload (nạp chồng) được hay không. Nếu một toán tử có thể overload, trait tương ứng dùng để overload toán tử đó sẽ được liệt kê.

Bảng B-1: Toán tử

| Toán tử | Ví dụ | Giải thích | Overload được? |
| --- | --- | --- | --- |
| `!` | `ident!(...)`, `ident!{...}`, `ident![...]` | Mở rộng macro |  |
| `!` | `!expr` | Phép bù bitwise hoặc phủ định logic | `Not` |
| `!=` | `expr != expr` | So sánh khác nhau | `PartialEq` |
| `%` | `expr % expr` | Phép chia lấy dư | `Rem` |
| `%=` | `var %= expr` | Chia lấy dư và gán | `RemAssign` |
| `&` | `&expr`, `&mut expr` | Borrow |  |
| `&` | `&type`, `&mut type`, `&'a type`, `&'a mut type` | Kiểu con trỏ được borrow |  |
| `&` | `expr & expr` | AND bitwise | `BitAnd` |
| `&=` | `var &= expr` | AND bitwise và gán | `BitAndAssign` |
| `&&` | `expr && expr` | AND logic đoản mạch (short-circuit) |  |
| `*` | `expr * expr` | Phép nhân số học | `Mul` |
| `*=` | `var *= expr` | Nhân số học và gán | `MulAssign` |
| `*` | `*expr` | Giải tham chiếu (dereference) | `Deref` |
| `*` | `*const type`, `*mut type` | Raw pointer |  |
| `+` | `trait + trait`, `'a + trait` | Ràng buộc kiểu kết hợp |  |
| `+` | `expr + expr` | Phép cộng số học | `Add` |
| `+=` | `var += expr` | Cộng số học và gán | `AddAssign` |
| `,` | `expr, expr` | Dấu phân cách đối số và phần tử |  |
| `-` | `- expr` | Phép đổi dấu số học | `Neg` |
| `-` | `expr - expr` | Phép trừ số học | `Sub` |
| `-=` | `var -= expr` | Trừ số học và gán | `SubAssign` |
| `->` | `fn(...) -> type`, `|…| -> type` | Kiểu trả về của hàm và closure |  |
| `.` | `expr.ident` | Truy cập field |  |
| `.` | `expr.ident(expr, ...)` | Gọi method |  |
| `.` | `expr.0`, `expr.1`, v.v. | Truy cập tuple theo chỉ số |  |
| `..` | `..`, `expr..`, `..expr`, `expr..expr` | Literal range không bao gồm đầu phải | `PartialOrd` |
| `..=` | `..=expr`, `expr..=expr` | Literal range bao gồm đầu phải | `PartialOrd` |
| `..` | `..expr` | Cú pháp cập nhật struct literal |  |
| `..` | `variant(x, ..)`, `struct_type { x, .. }` | Pattern binding “và phần còn lại” |  |
| `...` | `expr...expr` | (Đã lỗi thời, hãy dùng `..=` thay thế) Trong pattern: pattern range bao gồm hai đầu |  |
| `/` | `expr / expr` | Phép chia số học | `Div` |
| `/=` | `var /= expr` | Chia số học và gán | `DivAssign` |
| `:` | `pat: type`, `ident: type` | Ràng buộc |  |
| `:` | `ident: expr` | Khởi tạo field của struct |  |
| `:` | `'a: loop {...}` | Nhãn vòng lặp |  |
| `;` | `expr;` | Kết thúc câu lệnh và item |  |
| `;` | `[...; len]` | Một phần của cú pháp mảng kích thước cố định |  |
| `<<` | `expr << expr` | Dịch trái | `Shl` |
| `<<=` | `var <<= expr` | Dịch trái và gán | `ShlAssign` |
| `<` | `expr < expr` | So sánh nhỏ hơn | `PartialOrd` |
| `<=` | `expr <= expr` | So sánh nhỏ hơn hoặc bằng | `PartialOrd` |
| `=` | `var = expr`, `ident = type` | Gán/tương đương |  |
| `==` | `expr == expr` | So sánh bằng | `PartialEq` |
| `=>` | `pat => expr` | Một phần của cú pháp nhánh match |  |
| `>` | `expr > expr` | So sánh lớn hơn | `PartialOrd` |
| `>=` | `expr >= expr` | So sánh lớn hơn hoặc bằng | `PartialOrd` |
| `>>` | `expr >> expr` | Dịch phải | `Shr` |
| `>>=` | `var >>= expr` | Dịch phải và gán | `ShrAssign` |
| `@` | `ident @ pat` | Pattern binding |  |
| `^` | `expr ^ expr` | OR loại trừ (XOR) bitwise | `BitXor` |
| `^=` | `var ^= expr` | OR loại trừ bitwise và gán | `BitXorAssign` |
| `|` | `pat | pat` | Các pattern thay thế |  |
| `|` | `expr | expr` | OR bitwise | `BitOr` |
| `|=` | `var |= expr` | OR bitwise và gán | `BitOrAssign` |
| `||` | `expr || expr` | OR logic đoản mạch |  |
| `?` | `expr?` | Lan truyền lỗi |  |

### Các ký hiệu không phải toán tử

Các bảng sau chứa tất cả những ký hiệu không hoạt động như toán tử; tức là chúng không hoạt động như một lời gọi hàm hay method.

Bảng B-2 cho thấy các ký hiệu xuất hiện độc lập và hợp lệ ở nhiều vị trí khác nhau.

Bảng B-2: Cú pháp độc lập

| Ký hiệu | Giải thích |
| --- | --- |
| `'ident` | Lifetime có tên hoặc nhãn vòng lặp |
| Các chữ số theo ngay sau là `u8`, `i32`, `f64`, `usize`, v.v. | Literal số thuộc kiểu cụ thể |
| `"..."` | String literal |
| `r"..."`, `r#"..."#`, `r##"..."##`, v.v. | Raw string literal; các ký tự escape không được xử lý |
| `b"..."` | Byte string literal; tạo ra một mảng byte thay vì một string |
| `br"..."`, `br#"..."#`, `br##"..."##`, v.v. | Raw byte string literal; kết hợp giữa raw string literal và byte string literal |
| `'...'` | Literal ký tự |
| `b'...'` | Literal byte ASCII |
| `|…| expr` | Closure |
| `!` | Kiểu bottom luôn rỗng dành cho các hàm phân kỳ (diverging function) |
| `_` | Pattern binding “bị bỏ qua”; cũng dùng để làm literal số nguyên dễ đọc hơn |

Bảng B-3 cho thấy các ký hiệu xuất hiện trong ngữ cảnh của một đường dẫn qua cây phân cấp module tới một item.

Bảng B-3: Cú pháp liên quan đến đường dẫn

| Ký hiệu | Giải thích |
| --- | --- |
| `ident::ident` | Đường dẫn namespace |
| `::path` | Đường dẫn tương đối so với crate root (tức là một đường dẫn tuyệt đối tường minh) |
| `self::path` | Đường dẫn tương đối so với module hiện tại (tức là một đường dẫn tương đối tường minh) |
| `super::path` | Đường dẫn tương đối so với module cha của module hiện tại |
| `type::ident`, `<type as trait>::ident` | Hằng, hàm và type liên kết (associated) |
| `<type>::...` | Associated item cho một type không thể đặt tên trực tiếp (ví dụ: `<&T>::...`, `<[T]>::...`, v.v.) |
| `trait::method(...)` | Phân định rõ một lời gọi method bằng cách nêu tên trait định nghĩa nó |
| `type::method(...)` | Phân định rõ một lời gọi method bằng cách nêu tên type mà nó được định nghĩa cho |
| `<type as trait>::method(...)` | Phân định rõ một lời gọi method bằng cách nêu tên cả trait và type |

Bảng B-4 cho thấy các ký hiệu xuất hiện trong ngữ cảnh sử dụng tham số kiểu generic.

Bảng B-4: Generic

| Ký hiệu | Giải thích |
| --- | --- |
| `path<...>` | Chỉ định tham số cho một kiểu generic trong một type (ví dụ: `Vec<u8>`) |
| `path::<...>`, `method::<...>` | Chỉ định tham số cho một kiểu generic, hàm hoặc method trong một biểu thức; thường được gọi là *turbofish* (ví dụ: `"42".parse::<i32>()`) |
| `fn ident<...> ...` | Định nghĩa hàm generic |
| `struct ident<...> ...` | Định nghĩa cấu trúc generic |
| `enum ident<...> ...` | Định nghĩa kiểu liệt kê generic |
| `impl<...> ...` | Định nghĩa implementation generic |
| `for<...> type` | Higher ranked lifetime bound |
| `type<ident=type>` | Một kiểu generic trong đó một hoặc nhiều associated type được gán cụ thể (ví dụ: `Iterator<Item=T>`) |

Bảng B-5 cho thấy các ký hiệu xuất hiện trong ngữ cảnh ràng buộc tham số kiểu generic bằng trait bound.

Bảng B-5: Ràng buộc trait bound

| Ký hiệu | Giải thích |
| --- | --- |
| `T: U` | Tham số generic `T` bị ràng buộc với các type triển khai `U` |
| `T: 'a` | Kiểu generic `T` phải sống lâu hơn lifetime `'a` (nghĩa là type đó không thể chứa, kể cả gián tiếp, bất kỳ reference nào có lifetime ngắn hơn `'a`) |
| `T: 'static` | Kiểu generic `T` không chứa reference được borrow nào ngoài các reference `'static` |
| `'b: 'a` | Lifetime generic `'b` phải sống lâu hơn lifetime `'a` |
| `T: ?Sized` | Cho phép tham số kiểu generic là một type có kích thước động (dynamically sized type) |
| `'a + trait`, `trait + trait` | Ràng buộc kiểu kết hợp |

Bảng B-6 cho thấy các ký hiệu xuất hiện trong ngữ cảnh gọi hoặc định nghĩa macro và chỉ định attribute trên một item.

Bảng B-6: Macro và attribute

| Ký hiệu | Giải thích |
| --- | --- |
| `#[meta]` | Attribute ngoài (outer attribute) |
| `#![meta]` | Attribute trong (inner attribute) |
| `$ident` | Thay thế trong macro |
| `$ident:kind` | Metavariable của macro |
| `$(...)...` | Lặp lại trong macro |
| `ident!(...)`, `ident!{...}`, `ident![...]` | Gọi macro |

Bảng B-7 cho thấy các ký hiệu tạo comment.

Bảng B-7: Comment

| Ký hiệu | Giải thích |
| --- | --- |
| `//` | Comment một dòng |
| `//!` | Doc comment một dòng dạng inner |
| `///` | Doc comment một dòng dạng outer |
| `/*...*/` | Comment khối |
| `/*!...*/` | Doc comment khối dạng inner |
| `/**...*/` | Doc comment khối dạng outer |

Bảng B-8 cho thấy các ngữ cảnh sử dụng dấu ngoặc đơn.

Bảng B-8: Dấu ngoặc đơn

| Ký hiệu | Giải thích |
| --- | --- |
| `()` | Tuple rỗng (còn gọi là unit), vừa là literal vừa là type |
| `(expr)` | Biểu thức trong ngoặc đơn |
| `(expr,)` | Biểu thức tuple một phần tử |
| `(type,)` | Kiểu tuple một phần tử |
| `(expr, ...)` | Biểu thức tuple |
| `(type, ...)` | Kiểu tuple |
| `expr(expr, ...)` | Biểu thức gọi hàm; cũng dùng để khởi tạo tuple `struct` và các variant tuple của `enum` |

Bảng B-9 cho thấy các ngữ cảnh sử dụng dấu ngoặc nhọn.

Bảng B-9: Dấu ngoặc nhọn

| Ngữ cảnh | Giải thích |
| --- | --- |
| `{...}` | Biểu thức khối |
| `Type {...}` | Struct literal |

Bảng B-10 cho thấy các ngữ cảnh sử dụng dấu ngoặc vuông.

Bảng B-10: Dấu ngoặc vuông

| Ngữ cảnh | Giải thích |
| --- | --- |
| `[...]` | Literal mảng |
| `[expr; len]` | Literal mảng chứa `len` bản sao của `expr` |
| `[type; len]` | Kiểu mảng chứa `len` instance của `type` |
| `expr[expr]` | Truy cập collection theo chỉ số; overload được (`Index`, `IndexMut`) |
| `expr[..]`, `expr[a..]`, `expr[..b]`, `expr[a..b]` | Truy cập collection theo chỉ số nhưng đóng vai trò cắt slice của collection, dùng `Range`, `RangeFrom`, `RangeTo` hoặc `RangeFull` làm “chỉ số” |
