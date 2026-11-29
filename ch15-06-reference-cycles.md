<!-- source: https://doc.rust-lang.org/stable/book/ch15-06-reference-cycles.html -->

## Reference cycle có thể gây rò rỉ bộ nhớ

Các đảm bảo về an toàn bộ nhớ của Rust khiến việc vô tình tạo ra vùng nhớ không
bao giờ được dọn dẹp (gọi là *memory leak* — rò rỉ bộ nhớ) trở nên khó khăn,
nhưng không phải là bất khả thi. Ngăn chặn hoàn toàn memory leak không nằm trong
các đảm bảo của Rust, nghĩa là memory leak được coi là an toàn bộ nhớ trong
Rust. Chúng ta có thể thấy Rust cho phép memory leak bằng cách dùng `Rc<T>` và
`RefCell<T>`: Có thể tạo ra các reference mà ở đó các phần tử tham chiếu lẫn
nhau theo một vòng tròn (cycle). Điều này gây ra memory leak vì bộ đếm tham
chiếu của mỗi phần tử trong vòng sẽ không bao giờ về 0, và các giá trị sẽ không
bao giờ bị drop.

### Tạo một reference cycle

Hãy xem một reference cycle có thể xảy ra như thế nào và cách ngăn chặn nó, bắt
đầu với định nghĩa của enum `List` và một method `tail` trong Listing 15-25.

Tên file: src/main.rs

```rust
use crate::List::{Cons, Nil};
use std::cell::RefCell;
use std::rc::Rc;

#[derive(Debug)]
enum List {
    Cons(i32, RefCell<Rc<List>>),
    Nil,
}

impl List {
    fn tail(&self) -> Option<&RefCell<Rc<List>>> {
        match self {
            Cons(_, item) => Some(item),
            Nil => None,
        }
    }
}
```

