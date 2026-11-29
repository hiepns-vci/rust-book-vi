<!-- source: https://doc.rust-lang.org/stable/book/ch20-01-unsafe-rust.html -->

## Unsafe Rust

Tất cả code mà chúng ta đã thảo luận cho đến giờ đều có các đảm bảo an toàn bộ nhớ (memory safety) của Rust được áp đặt tại compile time. Tuy nhiên, Rust có một ngôn ngữ thứ hai ẩn bên trong nó không áp đặt những đảm bảo an toàn bộ nhớ này: nó được gọi là *unsafe Rust* và hoạt động giống hệt Rust thông thường nhưng cho chúng ta thêm những siêu năng lực.

Unsafe Rust tồn tại vì, về bản chất, phân tích tĩnh (static analysis) mang tính bảo thủ. Khi compiler cố xác định liệu code có duy trì các đảm bảo hay không, thà nó từ chối một số chương trình hợp lệ còn hơn chấp nhận một số chương trình không hợp lệ. Dù code *có thể* ổn, nếu compiler Rust không có đủ thông tin để tự tin, nó sẽ từ chối code đó. Trong những trường hợp này, bạn có thể dùng unsafe code để nói với compiler rằng: “Tin tôi đi, tôi biết mình đang làm gì.” Tuy nhiên, hãy cảnh giác rằng bạn dùng unsafe Rust với rủi ro do chính bạn chịu: nếu bạn dùng unsafe code không đúng cách, các vấn đề có thể xảy ra do mất an toàn bộ nhớ, chẳng hạn như dereference con trỏ null.

Một lý do khác khiến Rust có một “bản ngã” unsafe là phần cứng máy tính bên dưới vốn dĩ không an toàn. Nếu Rust không cho phép bạn thực hiện các thao tác unsafe, bạn sẽ không thể làm được một số tác vụ nhất định. Rust cần cho phép bạn lập trình hệ thống cấp thấp (low-level systems programming), chẳng hạn như tương tác trực tiếp với hệ điều hành hoặc thậm chí viết hệ điều hành của riêng bạn. Làm việc với lập trình hệ thống cấp thấp là một trong những mục tiêu của ngôn ngữ này. Hãy cùng khám phá những gì chúng ta có thể làm với unsafe Rust và cách thực hiện.

### Sử dụng các siêu năng lực unsafe

Để chuyển sang unsafe Rust, hãy dùng từ khóa `unsafe` rồi bắt đầu một block mới chứa unsafe code. Bạn có thể thực hiện năm hành động trong unsafe Rust mà không thể làm trong safe Rust, chúng ta gọi chúng là *các siêu năng lực unsafe* (unsafe superpowers). Những siêu năng lực đó bao gồm khả năng:

1. Dereference một raw pointer.
2. Gọi một hàm hoặc method unsafe.
3. Truy cập hoặc sửa đổi một biến static mutable.
4. Implement một trait unsafe.
5. Truy cập các field của `union`.

Điều quan trọng cần hiểu là `unsafe` không tắt borrow checker hay vô hiệu hóa bất kỳ kiểm tra an toàn nào khác của Rust: nếu bạn dùng một reference trong unsafe code, nó vẫn sẽ được kiểm tra. Từ khóa `unsafe` chỉ cho bạn quyền truy cập năm tính năng này, những tính năng sau đó sẽ không được compiler kiểm tra về an toàn bộ nhớ. Bạn vẫn có một mức độ an toàn nhất định bên trong một block unsafe.

Ngoài ra, `unsafe` không có nghĩa là code bên trong block nhất thiết nguy hiểm hay chắc chắn sẽ có vấn đề về an toàn bộ nhớ: ý định là, với tư cách lập trình viên, bạn sẽ đảm bảo rằng code bên trong một block `unsafe` sẽ truy cập bộ nhớ một cách hợp lệ.

Con người đều có thể sai và lỗi sẽ xảy ra, nhưng bằng cách yêu cầu năm thao tác unsafe này phải nằm trong các block được đánh dấu bằng `unsafe`, bạn sẽ biết rằng mọi lỗi liên quan đến an toàn bộ nhớ hẳn phải nằm trong một block `unsafe`. Hãy giữ các block `unsafe` nhỏ gọn; bạn sẽ thấy biết ơn về sau khi điều tra các bug bộ nhớ.

Để cô lập unsafe code nhiều nhất có thể, tốt nhất là bao bọc code đó bên trong một lớp trừu tượng an toàn (safe abstraction) và cung cấp một API an toàn, điều mà chúng ta sẽ thảo luận ở phần sau của chương khi xem xét các hàm và method unsafe. Một số phần của thư viện chuẩn được implement như các lớp trừu tượng an toàn bên trên unsafe code đã được kiểm định. Bao bọc unsafe code trong một lớp trừu tượng an toàn ngăn việc dùng `unsafe` lan ra mọi nơi mà bạn hoặc người dùng của bạn có thể muốn sử dụng chức năng được implement bằng code `unsafe`, vì dùng một lớp trừu tượng an toàn là an toàn.

