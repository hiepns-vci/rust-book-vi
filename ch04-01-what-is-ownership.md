<!-- source: https://doc.rust-lang.org/stable/book/ch04-01-what-is-ownership.html -->

## Ownership là gì? (What Is Ownership?)

*Ownership* (quyền sở hữu) là một tập hợp các quy tắc chi phối cách một chương trình Rust quản lý bộ nhớ. Mọi chương trình đều phải quản lý cách chúng sử dụng bộ nhớ của máy tính trong khi chạy. Một số ngôn ngữ có garbage collection (thu gom rác), thường xuyên tìm kiếm vùng bộ nhớ không còn được sử dụng trong khi chương trình chạy; ở những ngôn ngữ khác, lập trình viên phải cấp phát và giải phóng bộ nhớ một cách tường minh. Rust dùng cách tiếp cận thứ ba: Bộ nhớ được quản lý thông qua một hệ thống ownership với một tập quy tắc mà compiler kiểm tra. Nếu bất kỳ quy tắc nào bị vi phạm, chương trình sẽ không biên dịch được. Không có tính năng nào của ownership làm chậm chương trình của bạn khi nó đang chạy.

Vì ownership là một khái niệm mới với nhiều lập trình viên, sẽ cần một chút thời gian để làm quen. Tin tốt là bạn càng có nhiều kinh nghiệm với Rust và các quy tắc của hệ thống ownership, bạn sẽ càng thấy dễ dàng hơn trong việc viết ra code an toàn và hiệu quả một cách tự nhiên. Hãy kiên trì nhé!

Khi bạn hiểu ownership, bạn sẽ có một nền tảng vững chắc để hiểu các tính năng làm nên sự độc đáo của Rust. Trong chương này, bạn sẽ học ownership thông qua một số ví dụ tập trung vào một cấu trúc dữ liệu rất phổ biến: chuỗi (string).

### Stack và heap (The Stack and the Heap)

Nhiều ngôn ngữ lập trình không đòi hỏi bạn phải thường xuyên nghĩ về stack và heap. Nhưng trong một ngôn ngữ lập trình hệ thống như Rust, việc một giá trị nằm trên stack hay heap ảnh hưởng đến cách ngôn ngữ hoạt động và lý do bạn phải đưa ra một số quyết định nhất định. Một số phần của ownership sẽ được mô tả trong mối liên hệ với stack và heap ở phần sau của chương này, vì vậy dưới đây là một lời giải thích ngắn gọn để chuẩn bị.

Cả stack và heap đều là các phần của bộ nhớ mà code của bạn có thể sử dụng tại runtime, nhưng chúng được tổ chức theo những cách khác nhau. Stack lưu các giá trị theo thứ tự nó nhận được và loại bỏ các giá trị theo thứ tự ngược lại. Điều này được gọi là *last in, first out (LIFO)* — vào sau, ra trước. Hãy nghĩ về một chồng đĩa: Khi bạn thêm đĩa, bạn đặt chúng lên trên cùng của chồng, và khi bạn cần một chiếc đĩa, bạn lấy một chiếc từ trên cùng. Thêm hoặc lấy đĩa từ giữa hay dưới đáy sẽ không hiệu quả bằng! Việc thêm dữ liệu được gọi là *pushing onto the stack* (đẩy vào stack), và việc lấy dữ liệu ra được gọi là *popping off the stack* (lấy ra khỏi stack). Mọi dữ liệu được lưu trên stack phải có kích thước cố định, biết trước. Dữ liệu có kích thước không biết tại compile time hoặc kích thước có thể thay đổi thì phải được lưu trên heap.

Heap kém ngăn nắp hơn: Khi bạn đặt dữ liệu lên heap, bạn yêu cầu một lượng không gian nhất định. Bộ cấp phát bộ nhớ (memory allocator) tìm một chỗ trống trong heap đủ lớn, đánh dấu nó là đang được sử dụng, và trả về một *pointer* (con trỏ), là địa chỉ của vị trí đó. Quá trình này được gọi là *allocating on the heap* (cấp phát trên heap) và đôi khi được gọi tắt là *allocating* (cấp phát) (việc đẩy giá trị vào stack không được coi là cấp phát). Vì pointer tới heap có kích thước cố định, biết trước, bạn có thể lưu pointer trên stack, nhưng khi bạn muốn lấy dữ liệu thực sự, bạn phải đi theo pointer. Hãy nghĩ đến việc được xếp chỗ ngồi tại một nhà hàng. Khi bạn bước vào, bạn nói số người trong nhóm của mình, và nhân viên tìm một bàn trống đủ chỗ cho tất cả mọi người rồi dẫn bạn tới đó. Nếu ai đó trong nhóm bạn đến muộn, họ có thể hỏi bạn được xếp ngồi ở đâu để tìm bạn.

