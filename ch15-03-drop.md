<!-- source: https://doc.rust-lang.org/stable/book/ch15-03-drop.html -->

## Chạy code khi dọn dẹp với trait `Drop`

Trait thứ hai quan trọng đối với pattern smart pointer là `Drop`, cho phép bạn
tùy chỉnh điều gì xảy ra khi một giá trị sắp ra khỏi scope. Bạn có thể cung cấp
một implementation của trait `Drop` cho bất kỳ type nào, và code đó có thể được
dùng để giải phóng các tài nguyên như file hoặc kết nối mạng.

Chúng ta giới thiệu `Drop` trong bối cảnh smart pointer vì chức năng của trait
`Drop` hầu như luôn được dùng khi implement một smart pointer. Ví dụ, khi một
`Box<T>` bị drop, nó sẽ giải phóng (deallocate) vùng nhớ trên heap mà box trỏ
tới.

Trong một số ngôn ngữ, với một số type, lập trình viên phải gọi code để giải
phóng bộ nhớ hoặc tài nguyên mỗi khi họ dùng xong một instance của các type đó.
Các ví dụ bao gồm file handle, socket và lock. Nếu lập trình viên quên, hệ thống
có thể bị quá tải và sập. Trong Rust, bạn có thể chỉ định rằng một đoạn code cụ
thể sẽ được chạy bất cứ khi nào một giá trị ra khỏi scope, và compiler sẽ tự
động chèn đoạn code này vào. Nhờ vậy, bạn không cần phải cẩn thận đặt code dọn
dẹp ở khắp mọi nơi trong chương trình mà một instance của một type cụ thể không
còn được dùng nữa—bạn vẫn sẽ không bị rò rỉ tài nguyên!

Bạn chỉ định code sẽ chạy khi một giá trị ra khỏi scope bằng cách implement
trait `Drop`. Trait `Drop` yêu cầu bạn implement một method tên là `drop` nhận
một mutable reference tới `self`. Để thấy khi nào Rust gọi `drop`, tạm thời
chúng ta hãy implement `drop` với các câu lệnh `println!`.

Listing 15-14 cho thấy một struct `CustomSmartPointer` mà chức năng tùy chỉnh
duy nhất là nó sẽ in ra `Dropping CustomSmartPointer!` khi instance ra khỏi
scope, để cho thấy khi nào Rust chạy method `drop`.

Tên file: src/main.rs

```rust
struct CustomSmartPointer {
    data: String,
}

impl Drop for CustomSmartPointer {
    fn drop(&mut self) {
        println!("Dropping CustomSmartPointer with data `{}`!", self.data);
    }
}

fn main() {
    let c = CustomSmartPointer {
        data: String::from("my stuff"),
    };
    let d = CustomSmartPointer {
        data: String::from("other stuff"),
    };
    println!("CustomSmartPointers created");
}
```

