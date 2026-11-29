<!-- source: https://doc.rust-lang.org/stable/book/ch08-03-hash-maps.html -->

## Lưu khóa cùng giá trị tương ứng trong hash map

Collection thông dụng cuối cùng của chúng ta là hash map. Type `HashMap<K, V>` lưu một ánh xạ từ các khóa (key) có type `K` đến các giá trị có type `V` bằng một *hàm băm* (hashing function), hàm này quyết định cách nó đặt các khóa và giá trị này vào bộ nhớ. Nhiều ngôn ngữ lập trình hỗ trợ loại cấu trúc dữ liệu này, nhưng chúng thường dùng tên khác, chẳng hạn như *hash*, *map*, *object*, *hash table*, *dictionary*, hoặc *associative array*, đó mới chỉ là một vài ví dụ.

Hash map hữu ích khi bạn muốn tra cứu dữ liệu không phải bằng chỉ số, như bạn có thể làm với vector, mà bằng một khóa có thể thuộc bất kỳ type nào. Ví dụ, trong một trò chơi, bạn có thể theo dõi điểm số của mỗi đội trong một hash map, trong đó mỗi khóa là tên của một đội và các giá trị là điểm số của từng đội. Khi có tên một đội, bạn có thể lấy ra điểm số của đội đó.

Chúng ta sẽ đi qua API cơ bản của hash map trong phần này, nhưng còn rất nhiều điều thú vị khác ẩn trong các hàm được thư viện chuẩn định nghĩa trên `HashMap<K, V>`. Như thường lệ, hãy xem tài liệu thư viện chuẩn để biết thêm thông tin.

### Tạo một hash map mới

Một cách để tạo một hash map rỗng là dùng `new` và thêm phần tử bằng `insert`. Trong Listing 8-20, chúng ta theo dõi điểm số của hai đội có tên là *Blue* và *Yellow*. Đội Blue bắt đầu với 10 điểm, còn đội Yellow bắt đầu với 50 điểm.

```rust
    use std::collections::HashMap;

    let mut scores = HashMap::new();

    scores.insert(String::from("Blue"), 10);
    scores.insert(String::from("Yellow"), 50);
```

