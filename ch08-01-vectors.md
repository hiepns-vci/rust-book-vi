<!-- source: https://doc.rust-lang.org/stable/book/ch08-01-vectors.html -->

## Lưu danh sách giá trị bằng vector

Type collection đầu tiên mà chúng ta sẽ xem xét là `Vec<T>`, còn được gọi là vector. Vector cho phép bạn lưu nhiều hơn một giá trị trong một cấu trúc dữ liệu duy nhất, đặt tất cả các giá trị cạnh nhau trong bộ nhớ. Vector chỉ có thể lưu các giá trị có cùng type. Chúng hữu ích khi bạn có một danh sách các phần tử, chẳng hạn như các dòng văn bản trong một file hoặc giá của các món hàng trong giỏ mua sắm.

### Tạo một vector mới

Để tạo một vector mới, rỗng, chúng ta gọi hàm `Vec::new`, như trong Listing 8-1.

```rust
    let v: Vec<i32> = Vec::new();
```

[Listing 8-1](#listing-8-1): Tạo một vector mới, rỗng để chứa các giá trị có type `i32`

Lưu ý rằng chúng ta đã thêm một type annotation (chú thích kiểu) ở đây. Vì chúng ta không chèn giá trị nào vào vector này, Rust không biết chúng ta định lưu loại phần tử nào. Đây là một điểm quan trọng. Vector được triển khai bằng generic; chúng ta sẽ tìm hiểu cách dùng generic với các type của riêng bạn trong Chương 10. Còn bây giờ, hãy biết rằng type `Vec<T>` do thư viện chuẩn cung cấp có thể chứa bất kỳ type nào. Khi tạo một vector để chứa một type cụ thể, chúng ta có thể chỉ định type đó bên trong cặp dấu ngoặc góc (`<>`). Trong Listing 8-1, chúng ta đã cho Rust biết rằng `Vec<T>` trong `v` sẽ chứa các phần tử có type `i32`.

Thường thì bạn sẽ tạo một `Vec<T>` với các giá trị ban đầu, và Rust sẽ suy luận ra type của giá trị mà bạn muốn lưu, nên bạn hiếm khi cần viết type annotation này. Rust cung cấp sẵn macro `vec!` rất tiện lợi, macro này sẽ tạo một vector mới chứa các giá trị mà bạn đưa cho nó. Listing 8-2 tạo một `Vec<i32>` mới chứa các giá trị `1`, `2` và `3`. Type số nguyên là `i32` vì đó là type số nguyên mặc định, như chúng ta đã bàn trong phần [“Các kiểu dữ liệu”](ch03-02-data-types.md#data-types) của Chương 3.

```rust
    let v = vec![1, 2, 3];
```

[Listing 8-2](#listing-8-2): Tạo một vector mới chứa các giá trị

Vì chúng ta đã đưa vào các giá trị `i32` ban đầu, Rust có thể suy luận rằng type của `v` là `Vec<i32>`, và type annotation là không cần thiết. Tiếp theo, chúng ta sẽ xem cách sửa đổi một vector.

### Cập nhật một vector

Để tạo một vector rồi thêm phần tử vào nó, chúng ta có thể dùng method `push`, như trong Listing 8-3.

```rust
    let mut v = Vec::new();

    v.push(5);
    v.push(6);
    v.push(7);
    v.push(8);
```

[Listing 8-3](#listing-8-3): Dùng method `push` để thêm giá trị vào một vector

Như với mọi biến khác, nếu muốn có thể thay đổi giá trị của nó, chúng ta cần làm cho nó mutable bằng từ khóa `mut`, như đã bàn trong Chương 3. Các số mà chúng ta đặt vào đều có type `i32`, và Rust suy luận ra điều này từ dữ liệu, nên chúng ta không cần chú thích `Vec<i32>`.

### Đọc các phần tử của vector

Có hai cách để tham chiếu đến một giá trị được lưu trong vector: qua indexing (chỉ số) hoặc bằng method `get`. Trong các ví dụ sau, chúng tôi đã chú thích type của các giá trị được trả về từ các hàm này để rõ ràng hơn.

Listing 8-4 cho thấy cả hai cách truy cập một giá trị trong vector, bằng cú pháp indexing và bằng method `get`.

```rust
    let v = vec![1, 2, 3, 4, 5];

    let third: &i32 = &v[2];
    println!("The third element is {third}");

    let third: Option<&i32> = v.get(2);
    match third {
        Some(third) => println!("The third element is {third}"),
        None => println!("There is no third element."),
    }
```

[Listing 8-4](#listing-8-4): Dùng cú pháp indexing và dùng method `get` để truy cập một phần tử trong vector

Hãy lưu ý một vài chi tiết ở đây. Chúng ta dùng giá trị chỉ số `2` để lấy phần tử thứ ba vì vector được đánh chỉ số bằng số, bắt đầu từ không. Dùng `&` và `[]` cho chúng ta một reference đến phần tử tại giá trị chỉ số đó. Khi dùng method `get` với chỉ số được truyền vào làm đối số, chúng ta nhận được một `Option<&T>` mà chúng ta có thể dùng với `match`.

Rust cung cấp hai cách tham chiếu đến một phần tử này để bạn có thể chọn cách chương trình hoạt động khi bạn cố dùng một giá trị chỉ số nằm ngoài phạm vi các phần tử đang có. Ví dụ, hãy xem điều gì xảy ra khi chúng ta có một vector năm phần tử và cố truy cập phần tử tại chỉ số 100 bằng mỗi kỹ thuật, như trong Listing 8-5.

```rust
    let v = vec![1, 2, 3, 4, 5];

    let does_not_exist = &v[100];
    let does_not_exist = v.get(100);
```

[Listing 8-5](#listing-8-5): Cố truy cập phần tử tại chỉ số 100 trong một vector chứa năm phần tử

Khi chạy code này, cách thứ nhất dùng `[]` sẽ khiến chương trình panic vì nó tham chiếu đến một phần tử không tồn tại. Cách này phù hợp nhất khi bạn muốn chương trình bị crash nếu có lần thử truy cập một phần tử vượt quá cuối vector.

Khi method `get` được truyền vào một chỉ số nằm ngoài vector, nó trả về `None` mà không panic. Bạn sẽ dùng cách này nếu việc truy cập một phần tử vượt quá phạm vi của vector có thể thỉnh thoảng xảy ra trong các tình huống bình thường. Khi đó, code của bạn sẽ có logic để xử lý trường hợp nhận được `Some(&element)` hoặc `None`, như đã bàn trong Chương 6. Ví dụ, chỉ số có thể đến từ việc một người nhập vào một con số. Nếu họ vô tình nhập một số quá lớn và chương trình nhận được giá trị `None`, bạn có thể cho người dùng biết vector hiện tại có bao nhiêu phần tử và cho họ thêm một cơ hội để nhập một giá trị hợp lệ. Như vậy sẽ thân thiện với người dùng hơn là làm chương trình crash chỉ vì một lỗi gõ phím!

Khi chương trình có một reference hợp lệ, borrow checker sẽ áp dụng các quy tắc ownership và borrowing (đã đề cập trong Chương 4) để đảm bảo rằng reference này và mọi reference khác đến nội dung của vector vẫn hợp lệ. Hãy nhớ lại quy tắc nói rằng bạn không thể có mutable reference và immutable reference trong cùng một scope. Quy tắc đó được áp dụng trong Listing 8-6, nơi chúng ta giữ một immutable reference đến phần tử đầu tiên của vector và cố thêm một phần tử vào cuối. Chương trình này sẽ không hoạt động nếu chúng ta còn cố tham chiếu đến phần tử đó ở phía sau trong hàm.

```rust
    let mut v = vec![1, 2, 3, 4, 5];

    let first = &v[0];

    v.push(6);

    println!("The first element is: {first}");
```

[Listing 8-6](#listing-8-6): Cố thêm một phần tử vào vector trong khi đang giữ một reference đến một phần tử

Biên dịch code này sẽ dẫn đến lỗi sau:

```console
$ cargo run
   Compiling collections v0.1.0 (file:///projects/collections)
error[E0502]: cannot borrow `v` as mutable because it is also borrowed as immutable
 --> src/main.rs:6:5
  |
4 |     let first = &v[0];
  |                  - immutable borrow occurs here
5 |
6 |     v.push(6);
  |     ^^^^^^^^^ mutable borrow occurs here
7 |
8 |     println!("The first element is: {first}");
  |                                      ----- immutable borrow later used here

For more information about this error, try `rustc --explain E0502`.
error: could not compile `collections` (bin "collections") due to 1 previous error
```

Code trong Listing 8-6 trông có vẻ như lẽ ra phải hoạt động: Tại sao một reference đến phần tử đầu tiên lại phải quan tâm đến những thay đổi ở cuối vector? Lỗi này xuất phát từ cách vector hoạt động: Vì vector đặt các giá trị cạnh nhau trong bộ nhớ, việc thêm một phần tử mới vào cuối vector có thể đòi hỏi cấp phát vùng nhớ mới và sao chép các phần tử cũ sang vùng mới, nếu không còn đủ chỗ để đặt tất cả các phần tử cạnh nhau tại nơi vector đang được lưu. Trong trường hợp đó, reference đến phần tử đầu tiên sẽ trỏ đến vùng nhớ đã bị giải phóng. Các quy tắc borrowing ngăn chương trình rơi vào tình huống đó.

Lưu ý: Để biết thêm về chi tiết triển khai của type `Vec<T>`, hãy xem [“The Rustonomicon”](https://doc.rust-lang.org/stable/nomicon/vec/vec.html).

### Duyệt qua các giá trị trong vector

Để lần lượt truy cập từng phần tử trong một vector, chúng ta sẽ duyệt (iterate) qua tất cả các phần tử thay vì dùng chỉ số để truy cập từng phần tử một. Listing 8-7 cho thấy cách dùng vòng lặp `for` để lấy immutable reference đến từng phần tử trong một vector các giá trị `i32` và in chúng ra.

```rust
    let v = vec![100, 32, 57];
    for i in &v {
        println!("{i}");
    }
```

[Listing 8-7](#listing-8-7): In ra từng phần tử trong vector bằng cách duyệt qua các phần tử với vòng lặp `for`

Chúng ta cũng có thể duyệt qua các mutable reference đến từng phần tử trong một vector mutable để thay đổi tất cả các phần tử. Vòng lặp `for` trong Listing 8-8 sẽ cộng thêm `50` vào mỗi phần tử.

```rust
    let mut v = vec![100, 32, 57];
    for i in &mut v {
        *i += 50;
    }
```

[Listing 8-8](#listing-8-8): Duyệt qua các mutable reference đến các phần tử trong vector

Để thay đổi giá trị mà mutable reference trỏ tới, chúng ta phải dùng toán tử dereference `*` để đi tới giá trị trong `i` trước khi có thể dùng toán tử `+=`. Chúng ta sẽ nói thêm về toán tử dereference trong phần [“Đi theo reference đến giá trị”](ch15-02-deref.md#following-the-pointer-to-the-value-with-the-dereference-operator) của Chương 15.

Việc duyệt qua một vector, dù là immutable hay mutable, đều an toàn nhờ các quy tắc của borrow checker. Nếu chúng ta cố chèn hoặc xoá phần tử trong thân vòng lặp `for` ở Listing 8-7 và Listing 8-8, chúng ta sẽ nhận được lỗi compiler tương tự như lỗi đã gặp với code trong Listing 8-6. Reference đến vector mà vòng lặp `for` đang giữ ngăn việc sửa đổi đồng thời toàn bộ vector.

### Dùng enum để lưu nhiều type

Vector chỉ có thể lưu các giá trị có cùng type. Điều này có thể bất tiện; chắc chắn có những trường hợp cần lưu một danh sách các phần tử có type khác nhau. May mắn thay, các variant của một enum được định nghĩa dưới cùng một type enum, nên khi cần một type để biểu diễn các phần tử thuộc nhiều type khác nhau, chúng ta có thể định nghĩa và dùng một enum!

Ví dụ, giả sử chúng ta muốn lấy giá trị từ một hàng trong bảng tính, trong đó một số cột của hàng chứa số nguyên, một số chứa số thực dấu phẩy động, và một số chứa chuỗi. Chúng ta có thể định nghĩa một enum có các variant chứa các type giá trị khác nhau, và tất cả các variant của enum sẽ được coi là cùng một type: type của enum. Sau đó, chúng ta có thể tạo một vector để chứa enum đó và như vậy, rốt cuộc, chứa được các type khác nhau. Chúng tôi đã minh họa điều này trong Listing 8-9.

```rust
    enum SpreadsheetCell {
        Int(i32),
        Float(f64),
        Text(String),
    }

    let row = vec![
        SpreadsheetCell::Int(3),
        SpreadsheetCell::Text(String::from("blue")),
        SpreadsheetCell::Float(10.12),
    ];
```

[Listing 8-9](#listing-8-9): Định nghĩa một enum để lưu các giá trị thuộc type khác nhau trong một vector

Rust cần biết những type nào sẽ có trong vector tại compile time để biết chính xác cần bao nhiêu bộ nhớ trên heap để lưu mỗi phần tử. Chúng ta cũng phải chỉ rõ những type nào được phép có trong vector này. Nếu Rust cho phép một vector chứa bất kỳ type nào, sẽ có khả năng một hoặc nhiều type gây ra lỗi với các thao tác được thực hiện trên các phần tử của vector. Dùng enum kết hợp với biểu thức `match` có nghĩa là Rust sẽ đảm bảo tại compile time rằng mọi trường hợp có thể xảy ra đều được xử lý, như đã bàn trong Chương 6.

Nếu bạn không biết đầy đủ tập hợp các type mà chương trình sẽ nhận được tại runtime để lưu vào vector, kỹ thuật enum sẽ không dùng được. Thay vào đó, bạn có thể dùng trait object, thứ mà chúng ta sẽ tìm hiểu trong Chương 18.

Giờ đây khi chúng ta đã bàn về một số cách phổ biến nhất để dùng vector, hãy nhớ xem qua [tài liệu API](https://doc.rust-lang.org/stable/std/vec/struct.Vec.html) để biết tất cả các method hữu ích được thư viện chuẩn định nghĩa trên `Vec<T>`. Ví dụ, ngoài `push`, method `pop` sẽ xoá và trả về phần tử cuối cùng.

### Drop một vector sẽ drop các phần tử của nó

Giống như mọi `struct` khác, một vector được giải phóng khi nó ra khỏi scope, như được chú thích trong Listing 8-10.

```rust
    {
        let v = vec![1, 2, 3, 4];

        // do stuff with v
    } // <- v goes out of scope and is freed here
```

[Listing 8-10](#listing-8-10): Cho thấy vị trí mà vector và các phần tử của nó bị drop

Khi vector bị drop, toàn bộ nội dung của nó cũng bị drop, nghĩa là các số nguyên mà nó chứa sẽ được dọn dẹp. Borrow checker đảm bảo rằng mọi reference đến nội dung của vector chỉ được dùng khi bản thân vector còn hợp lệ.

Hãy chuyển sang type collection tiếp theo: `String`!
