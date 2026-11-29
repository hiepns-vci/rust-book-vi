<!-- source: https://doc.rust-lang.org/stable/book/ch14-03-cargo-workspaces.html -->

## Cargo Workspace

Ở Chương 12, chúng ta đã xây dựng một package gồm một binary crate và một library crate. Khi dự án của bạn phát triển, bạn có thể nhận thấy library crate tiếp tục lớn dần và bạn muốn tách package của mình thành nhiều library crate hơn nữa. Cargo cung cấp một tính năng gọi là *workspace* có thể giúp quản lý nhiều package có liên quan được phát triển song song với nhau.

### Tạo một workspace

Một *workspace* là một tập hợp các package dùng chung cùng một file *Cargo.lock* và thư mục output. Hãy tạo một dự án dùng workspace — chúng ta sẽ dùng code đơn giản để có thể tập trung vào cấu trúc của workspace. Có nhiều cách để tổ chức một workspace, vì vậy chúng ta sẽ chỉ trình bày một cách phổ biến. Chúng ta sẽ có một workspace chứa một binary và hai thư viện. Binary, thứ cung cấp chức năng chính, sẽ phụ thuộc vào hai thư viện. Một thư viện sẽ cung cấp hàm `add_one` và thư viện còn lại cung cấp hàm `add_two`. Ba crate này sẽ là một phần của cùng một workspace. Chúng ta sẽ bắt đầu bằng cách tạo một thư mục mới cho workspace:

```console
$ mkdir add
$ cd add
```

Tiếp theo, trong thư mục *add*, chúng ta tạo file *Cargo.toml* sẽ cấu hình cho toàn bộ workspace. File này sẽ không có phần `[package]`. Thay vào đó, nó sẽ bắt đầu bằng phần `[workspace]` cho phép chúng ta thêm các thành viên (member) vào workspace. Chúng ta cũng chủ động dùng phiên bản mới nhất và tốt nhất của thuật toán resolver của Cargo trong workspace bằng cách đặt giá trị `resolver` thành `"3"`:

Tên file: Cargo.toml

```toml
[workspace]
resolver = "3"
```

Tiếp theo, chúng ta sẽ tạo binary crate `adder` bằng cách chạy `cargo new` bên trong thư mục *add*:

```console
$ cargo new adder
     Created binary (application) `adder` package
      Adding `adder` as member of workspace at `file:///projects/add`
```

Chạy `cargo new` bên trong một workspace cũng tự động thêm package vừa được tạo vào key `members` trong định nghĩa `[workspace]` của file *Cargo.toml* của workspace, như sau:

```toml
[workspace]
resolver = "3"
members = ["adder"]
```

Đến đây, chúng ta có thể build workspace bằng cách chạy `cargo build`. Các file trong thư mục *add* của bạn sẽ trông như sau:

```text
├── Cargo.lock
├── Cargo.toml
├── adder
│   ├── Cargo.toml
│   └── src
│       └── main.rs
└── target
```

Workspace có một thư mục *target* ở cấp cao nhất, nơi các artifact đã compile sẽ được đặt vào; package `adder` không có thư mục *target* riêng. Ngay cả khi chúng ta chạy `cargo build` từ bên trong thư mục *adder*, các artifact đã compile vẫn sẽ nằm trong *add/target* chứ không phải *add/adder/target*. Cargo tổ chức thư mục *target* trong một workspace như vậy vì các crate trong một workspace được thiết kế để phụ thuộc lẫn nhau. Nếu mỗi crate có thư mục *target* riêng, mỗi crate sẽ phải compile lại từng crate khác trong workspace để đặt các artifact vào thư mục *target* của chính nó. Bằng cách dùng chung một thư mục *target*, các crate có thể tránh việc build lại không cần thiết.

### Tạo package thứ hai trong workspace

Tiếp theo, hãy tạo một package thành viên khác trong workspace và đặt tên nó là `add_one`. Tạo một library crate mới tên là `add_one`:

```console
$ cargo new add_one --lib
     Created library `add_one` package
      Adding `add_one` as member of workspace at `file:///projects/add`