Đẩy dữ liệu vào stack nhanh hơn cấp phát trên heap vì allocator không bao giờ phải tìm chỗ để lưu dữ liệu mới; vị trí đó luôn ở trên cùng của stack. So với đó, cấp phát không gian trên heap đòi hỏi nhiều công việc hơn vì allocator trước tiên phải tìm một không gian đủ lớn để chứa dữ liệu rồi thực hiện việc ghi chép sổ sách để chuẩn bị cho lần cấp phát tiếp theo.

Truy cập dữ liệu trên heap nhìn chung chậm hơn truy cập dữ liệu trên stack vì bạn phải đi theo một pointer để tới đó. Các bộ xử lý hiện đại chạy nhanh hơn nếu chúng ít phải nhảy qua lại trong bộ nhớ. Tiếp tục phép so sánh, hãy xét một người phục vụ ở nhà hàng nhận gọi món từ nhiều bàn. Cách hiệu quả nhất là nhận tất cả các món ở một bàn trước khi chuyển sang bàn tiếp theo. Nhận một món từ bàn A, rồi một món từ bàn B, rồi lại một món từ bàn A, rồi lại một món từ bàn B sẽ là một quá trình chậm hơn nhiều. Tương tự như vậy, một bộ xử lý thường làm việc tốt hơn nếu nó xử lý dữ liệu nằm gần các dữ liệu khác (như trên stack) thay vì nằm xa hơn (như có thể xảy ra trên heap).

Khi code của bạn gọi một hàm, các giá trị được truyền vào hàm (có thể bao gồm cả pointer tới dữ liệu trên heap) và các biến cục bộ của hàm được đẩy vào stack. Khi hàm kết thúc, những giá trị đó được lấy ra khỏi stack.

Theo dõi xem những phần code nào đang dùng dữ liệu nào trên heap, giảm thiểu lượng dữ liệu trùng lặp trên heap, và dọn dẹp dữ liệu không dùng trên heap để bạn không bị hết bộ nhớ — đó đều là những vấn đề mà ownership giải quyết. Một khi bạn hiểu ownership, bạn sẽ không cần phải thường xuyên nghĩ về stack và heap. Nhưng việc biết rằng mục đích chính của ownership là quản lý dữ liệu trên heap có thể giúp giải thích tại sao nó hoạt động theo cách như vậy.

### Các quy tắc ownership (Ownership Rules)

Trước tiên, hãy xem các quy tắc ownership. Hãy ghi nhớ các quy tắc này khi chúng ta đi qua các ví dụ minh họa chúng:

- Mỗi giá trị trong Rust có một *owner* (chủ sở hữu).
- Tại một thời điểm chỉ có thể có một owner.
- Khi owner ra khỏi scope, giá trị sẽ bị drop (giải phóng).

### Scope của biến (Variable Scope)

Giờ chúng ta đã đi qua phần cú pháp Rust cơ bản, chúng ta sẽ không đưa toàn bộ code `fn main() {` vào các ví dụ nữa, vì vậy nếu bạn đang làm theo, hãy nhớ tự đặt các ví dụ sau vào trong một hàm `main`. Nhờ vậy, các ví dụ của chúng ta sẽ ngắn gọn hơn một chút, giúp chúng ta tập trung vào các chi tiết thực sự thay vì code khuôn mẫu (boilerplate).

Làm ví dụ đầu tiên về ownership, chúng ta sẽ xem scope của một số biến. Một *scope* (phạm vi) là khoảng trong chương trình mà một item còn hợp lệ. Hãy xét biến sau:

```rust
let s = "hello";
```

Biến `s` tham chiếu tới một string literal, trong đó giá trị của chuỗi được viết cứng (hardcode) vào văn bản của chương trình. Biến này hợp lệ từ thời điểm nó được khai báo cho đến cuối scope hiện tại. Listing 4-1 cho thấy một chương trình với các chú thích chỉ ra nơi biến `s` hợp lệ.