Hãy lần lượt xem xét từng siêu năng lực unsafe trong năm siêu năng lực này. Chúng ta cũng sẽ xem một số lớp trừu tượng cung cấp giao diện an toàn cho unsafe code.

### Dereference một raw pointer

Ở Chương 4, trong phần [“Dangling Reference”](ch04-02-references-and-borrowing.md#dangling-references), chúng ta đã đề cập rằng compiler đảm bảo reference luôn hợp lệ. Unsafe Rust có hai type mới gọi là *raw pointer*, tương tự như reference. Giống như reference, raw pointer có thể immutable hoặc mutable và được viết lần lượt là `*const T` và `*mut T`. Dấu hoa thị ở đây không phải toán tử dereference; nó là một phần của tên type. Trong ngữ cảnh của raw pointer, *immutable* có nghĩa là không thể gán giá trị trực tiếp cho con trỏ sau khi đã dereference nó.

Khác với reference và smart pointer, raw pointer:

- Được phép bỏ qua các quy tắc borrowing bằng cách có cả con trỏ immutable lẫn mutable, hoặc nhiều con trỏ mutable, trỏ tới cùng một vị trí
- Không được đảm bảo trỏ tới bộ nhớ hợp lệ
- Được phép là null
- Không implement bất kỳ cơ chế dọn dẹp tự động nào

Bằng cách từ chối để Rust áp đặt những đảm bảo này, bạn có thể đánh đổi sự an toàn được đảm bảo để lấy hiệu năng cao hơn hoặc khả năng giao tiếp với một ngôn ngữ khác hay phần cứng, nơi các đảm bảo của Rust không áp dụng.

Listing 20-1 cho thấy cách tạo một raw pointer immutable và một raw pointer mutable.

```rust
    let mut num = 5;

    let r1 = &raw const num;
    let r2 = &raw mut num;
```

[Listing 20-1](#listing-20-1): Tạo raw pointer bằng các toán tử raw borrow

Lưu ý rằng chúng ta không đưa từ khóa `unsafe` vào code này. Chúng ta có thể tạo raw pointer trong safe code; chỉ là không thể dereference raw pointer bên ngoài một block unsafe, như bạn sẽ thấy ngay sau đây.

Chúng ta đã tạo raw pointer bằng các toán tử raw borrow: `&raw const num` tạo ra một raw pointer immutable `*const i32`, và `&raw mut num` tạo ra một raw pointer mutable `*mut i32`. Vì chúng ta tạo chúng trực tiếp từ một biến cục bộ, chúng ta biết những raw pointer cụ thể này là hợp lệ, nhưng không thể giả định như vậy với bất kỳ raw pointer nào.

Để minh họa điều này, tiếp theo chúng ta sẽ tạo một raw pointer mà tính hợp lệ của nó không thể chắc chắn như vậy, bằng cách dùng từ khóa `as` để ép kiểu (cast) một giá trị thay vì dùng toán tử raw borrow. Listing 20-2 cho thấy cách tạo một raw pointer trỏ tới một vị trí tùy ý trong bộ nhớ. Cố gắng dùng bộ nhớ tùy ý là hành vi không xác định (undefined): có thể có dữ liệu ở địa chỉ đó hoặc có thể không, compiler có thể tối ưu code sao cho không có truy cập bộ nhớ nào, hoặc chương trình có thể kết thúc với lỗi segmentation fault. Thông thường, không có lý do chính đáng nào để viết code như thế này, đặc biệt trong những trường hợp bạn có thể dùng toán tử raw borrow thay thế, nhưng điều đó là có thể.

```rust
    let address = 0x012345usize;
    let r = address as *const i32;
```

[Listing 20-2](#listing-20-2): Tạo một raw pointer tới một địa chỉ bộ nhớ tùy ý

Hãy nhớ rằng chúng ta có thể tạo raw pointer trong safe code, nhưng không thể dereference raw pointer và đọc dữ liệu mà nó trỏ tới. Trong Listing 20-3, chúng ta dùng toán tử dereference `*` trên một raw pointer, việc này cần một block `unsafe`.

```rust
    let mut num = 5;

    let r1 = &raw const num;
    let r2 = &raw mut num;

    unsafe {
        println!("r1 is: {}", *r1);
        println!("r2 is: {}", *r2);
    }
```

[Listing 20-3](#listing-20-3): Dereference raw pointer bên trong một block `unsafe`

Việc tạo một con trỏ không gây hại gì; chỉ khi chúng ta cố truy cập giá trị mà nó trỏ tới thì mới có thể phải xử lý một giá trị không hợp lệ.

Cũng lưu ý rằng trong Listing 20-1 và 20-3, chúng ta đã tạo các raw pointer `*const i32` và `*mut i32` cùng trỏ tới một vị trí bộ nhớ, nơi lưu `num`. Nếu thay vào đó chúng ta cố tạo một reference immutable và một reference mutable tới `num`, code sẽ không biên dịch được vì các quy tắc ownership của Rust không cho phép một reference mutable tồn tại cùng lúc với bất kỳ reference immutable nào. Với raw pointer, chúng ta có thể tạo một con trỏ mutable và một con trỏ immutable tới cùng một vị trí và thay đổi dữ liệu thông qua con trỏ mutable, có khả năng tạo ra data race. Hãy cẩn thận!

Với tất cả những nguy hiểm này, tại sao bạn lại dùng raw pointer? Một trường hợp sử dụng chính là khi giao tiếp với code C, như bạn sẽ thấy trong phần tiếp theo. Một trường hợp khác là khi xây dựng các lớp trừu tượng an toàn mà borrow checker không hiểu được. Chúng ta sẽ giới thiệu các hàm unsafe rồi xem một ví dụ về lớp trừu tượng an toàn sử dụng unsafe code.

### Gọi một hàm hoặc method unsafe

Loại thao tác thứ hai bạn có thể thực hiện trong một block unsafe là gọi các hàm unsafe. Hàm và method unsafe trông giống hệt hàm và method thông thường, nhưng chúng có thêm một từ `unsafe` trước phần còn lại của định nghĩa. Từ khóa `unsafe` trong ngữ cảnh này cho biết hàm có những yêu cầu mà chúng ta cần tuân thủ khi gọi hàm này, vì Rust không thể đảm bảo chúng ta đã đáp ứng các yêu cầu đó. Bằng cách gọi một hàm unsafe bên trong một block `unsafe`, chúng ta đang nói rằng mình đã đọc tài liệu của hàm này và chịu trách nhiệm tuân thủ các “hợp đồng” (contract) của hàm.

Đây là một hàm unsafe tên `dangerous` không làm gì trong thân hàm:

```rust
    unsafe fn dangerous() {}

    unsafe {
        dangerous();
    }
```

Chúng ta phải gọi hàm `dangerous` bên trong một block `unsafe` riêng. Nếu cố gọi `dangerous` mà không có block `unsafe`, chúng ta sẽ gặp lỗi:

```console
$ cargo run
   Compiling unsafe-example v0.1.0 (file:///projects/unsafe-example)
error[E0133]: call to unsafe function `dangerous` is unsafe and requires unsafe block
 --> src/main.rs:4:5
  |
4 |     dangerous();
  |     ^^^^^^^^^^^ call to unsafe function
  |
  = note: consult the function's documentation for information on how to avoid undefined behavior

For more information about this error, try `rustc --explain E0133`.
error: could not compile `unsafe-example` (bin "unsafe-example") due to 1 previous error
```

Với block `unsafe`, chúng ta đang khẳng định với Rust rằng mình đã đọc tài liệu của hàm, hiểu cách dùng nó đúng cách, và đã xác minh rằng chúng ta đang thực hiện đúng hợp đồng của hàm.

Để thực hiện các thao tác unsafe trong thân của một hàm `unsafe`, bạn vẫn cần dùng một block `unsafe`, giống như bên trong một hàm thông thường, và compiler sẽ cảnh báo nếu bạn quên. Điều này giúp chúng ta giữ các block `unsafe` nhỏ nhất có thể, vì các thao tác unsafe có thể không cần thiết trên toàn bộ thân hàm.

#### Tạo một lớp trừu tượng an toàn bên trên unsafe code

Việc một hàm chứa unsafe code không có nghĩa là chúng ta cần đánh dấu toàn bộ hàm là unsafe. Thực tế, bao bọc unsafe code trong một hàm an toàn là một lớp trừu tượng phổ biến. Ví dụ, hãy nghiên cứu hàm `split_at_mut` từ thư viện chuẩn, hàm này cần một ít unsafe code. Chúng ta sẽ khám phá cách có thể implement nó. Method an toàn này được định nghĩa trên các slice mutable: nó nhận một slice và biến nó thành hai bằng cách chia slice tại chỉ số được truyền làm đối số. Listing 20-4 cho thấy cách dùng `split_at_mut`.

```rust
    let mut v = vec![1, 2, 3, 4, 5, 6];

    let r = &mut v[..];

    let (a, b) = r.split_at_mut(3);

    assert_eq!(a, &mut [1, 2, 3]);
    assert_eq!(b, &mut [4, 5, 6]);
```

[Listing 20-4](#listing-20-4): Dùng hàm an toàn `split_at_mut`

Chúng ta không thể implement hàm này chỉ bằng safe Rust. Một nỗ lực có thể trông giống như Listing 20-5, và nó sẽ không biên dịch được. Để đơn giản, chúng ta sẽ implement `split_at_mut` dưới dạng một hàm thay vì method và chỉ cho các slice chứa giá trị `i32` thay vì cho một type generic `T`.

```rust
fn split_at_mut(values: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
    let len = values.len();

    assert!(mid <= len);

    (&mut values[..mid], &mut values[mid..])
}
```

[Listing 20-5](#listing-20-5): Một nỗ lực implement `split_at_mut` chỉ bằng safe Rust

Hàm này trước tiên lấy tổng độ dài của slice. Sau đó, nó assert rằng chỉ số được truyền làm tham số nằm trong slice bằng cách kiểm tra xem nó có nhỏ hơn hoặc bằng độ dài hay không. Phép assert này có nghĩa là nếu chúng ta truyền một chỉ số lớn hơn độ dài để chia slice, hàm sẽ panic trước khi cố dùng chỉ số đó.

Sau đó, chúng ta trả về hai slice mutable trong một tuple: một từ đầu slice gốc đến chỉ số `mid` và một từ `mid` đến cuối slice.

Khi cố biên dịch code trong Listing 20-5, chúng ta sẽ gặp lỗi:

```console
$ cargo run
   Compiling unsafe-example v0.1.0 (file:///projects/unsafe-example)
error[E0499]: cannot borrow `*values` as mutable more than once at a time
 --> src/main.rs:6:31
  |
1 | fn split_at_mut(values: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
  |                         - let's call the lifetime of this reference `'1`
...
6 |     (&mut values[..mid], &mut values[mid..])
  |     --------------------------^^^^^^--------
  |     |     |                   |
  |     |     |                   second mutable borrow occurs here
  |     |     first mutable borrow occurs here
  |     returning this value requires that `*values` is borrowed for `'1`
  |
  = help: use `.split_at_mut(position)` to obtain two mutable non-overlapping sub-slices

For more information about this error, try `rustc --explain E0499`.
error: could not compile `unsafe-example` (bin "unsafe-example") due to 1 previous error
```

Borrow checker của Rust không thể hiểu rằng chúng ta đang borrow các phần khác nhau của slice; nó chỉ biết rằng chúng ta đang borrow từ cùng một slice hai lần. Borrow các phần khác nhau của một slice về cơ bản là ổn vì hai slice không chồng lấn nhau, nhưng Rust không đủ thông minh để biết điều này. Khi chúng ta biết code ổn nhưng Rust thì không, đó là lúc cần dùng đến unsafe code.

Listing 20-6 cho thấy cách dùng một block `unsafe`, một raw pointer, và một số lời gọi hàm unsafe để làm cho implementation của `split_at_mut` hoạt động.

```rust
use std::slice;

fn split_at_mut(values: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
    let len = values.len();
    let ptr = values.as_mut_ptr();

    assert!(mid <= len);

    unsafe {
        (
            slice::from_raw_parts_mut(ptr, mid),
            slice::from_raw_parts_mut(ptr.add(mid), len - mid),
        )
    }
}
```

[Listing 20-6](#listing-20-6): Dùng unsafe code trong implementation của hàm `split_at_mut`

Hãy nhớ lại từ phần [“Slice Type”](ch04-03-slices.md#the-slice-type) ở Chương 4 rằng một slice là một con trỏ tới một số dữ liệu cùng với độ dài của slice. Chúng ta dùng method `len` để lấy độ dài của slice và method `as_mut_ptr` để truy cập raw pointer của slice. Trong trường hợp này, vì chúng ta có một slice mutable chứa các giá trị `i32`, `as_mut_ptr` trả về một raw pointer có type `*mut i32`, được chúng ta lưu vào biến `ptr`.

Chúng ta giữ phép assert rằng chỉ số `mid` nằm trong slice. Sau đó, chúng ta đến phần unsafe code: hàm `slice::from_raw_parts_mut` nhận một raw pointer và một độ dài, rồi tạo ra một slice. Chúng ta dùng hàm này để tạo một slice bắt đầu từ `ptr` và dài `mid` phần tử. Sau đó, chúng ta gọi method `add` trên `ptr` với `mid` làm đối số để lấy một raw pointer bắt đầu tại `mid`, và tạo một slice dùng con trỏ đó với số phần tử còn lại sau `mid` làm độ dài.

Hàm `slice::from_raw_parts_mut` là unsafe vì nó nhận một raw pointer và phải tin rằng con trỏ này hợp lệ. Method `add` trên raw pointer cũng là unsafe vì nó phải tin rằng vị trí sau khi cộng offset cũng là một con trỏ hợp lệ. Do đó, chúng ta phải đặt một block `unsafe` bao quanh các lời gọi `slice::from_raw_parts_mut` và `add` để có thể gọi chúng. Bằng cách nhìn vào code và bằng cách thêm phép assert rằng `mid` phải nhỏ hơn hoặc bằng `len`, chúng ta có thể biết rằng mọi raw pointer được dùng bên trong block `unsafe` sẽ là các con trỏ hợp lệ trỏ tới dữ liệu bên trong slice. Đây là một cách dùng `unsafe` chấp nhận được và phù hợp.

Lưu ý rằng chúng ta không cần đánh dấu hàm `split_at_mut` kết quả là `unsafe`, và chúng ta có thể gọi hàm này từ safe Rust. Chúng ta đã tạo một lớp trừu tượng an toàn cho unsafe code bằng một implementation của hàm sử dụng code `unsafe` theo cách an toàn, vì nó chỉ tạo ra các con trỏ hợp lệ từ dữ liệu mà hàm này có quyền truy cập.

Ngược lại, việc dùng `slice::from_raw_parts_mut` trong Listing 20-7 nhiều khả năng sẽ gây crash khi slice được sử dụng. Code này lấy một vị trí bộ nhớ tùy ý và tạo ra một slice dài 10.000 phần tử.

```rust
    use std::slice;

    let address = 0x01234usize;
    let r = address as *mut i32;

    let values: &[i32] = unsafe { slice::from_raw_parts_mut(r, 10000) };
```

[Listing 20-7](#listing-20-7): Tạo một slice từ một vị trí bộ nhớ tùy ý

Chúng ta không sở hữu bộ nhớ tại vị trí tùy ý này, và không có gì đảm bảo rằng slice mà code này tạo ra chứa các giá trị `i32` hợp lệ. Cố gắng dùng `values` như thể nó là một slice hợp lệ sẽ dẫn đến hành vi không xác định (undefined behavior).

#### Dùng hàm `extern` để gọi code bên ngoài

Đôi khi code Rust của bạn có thể cần tương tác với code được viết bằng một ngôn ngữ khác. Để làm điều này, Rust có từ khóa `extern` giúp tạo và sử dụng một *Foreign Function Interface (FFI)*, là một cách để một ngôn ngữ lập trình định nghĩa các hàm và cho phép một ngôn ngữ lập trình khác (ngoại lai) gọi những hàm đó.

Listing 20-8 minh họa cách thiết lập tích hợp với hàm `abs` từ thư viện chuẩn của C. Các hàm được khai báo bên trong block `extern` nhìn chung là không an toàn khi gọi từ code Rust, nên block `extern` cũng phải được đánh dấu `unsafe`. Lý do là các ngôn ngữ khác không áp đặt các quy tắc và đảm bảo của Rust, và Rust không thể kiểm tra chúng, nên trách nhiệm đảm bảo an toàn thuộc về lập trình viên.

Tên file: src/main.rs

```rust
unsafe extern "C" {
    fn abs(input: i32) -> i32;
}

fn main() {
    unsafe {
        println!("Absolute value of -3 according to C: {}", abs(-3));
    }
}
```

[Listing 20-8](#listing-20-8): Khai báo và gọi một hàm `extern` được định nghĩa trong một ngôn ngữ khác

Bên trong block `unsafe extern "C"`, chúng ta liệt kê tên và chữ ký của các hàm bên ngoài từ một ngôn ngữ khác mà chúng ta muốn gọi. Phần `"C"` xác định *application binary interface (ABI)* nào mà hàm bên ngoài sử dụng: ABI định nghĩa cách gọi hàm ở cấp độ assembly. ABI `"C"` là phổ biến nhất và tuân theo ABI của ngôn ngữ lập trình C. Thông tin về tất cả các ABI mà Rust hỗ trợ có trong [Rust Reference](https://doc.rust-lang.org/stable/reference/items/external-blocks.html#abi).

Mọi phần tử được khai báo bên trong một block `unsafe extern` đều ngầm định là unsafe. Tuy nhiên, một số hàm FFI *thực sự* an toàn khi gọi. Ví dụ, hàm `abs` từ thư viện chuẩn của C không có bất kỳ vấn đề gì về an toàn bộ nhớ, và chúng ta biết nó có thể được gọi với bất kỳ giá trị `i32` nào. Trong những trường hợp như thế này, chúng ta có thể dùng từ khóa `safe` để nói rằng hàm cụ thể này an toàn khi gọi dù nó nằm trong một block `unsafe extern`. Sau khi thực hiện thay đổi đó, việc gọi nó không còn cần block `unsafe` nữa, như trong Listing 20-9.

Tên file: src/main.rs

```rust
unsafe extern "C" {
    safe fn abs(input: i32) -> i32;
}

fn main() {
    println!("Absolute value of -3 according to C: {}", abs(-3));
}
```

[Listing 20-9](#listing-20-9): Đánh dấu rõ ràng một hàm là `safe` bên trong một block `unsafe extern` và gọi nó một cách an toàn

Việc đánh dấu một hàm là `safe` không tự khiến nó trở nên an toàn! Thay vào đó, nó giống như một lời hứa bạn đưa ra với Rust rằng hàm đó an toàn. Đảm bảo lời hứa đó được giữ vẫn là trách nhiệm của bạn!

#### Gọi hàm Rust từ các ngôn ngữ khác

Chúng ta cũng có thể dùng `extern` để tạo một giao diện cho phép các ngôn ngữ khác gọi hàm Rust. Thay vì tạo cả một block `extern`, chúng ta thêm từ khóa `extern` và chỉ định ABI cần dùng ngay trước từ khóa `fn` của hàm liên quan. Chúng ta cũng cần thêm annotation `#[unsafe(no_mangle)]` để bảo compiler Rust không mangle tên của hàm này. *Mangling* là khi compiler đổi tên mà chúng ta đặt cho một hàm thành một tên khác chứa thêm thông tin để các phần khác của quá trình biên dịch sử dụng nhưng khó đọc hơn đối với con người. Compiler của mỗi ngôn ngữ lập trình mangle tên theo cách hơi khác nhau, nên để một hàm Rust có thể được các ngôn ngữ khác gọi tên, chúng ta phải tắt cơ chế name mangling của compiler Rust. Việc này là unsafe vì có thể xảy ra xung đột tên giữa các thư viện khi không có mangling tích hợp sẵn, nên trách nhiệm của chúng ta là đảm bảo tên mình chọn là an toàn để export mà không cần mangling.

Trong ví dụ sau, chúng ta làm cho hàm `call_from_c` có thể được truy cập từ code C, sau khi nó được biên dịch thành một shared library và được link từ C:

```
#[unsafe(no_mangle)]
pub extern "C" fn call_from_c() {
    println!("Just called a Rust function from C!");
}
```

Cách dùng `extern` này chỉ yêu cầu `unsafe` trong attribute, không phải trên block `extern`.

### Truy cập hoặc sửa đổi một biến static mutable

Trong cuốn sách này, chúng ta chưa nói về biến toàn cục (global variable), thứ mà Rust có hỗ trợ nhưng có thể gây rắc rối với các quy tắc ownership của Rust. Nếu hai thread cùng truy cập một biến toàn cục mutable, nó có thể gây ra data race.

Trong Rust, biến toàn cục được gọi là biến *static*. Listing 20-10 cho thấy một ví dụ khai báo và sử dụng một biến static có giá trị là một string slice.

Tên file: src/main.rs

```rust
static HELLO_WORLD: &str = "Hello, world!";

fn main() {
    println!("value is: {HELLO_WORLD}");
}
```

[Listing 20-10](#listing-20-10): Định nghĩa và sử dụng một biến static immutable

Biến static tương tự như hằng số (constant), thứ mà chúng ta đã thảo luận trong phần [“Khai báo hằng số”](ch03-01-variables-and-mutability.md#declaring-constants) ở Chương 3. Theo quy ước, tên của biến static được viết theo kiểu `SCREAMING_SNAKE_CASE`. Biến static chỉ có thể lưu reference với lifetime `'static`, nghĩa là compiler Rust có thể tự xác định lifetime và chúng ta không bắt buộc phải annotate nó một cách rõ ràng. Truy cập một biến static immutable là an toàn.

Một khác biệt tinh tế giữa hằng số và biến static immutable là giá trị trong một biến static có một địa chỉ cố định trong bộ nhớ. Dùng giá trị đó sẽ luôn truy cập cùng một dữ liệu. Ngược lại, hằng số được phép nhân bản dữ liệu của chúng mỗi khi được sử dụng. Một khác biệt khác là biến static có thể mutable. Truy cập và sửa đổi biến static mutable là *unsafe*. Listing 20-11 cho thấy cách khai báo, truy cập, và sửa đổi một biến static mutable tên `COUNTER`.

Tên file: src/main.rs

```rust
static mut COUNTER: u32 = 0;

/// SAFETY: Calling this from more than a single thread at a time is undefined
/// behavior, so you *must* guarantee you only call it from a single thread at
/// a time.
unsafe fn add_to_count(inc: u32) {
    unsafe {
        COUNTER += inc;
    }
}

fn main() {
    unsafe {
        // SAFETY: This is only called from a single thread in `main`.
        add_to_count(3);
        println!("COUNTER: {}", *(&raw const COUNTER));
    }
}
```

[Listing 20-11](#listing-20-11): Đọc từ hoặc ghi vào một biến static mutable là unsafe.

Giống như biến thông thường, chúng ta chỉ định tính mutable bằng từ khóa `mut`. Mọi code đọc hoặc ghi `COUNTER` đều phải nằm trong một block `unsafe`. Code trong Listing 20-11 biên dịch được và in ra `COUNTER: 3` như chúng ta mong đợi vì nó chạy đơn luồng. Việc có nhiều thread truy cập `COUNTER` nhiều khả năng sẽ dẫn đến data race, vì vậy đó là hành vi không xác định. Do đó, chúng ta cần đánh dấu toàn bộ hàm là `unsafe` và ghi tài liệu về giới hạn an toàn để bất kỳ ai gọi hàm đều biết những gì họ được và không được phép làm một cách an toàn.

Bất cứ khi nào chúng ta viết một hàm unsafe, cách viết idiomatic là viết một comment bắt đầu bằng `SAFETY` và giải thích người gọi cần làm gì để gọi hàm một cách an toàn. Tương tự, bất cứ khi nào thực hiện một thao tác unsafe, cách viết idiomatic là viết một comment bắt đầu bằng `SAFETY` để giải thích các quy tắc an toàn được duy trì như thế nào.

Ngoài ra, compiler mặc định sẽ từ chối mọi nỗ lực tạo reference tới một biến static mutable thông qua một lint của compiler. Bạn phải hoặc là chủ động từ bỏ sự bảo vệ của lint đó bằng cách thêm annotation `#[allow(static_mut_refs)]`, hoặc là truy cập biến static mutable thông qua một raw pointer được tạo bằng một trong các toán tử raw borrow. Điều đó bao gồm cả những trường hợp reference được tạo ra một cách ngầm định, như khi nó được dùng trong `println!` ở listing code này. Việc yêu cầu reference tới biến static mutable phải được tạo thông qua raw pointer giúp các yêu cầu an toàn khi sử dụng chúng trở nên rõ ràng hơn.

Với dữ liệu mutable có thể truy cập toàn cục, rất khó đảm bảo rằng không có data race, đó là lý do Rust coi biến static mutable là unsafe. Khi có thể, nên ưu tiên dùng các kỹ thuật concurrency và smart pointer thread-safe mà chúng ta đã thảo luận ở Chương 16 để compiler kiểm tra rằng việc truy cập dữ liệu từ các thread khác nhau được thực hiện một cách an toàn.

### Implement một trait unsafe

Chúng ta có thể dùng `unsafe` để implement một trait unsafe. Một trait là unsafe khi ít nhất một trong các method của nó có một bất biến (invariant) nào đó mà compiler không thể xác minh. Chúng ta khai báo một trait là `unsafe` bằng cách thêm từ khóa `unsafe` trước `trait` và đánh dấu implementation của trait cũng là `unsafe`, như trong Listing 20-12.

```rust
unsafe trait Foo {
    // methods go here
}

unsafe impl Foo for i32 {
    // method implementations go here
}
```

[Listing 20-12](#listing-20-12): Định nghĩa và implement một trait unsafe

Bằng cách dùng `unsafe impl`, chúng ta đang hứa rằng sẽ duy trì những bất biến mà compiler không thể xác minh.

Ví dụ, hãy nhớ lại các marker trait `Send` và `Sync` mà chúng ta đã thảo luận trong phần [“Concurrency có thể mở rộng với `Send` và `Sync`”](ch16-04-extensible-concurrency-sync-and-send.md) ở Chương 16: compiler tự động implement các trait này nếu các type của chúng ta được cấu thành hoàn toàn từ các type khác có implement `Send` và `Sync`. Nếu chúng ta implement một type chứa một type không implement `Send` hoặc `Sync`, chẳng hạn như raw pointer, và chúng ta muốn đánh dấu type đó là `Send` hoặc `Sync`, chúng ta phải dùng `unsafe`. Rust không thể xác minh rằng type của chúng ta duy trì các đảm bảo rằng nó có thể được gửi an toàn qua các thread hoặc được truy cập từ nhiều thread; do đó, chúng ta cần tự thực hiện những kiểm tra đó và biểu thị điều này bằng `unsafe`.

### Truy cập các field của một union

Hành động cuối cùng chỉ hoạt động với `unsafe` là truy cập các field của một union. Một *union* tương tự như một `struct`, nhưng tại một thời điểm, chỉ có một field được khai báo được dùng trong một instance cụ thể. Union chủ yếu được dùng để giao tiếp với union trong code C. Truy cập field của union là unsafe vì Rust không thể đảm bảo type của dữ liệu hiện đang được lưu trong instance của union. Bạn có thể tìm hiểu thêm về union trong [Rust Reference](https://doc.rust-lang.org/stable/reference/items/unions.html).

### Dùng Miri để kiểm tra unsafe code

Khi viết unsafe code, có thể bạn sẽ muốn kiểm tra rằng những gì mình viết thực sự an toàn và đúng đắn. Một trong những cách tốt nhất để làm điều đó là dùng Miri, một công cụ chính thức của Rust để phát hiện hành vi không xác định. Trong khi borrow checker là một công cụ *tĩnh* hoạt động tại compile time, Miri là một công cụ *động* hoạt động tại runtime. Nó kiểm tra code của bạn bằng cách chạy chương trình, hoặc bộ test của chương trình, và phát hiện khi bạn vi phạm các quy tắc mà nó hiểu về cách Rust nên hoạt động.

Dùng Miri yêu cầu một bản build nightly của Rust (mà chúng ta nói thêm trong [Phụ lục G: Rust được tạo ra như thế nào và “Nightly Rust”](appendix-07-nightly-rust.md)). Bạn có thể cài cả một phiên bản nightly của Rust lẫn công cụ Miri bằng cách gõ `rustup +nightly component add miri`. Việc này không thay đổi phiên bản Rust mà dự án của bạn sử dụng; nó chỉ thêm công cụ vào hệ thống để bạn có thể dùng khi muốn. Bạn có thể chạy Miri trên một dự án bằng cách gõ `cargo +nightly miri run` hoặc `cargo +nightly miri test`.

Để thấy ví dụ về việc điều này hữu ích đến mức nào, hãy xem điều gì xảy ra khi chúng ta chạy nó trên Listing 20-7.

```console
$ cargo +nightly miri run
   Compiling unsafe-example v0.1.0 (file:///projects/unsafe-example)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.17s
     Running `file:///home/.rustup/toolchains/nightly/bin/cargo-miri runner target/miri/debug/unsafe-example`
warning: integer-to-pointer cast
 --> src/main.rs:5:13
  |
5 |     let r = address as *mut i32;
  |             ^^^^^^^^^^^^^^^^^^^ integer-to-pointer cast
  |
  = help: this program is using integer-to-pointer casts or (equivalently) `ptr::with_exposed_provenance`, which means that Miri might miss pointer bugs in this program
  = help: see https://doc.rust-lang.org/nightly/std/ptr/fn.with_exposed_provenance.html for more details on that operation
  = help: to ensure that Miri does not miss bugs in your program, use Strict Provenance APIs (https://doc.rust-lang.org/nightly/std/ptr/index.html#strict-provenance, https://crates.io/crates/sptr) instead
  = help: you can then set `MIRIFLAGS=-Zmiri-strict-provenance` to ensure you are not relying on `with_exposed_provenance` semantics
  = help: alternatively, `MIRIFLAGS=-Zmiri-permissive-provenance` disables this warning

error: Undefined Behavior: constructing invalid value of type &mut [i32]: encountered a dangling reference (0x1234[noalloc] has no provenance)
 --> src/main.rs:7:35
  |
7 |     let values: &[i32] = unsafe { slice::from_raw_parts_mut(r, 10000) };
  |                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ Undefined Behavior occurred here
  |
  = help: this indicates a bug in the program: it performed an invalid operation, and caused Undefined Behavior
  = help: see https://doc.rust-lang.org/nightly/reference/behavior-considered-undefined.html for further information

note: some details are omitted, run with `MIRIFLAGS=-Zmiri-backtrace=full` for a verbose backtrace

error: aborting due to 1 previous error; 1 warning emitted
```

Miri cảnh báo chính xác rằng chúng ta đang ép kiểu một số nguyên thành con trỏ, điều có thể là một vấn đề, nhưng Miri không thể xác định liệu có vấn đề hay không vì nó không biết con trỏ có nguồn gốc từ đâu. Sau đó, Miri trả về một lỗi tại chỗ Listing 20-7 có hành vi không xác định vì chúng ta có một dangling pointer. Nhờ Miri, giờ chúng ta biết có rủi ro xảy ra hành vi không xác định, và có thể suy nghĩ cách làm cho code an toàn. Trong một số trường hợp, Miri thậm chí có thể đưa ra gợi ý về cách sửa lỗi.

Miri không bắt được mọi thứ bạn có thể làm sai khi viết unsafe code. Miri là một công cụ phân tích động, nên nó chỉ bắt được vấn đề với code thực sự được chạy. Điều đó có nghĩa là bạn sẽ cần dùng nó kết hợp với các kỹ thuật test tốt để tăng sự tự tin về unsafe code mà bạn đã viết. Miri cũng không bao phủ mọi cách mà code của bạn có thể bị unsound (không đúng đắn).

Nói cách khác: nếu Miri *có* bắt được một vấn đề, bạn biết là có bug, nhưng việc Miri *không* bắt được bug không có nghĩa là không có vấn đề. Dù vậy, nó có thể bắt được rất nhiều thứ. Hãy thử chạy nó trên các ví dụ unsafe code khác trong chương này và xem nó nói gì!

Bạn có thể tìm hiểu thêm về Miri tại [kho GitHub của nó](https://github.com/rust-lang/miri).

### Sử dụng unsafe code đúng cách

Dùng `unsafe` để sử dụng một trong năm siêu năng lực vừa thảo luận không phải là sai hay thậm chí bị xem thường, nhưng viết code `unsafe` cho đúng thì khó hơn vì compiler không thể giúp duy trì an toàn bộ nhớ. Khi có lý do để dùng code `unsafe`, bạn có thể làm vậy, và việc có annotation `unsafe` rõ ràng giúp dễ dàng truy tìm nguồn gốc vấn đề khi chúng xảy ra. Bất cứ khi nào viết unsafe code, bạn có thể dùng Miri để giúp tự tin hơn rằng code mình viết tuân thủ các quy tắc của Rust.

Để khám phá sâu hơn nhiều về cách làm việc hiệu quả với unsafe Rust, hãy đọc hướng dẫn chính thức của Rust về `unsafe`, [The Rustonomicon](https://doc.rust-lang.org/nomicon/).