```

File *Cargo.toml* ở cấp cao nhất giờ sẽ bao gồm đường dẫn *add\_one* trong danh sách `members`:

Tên file: Cargo.toml

```toml
[workspace]
resolver = "3"
members = ["adder", "add_one"]
```

Thư mục *add* của bạn giờ sẽ có các thư mục và file sau:

```text
├── Cargo.lock
├── Cargo.toml
├── add_one
│   ├── Cargo.toml
│   └── src
│       └── lib.rs
├── adder
│   ├── Cargo.toml
│   └── src
│       └── main.rs
└── target
```

Trong file *add\_one/src/lib.rs*, hãy thêm một hàm `add_one`:

Tên file: add\_one/src/lib.rs

```rust
pub fn add_one(x: i32) -> i32 {
    x + 1
}
```

Giờ chúng ta có thể cho package `adder` chứa binary phụ thuộc vào package `add_one` chứa thư viện. Trước tiên, chúng ta cần thêm một path dependency tới `add_one` vào *adder/Cargo.toml*.

Tên file: adder/Cargo.toml

```toml
[dependencies]
add_one = { path = "../add_one" }
```

Cargo không mặc định rằng các crate trong một workspace sẽ phụ thuộc lẫn nhau, vì vậy chúng ta cần khai báo tường minh các quan hệ phụ thuộc.

Tiếp theo, hãy dùng hàm `add_one` (từ crate `add_one`) trong crate `adder`. Mở file *adder/src/main.rs* và thay đổi hàm `main` để gọi hàm `add_one`, như trong Listing 14-7.

Tên file: adder/src/main.rs

```rust
fn main() {
    let num = 10;
    println!("Hello, world! {num} plus one is {}!", add_one::add_one(num));
}
```

[Listing 14-7](#listing-14-7): Dùng library crate `add_one` từ crate `adder`

Hãy build workspace bằng cách chạy `cargo build` trong thư mục *add* ở cấp cao nhất!

```console
$ cargo build
   Compiling add_one v0.1.0 (file:///projects/add/add_one)
   Compiling adder v0.1.0 (file:///projects/add/adder)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.22s
```

Để chạy binary crate từ thư mục *add*, chúng ta có thể chỉ định package nào trong workspace mà chúng ta muốn chạy bằng cách dùng đối số `-p` và tên package với `cargo run`:

```console
$ cargo run -p adder
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.00s
     Running `target/debug/adder`
Hello, world! 10 plus one is 11!
```

Lệnh này chạy code trong *adder/src/main.rs*, vốn phụ thuộc vào crate `add_one`.

### Phụ thuộc vào một package bên ngoài

Hãy để ý rằng workspace chỉ có một file *Cargo.lock* ở cấp cao nhất, thay vì có một *Cargo.lock* trong thư mục của mỗi crate. Điều này đảm bảo rằng tất cả các crate đều dùng cùng một phiên bản cho mọi dependency. Nếu chúng ta thêm package `rand` vào các file *adder/Cargo.toml* và *add\_one/Cargo.toml*, Cargo sẽ phân giải cả hai về một phiên bản `rand` duy nhất và ghi lại điều đó trong file *Cargo.lock* duy nhất. Việc làm cho tất cả các crate trong workspace dùng cùng các dependency có nghĩa là các crate sẽ luôn tương thích với nhau. Hãy thêm crate `rand` vào phần `[dependencies]` trong file *add\_one/Cargo.toml* để có thể dùng crate `rand` trong crate `add_one`:

Tên file: add\_one/Cargo.toml

```toml
[dependencies]
rand = "0.10.1"
```

Giờ chúng ta có thể thêm `use rand;` vào file *add\_one/src/lib.rs*, và việc build toàn bộ workspace bằng cách chạy `cargo build` trong thư mục *add* sẽ tải về và compile crate `rand`. Chúng ta sẽ nhận được một cảnh báo vì chúng ta không tham chiếu tới `rand` mà chúng ta đã đưa vào scope:

```console
$ cargo build
    Updating crates.io index
  Downloaded rand v0.10.1
   --snip--
   Compiling rand v0.10.1
   Compiling add_one v0.1.0 (file:///projects/add/add_one)
warning: unused import: `rand`
 --> add_one/src/lib.rs:1:5
  |
1 | use rand;
  |     ^^^^
  |
  = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

warning: `add_one` (lib) generated 1 warning (run `cargo fix --lib -p add_one` to apply 1 suggestion)
   Compiling adder v0.1.0 (file:///projects/add/adder)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.95s
```

File *Cargo.lock* ở cấp cao nhất giờ chứa thông tin về việc `add_one` phụ thuộc vào `rand`. Tuy nhiên, mặc dù `rand` được dùng ở đâu đó trong workspace, chúng ta không thể dùng nó trong các crate khác của workspace trừ khi chúng ta cũng thêm `rand` vào các file *Cargo.toml* của chúng. Ví dụ, nếu chúng ta thêm `use rand;` vào file *adder/src/main.rs* cho package `adder`, chúng ta sẽ gặp lỗi:

```console
$ cargo build
  --snip--
   Compiling adder v0.1.0 (file:///projects/add/adder)
error[E0432]: unresolved import `rand`
 --> adder/src/main.rs:2:5
  |
2 | use rand;
  |     ^^^^ no external crate `rand`
```

Để sửa lỗi này, hãy sửa file *Cargo.toml* của package `adder` và chỉ ra rằng `rand` cũng là một dependency của nó. Việc build package `adder` sẽ thêm `rand` vào danh sách dependency của `adder` trong *Cargo.lock*, nhưng sẽ không có bản sao bổ sung nào của `rand` được tải về. Cargo sẽ đảm bảo rằng mọi crate trong mọi package của workspace dùng package `rand` sẽ dùng cùng một phiên bản, miễn là chúng chỉ định các phiên bản `rand` tương thích, giúp chúng ta tiết kiệm dung lượng và đảm bảo rằng các crate trong workspace sẽ tương thích với nhau.

Nếu các crate trong workspace chỉ định các phiên bản không tương thích của cùng một dependency, Cargo sẽ phân giải từng phiên bản nhưng vẫn cố gắng phân giải ra càng ít phiên bản càng tốt.

### Thêm test vào một workspace

Để cải tiến thêm, hãy thêm một test cho hàm `add_one::add_one` bên trong crate `add_one`:

Tên file: add\_one/src/lib.rs

```rust
pub fn add_one(x: i32) -> i32 {
    x + 1
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn it_works() {
        assert_eq!(3, add_one(2));
    }
}
```

Giờ hãy chạy `cargo test` trong thư mục *add* ở cấp cao nhất. Chạy `cargo test` trong một workspace có cấu trúc như thế này sẽ chạy test cho tất cả các crate trong workspace:

```console
$ cargo test
   Compiling add_one v0.1.0 (file:///projects/add/add_one)
   Compiling adder v0.1.0 (file:///projects/add/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.20s
     Running unittests src/lib.rs (target/debug/deps/add_one-93c49ee75dc46543)

running 1 test
test tests::it_works ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running unittests src/main.rs (target/debug/deps/adder-3a47283c568d2b6a)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests add_one

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Phần đầu tiên của output cho thấy test `it_works` trong crate `add_one` đã pass. Phần tiếp theo cho thấy không tìm thấy test nào trong crate `adder`, và phần cuối cùng cho thấy không tìm thấy documentation test nào trong crate `add_one`.

Chúng ta cũng có thể chạy test cho một crate cụ thể trong workspace từ thư mục cấp cao nhất bằng cách dùng cờ `-p` và chỉ định tên của crate mà chúng ta muốn test:

```console
$ cargo test -p add_one
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.00s
     Running unittests src/lib.rs (target/debug/deps/add_one-93c49ee75dc46543)

running 1 test
test tests::it_works ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests add_one

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Output này cho thấy `cargo test` chỉ chạy test cho crate `add_one` và không chạy test của crate `adder`.

Nếu bạn publish các crate trong workspace lên [crates.io](https://crates.io/), mỗi crate trong workspace sẽ cần được publish riêng biệt. Giống như `cargo test`, chúng ta có thể publish một crate cụ thể trong workspace bằng cách dùng cờ `-p` và chỉ định tên của crate mà chúng ta muốn publish.

Để luyện tập thêm, hãy thêm một crate `add_two` vào workspace này theo cách tương tự như crate `add_one`!

Khi dự án của bạn lớn dần, hãy cân nhắc dùng workspace: nó cho phép bạn làm việc với các thành phần nhỏ hơn, dễ hiểu hơn thay vì một khối code lớn. Hơn nữa, việc giữ các crate trong một workspace có thể giúp việc phối hợp giữa các crate dễ dàng hơn nếu chúng thường được thay đổi cùng lúc.
