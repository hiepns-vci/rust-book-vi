<!-- source: https://doc.rust-lang.org/stable/book/ch13-02-iterators.html -->

## Xử lý một chuỗi phần tử với Iterator

Iterator pattern cho phép bạn lần lượt thực hiện một tác vụ nào đó trên một chuỗi các phần tử. Một iterator chịu trách nhiệm về logic duyệt qua từng phần tử và xác định khi nào chuỗi đã kết thúc. Khi dùng iterator, bạn không phải tự cài đặt lại logic đó.

Trong Rust, iterator là *lazy* (lười), nghĩa là chúng không có tác dụng gì cho đến khi bạn gọi các method tiêu thụ (consume) iterator để dùng hết nó. Ví dụ, đoạn code trong Listing 13-10 tạo một iterator duyệt qua các phần tử trong vector `v1` bằng cách gọi method `iter` được định nghĩa trên `Vec<T>`. Bản thân đoạn code này không làm được gì hữu ích.

Tên file: src/main.rs

```rust
    let v1 = vec![1, 2, 3];

    let v1_iter = v1.iter();
```

[Listing 13-10](#listing-13-10): Tạo một iterator

Iterator được lưu trong biến `v1_iter`. Khi đã tạo được một iterator, chúng ta có thể dùng nó theo nhiều cách khác nhau. Trong Listing 3-5, chúng ta đã duyệt qua một mảng bằng vòng lặp `for` để thực thi một đoạn code trên từng phần tử của nó. Bên dưới, việc này đã ngầm tạo ra rồi tiêu thụ một iterator, nhưng cho đến giờ chúng ta vẫn lướt qua việc nó hoạt động chính xác như thế nào.

Trong ví dụ ở Listing 13-11, chúng ta tách việc tạo iterator ra khỏi việc dùng iterator trong vòng lặp `for`. Khi vòng lặp `for` được gọi với iterator trong `v1_iter`, mỗi phần tử trong iterator được dùng trong một lần lặp của vòng lặp, qua đó in ra từng giá trị.

Tên file: src/main.rs

```rust
    let v1 = vec![1, 2, 3];

    let v1_iter = v1.iter();

    for val in v1_iter {
        println!("Got: {val}");
    }
```

[Listing 13-11](#listing-13-11): Dùng một iterator trong vòng lặp `for`

Trong những ngôn ngữ mà thư viện chuẩn không cung cấp iterator, có lẽ bạn sẽ viết cùng chức năng này bằng cách khởi tạo một biến tại chỉ số 0, dùng biến đó làm chỉ số truy cập vào vector để lấy giá trị, và tăng giá trị của biến trong một vòng lặp cho đến khi nó đạt tới tổng số phần tử trong vector.

Iterator xử lý toàn bộ logic đó cho bạn, giảm bớt code lặp đi lặp lại mà bạn có thể làm sai. Iterator cho bạn sự linh hoạt hơn để dùng cùng một logic với nhiều loại chuỗi khác nhau, chứ không chỉ các cấu trúc dữ liệu mà bạn có thể truy cập theo chỉ số, như vector. Hãy cùng xem iterator làm điều đó như thế nào.

### Trait `Iterator` và method `next`

Mọi iterator đều implement một trait tên là `Iterator` được định nghĩa trong thư viện chuẩn. Định nghĩa của trait này trông như sau:

```rust
pub trait Iterator {
    type Item;

    fn next(&mut self) -> Option<Self::Item>;

    // methods with default implementations elided
}
```

Hãy để ý rằng định nghĩa này dùng một số cú pháp mới: `type Item` và `Self::Item`, chúng định nghĩa một associated type (kiểu liên kết) cho trait này. Chúng ta sẽ nói sâu về associated type trong Chương 20. Hiện tại, tất cả những gì bạn cần biết là đoạn code này nói rằng việc implement trait `Iterator` yêu cầu bạn cũng phải định nghĩa một type `Item`, và type `Item` này được dùng trong kiểu trả về của method `next`. Nói cách khác, type `Item` sẽ là type được trả về từ iterator.

Trait `Iterator` chỉ yêu cầu bên implement định nghĩa một method: method `next`, trả về mỗi lần một phần tử của iterator, được bọc trong `Some`, và khi việc duyệt kết thúc thì trả về `None`.

Chúng ta có thể gọi trực tiếp method `next` trên iterator; Listing 13-12 minh họa những giá trị được trả về từ các lần gọi `next` liên tiếp trên iterator được tạo từ vector.

Tên file: src/lib.rs

```rust
    #[test]
    fn iterator_demonstration() {
        let v1 = vec![1, 2, 3];

        let mut v1_iter = v1.iter();

        assert_eq!(v1_iter.next(), Some(&1));
        assert_eq!(v1_iter.next(), Some(&2));
        assert_eq!(v1_iter.next(), Some(&3));
        assert_eq!(v1_iter.next(), None);
    }
```

[Listing 13-12](#listing-13-12): Gọi method `next` trên một iterator

Lưu ý rằng chúng ta cần khai báo `v1_iter` là mutable: việc gọi method `next` trên một iterator làm thay đổi trạng thái bên trong mà iterator dùng để theo dõi xem nó đang ở đâu trong chuỗi. Nói cách khác, đoạn code này *tiêu thụ* (consume), hay dùng hết, iterator. Mỗi lần gọi `next` lại "ăn" mất một phần tử của iterator. Chúng ta không cần khai báo `v1_iter` là mutable khi dùng vòng lặp `for`, vì vòng lặp đã lấy ownership của `v1_iter` và biến nó thành mutable ở phía sau.

Cũng lưu ý rằng các giá trị chúng ta nhận được từ các lần gọi `next` là các immutable reference tới các giá trị trong vector. Method `iter` tạo ra một iterator duyệt qua các immutable reference. Nếu muốn tạo một iterator lấy ownership của `v1` và trả về các giá trị được sở hữu (owned value), chúng ta có thể gọi `into_iter` thay vì `iter`. Tương tự, nếu muốn duyệt qua các mutable reference, chúng ta có thể gọi `iter_mut` thay vì `iter`.

### Các method tiêu thụ iterator

Trait `Iterator` có nhiều method khác nhau với implementation mặc định do thư viện chuẩn cung cấp; bạn có thể tìm hiểu về các method này bằng cách xem tài liệu API của thư viện chuẩn cho trait `Iterator`. Một số method trong đó gọi method `next` trong định nghĩa của chúng, đó là lý do bạn bắt buộc phải implement method `next` khi implement trait `Iterator`.

Các method gọi `next` được gọi là *consuming adapter* (adapter tiêu thụ) vì việc gọi chúng sẽ dùng hết iterator. Một ví dụ là method `sum`, method này lấy ownership của iterator và duyệt qua các phần tử bằng cách gọi `next` lặp đi lặp lại, qua đó tiêu thụ iterator. Trong khi duyệt, nó cộng từng phần tử vào một tổng tích lũy và trả về tổng đó khi việc duyệt hoàn tất. Listing 13-13 có một test minh họa cách dùng method `sum`.

Tên file: src/lib.rs

```rust
    #[test]
    fn iterator_sum() {
        let v1 = vec![1, 2, 3];

        let v1_iter = v1.iter();

        let total: i32 = v1_iter.sum();

        assert_eq!(total, 6);
    }
```

[Listing 13-13](#listing-13-13): Gọi method `sum` để lấy tổng của tất cả phần tử trong iterator

Chúng ta không được phép dùng `v1_iter` sau lời gọi `sum`, vì `sum` lấy ownership của iterator mà chúng ta gọi nó trên đó.

### Các method tạo ra iterator khác

*Iterator adapter* là các method được định nghĩa trên trait `Iterator` mà không tiêu thụ iterator. Thay vào đó, chúng tạo ra các iterator khác bằng cách thay đổi một khía cạnh nào đó của iterator ban đầu.

Listing 13-14 cho thấy một ví dụ về việc gọi method iterator adapter `map`, method này nhận một closure để gọi trên từng phần tử khi các phần tử được duyệt qua. Method `map` trả về một iterator mới tạo ra các phần tử đã được biến đổi. Closure ở đây tạo ra một iterator mới, trong đó mỗi phần tử từ vector sẽ được tăng thêm 1.

Tên file: src/main.rs

```rust
    let v1: Vec<i32> = vec![1, 2, 3];

    v1.iter().map(|x| x + 1);
```

[Listing 13-14](#listing-13-14): Gọi iterator adapter `map` để tạo một iterator mới

Tuy nhiên, đoạn code này sinh ra một cảnh báo (warning):

```console
$ cargo run
   Compiling iterators v0.1.0 (file:///projects/iterators)
warning: unused `Map` that must be used
 --> src/main.rs:4:5
  |
4 |     v1.iter().map(|x| x + 1);
  |     ^^^^^^^^^^^^^^^^^^^^^^^^
  |
  = note: iterators are lazy and do nothing unless consumed
  = note: `#[warn(unused_must_use)]` (part of `#[warn(unused)]`) on by default
help: use `let _ = ...` to ignore the resulting value
  |
4 |     let _ = v1.iter().map(|x| x + 1);
  |     +++++++

warning: `iterators` (bin "iterators") generated 1 warning
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.47s
     Running `target/debug/iterators`
```

Đoạn code trong Listing 13-14 không làm gì cả; closure mà chúng ta chỉ định không bao giờ được gọi. Cảnh báo nhắc chúng ta lý do: iterator adapter là lazy, và chúng ta cần tiêu thụ iterator ở đây.

Để sửa cảnh báo này và tiêu thụ iterator, chúng ta sẽ dùng method `collect`, method mà chúng ta đã dùng với `env::args` trong Listing 12-1. Method này tiêu thụ iterator và gom các giá trị kết quả vào một kiểu dữ liệu collection.

Trong Listing 13-15, chúng ta gom các kết quả của việc duyệt qua iterator được trả về từ lời gọi `map` vào một vector. Vector này cuối cùng sẽ chứa từng phần tử từ vector ban đầu, đã được tăng thêm 1.

Tên file: src/main.rs

```rust
    let v1: Vec<i32> = vec![1, 2, 3];

    let v2: Vec<_> = v1.iter().map(|x| x + 1).collect();

    assert_eq!(v2, vec![2, 3, 4]);
```

[Listing 13-15](#listing-13-15): Gọi method `map` để tạo một iterator mới, rồi gọi method `collect` để tiêu thụ iterator mới đó và tạo ra một vector

Vì `map` nhận một closure, chúng ta có thể chỉ định bất kỳ thao tác nào muốn thực hiện trên từng phần tử. Đây là một ví dụ tuyệt vời về cách closure cho phép bạn tùy biến một hành vi nào đó trong khi vẫn tái sử dụng hành vi duyệt mà trait `Iterator` cung cấp.

Bạn có thể nối chuỗi nhiều lời gọi iterator adapter để thực hiện các thao tác phức tạp theo cách dễ đọc. Nhưng vì mọi iterator đều lazy, bạn phải gọi một trong các method consuming adapter để lấy kết quả từ các lời gọi iterator adapter.

### Closure capture môi trường của chúng

Nhiều iterator adapter nhận closure làm đối số, và thông thường các closure mà chúng ta truyền làm đối số cho iterator adapter sẽ là những closure capture (bắt giữ) môi trường của chúng.

Với ví dụ này, chúng ta sẽ dùng method `filter`, method nhận một closure. Closure nhận một phần tử từ iterator và trả về một `bool`. Nếu closure trả về `true`, giá trị đó sẽ được đưa vào iterator do `filter` tạo ra. Nếu closure trả về `false`, giá trị đó sẽ không được đưa vào.

Trong Listing 13-16, chúng ta dùng `filter` với một closure capture biến `shoe_size` từ môi trường của nó để duyệt qua một collection các instance của struct `Shoe`. Nó sẽ chỉ trả về những đôi giày có kích cỡ được chỉ định.

Tên file: src/lib.rs

```rust
#[derive(PartialEq, Debug)]
struct Shoe {
    size: u32,
    style: String,
}

fn shoes_in_size(shoes: Vec<Shoe>, shoe_size: u32) -> Vec<Shoe> {
    shoes.into_iter().filter(|s| s.size == shoe_size).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn filters_by_size() {
        let shoes = vec![
            Shoe {
                size: 10,
                style: String::from("sneaker"),
            },
            Shoe {
                size: 13,
                style: String::from("sandal"),
            },
            Shoe {
                size: 10,
                style: String::from("boot"),
            },
        ];

        let in_my_size = shoes_in_size(shoes, 10);

        assert_eq!(
            in_my_size,
            vec![
                Shoe {
                    size: 10,
                    style: String::from("sneaker")
                },
                Shoe {
                    size: 10,
                    style: String::from("boot")
                },
            ]
        );
    }
}
```

[Listing 13-16](#listing-13-16): Dùng method `filter` với một closure capture `shoe_size`

Hàm `shoes_in_size` nhận ownership của một vector giày và một kích cỡ giày làm tham số. Nó trả về một vector chỉ chứa những đôi giày có kích cỡ được chỉ định.

Trong thân hàm `shoes_in_size`, chúng ta gọi `into_iter` để tạo một iterator lấy ownership của vector. Sau đó, chúng ta gọi `filter` để biến đổi iterator đó thành một iterator mới chỉ chứa những phần tử mà closure trả về `true`.

Closure capture tham số `shoe_size` từ môi trường và so sánh giá trị đó với kích cỡ của từng đôi giày, chỉ giữ lại những đôi có kích cỡ được chỉ định. Cuối cùng, lời gọi `collect` gom các giá trị được trả về bởi iterator đã biến đổi vào một vector, và vector đó được hàm trả về.

Test cho thấy khi gọi `shoes_in_size`, chúng ta chỉ nhận lại những đôi giày có cùng kích cỡ với giá trị mà chúng ta đã chỉ định.