[Listing 8-20](#listing-8-20): Tạo một hash map mới và chèn một số khóa và giá trị

Lưu ý rằng trước tiên chúng ta cần `use` `HashMap` từ phần collections của thư viện chuẩn. Trong ba collection thông dụng của chúng ta, đây là collection ít được dùng nhất, nên nó không nằm trong các tính năng được tự động đưa vào scope trong prelude. Hash map cũng ít được thư viện chuẩn hỗ trợ hơn; chẳng hạn, không có macro có sẵn nào để tạo chúng.

Giống như vector, hash map lưu dữ liệu của chúng trên heap. `HashMap` này có các khóa type `String` và các giá trị type `i32`. Giống như vector, hash map là đồng nhất (homogeneous): Tất cả các khóa phải có cùng type, và tất cả các giá trị phải có cùng type.

### Truy cập giá trị trong hash map

Chúng ta có thể lấy một giá trị ra khỏi hash map bằng cách cung cấp khóa của nó cho method `get`, như trong Listing 8-21.

```rust
    use std::collections::HashMap;

    let mut scores = HashMap::new();

    scores.insert(String::from("Blue"), 10);
    scores.insert(String::from("Yellow"), 50);

    let team_name = String::from("Blue");
    let score = scores.get(&team_name).copied().unwrap_or(0);
```

[Listing 8-21](#listing-8-21): Truy cập điểm số của đội Blue được lưu trong hash map

Ở đây, `score` sẽ có giá trị gắn với đội Blue, và kết quả sẽ là `10`. Method `get` trả về một `Option<&V>`; nếu không có giá trị nào cho khóa đó trong hash map, `get` sẽ trả về `None`. Chương trình này xử lý `Option` bằng cách gọi `copied` để nhận được một `Option<i32>` thay vì một `Option<&i32>`, rồi gọi `unwrap_or` để gán `score` bằng không nếu `scores` không có mục nào cho khóa đó.

Chúng ta có thể duyệt qua từng cặp khóa-giá trị trong một hash map theo cách tương tự như với vector, bằng vòng lặp `for`:

```rust
    use std::collections::HashMap;

    let mut scores = HashMap::new();

    scores.insert(String::from("Blue"), 10);
    scores.insert(String::from("Yellow"), 50);

    for (key, value) in &scores {
        println!("{key}: {value}");
    }
```

Code này sẽ in ra từng cặp theo một thứ tự bất kỳ:

```text
Yellow: 50
Blue: 10
```

### Quản lý ownership trong hash map

Với các type triển khai trait `Copy`, như `i32`, các giá trị được sao chép vào hash map. Với các giá trị có ownership như `String`, các giá trị sẽ bị move và hash map sẽ trở thành owner của những giá trị đó, như được minh họa trong Listing 8-22.

```rust
    use std::collections::HashMap;

    let field_name = String::from("Favorite color");
    let field_value = String::from("Blue");

    let mut map = HashMap::new();
    map.insert(field_name, field_value);
    // field_name and field_value are invalid at this point, try using them and
    // see what compiler error you get!
```

[Listing 8-22](#listing-8-22): Cho thấy khóa và giá trị thuộc ownership của hash map một khi chúng đã được chèn vào

Chúng ta không thể dùng các biến `field_name` và `field_value` sau khi chúng đã bị move vào hash map qua lời gọi `insert`.

Nếu chúng ta chèn reference đến các giá trị vào hash map, các giá trị đó sẽ không bị move vào hash map. Các giá trị mà reference trỏ tới phải hợp lệ ít nhất là lâu bằng thời gian hash map còn hợp lệ. Chúng ta sẽ nói thêm về những vấn đề này trong [“Kiểm tra tính hợp lệ của reference bằng lifetime”](ch10-03-lifetime-syntax.md#validating-references-with-lifetimes) ở Chương 10.

### Cập nhật một hash map

Mặc dù số lượng cặp khóa và giá trị có thể tăng lên, mỗi khóa duy nhất chỉ có thể có một giá trị gắn với nó tại một thời điểm (nhưng điều ngược lại thì không đúng: Ví dụ, cả đội Blue và đội Yellow đều có thể có giá trị `10` được lưu trong hash map `scores`).

Khi muốn thay đổi dữ liệu trong một hash map, bạn phải quyết định cách xử lý trường hợp một khóa đã có giá trị được gán. Bạn có thể thay giá trị cũ bằng giá trị mới, hoàn toàn bỏ qua giá trị cũ. Bạn có thể giữ giá trị cũ và bỏ qua giá trị mới, chỉ thêm giá trị mới nếu khóa đó *chưa* có giá trị. Hoặc bạn có thể kết hợp giá trị cũ và giá trị mới. Hãy xem cách thực hiện từng cách này!

#### Ghi đè một giá trị

Nếu chúng ta chèn một khóa và một giá trị vào hash map rồi chèn lại chính khóa đó với một giá trị khác, giá trị gắn với khóa đó sẽ bị thay thế. Mặc dù code trong Listing 8-23 gọi `insert` hai lần, hash map sẽ chỉ chứa một cặp khóa-giá trị vì cả hai lần chúng ta đều chèn giá trị cho khóa của đội Blue.

```rust
    use std::collections::HashMap;

    let mut scores = HashMap::new();

    scores.insert(String::from("Blue"), 10);
    scores.insert(String::from("Blue"), 25);

    println!("{scores:?}");
```

[Listing 8-23](#listing-8-23): Thay thế một giá trị được lưu với một khóa cụ thể

Code này sẽ in ra `{"Blue": 25}`. Giá trị ban đầu `10` đã bị ghi đè.

#### Chỉ thêm khóa và giá trị nếu khóa chưa tồn tại

Việc kiểm tra xem một khóa cụ thể đã tồn tại trong hash map cùng với một giá trị hay chưa, rồi thực hiện các hành động sau là rất phổ biến: Nếu khóa đã tồn tại trong hash map, giá trị hiện có nên được giữ nguyên; nếu khóa chưa tồn tại, hãy chèn nó cùng một giá trị cho nó.

Hash map có một API đặc biệt cho việc này gọi là `entry`, nhận khóa mà bạn muốn kiểm tra làm tham số. Giá trị trả về của method `entry` là một enum tên là `Entry`, biểu diễn một giá trị có thể tồn tại hoặc không. Giả sử chúng ta muốn kiểm tra xem khóa của đội Yellow đã có giá trị gắn với nó hay chưa. Nếu chưa, chúng ta muốn chèn giá trị `50`, và tương tự cho đội Blue. Khi dùng API `entry`, code trông như Listing 8-24.

```rust
    use std::collections::HashMap;

    let mut scores = HashMap::new();
    scores.insert(String::from("Blue"), 10);

    scores.entry(String::from("Yellow")).or_insert(50);
    scores.entry(String::from("Blue")).or_insert(50);

    println!("{scores:?}");
```

[Listing 8-24](#listing-8-24): Dùng method `entry` để chỉ chèn khi khóa chưa có giá trị

Method `or_insert` trên `Entry` được định nghĩa để trả về một mutable reference đến giá trị của khóa `Entry` tương ứng nếu khóa đó tồn tại, còn nếu không, nó chèn tham số vào làm giá trị mới cho khóa này và trả về một mutable reference đến giá trị mới. Kỹ thuật này gọn gàng hơn nhiều so với việc tự viết logic, và ngoài ra còn hoạt động hài hoà hơn với borrow checker.

Chạy code trong Listing 8-24 sẽ in ra `{"Yellow": 50, "Blue": 10}`. Lời gọi `entry` đầu tiên sẽ chèn khóa của đội Yellow với giá trị `50` vì đội Yellow chưa có giá trị. Lời gọi `entry` thứ hai sẽ không thay đổi hash map, vì đội Blue đã có giá trị `10`.

#### Cập nhật một giá trị dựa trên giá trị cũ

Một trường hợp sử dụng phổ biến khác của hash map là tra cứu giá trị của một khóa rồi cập nhật nó dựa trên giá trị cũ. Ví dụ, Listing 8-25 cho thấy code đếm số lần mỗi từ xuất hiện trong một đoạn văn bản. Chúng ta dùng một hash map với các từ làm khóa và tăng giá trị lên để theo dõi số lần đã gặp từ đó. Nếu đây là lần đầu tiên gặp một từ, trước tiên chúng ta sẽ chèn giá trị `0`.

```rust
    use std::collections::HashMap;

    let text = "hello world wonderful world";

    let mut map = HashMap::new();

    for word in text.split_whitespace() {
        let count = map.entry(word).or_insert(0);
        *count += 1;
    }

    println!("{map:?}");
```

[Listing 8-25](#listing-8-25): Đếm số lần xuất hiện của các từ bằng một hash map lưu các từ và số đếm

Code này sẽ in ra `{"world": 2, "hello": 1, "wonderful": 1}`. Bạn có thể thấy các cặp khóa-giá trị giống vậy được in ra theo thứ tự khác: Hãy nhớ lại từ phần [“Truy cập giá trị trong hash map”](#accessing-values-in-a-hash-map) rằng việc duyệt qua một hash map diễn ra theo thứ tự bất kỳ.

Method `split_whitespace` trả về một iterator qua các slice con, được phân tách bằng khoảng trắng, của giá trị trong `text`. Method `or_insert` trả về một mutable reference (`&mut V`) đến giá trị của khóa được chỉ định. Ở đây, chúng ta lưu mutable reference đó trong biến `count`, nên để gán cho giá trị đó, trước tiên chúng ta phải dereference `count` bằng dấu sao (`*`). Mutable reference ra khỏi scope ở cuối vòng lặp `for`, nên tất cả những thay đổi này đều an toàn và được các quy tắc borrowing cho phép.

### Hàm băm

Theo mặc định, `HashMap` dùng một hàm băm gọi là *SipHash*, hàm này có thể cung cấp khả năng chống lại các cuộc tấn công từ chối dịch vụ (DoS) liên quan đến bảng băm[1](#footnote-siphash). Đây không phải là thuật toán băm nhanh nhất hiện có, nhưng sự đánh đổi để có bảo mật tốt hơn đi kèm với việc giảm hiệu năng là đáng giá. Nếu bạn profile code của mình và thấy rằng hàm băm mặc định quá chậm cho mục đích của bạn, bạn có thể chuyển sang một hàm khác bằng cách chỉ định một hasher khác. Một *hasher* là một type triển khai trait `BuildHasher`. Chúng ta sẽ nói về trait và cách triển khai chúng trong [Chương 10](ch10-02-traits.md). Bạn không nhất thiết phải tự triển khai hasher của riêng mình từ đầu; [crates.io](https://crates.io/) có các thư viện được những người dùng Rust khác chia sẻ, cung cấp các hasher triển khai nhiều thuật toán băm phổ biến.

## Tóm tắt

Vector, string và hash map sẽ cung cấp một lượng lớn chức năng cần thiết trong các chương trình khi bạn cần lưu trữ, truy cập và sửa đổi dữ liệu. Dưới đây là một số bài tập mà giờ đây bạn đã đủ khả năng giải quyết:

1. Cho một danh sách các số nguyên, hãy dùng một vector và trả về trung vị (median — giá trị ở vị trí chính giữa khi đã sắp xếp) và mode (giá trị xuất hiện nhiều nhất; một hash map sẽ hữu ích ở đây) của danh sách.
2. Chuyển string sang Pig Latin. Phụ âm đầu tiên của mỗi từ được chuyển xuống cuối từ và thêm *ay*, nên *first* trở thành *irst-fay*. Những từ bắt đầu bằng nguyên âm thì được thêm *hay* vào cuối thay thế (*apple* trở thành *apple-hay*). Hãy lưu ý các chi tiết về mã hoá UTF-8!
3. Dùng một hash map và các vector, hãy tạo một giao diện văn bản cho phép người dùng thêm tên nhân viên vào một phòng ban trong công ty; ví dụ, “Add Sally to Engineering” hoặc “Add Amir to Sales.” Sau đó, cho phép người dùng lấy danh sách tất cả mọi người trong một phòng ban hoặc tất cả mọi người trong công ty theo từng phòng ban, được sắp xếp theo thứ tự bảng chữ cái.

Tài liệu API của thư viện chuẩn mô tả các method mà vector, string và hash map có, những method này sẽ hữu ích cho các bài tập trên!

Chúng ta đang bước vào những chương trình phức tạp hơn, trong đó các thao tác có thể thất bại, nên đây là thời điểm hoàn hảo để bàn về xử lý lỗi. Chúng ta sẽ làm điều đó ngay tiếp theo!

---

1. <https://en.wikipedia.org/wiki/SipHash> [↩](#fr-siphash-1)