[Listing 15-25](#listing-15-25): Một định nghĩa cons list chứa một `RefCell<T>` để chúng ta có thể sửa thứ mà một variant `Cons` đang tham chiếu tới

Chúng ta đang dùng một biến thể khác của định nghĩa `List` từ Listing 15-5.
Phần tử thứ hai trong variant `Cons` giờ là `RefCell<Rc<List>>`, nghĩa là thay
vì có khả năng sửa giá trị `i32` như đã làm trong Listing 15-24, chúng ta muốn
sửa giá trị `List` mà một variant `Cons` đang trỏ tới. Chúng ta cũng thêm một
method `tail` để thuận tiện truy cập phần tử thứ hai nếu có một variant `Cons`.

Trong Listing 15-26, chúng ta thêm một hàm `main` dùng các định nghĩa trong
Listing 15-25. Đoạn code này tạo một list trong `a` và một list trong `b` trỏ
tới list trong `a`. Sau đó, nó sửa list trong `a` để trỏ tới `b`, tạo ra một
reference cycle. Có các câu lệnh `println!` dọc đường để cho thấy bộ đếm tham
chiếu là bao nhiêu tại các thời điểm khác nhau trong quá trình này.

Tên file: src/main.rs

```rust
fn main() {
    let a = Rc::new(Cons(5, RefCell::new(Rc::new(Nil))));

    println!("a initial rc count = {}", Rc::strong_count(&a));
    println!("a next item = {:?}", a.tail());

    let b = Rc::new(Cons(10, RefCell::new(Rc::clone(&a))));

    println!("a rc count after b creation = {}", Rc::strong_count(&a));
    println!("b initial rc count = {}", Rc::strong_count(&b));
    println!("b next item = {:?}", b.tail());

    if let Some(link) = a.tail() {
        *link.borrow_mut() = Rc::clone(&b);
    }

    println!("b rc count after changing a = {}", Rc::strong_count(&b));
    println!("a rc count after changing a = {}", Rc::strong_count(&a));

    // Uncomment the next line to see that we have a cycle;
    // it will overflow the stack.
    // println!("a next item = {:?}", a.tail());
}
```

[Listing 15-26](#listing-15-26): Tạo một reference cycle gồm hai giá trị `List` trỏ tới nhau

Chúng ta tạo một instance `Rc<List>` chứa một giá trị `List` trong biến `a` với
list ban đầu là `5, Nil`. Sau đó chúng ta tạo một instance `Rc<List>` chứa một
giá trị `List` khác trong biến `b`, chứa giá trị `10` và trỏ tới list trong
`a`.

Chúng ta sửa `a` để nó trỏ tới `b` thay vì `Nil`, tạo ra một cycle. Chúng ta
làm điều đó bằng cách dùng method `tail` để lấy một reference tới
`RefCell<Rc<List>>` trong `a`, và đặt nó vào biến `link`. Sau đó, chúng ta dùng
method `borrow_mut` trên `RefCell<Rc<List>>` để đổi giá trị bên trong từ một
`Rc<List>` chứa giá trị `Nil` thành `Rc<List>` trong `b`.

Khi chạy đoạn code này, tạm thời giữ dòng `println!` cuối cùng ở dạng comment,
chúng ta sẽ nhận được output sau:

```console
$ cargo run
   Compiling cons-list v0.1.0 (file:///projects/cons-list)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.53s
     Running `target/debug/cons-list`
a initial rc count = 1
a next item = Some(RefCell { value: Nil })
a rc count after b creation = 2
b initial rc count = 1
b next item = Some(RefCell { value: Cons(5, RefCell { value: Nil }) })
b rc count after changing a = 2
a rc count after changing a = 2
```

Bộ đếm tham chiếu của các instance `Rc<List>` trong cả `a` và `b` đều là 2 sau
khi chúng ta đổi list trong `a` để trỏ tới `b`. Ở cuối `main`, Rust drop biến
`b`, làm giảm bộ đếm tham chiếu của instance `Rc<List>` của `b` từ 2 xuống 1.
Vùng nhớ mà `Rc<List>` có trên heap sẽ không bị drop tại thời điểm này vì bộ
đếm tham chiếu của nó là 1, không phải 0. Sau đó, Rust drop `a`, cũng làm giảm
bộ đếm tham chiếu của instance `Rc<List>` của `a` từ 2 xuống 1. Vùng nhớ của
instance này cũng không thể bị drop, vì instance `Rc<List>` kia vẫn tham chiếu
tới nó. Vùng nhớ được cấp phát cho list sẽ mãi mãi không được thu hồi. Để hình
dung reference cycle này, chúng ta đã tạo sơ đồ trong Hình 15-4.

![Một hình chữ nhật có nhãn 'a' trỏ tới một hình chữ nhật chứa số nguyên 5. Một hình chữ nhật có nhãn 'b' trỏ tới một hình chữ nhật chứa số nguyên 10. Hình chữ nhật chứa 5 trỏ tới hình chữ nhật chứa 10, và hình chữ nhật chứa 10 trỏ ngược lại hình chữ nhật chứa 5, tạo thành một vòng.](https://doc.rust-lang.org/stable/book/img/trpl15-04.svg)

Hình 15-4: Một reference cycle gồm list `a` và `b`
trỏ tới nhau

Nếu bạn bỏ comment dòng `println!` cuối cùng và chạy chương trình, Rust sẽ cố
in ra cycle này với `a` trỏ tới `b` trỏ tới `a`, cứ thế cho đến khi tràn stack
(stack overflow).

So với một chương trình thực tế, hậu quả của việc tạo reference cycle trong ví
dụ này không quá nghiêm trọng: Ngay sau khi tạo reference cycle, chương trình
kết thúc. Tuy nhiên, nếu một chương trình phức tạp hơn cấp phát nhiều bộ nhớ
trong một cycle và giữ nó trong thời gian dài, chương trình sẽ dùng nhiều bộ
nhớ hơn mức cần thiết và có thể làm quá tải hệ thống, khiến hệ thống cạn kiệt
bộ nhớ khả dụng.

Tạo reference cycle không phải là điều dễ làm, nhưng cũng không phải bất khả
thi. Nếu bạn có các giá trị `RefCell<T>` chứa các giá trị `Rc<T>` hoặc các tổ
hợp lồng nhau tương tự của các type có interior mutability và đếm tham chiếu,
bạn phải đảm bảo rằng mình không tạo ra cycle; bạn không thể trông cậy vào Rust
để bắt chúng. Tạo một reference cycle sẽ là một lỗi logic trong chương trình mà
bạn nên dùng test tự động, code review và các thực hành phát triển phần mềm khác
để giảm thiểu.

Một giải pháp khác để tránh reference cycle là tổ chức lại cấu trúc dữ liệu để
một số reference thể hiện ownership và một số reference thì không. Nhờ đó, bạn
có thể có các cycle tạo thành từ một số quan hệ ownership và một số quan hệ
không-ownership, và chỉ các quan hệ ownership mới ảnh hưởng tới việc một giá trị
có thể bị drop hay không. Trong Listing 15-25, chúng ta luôn muốn các variant
`Cons` sở hữu list của chúng, nên việc tổ chức lại cấu trúc dữ liệu là không
khả thi. Hãy xem một ví dụ dùng đồ thị gồm các nút cha và nút con để thấy khi
nào quan hệ không-ownership là cách phù hợp để ngăn reference cycle.

### Ngăn chặn reference cycle bằng `Weak<T>`

Cho đến giờ, chúng ta đã minh họa rằng gọi `Rc::clone` làm tăng `strong_count`
của một instance `Rc<T>`, và một instance `Rc<T>` chỉ được dọn dẹp nếu
`strong_count` của nó bằng 0. Bạn cũng có thể tạo một weak reference (tham
chiếu yếu) tới giá trị bên trong một instance `Rc<T>` bằng cách gọi
`Rc::downgrade` và truyền vào một reference tới `Rc<T>`. *Strong reference*
(tham chiếu mạnh) là cách bạn chia sẻ ownership của một instance `Rc<T>`. *Weak
reference* không thể hiện quan hệ ownership, và bộ đếm của chúng không ảnh
hưởng tới thời điểm một instance `Rc<T>` được dọn dẹp. Chúng sẽ không gây ra
reference cycle, vì bất kỳ cycle nào có liên quan tới weak reference sẽ bị phá
vỡ ngay khi bộ đếm strong reference của các giá trị liên quan bằng 0.

Khi gọi `Rc::downgrade`, bạn nhận được một smart pointer có type `Weak<T>`.
Thay vì tăng `strong_count` trong instance `Rc<T>` thêm 1, việc gọi
`Rc::downgrade` tăng `weak_count` thêm 1. Type `Rc<T>` dùng `weak_count` để
theo dõi có bao nhiêu reference `Weak<T>` đang tồn tại, tương tự như
`strong_count`. Điểm khác biệt là instance `Rc<T>` vẫn có thể được dọn dẹp dù
`weak_count` chưa bằng 0.

Vì giá trị mà `Weak<T>` tham chiếu tới có thể đã bị drop, để làm bất cứ điều gì
với giá trị mà một `Weak<T>` đang trỏ tới, bạn phải đảm bảo giá trị đó vẫn tồn
tại. Làm điều này bằng cách gọi method `upgrade` trên một instance `Weak<T>`,
method này sẽ trả về một `Option<Rc<T>>`. Bạn sẽ nhận kết quả `Some` nếu giá
trị `Rc<T>` chưa bị drop và kết quả `None` nếu giá trị `Rc<T>` đã bị drop. Vì
`upgrade` trả về một `Option<Rc<T>>`, Rust sẽ đảm bảo rằng trường hợp `Some` và
trường hợp `None` đều được xử lý, và sẽ không có con trỏ không hợp lệ nào.

Làm ví dụ, thay vì dùng một list mà các phần tử chỉ biết về phần tử kế tiếp,
chúng ta sẽ tạo một cây (tree) mà các phần tử biết về các phần tử con *và* các
phần tử cha của chúng.

#### Tạo một cấu trúc dữ liệu cây

Để bắt đầu, chúng ta sẽ xây dựng một cây với các nút biết về các nút con của
chúng. Chúng ta sẽ tạo một struct tên là `Node` chứa giá trị `i32` của riêng nó
cũng như các reference tới các giá trị `Node` con:

Tên file: src/main.rs

```rust
use std::cell::RefCell;
use std::rc::Rc;

#[derive(Debug)]
struct Node {
    value: i32,
    children: RefCell<Vec<Rc<Node>>>,
}
```

Chúng ta muốn một `Node` sở hữu các nút con của nó, và muốn chia sẻ ownership
đó với các biến để có thể truy cập trực tiếp từng `Node` trong cây. Để làm
điều này, chúng ta định nghĩa các phần tử `Vec<T>` là các giá trị có type
`Rc<Node>`. Chúng ta cũng muốn sửa đổi xem những nút nào là con của một nút
khác, nên chúng ta có một `RefCell<T>` trong `children` bao quanh
`Vec<Rc<Node>>`.

Tiếp theo, chúng ta sẽ dùng định nghĩa struct này và tạo một instance `Node`
tên là `leaf` với giá trị `3` và không có nút con, cùng một instance khác tên
là `branch` với giá trị `5` và có `leaf` là một trong các nút con, như trong
Listing 15-27.

Tên file: src/main.rs

```rust
fn main() {
    let leaf = Rc::new(Node {
        value: 3,
        children: RefCell::new(vec![]),
    });

    let branch = Rc::new(Node {
        value: 5,
        children: RefCell::new(vec![Rc::clone(&leaf)]),
    });
}
```

[Listing 15-27](#listing-15-27): Tạo một nút `leaf` không có nút con và một nút `branch` có `leaf` là một trong các nút con

Chúng ta clone `Rc<Node>` trong `leaf` và lưu nó vào `branch`, nghĩa là `Node`
trong `leaf` giờ có hai owner: `leaf` và `branch`. Chúng ta có thể đi từ
`branch` tới `leaf` thông qua `branch.children`, nhưng không có cách nào đi từ
`leaf` tới `branch`. Lý do là `leaf` không có reference tới `branch` và không
biết rằng chúng có liên quan với nhau. Chúng ta muốn `leaf` biết rằng `branch`
là nút cha của nó. Chúng ta sẽ làm điều đó tiếp theo.

#### Thêm reference từ nút con tới nút cha

Để nút con biết về nút cha của nó, chúng ta cần thêm một field `parent` vào
định nghĩa struct `Node`. Rắc rối nằm ở việc quyết định type của `parent` nên
là gì. Chúng ta biết nó không thể chứa một `Rc<T>`, vì điều đó sẽ tạo ra một
reference cycle với `leaf.parent` trỏ tới `branch` và `branch.children` trỏ tới
`leaf`, khiến các giá trị `strong_count` của chúng không bao giờ bằng 0.

Nghĩ về các mối quan hệ theo một cách khác, một nút cha nên sở hữu các nút con
của nó: Nếu một nút cha bị drop, các nút con của nó cũng nên bị drop. Tuy
nhiên, một nút con không nên sở hữu nút cha của nó: Nếu chúng ta drop một nút
con, nút cha vẫn nên tồn tại. Đây chính là trường hợp dành cho weak reference!

Vì vậy, thay vì `Rc<T>`, chúng ta sẽ cho type của `parent` dùng `Weak<T>`, cụ
thể là một `RefCell<Weak<Node>>`. Giờ định nghĩa struct `Node` của chúng ta
trông như thế này:

Tên file: src/main.rs

```rust
use std::cell::RefCell;
use std::rc::{Rc, Weak};

#[derive(Debug)]
struct Node {
    value: i32,
    parent: RefCell<Weak<Node>>,
    children: RefCell<Vec<Rc<Node>>>,
}
```

Một nút sẽ có thể tham chiếu tới nút cha của nó nhưng không sở hữu nút cha.
Trong Listing 15-28, chúng ta cập nhật `main` để dùng định nghĩa mới này, nhờ
đó nút `leaf` sẽ có cách để tham chiếu tới nút cha của nó, `branch`.

Tên file: src/main.rs

```rust
fn main() {
    let leaf = Rc::new(Node {
        value: 3,
        parent: RefCell::new(Weak::new()),
        children: RefCell::new(vec![]),
    });

    println!("leaf parent = {:?}", leaf.parent.borrow().upgrade());

    let branch = Rc::new(Node {
        value: 5,
        parent: RefCell::new(Weak::new()),
        children: RefCell::new(vec![Rc::clone(&leaf)]),
    });

    *leaf.parent.borrow_mut() = Rc::downgrade(&branch);

    println!("leaf parent = {:?}", leaf.parent.borrow().upgrade());
}
```

[Listing 15-28](#listing-15-28): Một nút `leaf` với một weak reference tới nút cha của nó, `branch`

Việc tạo nút `leaf` trông tương tự Listing 15-27, ngoại trừ field `parent`:
`leaf` bắt đầu mà không có nút cha, nên chúng ta tạo một instance reference
`Weak<Node>` mới, rỗng.

Tại thời điểm này, khi cố lấy một reference tới nút cha của `leaf` bằng method
`upgrade`, chúng ta nhận được giá trị `None`. Chúng ta thấy điều này trong
output của câu lệnh `println!` đầu tiên:

```text
leaf parent = None
```

Khi tạo nút `branch`, nó cũng sẽ có một reference `Weak<Node>` mới trong field
`parent` vì `branch` không có nút cha. Chúng ta vẫn có `leaf` là một trong các
nút con của `branch`. Một khi đã có instance `Node` trong `branch`, chúng ta có
thể sửa `leaf` để cho nó một reference `Weak<Node>` tới nút cha. Chúng ta dùng
method `borrow_mut` trên `RefCell<Weak<Node>>` trong field `parent` của `leaf`,
rồi dùng hàm `Rc::downgrade` để tạo một reference `Weak<Node>` tới `branch` từ
`Rc<Node>` trong `branch`.

Khi in nút cha của `leaf` lần nữa, lần này chúng ta sẽ nhận được một variant
`Some` chứa `branch`: Giờ `leaf` đã có thể truy cập nút cha của nó! Khi in
`leaf`, chúng ta cũng tránh được cycle mà cuối cùng dẫn tới stack overflow như
trong Listing 15-26; các reference `Weak<Node>` được in ra là `(Weak)`:

```text
leaf parent = Some(Node { value: 5, parent: RefCell { value: (Weak) },
children: RefCell { value: [Node { value: 3, parent: RefCell { value: (Weak) },
children: RefCell { value: [] } }] } })
```

Việc không có output vô hạn cho thấy đoạn code này không tạo ra reference
cycle. Chúng ta cũng có thể biết điều này bằng cách xem các giá trị nhận được
khi gọi `Rc::strong_count` và `Rc::weak_count`.

#### Trực quan hóa sự thay đổi của `strong_count` và `weak_count`

Hãy xem các giá trị `strong_count` và `weak_count` của các instance `Rc<Node>`
thay đổi như thế nào bằng cách tạo một scope bên trong mới và chuyển việc tạo
`branch` vào scope đó. Làm như vậy, chúng ta có thể thấy điều gì xảy ra khi
`branch` được tạo rồi bị drop khi nó ra khỏi scope. Các thay đổi được trình bày
trong Listing 15-29.

Tên file: src/main.rs

```rust
fn main() {
    let leaf = Rc::new(Node {
        value: 3,
        parent: RefCell::new(Weak::new()),
        children: RefCell::new(vec![]),
    });

    println!(
        "leaf strong = {}, weak = {}",
        Rc::strong_count(&leaf),
        Rc::weak_count(&leaf),
    );

    {
        let branch = Rc::new(Node {
            value: 5,
            parent: RefCell::new(Weak::new()),
            children: RefCell::new(vec![Rc::clone(&leaf)]),
        });

        *leaf.parent.borrow_mut() = Rc::downgrade(&branch);

        println!(
            "branch strong = {}, weak = {}",
            Rc::strong_count(&branch),
            Rc::weak_count(&branch),
        );

        println!(
            "leaf strong = {}, weak = {}",
            Rc::strong_count(&leaf),
            Rc::weak_count(&leaf),
        );
    }

    println!("leaf parent = {:?}", leaf.parent.borrow().upgrade());
    println!(
        "leaf strong = {}, weak = {}",
        Rc::strong_count(&leaf),
        Rc::weak_count(&leaf),
    );
}
```

[Listing 15-29](#listing-15-29): Tạo `branch` trong một scope bên trong và kiểm tra bộ đếm strong reference và weak reference

Sau khi `leaf` được tạo, `Rc<Node>` của nó có strong count là 1 và weak count
là 0. Trong scope bên trong, chúng ta tạo `branch` và liên kết nó với `leaf`,
tại thời điểm đó khi in các bộ đếm, `Rc<Node>` trong `branch` sẽ có strong
count là 1 và weak count là 1 (do `leaf.parent` trỏ tới `branch` bằng một
`Weak<Node>`). Khi in các bộ đếm trong `leaf`, chúng ta sẽ thấy nó có strong
count là 2 vì `branch` giờ có một bản clone của `Rc<Node>` của `leaf` được lưu
trong `branch.children`, nhưng vẫn có weak count là 0.

Khi scope bên trong kết thúc, `branch` ra khỏi scope và strong count của
`Rc<Node>` giảm về 0, nên `Node` của nó bị drop. Weak count bằng 1 từ
`leaf.parent` không ảnh hưởng gì tới việc `Node` có bị drop hay không, nên
chúng ta không bị memory leak nào cả!

Nếu cố truy cập nút cha của `leaf` sau khi scope kết thúc, chúng ta sẽ lại nhận
được `None`. Ở cuối chương trình, `Rc<Node>` trong `leaf` có strong count là 1
và weak count là 0 vì biến `leaf` giờ lại là reference duy nhất tới `Rc<Node>`.

Toàn bộ logic quản lý các bộ đếm và việc drop giá trị đều được tích hợp sẵn
trong `Rc<T>` và `Weak<T>` cùng các implementation trait `Drop` của chúng. Bằng
cách chỉ định rằng quan hệ từ nút con tới nút cha nên là một reference `Weak<T>`
trong định nghĩa của `Node`, bạn có thể cho các nút cha trỏ tới các nút con và
ngược lại mà không tạo ra reference cycle và memory leak.

## Tổng kết

Chương này đã trình bày cách dùng smart pointer để có được những đảm bảo và
đánh đổi khác với những gì Rust đưa ra mặc định với reference thông thường.
Type `Box<T>` có kích thước đã biết và trỏ tới dữ liệu được cấp phát trên heap.
Type `Rc<T>` theo dõi số lượng reference tới dữ liệu trên heap để dữ liệu có thể
có nhiều owner. Type `RefCell<T>` với interior mutability của nó cho chúng ta
một type có thể dùng khi cần một type immutable nhưng lại cần thay đổi một giá
trị bên trong của type đó; nó cũng áp đặt các quy tắc borrowing tại runtime
thay vì tại compile time.

Chương này cũng đã bàn về các trait `Deref` và `Drop`, những trait mang lại rất
nhiều chức năng cho smart pointer. Chúng ta đã khám phá reference cycle có thể
gây ra memory leak và cách ngăn chặn chúng bằng `Weak<T>`.

Nếu chương này đã khơi gợi sự hứng thú của bạn và bạn muốn tự implement smart
pointer của riêng mình, hãy xem [“The Rustonomicon”](https://doc.rust-lang.org/stable/nomicon/index.html) để
có thêm thông tin hữu ích.

Tiếp theo, chúng ta sẽ nói về concurrency trong Rust. Bạn thậm chí sẽ được học
về một vài smart pointer mới.
