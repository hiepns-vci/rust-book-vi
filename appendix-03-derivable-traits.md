<!-- source: https://doc.rust-lang.org/stable/book/appendix-03-derivable-traits.html -->

## Phụ lục C: Các trait có thể derive

Ở nhiều chỗ trong sách, chúng ta đã bàn về attribute `derive`, thứ bạn có thể áp dụng lên định nghĩa của một struct hoặc enum. Attribute `derive` sinh ra code triển khai một trait với implementation mặc định của riêng nó trên type mà bạn đã chú thích bằng cú pháp `derive`.

Trong phụ lục này, chúng tôi cung cấp tài liệu tham khảo về tất cả các trait trong thư viện chuẩn mà bạn có thể dùng với `derive`. Mỗi phần trình bày:

- Những toán tử và method nào sẽ khả dụng khi derive trait này
- Implementation của trait do `derive` cung cấp làm gì
- Việc triển khai trait này nói lên điều gì về type
- Các điều kiện mà bạn được phép hoặc không được phép triển khai trait
- Ví dụ về các thao tác đòi hỏi trait đó

Nếu bạn muốn hành vi khác với hành vi do attribute `derive` cung cấp, hãy tham khảo [tài liệu thư viện chuẩn](https://doc.rust-lang.org/stable/std/index.html) của từng trait để biết chi tiết cách triển khai chúng thủ công.

Các trait liệt kê ở đây là những trait duy nhất được định nghĩa bởi thư viện chuẩn có thể được triển khai trên type của bạn bằng `derive`. Các trait khác được định nghĩa trong thư viện chuẩn không có hành vi mặc định hợp lý, nên việc triển khai chúng theo cách hợp lý với mục tiêu bạn đang hướng tới là tùy bạn.

Một ví dụ về trait không thể derive là `Display`, trait xử lý việc định dạng cho người dùng cuối. Bạn nên luôn cân nhắc cách phù hợp để hiển thị một type cho người dùng cuối. Người dùng cuối nên được phép thấy những phần nào của type? Họ sẽ thấy những phần nào là liên quan? Định dạng dữ liệu nào sẽ phù hợp nhất với họ? Compiler của Rust không có được sự hiểu biết này, nên nó không thể cung cấp hành vi mặc định phù hợp cho bạn.

Danh sách các trait có thể derive trong phụ lục này không đầy đủ: các thư viện có thể triển khai `derive` cho trait của riêng chúng, khiến danh sách các trait bạn có thể dùng với `derive` thực sự là mở. Việc triển khai `derive` liên quan đến việc dùng một procedural macro, được trình bày trong phần [“Macro `derive` tùy chỉnh”](ch20-05-macros.md#custom-derive-macros) ở Chương 20.

### `Debug` cho output dành cho lập trình viên

Trait `Debug` cho phép định dạng debug trong format string, được bạn chỉ định bằng cách thêm `:?` bên trong placeholder `{}`.

Trait `Debug` cho phép bạn in các instance của một type cho mục đích debug, nhờ đó bạn và các lập trình viên khác dùng type của bạn có thể kiểm tra một instance tại một thời điểm cụ thể trong quá trình thực thi chương trình.

Ví dụ, trait `Debug` là bắt buộc khi dùng macro `assert_eq!`. Macro này in ra giá trị của các instance được truyền làm đối số nếu assertion so sánh bằng thất bại, để lập trình viên có thể thấy tại sao hai instance không bằng nhau.

### `PartialEq` và `Eq` cho so sánh bằng

Trait `PartialEq` cho phép bạn so sánh các instance của một type để kiểm tra sự bằng nhau và cho phép dùng các toán tử `==` và `!=`.

Derive `PartialEq` sẽ triển khai method `eq`. Khi `PartialEq` được derive trên struct, hai instance chỉ bằng nhau nếu *tất cả* các field bằng nhau, và các instance không bằng nhau nếu có *bất kỳ* field nào không bằng nhau. Khi được derive trên enum, mỗi variant bằng chính nó và không bằng các variant khác.

Ví dụ, trait `PartialEq` là bắt buộc khi dùng macro `assert_eq!`, macro cần có khả năng so sánh hai instance của một type để kiểm tra sự bằng nhau.

Trait `Eq` không có method nào. Mục đích của nó là báo hiệu rằng với mọi giá trị của type được chú thích, giá trị đó bằng chính nó. Trait `Eq` chỉ có thể áp dụng cho các type cũng triển khai `PartialEq`, mặc dù không phải mọi type triển khai `PartialEq` đều có thể triển khai `Eq`. Một ví dụ về điều này là các kiểu số thực dấu phẩy động (floating-point): implementation của số thực dấu phẩy động quy định rằng hai instance của giá trị không-phải-số (`NaN`) không bằng nhau.

Một ví dụ về trường hợp cần `Eq` là cho key trong `HashMap<K, V>`, để `HashMap<K, V>` có thể biết hai key có giống nhau hay không.

### `PartialOrd` và `Ord` cho so sánh thứ tự

Trait `PartialOrd` cho phép bạn so sánh các instance của một type cho mục đích sắp xếp. Một type triển khai `PartialOrd` có thể được dùng với các toán tử `<`, `>`, `<=` và `>=`. Bạn chỉ có thể áp dụng trait `PartialOrd` cho các type cũng triển khai `PartialEq`.

Derive `PartialOrd` sẽ triển khai method `partial_cmp`, method trả về một `Option<Ordering>` có giá trị `None` khi các giá trị được đưa vào không tạo ra được thứ tự. Một ví dụ về giá trị không tạo ra được thứ tự, mặc dù hầu hết các giá trị của type đó có thể so sánh được, là giá trị dấu phẩy động `NaN`. Gọi `partial_cmp` với bất kỳ số dấu phẩy động nào và giá trị dấu phẩy động `NaN` sẽ trả về `None`.

Khi được derive trên struct, `PartialOrd` so sánh hai instance bằng cách so sánh giá trị ở từng field theo thứ tự các field xuất hiện trong định nghĩa struct. Khi được derive trên enum, các variant của enum được khai báo sớm hơn trong định nghĩa enum được coi là nhỏ hơn các variant được liệt kê sau.

Ví dụ, trait `PartialOrd` là bắt buộc với method `gen_range` từ crate `rand`, method sinh ra một giá trị ngẫu nhiên trong khoảng được chỉ định bởi một biểu thức range.

Trait `Ord` cho phép bạn biết rằng với hai giá trị bất kỳ của type được chú thích, luôn tồn tại một thứ tự hợp lệ. Trait `Ord` triển khai method `cmp`, method trả về một `Ordering` thay vì một `Option<Ordering>` vì luôn có thể có một thứ tự hợp lệ. Bạn chỉ có thể áp dụng trait `Ord` cho các type cũng triển khai `PartialOrd` và `Eq` (và `Eq` đòi hỏi `PartialEq`). Khi được derive trên struct và enum, `cmp` hoạt động giống như cách implementation được derive của `partial_cmp` hoạt động với `PartialOrd`.

Một ví dụ về trường hợp cần `Ord` là khi lưu giá trị trong một `BTreeSet<T>`, một cấu trúc dữ liệu lưu dữ liệu dựa trên thứ tự sắp xếp của các giá trị.

### `Clone` và `Copy` để nhân bản giá trị

Trait `Clone` cho phép bạn tạo tường minh một bản sao sâu (deep copy) của một giá trị, và quá trình nhân bản có thể liên quan đến việc chạy code tùy ý và sao chép dữ liệu trên heap. Xem phần [“Biến và dữ liệu tương tác với Clone”](ch04-01-what-is-ownership.md#variables-and-data-interacting-with-clone) ở Chương 4 để biết thêm thông tin về `Clone`.

Derive `Clone` sẽ triển khai method `clone`, method này khi được triển khai cho toàn bộ type sẽ gọi `clone` trên từng phần của type. Điều này có nghĩa là tất cả các field hoặc giá trị trong type cũng phải triển khai `Clone` thì mới derive được `Clone`.

Một ví dụ về trường hợp cần `Clone` là khi gọi method `to_vec` trên một slice. Slice không sở hữu các instance của type mà nó chứa, nhưng vector trả về từ `to_vec` sẽ cần sở hữu các instance của nó, nên `to_vec` gọi `clone` trên từng phần tử. Do đó, type được lưu trong slice phải triển khai `Clone`.

Trait `Copy` cho phép bạn nhân bản một giá trị chỉ bằng cách sao chép các bit lưu trên stack; không cần code tùy ý nào. Xem phần [“Dữ liệu chỉ nằm trên stack: Copy”](ch04-01-what-is-ownership.md#stack-only-data-copy) ở Chương 4 để biết thêm thông tin về `Copy`.

Trait `Copy` không định nghĩa method nào, nhằm ngăn lập trình viên overload các method đó và vi phạm giả định rằng không có code tùy ý nào đang được chạy. Nhờ vậy, mọi lập trình viên đều có thể giả định rằng việc sao chép một giá trị sẽ rất nhanh.

Bạn có thể derive `Copy` trên bất kỳ type nào mà tất cả các phần của nó đều triển khai `Copy`. Một type triển khai `Copy` cũng phải triển khai `Clone`, vì một type triển khai `Copy` có một implementation tầm thường của `Clone` thực hiện cùng nhiệm vụ như `Copy`.

Trait `Copy` hiếm khi là bắt buộc; các type triển khai `Copy` có sẵn những tối ưu hóa, nghĩa là bạn không phải gọi `clone`, giúp code ngắn gọn hơn.

Mọi điều có thể làm với `Copy` bạn cũng có thể đạt được với `Clone`, nhưng code có thể chậm hơn hoặc phải dùng `clone` ở một số chỗ.

### `Hash` để ánh xạ một giá trị sang một giá trị có kích thước cố định

Trait `Hash` cho phép bạn lấy một instance của một type có kích thước tùy ý và ánh xạ instance đó sang một giá trị có kích thước cố định bằng một hàm băm (hash function). Derive `Hash` sẽ triển khai method `hash`. Implementation được derive của method `hash` kết hợp kết quả của việc gọi `hash` trên từng phần của type, nghĩa là tất cả các field hoặc giá trị cũng phải triển khai `Hash` thì mới derive được `Hash`.

Một ví dụ về trường hợp cần `Hash` là khi lưu key trong một `HashMap<K, V>` để lưu trữ dữ liệu hiệu quả.

### `Default` cho giá trị mặc định

Trait `Default` cho phép bạn tạo một giá trị mặc định cho một type. Derive `Default` sẽ triển khai hàm `default`. Implementation được derive của hàm `default` gọi hàm `default` trên từng phần của type, nghĩa là tất cả các field hoặc giá trị trong type cũng phải triển khai `Default` thì mới derive được `Default`.

Hàm `Default::default` thường được dùng kết hợp với cú pháp cập nhật struct (struct update syntax) đã bàn trong phần [“Tạo instance từ instance khác bằng cú pháp cập nhật struct”](ch05-01-defining-structs.md#creating-instances-from-other-instances-with-struct-update-syntax) ở Chương 5. Bạn có thể tùy chỉnh một vài field của struct rồi thiết lập và dùng giá trị mặc định cho các field còn lại bằng cách dùng `..Default::default()`.

Ví dụ, trait `Default` là bắt buộc khi bạn dùng method `unwrap_or_default` trên các instance `Option<T>`. Nếu `Option<T>` là `None`, method `unwrap_or_default` sẽ trả về kết quả của `Default::default` cho type `T` được lưu trong `Option<T>`.
