<!-- source: https://doc.rust-lang.org/stable/book/ch09-01-unrecoverable-errors-with-panic.html -->

## Lỗi không thể phục hồi với `panic!`

Đôi khi những điều tồi tệ xảy ra trong code của bạn, và bạn không thể làm gì được. Trong những trường hợp này, Rust có macro `panic!`. Trên thực tế có hai cách gây ra một panic: thực hiện một hành động khiến code của chúng ta panic (chẳng hạn như truy cập một mảng vượt quá phần tử cuối cùng) hoặc gọi tường minh macro `panic!`. Trong cả hai trường hợp, chúng ta đều gây ra một panic trong chương trình. Theo mặc định, các panic này sẽ in ra một thông báo lỗi, unwind (tháo ngược), dọn dẹp stack, rồi thoát. Thông qua một biến môi trường, bạn cũng có thể yêu cầu Rust hiển thị call stack khi panic xảy ra để dễ dàng truy ra nguồn gốc của panic hơn.

### Unwind stack hay abort khi xảy ra panic

Theo mặc định, khi một panic xảy ra, chương trình bắt đầu *unwinding* (tháo ngược), nghĩa là Rust đi ngược lên stack và dọn dẹp dữ liệu của từng hàm mà nó gặp. Tuy nhiên, việc đi ngược lại và dọn dẹp tốn rất nhiều công sức. Vì vậy, Rust cho phép bạn chọn phương án thay thế là *aborting* (hủy bỏ) ngay lập tức, tức là kết thúc chương trình mà không dọn dẹp gì.

Bộ nhớ mà chương trình đang sử dụng khi đó sẽ cần được hệ điều hành dọn dẹp. Nếu trong dự án của bạn cần làm cho file binary kết quả nhỏ nhất có thể, bạn có thể chuyển từ unwinding sang aborting khi panic bằng cách thêm `panic = 'abort'` vào các phần `[profile]` thích hợp trong file *Cargo.toml*. Ví dụ, nếu bạn muốn abort khi panic ở chế độ release, hãy thêm đoạn sau:

```toml
[profile.release]
panic = 'abort'
```

Hãy thử gọi `panic!` trong một chương trình đơn giản:

Tên file: src/main.rs

```rust
fn main() {
    panic!("crash and burn");
}
```

Khi chạy chương trình, bạn sẽ thấy kết quả tương tự như sau:

```console
$ cargo run
   Compiling panic v0.1.0 (file:///projects/panic)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.25s
     Running `target/debug/panic`

thread 'main' (6018279) panicked at src/main.rs:2:5:
crash and burn
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Lời gọi `panic!` tạo ra thông báo lỗi nằm trong hai dòng cuối. Dòng đầu tiên hiển thị thông điệp panic của chúng ta và vị trí trong source code nơi panic xảy ra: *src/main.rs:2:5* cho biết đó là dòng thứ hai, ký tự thứ năm của file *src/main.rs*.

Trong trường hợp này, dòng được chỉ ra là một phần code của chúng ta, và nếu đi đến dòng đó, chúng ta sẽ thấy lời gọi macro `panic!`. Trong những trường hợp khác, lời gọi `panic!` có thể nằm trong code mà code của chúng ta gọi tới, và tên file cùng số dòng được báo trong thông báo lỗi sẽ là code của người khác nơi macro `panic!` được gọi, chứ không phải dòng code của chúng ta mà cuối cùng đã dẫn đến lời gọi `panic!`.

Chúng ta có thể dùng backtrace của các hàm mà lời gọi `panic!` đi qua để tìm ra phần code của chúng ta đang gây ra vấn đề. Để hiểu cách sử dụng backtrace của `panic!`, hãy xem một ví dụ khác và xem nó trông như thế nào khi lời gọi `panic!` đến từ một thư viện do một bug trong code của chúng ta, thay vì từ việc code của chúng ta gọi macro trực tiếp. Listing 9-1 có một đoạn code cố gắng truy cập một chỉ số trong vector vượt ngoài phạm vi các chỉ số hợp lệ.

Tên file: src/main.rs

```rust
fn main() {
    let v = vec![1, 2, 3];

    v[99];
}
```

[Listing 9-1](#listing-9-1): Cố gắng truy cập một phần tử vượt quá cuối vector, điều này sẽ gây ra một lời gọi `panic!`

Ở đây, chúng ta đang cố gắng truy cập phần tử thứ 100 của vector (nằm ở chỉ số 99 vì việc đánh chỉ số bắt đầu từ 0), nhưng vector chỉ có ba phần tử. Trong tình huống này, Rust sẽ panic. Việc dùng `[]` được kỳ vọng sẽ trả về một phần tử, nhưng nếu bạn truyền vào một chỉ số không hợp lệ, không có phần tử nào mà Rust có thể trả về ở đây mà lại đúng đắn.

Trong C, việc cố đọc vượt quá cuối một cấu trúc dữ liệu là hành vi không xác định (undefined behavior). Bạn có thể nhận được bất cứ thứ gì nằm ở vị trí trong bộ nhớ tương ứng với phần tử đó trong cấu trúc dữ liệu, mặc dù vùng bộ nhớ đó không thuộc về cấu trúc ấy. Điều này được gọi là *buffer overread* (đọc tràn bộ đệm) và có thể dẫn đến các lỗ hổng bảo mật nếu kẻ tấn công có thể thao túng chỉ số theo cách để đọc được dữ liệu mà họ không được phép đọc, vốn được lưu ngay sau cấu trúc dữ liệu.

Để bảo vệ chương trình của bạn khỏi loại lỗ hổng này, nếu bạn cố đọc một phần tử tại một chỉ số không tồn tại, Rust sẽ dừng thực thi và từ chối tiếp tục. Hãy thử và xem:

```console
$ cargo run
   Compiling panic v0.1.0 (file:///projects/panic)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.27s
     Running `target/debug/panic`

thread 'main' (6017887) panicked at src/main.rs:4:6:
index out of bounds: the len is 3 but the index is 99
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Lỗi này trỏ đến dòng 4 trong file *main.rs* của chúng ta, nơi chúng ta cố truy cập chỉ số 99 của vector trong `v`.

Dòng `note:` cho chúng ta biết rằng có thể đặt biến môi trường `RUST_BACKTRACE` để lấy backtrace về chính xác những gì đã xảy ra dẫn đến lỗi. Một *backtrace* là danh sách tất cả các hàm đã được gọi để đi đến điểm này. Backtrace trong Rust hoạt động giống như trong các ngôn ngữ khác: chìa khóa để đọc backtrace là bắt đầu từ trên cùng và đọc cho đến khi bạn thấy các file do chính bạn viết. Đó là chỗ vấn đề bắt nguồn. Các dòng phía trên chỗ đó là code mà code của bạn đã gọi; các dòng phía dưới là code đã gọi code của bạn. Những dòng trước và sau này có thể bao gồm code lõi của Rust, code của thư viện chuẩn, hoặc các crate mà bạn đang sử dụng. Hãy thử lấy backtrace bằng cách đặt biến môi trường `RUST_BACKTRACE` thành bất kỳ giá trị nào ngoại trừ `0`. Listing 9-2 hiển thị output tương tự như những gì bạn sẽ thấy.

```console
$ RUST_BACKTRACE=1 cargo run
thread 'main' panicked at src/main.rs:4:6:
index out of bounds: the len is 3 but the index is 99
stack backtrace:
   0: rust_begin_unwind
             at /rustc/4d91de4e48198da2e33413efdcd9cd2cc0c46688/library/std/src/panicking.rs:692:5
   1: core::panicking::panic_fmt
             at /rustc/4d91de4e48198da2e33413efdcd9cd2cc0c46688/library/core/src/panicking.rs:75:14
   2: core::panicking::panic_bounds_check
             at /rustc/4d91de4e48198da2e33413efdcd9cd2cc0c46688/library/core/src/panicking.rs:273:5
   3: <usize as core::slice::index::SliceIndex<[T]>>::index
             at file:///home/.rustup/toolchains/1.85/lib/rustlib/src/rust/library/core/src/slice/index.rs:274:10
   4: core::slice::index::<impl core::ops::index::Index<I> for [T]>::index
             at file:///home/.rustup/toolchains/1.85/lib/rustlib/src/rust/library/core/src/slice/index.rs:16:9
   5: <alloc::vec::Vec<T,A> as core::ops::index::Index<I>>::index
             at file:///home/.rustup/toolchains/1.85/lib/rustlib/src/rust/library/alloc/src/vec/mod.rs:3361:9
   6: panic::main
             at ./src/main.rs:4:6
   7: core::ops::function::FnOnce::call_once
             at file:///home/.rustup/toolchains/1.85/lib/rustlib/src/rust/library/core/src/ops/function.rs:250:5
note: Some details are omitted, run with `RUST_BACKTRACE=full` for a verbose backtrace.
```

[Listing 9-2](#listing-9-2): Backtrace được tạo ra bởi một lời gọi `panic!`, hiển thị khi biến môi trường `RUST_BACKTRACE` được đặt

Output thật nhiều! Output chính xác mà bạn thấy có thể khác nhau tùy theo hệ điều hành và phiên bản Rust. Để lấy được backtrace với thông tin này, debug symbol phải được bật. Debug symbol được bật theo mặc định khi dùng `cargo build` hoặc `cargo run` mà không có cờ `--release`, như chúng ta đang làm ở đây.

Trong output ở Listing 9-2, dòng 6 của backtrace trỏ đến dòng trong dự án của chúng ta đang gây ra vấn đề: dòng 4 của *src/main.rs*. Nếu không muốn chương trình panic, chúng ta nên bắt đầu điều tra tại vị trí được trỏ tới bởi dòng đầu tiên có nhắc đến một file do chúng ta viết. Trong Listing 9-1, nơi chúng ta cố tình viết code sẽ panic, cách để sửa panic là không yêu cầu một phần tử vượt ngoài phạm vi các chỉ số của vector. Khi code của bạn panic trong tương lai, bạn sẽ cần tìm ra code đang thực hiện hành động gì với những giá trị nào dẫn đến panic và code nên làm gì thay vào đó.

Chúng ta sẽ quay lại với `panic!` và khi nào nên hay không nên dùng `panic!` để xử lý các tình huống lỗi trong phần [“`panic!` hay không `panic!`”](ch09-03-to-panic-or-not-to-panic.md#to-panic-or-not-to-panic) ở phần sau của chương này. Tiếp theo, chúng ta sẽ xem cách phục hồi từ một lỗi bằng cách sử dụng `Result`.
