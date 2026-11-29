<!-- source: https://doc.rust-lang.org/stable/book/ch10-00-generics.html -->

# Generic Types, Traits và Lifetimes

Mọi ngôn ngữ lập trình đều có công cụ để xử lý hiệu quả sự trùng lặp của các khái niệm. Trong Rust, một công cụ như vậy là *generics*: những thứ thay thế trừu tượng cho các type cụ thể hoặc các thuộc tính khác. Chúng ta có thể diễn đạt hành vi của generics hoặc cách chúng liên hệ với các generics khác mà không cần biết thứ gì sẽ nằm ở vị trí của chúng khi compile và chạy code.

Các hàm có thể nhận tham số thuộc một type generic nào đó, thay vì một type cụ thể như `i32` hay `String`, theo cùng cách mà chúng nhận các tham số có giá trị chưa biết để chạy cùng một đoạn code trên nhiều giá trị cụ thể. Thực tế, chúng ta đã dùng generics trong Chương 6 với `Option<T>`, trong Chương 8 với `Vec<T>` và `HashMap<K, V>`, và trong Chương 9 với `Result<T, E>`. Trong chương này, bạn sẽ khám phá cách định nghĩa các type, hàm và method của riêng mình với generics!

Trước tiên, chúng ta sẽ ôn lại cách tách (extract) một hàm để giảm trùng lặp code. Sau đó, chúng ta sẽ dùng cùng kỹ thuật đó để tạo một hàm generic từ hai hàm chỉ khác nhau ở type của tham số. Chúng ta cũng sẽ giải thích cách dùng các type generic trong định nghĩa struct và enum.

Sau đó, bạn sẽ học cách dùng trait để định nghĩa hành vi theo cách generic. Bạn có thể kết hợp trait với các type generic để ràng buộc một type generic chỉ chấp nhận những type có một hành vi cụ thể, thay vì bất kỳ type nào.

Cuối cùng, chúng ta sẽ thảo luận về *lifetimes*: một dạng generics cung cấp cho compiler thông tin về cách các reference liên hệ với nhau. Lifetimes cho phép chúng ta cung cấp cho compiler đủ thông tin về các giá trị được borrow để nó có thể đảm bảo các reference sẽ hợp lệ trong nhiều tình huống hơn so với khi không có sự trợ giúp của chúng ta.

## Loại bỏ trùng lặp bằng cách tách hàm

Generics cho phép chúng ta thay thế các type cụ thể bằng một placeholder (chỗ giữ chỗ) đại diện cho nhiều type để loại bỏ trùng lặp code. Trước khi đi sâu vào cú pháp generics, trước hết hãy xem cách loại bỏ trùng lặp theo cách không liên quan đến type generic, bằng cách tách ra một hàm thay thế các giá trị cụ thể bằng một placeholder đại diện cho nhiều giá trị. Sau đó, chúng ta sẽ áp dụng cùng kỹ thuật đó để tách ra một hàm generic! Bằng cách xem cách nhận ra code trùng lặp mà bạn có thể tách thành một hàm, bạn sẽ bắt đầu nhận ra code trùng lặp có thể dùng generics.

Chúng ta sẽ bắt đầu với chương trình ngắn trong Listing 10-1 tìm số lớn nhất trong một danh sách.

Tên file: src/main.rs

```rust
fn main() {
    let number_list = vec![34, 50, 25, 100, 65];

    let mut largest = &number_list[0];

    for number in &number_list {
        if number > largest {
            largest = number;
        }
    }

    println!("The largest number is {largest}");
}
```