```rust
    {                      // s is not valid here, since it's not yet declared
        let s = "hello";   // s is valid from this point forward

        // do stuff with s
    }                      // this scope is now over, and s is no longer valid
```

[Listing 4-1](#listing-4-1): Một biến và phạm vi mà nó hợp lệ

Nói cách khác, có hai thời điểm quan trọng ở đây:

- Khi `s` đi *vào* scope, nó hợp lệ.
- Nó vẫn hợp lệ cho đến khi đi *ra khỏi* scope.

Ở thời điểm này, mối quan hệ giữa scope và thời điểm biến hợp lệ cũng tương tự như trong các ngôn ngữ lập trình khác. Giờ chúng ta sẽ xây dựng tiếp trên hiểu biết này bằng cách giới thiệu kiểu `String`.

### Kiểu `String` (The `String` Type)

Để minh họa các quy tắc ownership, chúng ta cần một kiểu dữ liệu phức tạp hơn những kiểu đã tìm hiểu trong phần [“Các kiểu dữ liệu”](ch03-02-data-types.md#data-types) của Chương 3. Các kiểu đã đề cập trước đó có kích thước biết trước, có thể được lưu trên stack và lấy ra khỏi stack khi scope của chúng kết thúc, và có thể được sao chép nhanh chóng, đơn giản để tạo một instance mới, độc lập nếu một phần code khác cần dùng cùng giá trị đó trong một scope khác. Nhưng chúng ta muốn xem xét dữ liệu được lưu trên heap và khám phá cách Rust biết khi nào cần dọn dẹp dữ liệu đó, và kiểu `String` là một ví dụ tuyệt vời.

Chúng ta sẽ tập trung vào những phần của `String` liên quan đến ownership. Những khía cạnh này cũng áp dụng cho các kiểu dữ liệu phức tạp khác, dù chúng do thư viện chuẩn cung cấp hay do bạn tự tạo. Chúng ta sẽ thảo luận các khía cạnh không liên quan đến ownership của `String` trong [Chương 8](ch08-02-strings.md).

Chúng ta đã thấy string literal, trong đó giá trị chuỗi được viết cứng vào chương trình. String literal rất tiện lợi, nhưng chúng không phù hợp với mọi tình huống mà chúng ta có thể muốn dùng văn bản. Một lý do là chúng immutable (bất biến). Một lý do khác là không phải giá trị chuỗi nào cũng có thể biết trước khi chúng ta viết code: Ví dụ, nếu chúng ta muốn nhận dữ liệu nhập từ người dùng và lưu lại thì sao? Chính vì những tình huống này mà Rust có kiểu `String`. Kiểu này quản lý dữ liệu được cấp phát trên heap và do đó có thể lưu một lượng văn bản mà chúng ta không biết trước tại compile time. Bạn có thể tạo một `String` từ một string literal bằng hàm `from`, như sau:

```rust
let s = String::from("hello");
```

Toán tử hai dấu hai chấm `::` cho phép chúng ta đặt hàm `from` cụ thể này vào namespace của kiểu `String` thay vì dùng một cái tên kiểu như `string_from`. Chúng ta sẽ thảo luận thêm về cú pháp này trong phần [“Method”](ch05-03-method-syntax.md#methods) của Chương 5, và khi nói về namespace với module trong phần [“Đường dẫn để tham chiếu tới một item trong cây module”](ch07-03-paths-for-referring-to-an-item-in-the-module-tree.md) ở Chương 7.

Loại chuỗi này *có thể* bị thay đổi (mutate):

```rust
    let mut s = String::from("hello");

    s.push_str(", world!"); // push_str() appends a literal to a String

    println!("{s}"); // this will print `hello, world!`
```

Vậy, sự khác biệt ở đây là gì? Tại sao `String` có thể thay đổi còn literal thì không? Sự khác biệt nằm ở cách hai kiểu này xử lý bộ nhớ.

### Bộ nhớ và cấp phát (Memory and Allocation)

Trong trường hợp string literal, chúng ta biết nội dung tại compile time, nên văn bản được viết cứng trực tiếp vào file thực thi cuối cùng. Đó là lý do string literal nhanh và hiệu quả. Nhưng những đặc tính này chỉ có được nhờ tính bất biến của string literal. Đáng tiếc là chúng ta không thể đặt một khối bộ nhớ vào file binary cho mỗi đoạn văn bản có kích thước không biết tại compile time và kích thước có thể thay đổi trong khi chạy chương trình.

Với kiểu `String`, để hỗ trợ một đoạn văn bản có thể thay đổi và tăng kích thước, chúng ta cần cấp phát một lượng bộ nhớ trên heap, không biết trước tại compile time, để chứa nội dung. Điều này có nghĩa là:

- Bộ nhớ phải được yêu cầu từ memory allocator tại runtime.
- Chúng ta cần một cách để trả bộ nhớ này lại cho allocator khi đã dùng xong `String`.

Phần thứ nhất do chúng ta thực hiện: Khi chúng ta gọi `String::from`, phần implementation của nó yêu cầu lượng bộ nhớ cần thiết. Điều này gần như phổ biến ở mọi ngôn ngữ lập trình.

Tuy nhiên, phần thứ hai thì khác. Trong các ngôn ngữ có *garbage collector (GC)*, GC theo dõi và dọn dẹp bộ nhớ không còn được sử dụng, và chúng ta không cần phải nghĩ về nó. Trong hầu hết các ngôn ngữ không có GC, chúng ta có trách nhiệm xác định khi nào bộ nhớ không còn được dùng và gọi code để giải phóng nó một cách tường minh, giống như khi chúng ta yêu cầu nó. Làm điều này đúng cách từ trước đến nay luôn là một bài toán lập trình khó. Nếu chúng ta quên, chúng ta sẽ lãng phí bộ nhớ. Nếu làm quá sớm, chúng ta sẽ có một biến không hợp lệ. Nếu làm hai lần, đó cũng là một bug. Chúng ta cần ghép đúng một `allocate` với đúng một `free`.

Rust đi theo một con đường khác: Bộ nhớ được tự động trả lại khi biến sở hữu nó ra khỏi scope. Đây là một phiên bản của ví dụ về scope trong Listing 4-1 dùng `String` thay vì string literal:

```rust
    {
        let s = String::from("hello"); // s is valid from this point forward

        // do stuff with s
    }                                  // this scope is now over, and s is no
                                       // longer valid
```

Có một thời điểm tự nhiên để chúng ta trả lại cho allocator phần bộ nhớ mà `String` cần: khi `s` ra khỏi scope. Khi một biến ra khỏi scope, Rust gọi một hàm đặc biệt cho chúng ta. Hàm này tên là `drop`, và đó là nơi tác giả của `String` có thể đặt code để trả lại bộ nhớ. Rust tự động gọi `drop` tại dấu ngoặc nhọn đóng.

Lưu ý: Trong C++, pattern giải phóng tài nguyên ở cuối lifetime của một item đôi khi được gọi là *Resource Acquisition Is Initialization (RAII)*. Hàm `drop` trong Rust sẽ quen thuộc với bạn nếu bạn đã từng dùng các pattern RAII.

Pattern này có ảnh hưởng sâu sắc đến cách viết code Rust. Bây giờ nó có vẻ đơn giản, nhưng hành vi của code có thể khó lường trong những tình huống phức tạp hơn khi chúng ta muốn nhiều biến cùng sử dụng dữ liệu đã cấp phát trên heap. Giờ hãy cùng khám phá một vài tình huống như vậy.

#### Biến và dữ liệu tương tác qua move (Variables and Data Interacting with Move)

Trong Rust, nhiều biến có thể tương tác với cùng một dữ liệu theo những cách khác nhau. Listing 4-2 cho thấy một ví dụ dùng số nguyên.

```rust
    let x = 5;
    let y = x;
```

[Listing 4-2](#listing-4-2): Gán giá trị số nguyên của biến `x` cho `y`

Chúng ta có thể đoán được đoạn code này làm gì: “Gán giá trị `5` vào `x`; sau đó, tạo một bản sao của giá trị trong `x` và gán nó vào `y`.” Giờ chúng ta có hai biến, `x` và `y`, và cả hai đều bằng `5`. Đây đúng là điều đang xảy ra, vì số nguyên là những giá trị đơn giản có kích thước cố định, biết trước, và hai giá trị `5` này được đẩy vào stack.

Giờ hãy xem phiên bản dùng `String`:

```rust
    let s1 = String::from("hello");
    let s2 = s1;
```

Đoạn này trông rất giống, nên chúng ta có thể cho rằng cách nó hoạt động cũng giống vậy: Tức là dòng thứ hai sẽ tạo một bản sao của giá trị trong `s1` và gán nó vào `s2`. Nhưng điều xảy ra không hẳn là như vậy.

Hãy xem Hình 4-1 để thấy điều gì đang xảy ra với `String` ở bên dưới. Một `String` được tạo thành từ ba phần, hiển thị bên trái: một pointer tới vùng bộ nhớ chứa nội dung của chuỗi, một độ dài (length), và một dung lượng (capacity). Nhóm dữ liệu này được lưu trên stack. Bên phải là vùng bộ nhớ trên heap chứa nội dung.

![Hai bảng: bảng thứ nhất chứa cách biểu diễn của s1 trên stack, gồm độ dài (5), dung lượng (5), và một pointer trỏ tới giá trị đầu tiên trong bảng thứ hai. Bảng thứ hai chứa cách biểu diễn dữ liệu chuỗi trên heap, từng byte một.](https://doc.rust-lang.org/stable/book/img/trpl04-01.svg)

Hình 4-1: Cách biểu diễn trong bộ nhớ của một `String` chứa giá trị `"hello"` được gán vào `s1`

Độ dài là lượng bộ nhớ, tính bằng byte, mà nội dung của `String` hiện đang sử dụng. Dung lượng là tổng lượng bộ nhớ, tính bằng byte, mà `String` đã nhận được từ allocator. Sự khác biệt giữa độ dài và dung lượng là quan trọng, nhưng không phải trong ngữ cảnh này, vì vậy hiện tại có thể bỏ qua dung lượng.

Khi chúng ta gán `s1` cho `s2`, dữ liệu `String` được sao chép, nghĩa là chúng ta sao chép pointer, độ dài và dung lượng nằm trên stack. Chúng ta không sao chép dữ liệu trên heap mà pointer trỏ tới. Nói cách khác, cách biểu diễn dữ liệu trong bộ nhớ trông giống như Hình 4-2.

![Ba bảng: bảng s1 và s2 lần lượt biểu diễn các chuỗi đó trên stack, và cả hai đều trỏ tới cùng một dữ liệu chuỗi trên heap.](https://doc.rust-lang.org/stable/book/img/trpl04-02.svg)

Hình 4-2: Cách biểu diễn trong bộ nhớ của biến `s2` có bản sao của pointer, độ dài và dung lượng của `s1`

Cách biểu diễn này *không* giống như Hình 4-3, là hình dạng bộ nhớ nếu Rust sao chép cả dữ liệu trên heap. Nếu Rust làm vậy, phép toán `s2 = s1` có thể rất tốn kém về hiệu năng runtime nếu dữ liệu trên heap lớn.

![Bốn bảng: hai bảng biểu diễn dữ liệu trên stack của s1 và s2, mỗi bảng trỏ tới bản sao dữ liệu chuỗi riêng của nó trên heap.](https://doc.rust-lang.org/stable/book/img/trpl04-03.svg)

Hình 4-3: Một khả năng khác về việc `s2 = s1` có thể làm nếu Rust sao chép cả dữ liệu trên heap

Trước đó, chúng ta đã nói rằng khi một biến ra khỏi scope, Rust tự động gọi hàm `drop` và dọn dẹp bộ nhớ heap của biến đó. Nhưng Hình 4-2 cho thấy cả hai pointer dữ liệu đều trỏ tới cùng một vị trí. Đây là một vấn đề: Khi `s2` và `s1` ra khỏi scope, cả hai sẽ cố giải phóng cùng một vùng bộ nhớ. Đây được gọi là lỗi *double free* (giải phóng hai lần) và là một trong những bug an toàn bộ nhớ mà chúng ta đã đề cập trước đó. Giải phóng bộ nhớ hai lần có thể dẫn đến hỏng bộ nhớ (memory corruption), và có khả năng dẫn đến các lỗ hổng bảo mật.

Để đảm bảo an toàn bộ nhớ, sau dòng `let s2 = s1;`, Rust coi `s1` là không còn hợp lệ. Do đó, Rust không cần giải phóng gì khi `s1` ra khỏi scope. Hãy xem điều gì xảy ra khi bạn cố dùng `s1` sau khi `s2` được tạo; nó sẽ không hoạt động:

```rust
    let s1 = String::from("hello");
    let s2 = s1;

    println!("{s1}, world!");
```

Bạn sẽ gặp lỗi như sau vì Rust ngăn bạn dùng reference đã bị vô hiệu hóa:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0382]: borrow of moved value: `s1`
 --> src/main.rs:5:16
  |
2 |     let s1 = String::from("hello");
  |         -- move occurs because `s1` has type `String`, which does not implement the `Copy` trait
3 |     let s2 = s1;
  |              -- value moved here
4 |
5 |     println!("{s1}, world!");
  |                ^^ value borrowed here after move
  |
help: consider cloning the value if the performance cost is acceptable
  |
3 |     let s2 = s1.clone();
  |                ++++++++

For more information about this error, try `rustc --explain E0382`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Nếu bạn đã nghe các thuật ngữ *shallow copy* (sao chép nông) và *deep copy* (sao chép sâu) khi làm việc với các ngôn ngữ khác, khái niệm sao chép pointer, độ dài và dung lượng mà không sao chép dữ liệu có lẽ nghe giống như tạo một shallow copy. Nhưng vì Rust còn vô hiệu hóa biến đầu tiên, thay vì được gọi là shallow copy, nó được gọi là *move* (di chuyển). Trong ví dụ này, chúng ta sẽ nói rằng `s1` đã được *move* sang `s2`. Vì vậy, điều thực sự xảy ra được thể hiện trong Hình 4-4.

![Ba bảng: bảng s1 và s2 lần lượt biểu diễn các chuỗi đó trên stack, và cả hai đều trỏ tới cùng một dữ liệu chuỗi trên heap. Bảng s1 bị tô xám vì s1 không còn hợp lệ; chỉ s2 có thể được dùng để truy cập dữ liệu trên heap.](https://doc.rust-lang.org/stable/book/img/trpl04-04.svg)

Hình 4-4: Cách biểu diễn trong bộ nhớ sau khi `s1` đã bị vô hiệu hóa

Điều đó giải quyết được vấn đề của chúng ta! Khi chỉ có `s2` hợp lệ, lúc nó ra khỏi scope, chỉ mình nó sẽ giải phóng bộ nhớ, và thế là xong.

Ngoài ra, có một lựa chọn thiết kế được ngầm định từ điều này: Rust sẽ không bao giờ tự động tạo các bản sao “sâu” (deep copy) của dữ liệu của bạn. Do đó, mọi thao tác sao chép *tự động* đều có thể được coi là không tốn kém về hiệu năng runtime.

#### Scope và phép gán (Scope and Assignment)

Điều ngược lại cũng đúng với mối quan hệ giữa scope, ownership, và việc bộ nhớ được giải phóng thông qua hàm `drop`. Khi bạn gán một giá trị hoàn toàn mới cho một biến đã tồn tại, Rust sẽ gọi `drop` và giải phóng bộ nhớ của giá trị ban đầu ngay lập tức. Ví dụ, hãy xét đoạn code này:

```rust
    let mut s = String::from("hello");
    s = String::from("ahoy");

    println!("{s}, world!");
```

Ban đầu chúng ta khai báo một biến `s` và gán nó vào một `String` có giá trị `"hello"`. Sau đó, chúng ta ngay lập tức tạo một `String` mới với giá trị `"ahoy"` và gán nó cho `s`. Tại thời điểm này, không còn gì tham chiếu tới giá trị ban đầu trên heap nữa. Hình 4-5 minh họa dữ liệu trên stack và heap lúc này:

![Một bảng biểu diễn giá trị chuỗi trên stack, trỏ tới phần dữ liệu chuỗi thứ hai (ahoy) trên heap, với dữ liệu chuỗi ban đầu (hello) bị tô xám vì không thể truy cập được nữa.](https://doc.rust-lang.org/stable/book/img/trpl04-05.svg)

Hình 4-5: Cách biểu diễn trong bộ nhớ sau khi giá trị ban đầu đã bị thay thế hoàn toàn

Do đó, chuỗi ban đầu lập tức ra khỏi scope. Rust sẽ chạy hàm `drop` trên nó và bộ nhớ của nó sẽ được giải phóng ngay. Khi chúng ta in giá trị ở cuối, nó sẽ là `"ahoy, world!"`.

#### Biến và dữ liệu tương tác qua clone (Variables and Data Interacting with Clone)

Nếu chúng ta *thực sự* muốn sao chép sâu dữ liệu trên heap của `String`, chứ không chỉ dữ liệu trên stack, chúng ta có thể dùng một method phổ biến tên là `clone`. Chúng ta sẽ thảo luận về cú pháp method trong Chương 5, nhưng vì method là một tính năng phổ biến trong nhiều ngôn ngữ lập trình, có lẽ bạn đã từng gặp chúng.

Đây là một ví dụ về method `clone` khi sử dụng:

```rust
    let s1 = String::from("hello");
    let s2 = s1.clone();

    println!("s1 = {s1}, s2 = {s2}");
```

Đoạn code này hoạt động hoàn toàn bình thường và tạo ra một cách tường minh hành vi được thể hiện trong Hình 4-3, nơi dữ liệu trên heap *thực sự* được sao chép.

Khi bạn thấy một lời gọi `clone`, bạn biết rằng có một đoạn code tùy ý nào đó đang được thực thi và đoạn code đó có thể tốn kém. Đó là một dấu hiệu trực quan cho thấy có điều gì đó khác biệt đang diễn ra.

#### Dữ liệu chỉ nằm trên stack: Copy (Stack-Only Data: Copy)

Còn một điểm tinh tế khác mà chúng ta chưa nói tới. Đoạn code dùng số nguyên này — một phần đã được trình bày trong Listing 4-2 — chạy được và hợp lệ:

```rust
    let x = 5;
    let y = x;

    println!("x = {x}, y = {y}");
```

Nhưng đoạn code này có vẻ mâu thuẫn với những gì chúng ta vừa học: Chúng ta không gọi `clone`, nhưng `x` vẫn hợp lệ và không bị move sang `y`.

Lý do là các kiểu như số nguyên có kích thước biết trước tại compile time được lưu hoàn toàn trên stack, nên việc tạo bản sao của các giá trị thực rất nhanh. Điều đó có nghĩa là không có lý do gì để chúng ta muốn `x` trở nên không hợp lệ sau khi tạo biến `y`. Nói cách khác, ở đây không có sự khác biệt giữa sao chép sâu và sao chép nông, nên việc gọi `clone` sẽ không làm gì khác so với sao chép nông thông thường, và chúng ta có thể bỏ nó đi.

Rust có một annotation đặc biệt gọi là trait `Copy` mà chúng ta có thể đặt lên các kiểu được lưu trên stack, như số nguyên (chúng ta sẽ nói thêm về trait trong [Chương 10](ch10-02-traits.md)). Nếu một kiểu implement trait `Copy`, các biến dùng kiểu đó sẽ không bị move, mà được sao chép một cách đơn giản, khiến chúng vẫn hợp lệ sau khi được gán cho một biến khác.

Rust sẽ không cho phép chúng ta gắn annotation `Copy` cho một kiểu nếu kiểu đó, hoặc bất kỳ thành phần nào của nó, đã implement trait `Drop`. Nếu kiểu đó cần một điều gì đó đặc biệt xảy ra khi giá trị ra khỏi scope và chúng ta thêm annotation `Copy` cho kiểu đó, chúng ta sẽ gặp lỗi compile-time. Để tìm hiểu cách thêm annotation `Copy` vào kiểu của bạn để implement trait này, hãy xem [“Các trait có thể derive”](appendix-03-derivable-traits.md) trong Phụ lục C.

Vậy, những kiểu nào implement trait `Copy`? Bạn có thể kiểm tra tài liệu của kiểu cụ thể để chắc chắn, nhưng theo quy tắc chung, bất kỳ nhóm giá trị scalar đơn giản nào cũng có thể implement `Copy`, còn bất cứ thứ gì đòi hỏi cấp phát hoặc là một dạng tài nguyên nào đó thì đều không thể implement `Copy`. Dưới đây là một số kiểu implement `Copy`:

- Tất cả các kiểu số nguyên, chẳng hạn `u32`.
- Kiểu Boolean, `bool`, với các giá trị `true` và `false`.
- Tất cả các kiểu số thực dấu phẩy động, chẳng hạn `f64`.
- Kiểu ký tự, `char`.
- Tuple, nếu chúng chỉ chứa các kiểu cũng implement `Copy`. Ví dụ, `(i32, i32)` implement `Copy`, nhưng `(i32, String)` thì không.

### Ownership và hàm (Ownership and Functions)

Cơ chế truyền một giá trị vào hàm tương tự như khi gán một giá trị cho biến. Truyền một biến vào hàm sẽ move hoặc copy, giống như phép gán. Listing 4-3 có một ví dụ với một số chú thích chỉ ra nơi các biến đi vào và ra khỏi scope.

Tên file: src/main.rs

```rust
fn main() {
    let s = String::from("hello");  // s comes into scope

    takes_ownership(s);             // s's value moves into the function...
                                    // ... and so is no longer valid here

    let x = 5;                      // x comes into scope

    makes_copy(x);                  // Because i32 implements the Copy trait,
                                    // x does NOT move into the function,
                                    // so it's okay to use x afterward.

} // Here, x goes out of scope, then s. However, because s's value was moved,
  // nothing special happens.

fn takes_ownership(some_string: String) { // some_string comes into scope
    println!("{some_string}");
} // Here, some_string goes out of scope and `drop` is called. The backing
  // memory is freed.

fn makes_copy(some_integer: i32) { // some_integer comes into scope
    println!("{some_integer}");
} // Here, some_integer goes out of scope. Nothing special happens.
```

[Listing 4-3](#listing-4-3): Các hàm với chú thích về ownership và scope

Nếu chúng ta cố dùng `s` sau lời gọi `takes_ownership`, Rust sẽ báo lỗi compile-time. Những kiểm tra tĩnh này bảo vệ chúng ta khỏi sai sót. Hãy thử thêm code vào `main` sử dụng `s` và `x` để xem bạn có thể dùng chúng ở đâu và các quy tắc ownership ngăn bạn làm vậy ở đâu.

### Giá trị trả về và scope (Return Values and Scope)

Việc trả về giá trị cũng có thể chuyển giao ownership. Listing 4-4 cho thấy một ví dụ về hàm trả về một giá trị nào đó, với các chú thích tương tự như trong Listing 4-3.

Tên file: src/main.rs

```rust
fn main() {
    let s1 = gives_ownership();        // gives_ownership moves its return
                                       // value into s1

    let s2 = String::from("hello");    // s2 comes into scope

    let s3 = takes_and_gives_back(s2); // s2 is moved into
                                       // takes_and_gives_back, which also
                                       // moves its return value into s3
} // Here, s3 goes out of scope and is dropped. s2 was moved, so nothing
  // happens. s1 goes out of scope and is dropped.

fn gives_ownership() -> String {       // gives_ownership will move its
                                       // return value into the function
                                       // that calls it

    let some_string = String::from("yours"); // some_string comes into scope

    some_string                        // some_string is returned and
                                       // moves out to the calling
                                       // function
}

// This function takes a String and returns a String.
fn takes_and_gives_back(a_string: String) -> String {
    // a_string comes into
    // scope

    a_string  // a_string is returned and moves out to the calling function
}
```

[Listing 4-4](#listing-4-4): Chuyển giao ownership của giá trị trả về

Ownership của một biến luôn tuân theo cùng một pattern: Gán một giá trị cho một biến khác sẽ move nó. Khi một biến chứa dữ liệu trên heap ra khỏi scope, giá trị sẽ được dọn dẹp bởi `drop` trừ khi ownership của dữ liệu đã được move sang một biến khác.

Mặc dù cách này hoạt động, việc nhận ownership rồi trả lại ownership với mọi hàm hơi tẻ nhạt. Nếu chúng ta muốn cho một hàm dùng một giá trị nhưng không nhận ownership thì sao? Thật phiền phức khi mọi thứ chúng ta truyền vào cũng cần được truyền trả lại nếu muốn dùng lại, bên cạnh bất kỳ dữ liệu nào phát sinh từ thân hàm mà chúng ta cũng có thể muốn trả về.

Rust cho phép chúng ta trả về nhiều giá trị bằng một tuple, như trong Listing 4-5.

Tên file: src/main.rs

```rust
fn main() {
    let s1 = String::from("hello");

    let (s2, len) = calculate_length(s1);

    println!("The length of '{s2}' is {len}.");
}

fn calculate_length(s: String) -> (String, usize) {
    let length = s.len(); // len() returns the length of a String

    (s, length)
}
```

[Listing 4-5](#listing-4-5): Trả lại ownership của tham số

Nhưng cách này quá rườm rà và tốn nhiều công sức cho một khái niệm lẽ ra phải phổ biến. May mắn cho chúng ta, Rust có một tính năng để dùng một giá trị mà không chuyển giao ownership: reference.
