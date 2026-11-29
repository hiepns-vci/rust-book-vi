<!-- source: https://doc.rust-lang.org/stable/book/ch12-02-reading-a-file.html -->

## Đọc một file

Bây giờ chúng ta sẽ thêm chức năng đọc file được chỉ định trong đối số
`file_path`. Trước tiên, ta cần một file mẫu để thử nghiệm: chúng ta sẽ dùng một
file có một lượng nhỏ văn bản trải trên nhiều dòng với một vài từ lặp lại. Listing
12-3 có một bài thơ của Emily Dickinson rất phù hợp! Hãy tạo một file tên
*poem.txt* ở cấp gốc của dự án, và nhập vào bài thơ “I’m Nobody! Who are you?”

Tên file: poem.txt

```text
I'm nobody! Who are you?
Are you nobody, too?
Then there's a pair of us - don't tell!
They'd banish us, you know.

How dreary to be somebody!
How public, like a frog
To tell your name the livelong day
To an admiring bog!
```

[Listing 12-3](#listing-12-3): Một bài thơ của Emily Dickinson là một trường hợp thử nghiệm tốt.

Khi đã có văn bản, hãy sửa *src/main.rs* và thêm code để đọc file, như trong
Listing 12-4.

Tên file: src/main.rs

```rust
use std::env;
use std::fs;

fn main() {
    // --snip--
    println!("In file {file_path}");

    let contents = fs::read_to_string(file_path)
        .expect("Should have been able to read the file");

    println!("With text:\n{contents}");
}
```

[Listing 12-4](#listing-12-4): Đọc nội dung của file được chỉ định bởi đối số thứ hai

Đầu tiên, chúng ta đưa vào một phần liên quan của thư viện chuẩn bằng một câu
lệnh `use`: ta cần `std::fs` để xử lý file.

Trong `main`, câu lệnh mới `fs::read_to_string` nhận `file_path`, mở file đó, và
trả về một giá trị có type `std::io::Result<String>` chứa nội dung của file.

Sau đó, chúng ta lại thêm một câu lệnh `println!` tạm thời để in ra giá trị của
`contents` sau khi file được đọc, nhờ vậy ta có thể kiểm tra rằng chương trình
đến giờ vẫn đang hoạt động đúng.

Hãy chạy code này với một chuỗi bất kỳ làm đối số dòng lệnh thứ nhất (vì chúng ta
chưa triển khai phần tìm kiếm) và file *poem.txt* làm đối số thứ hai:

```console
$ cargo run -- the poem.txt
   Compiling minigrep v0.1.0 (file:///projects/minigrep)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.0s
     Running `target/debug/minigrep the poem.txt`
Searching for the
In file poem.txt
With text:
I'm nobody! Who are you?
Are you nobody, too?
Then there's a pair of us - don't tell!
They'd banish us, you know.

How dreary to be somebody!
How public, like a frog
To tell your name the livelong day
To an admiring bog!
```

Tuyệt! Code đã đọc và sau đó in ra nội dung của file. Nhưng code này có một vài
khuyết điểm. Hiện tại, hàm `main` đang gánh nhiều trách nhiệm: nói chung, các hàm
sẽ rõ ràng và dễ bảo trì hơn nếu mỗi hàm chỉ chịu trách nhiệm cho một ý tưởng duy
nhất. Vấn đề còn lại là chúng ta chưa xử lý lỗi tốt như có thể. Chương trình vẫn
còn nhỏ nên những khuyết điểm này chưa phải vấn đề lớn, nhưng khi chương trình
lớn dần, sẽ càng khó sửa chúng một cách gọn gàng. Bắt đầu refactor sớm khi phát
triển chương trình là một thói quen tốt, vì refactor một lượng code nhỏ dễ hơn
nhiều. Chúng ta sẽ làm điều đó ngay sau đây.