[Listing 10-1](#listing-10-1): Tìm số lớn nhất trong một danh sách các số

Chúng ta lưu một danh sách các số nguyên trong biến `number_list` và đặt một reference tới số đầu tiên trong danh sách vào một biến tên là `largest`. Sau đó chúng ta duyệt qua tất cả các số trong danh sách, và nếu số hiện tại lớn hơn số được lưu trong `largest`, chúng ta thay thế reference trong biến đó. Tuy nhiên, nếu số hiện tại nhỏ hơn hoặc bằng số lớn nhất đã thấy cho đến giờ, biến không thay đổi, và code chuyển sang số tiếp theo trong danh sách. Sau khi xem xét hết tất cả các số trong danh sách, `largest` sẽ tham chiếu tới số lớn nhất, trong trường hợp này là 100.

Giờ chúng ta được giao nhiệm vụ tìm số lớn nhất trong hai danh sách số khác nhau. Để làm vậy, chúng ta có thể chọn sao chép code trong Listing 10-1 và dùng cùng logic ở hai nơi khác nhau trong chương trình, như trong Listing 10-2.

Tên file: src/main.rs

```rust
fn main() {
    let number_list = vec![34, 50, 25, 100, 65];

    let mut largest = &number_list[0];

    for number in &number_list {
        if number > largest {
            largest = number;
        }
    }

    println!("The largest number is {largest}");

    let number_list = vec![102, 34, 6000, 89, 54, 2, 43, 8];

    let mut largest = &number_list[0];

    for number in &number_list {
        if number > largest {
            largest = number;
        }
    }

    println!("The largest number is {largest}");
}
```

[Listing 10-2](#listing-10-2): Code tìm số lớn nhất trong *hai* danh sách số

Mặc dù đoạn code này chạy được, việc sao chép code rất tẻ nhạt và dễ gây lỗi. Chúng ta cũng phải nhớ cập nhật code ở nhiều chỗ khi muốn thay đổi nó.

Để loại bỏ sự trùng lặp này, chúng ta sẽ tạo một lớp trừu tượng bằng cách định nghĩa một hàm hoạt động trên bất kỳ danh sách số nguyên nào được truyền vào dưới dạng tham số. Giải pháp này làm code của chúng ta rõ ràng hơn và cho phép chúng ta diễn đạt khái niệm tìm số lớn nhất trong một danh sách một cách trừu tượng.

Trong Listing 10-3, chúng ta tách đoạn code tìm số lớn nhất thành một hàm tên là `largest`. Sau đó, chúng ta gọi hàm này để tìm số lớn nhất trong hai danh sách từ Listing 10-2. Chúng ta cũng có thể dùng hàm này cho bất kỳ danh sách giá trị `i32` nào khác mà chúng ta có thể có trong tương lai.

Tên file: src/main.rs

```rust
fn largest(list: &[i32]) -> &i32 {
    let mut largest = &list[0];

    for item in list {
        if item > largest {
            largest = item;
        }
    }

    largest
}

fn main() {
    let number_list = vec![34, 50, 25, 100, 65];

    let result = largest(&number_list);
    println!("The largest number is {result}");

    let number_list = vec![102, 34, 6000, 89, 54, 2, 43, 8];

    let result = largest(&number_list);
    println!("The largest number is {result}");
}
```

[Listing 10-3](#listing-10-3): Code đã được trừu tượng hóa để tìm số lớn nhất trong hai danh sách

Hàm `largest` có một tham số tên là `list`, đại diện cho bất kỳ slice cụ thể nào chứa các giá trị `i32` mà chúng ta có thể truyền vào hàm. Kết quả là, khi gọi hàm, code sẽ chạy trên các giá trị cụ thể mà chúng ta truyền vào.

Tóm lại, đây là các bước chúng ta đã thực hiện để thay đổi code từ Listing 10-2 sang Listing 10-3:

1. Xác định code trùng lặp.
2. Tách code trùng lặp vào thân hàm, và chỉ định đầu vào cũng như giá trị trả về của đoạn code đó trong signature của hàm.
3. Cập nhật hai chỗ code trùng lặp để gọi hàm thay thế.

Tiếp theo, chúng ta sẽ dùng chính các bước này với generics để giảm trùng lặp code. Giống như cách thân hàm có thể thao tác trên một `list` trừu tượng thay vì các giá trị cụ thể, generics cho phép code thao tác trên các type trừu tượng.

Ví dụ, giả sử chúng ta có hai hàm: một hàm tìm phần tử lớn nhất trong một slice các giá trị `i32` và một hàm tìm phần tử lớn nhất trong một slice các giá trị `char`. Làm thế nào để loại bỏ sự trùng lặp đó? Hãy cùng tìm hiểu!