[Listing 15-14](#listing-15-14): Một struct `CustomSmartPointer` implement trait `Drop`, nơi chúng ta sẽ đặt code dọn dẹp của mình

Trait `Drop` đã được bao gồm trong prelude, nên chúng ta không cần đưa nó vào
scope. Chúng ta implement trait `Drop` cho `CustomSmartPointer` và cung cấp một
implementation cho method `drop` gọi `println!`. Phần thân của method `drop` là
nơi bạn sẽ đặt bất kỳ logic nào bạn muốn chạy khi một instance của type ra khỏi
scope. Ở đây chúng ta in ra một đoạn văn bản để minh họa trực quan khi nào Rust
sẽ gọi `drop`.

Trong `main`, chúng ta tạo hai instance của `CustomSmartPointer` rồi in ra
`CustomSmartPointers created`. Ở cuối `main`, các instance của
`CustomSmartPointer` sẽ ra khỏi scope, và Rust sẽ gọi code mà chúng ta đặt
trong method `drop`, in ra thông điệp cuối cùng. Lưu ý rằng chúng ta không cần
gọi method `drop` một cách tường minh.

Khi chạy chương trình này, chúng ta sẽ thấy output sau:

```console
$ cargo run
   Compiling drop-example v0.1.0 (file:///projects/drop-example)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.60s
     Running `target/debug/drop-example`
CustomSmartPointers created
Dropping CustomSmartPointer with data `other stuff`!
Dropping CustomSmartPointer with data `my stuff`!
```

Rust đã tự động gọi `drop` cho chúng ta khi các instance ra khỏi scope, gọi
đoạn code mà chúng ta đã chỉ định. Các biến bị drop theo thứ tự ngược với thứ
tự tạo ra, nên `d` bị drop trước `c`. Mục đích của ví dụ này là cho bạn một
hình dung trực quan về cách method `drop` hoạt động; thông thường bạn sẽ chỉ
định code dọn dẹp mà type của bạn cần chạy chứ không phải một thông điệp in ra.

Đáng tiếc là việc vô hiệu hóa chức năng `drop` tự động không hề đơn giản. Việc
vô hiệu hóa `drop` thường là không cần thiết; toàn bộ ý nghĩa của trait `Drop`
là nó được xử lý một cách tự động. Tuy nhiên, đôi khi bạn có thể muốn dọn dẹp
một giá trị sớm. Một ví dụ là khi dùng smart pointer quản lý lock: Bạn có thể
muốn ép method `drop` giải phóng lock để code khác trong cùng scope có thể lấy
được lock. Rust không cho phép bạn gọi method `drop` của trait `Drop` một cách
thủ công; thay vào đó, bạn phải gọi hàm `std::mem::drop` do thư viện chuẩn cung
cấp nếu muốn ép một giá trị bị drop trước khi kết thúc scope của nó.

Việc cố gắng gọi thủ công method `drop` của trait `Drop` bằng cách sửa hàm
`main` từ Listing 15-14 sẽ không hoạt động, như trong Listing 15-15.

Tên file: src/main.rs

```rust
fn main() {
    let c = CustomSmartPointer {
        data: String::from("some data"),
    };
    println!("CustomSmartPointer created");
    c.drop();
    println!("CustomSmartPointer dropped before the end of main");
}
```

[Listing 15-15](#listing-15-15): Cố gắng gọi thủ công method `drop` từ trait `Drop` để dọn dẹp sớm

Khi cố compile đoạn code này, chúng ta sẽ nhận được lỗi sau:

```console
$ cargo run
   Compiling drop-example v0.1.0 (file:///projects/drop-example)
error[E0040]: explicit use of destructor method
  --> src/main.rs:16:7
   |
16 |     c.drop();
   |       ^^^^ explicit destructor calls not allowed
   |
help: consider using `drop` function
   |
16 -     c.drop();
16 +     drop(c);
   |

For more information about this error, try `rustc --explain E0040`.
error: could not compile `drop-example` (bin "drop-example") due to 1 previous error
```

Thông báo lỗi này nói rằng chúng ta không được phép gọi `drop` một cách tường
minh. Thông báo lỗi dùng thuật ngữ *destructor* (hàm hủy), là thuật ngữ lập
trình chung cho một hàm dọn dẹp một instance. Một *destructor* tương tự như một
*constructor* (hàm khởi tạo), thứ tạo ra một instance. Hàm `drop` trong Rust là
một destructor cụ thể.

Rust không cho phép chúng ta gọi `drop` một cách tường minh, vì Rust vẫn sẽ tự
động gọi `drop` trên giá trị đó ở cuối `main`. Điều này sẽ gây ra lỗi double
free vì Rust sẽ cố dọn dẹp cùng một giá trị hai lần.

Chúng ta không thể vô hiệu hóa việc tự động chèn `drop` khi một giá trị ra khỏi
scope, và chúng ta cũng không thể gọi method `drop` một cách tường minh. Vì vậy,
nếu cần ép một giá trị được dọn dẹp sớm, chúng ta dùng hàm `std::mem::drop`.

Hàm `std::mem::drop` khác với method `drop` trong trait `Drop`. Chúng ta gọi nó
bằng cách truyền vào giá trị mà chúng ta muốn ép drop làm đối số. Hàm này nằm
trong prelude, nên chúng ta có thể sửa `main` trong Listing 15-15 để gọi hàm
`drop`, như trong Listing 15-16.

Tên file: src/main.rs

```rust
fn main() {
    let c = CustomSmartPointer {
        data: String::from("some data"),
    };
    println!("CustomSmartPointer created");
    drop(c);
    println!("CustomSmartPointer dropped before the end of main");
}
```

[Listing 15-16](#listing-15-16): Gọi `std::mem::drop` để drop một giá trị một cách tường minh trước khi nó ra khỏi scope

Chạy đoạn code này sẽ in ra như sau:

```console
$ cargo run
   Compiling drop-example v0.1.0 (file:///projects/drop-example)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.73s
     Running `target/debug/drop-example`
CustomSmartPointer created
Dropping CustomSmartPointer with data `some data`!
CustomSmartPointer dropped before the end of main
```

Dòng chữ `` Dropping CustomSmartPointer with data `some data`! `` được in ra
giữa dòng `CustomSmartPointer created` và dòng `CustomSmartPointer dropped before the end of main`, cho thấy code của method `drop` được gọi để drop
`c` tại thời điểm đó.

Bạn có thể dùng code được chỉ định trong một implementation của trait `Drop`
theo nhiều cách để việc dọn dẹp trở nên tiện lợi và an toàn: Chẳng hạn, bạn có
thể dùng nó để tạo bộ cấp phát bộ nhớ (memory allocator) của riêng mình! Với
trait `Drop` và hệ thống ownership của Rust, bạn không phải nhớ dọn dẹp, vì Rust
làm việc đó một cách tự động.

Bạn cũng không phải lo lắng về các vấn đề phát sinh do vô tình dọn dẹp những
giá trị vẫn đang được dùng: Hệ thống ownership—thứ đảm bảo các reference luôn
hợp lệ—cũng đảm bảo rằng `drop` chỉ được gọi một lần khi giá trị không còn được
dùng nữa.

Giờ chúng ta đã xem xét `Box<T>` và một số đặc điểm của smart pointer, hãy cùng
xem qua một vài smart pointer khác được định nghĩa trong thư viện chuẩn.
