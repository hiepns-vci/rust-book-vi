<!-- source: https://doc.rust-lang.org/stable/book/ch21-01-single-threaded.html -->

## Xây dựng một web server đơn luồng (single-threaded)

Chúng ta sẽ bắt đầu bằng việc làm cho một web server đơn luồng hoạt động. Trước
khi bắt đầu, hãy điểm qua nhanh các giao thức liên quan đến việc xây dựng web
server. Chi tiết của các giao thức này nằm ngoài phạm vi cuốn sách, nhưng một cái
nhìn tổng quan ngắn gọn sẽ cung cấp cho bạn thông tin cần thiết.

Hai giao thức chính liên quan đến web server là *Hypertext Transfer Protocol*
*(HTTP)* và *Transmission Control Protocol* *(TCP)*. Cả hai giao thức đều là giao
thức *request-response* (yêu cầu - phản hồi), nghĩa là một *client* khởi tạo các
request và một *server* lắng nghe các request đó rồi cung cấp response cho
client. Nội dung của các request và response đó được định nghĩa bởi các giao
thức.

TCP là giao thức cấp thấp hơn, mô tả chi tiết cách thông tin đi từ server này
sang server khác nhưng không quy định thông tin đó là gì. HTTP được xây dựng trên
TCP bằng cách định nghĩa nội dung của request và response. Về mặt kỹ thuật, có
thể dùng HTTP với các giao thức khác, nhưng trong đại đa số trường hợp, HTTP gửi
dữ liệu của nó qua TCP. Chúng ta sẽ làm việc với các byte thô (raw bytes) của
request và response TCP và HTTP.

### Lắng nghe kết nối TCP

Web server của chúng ta cần lắng nghe một kết nối TCP, nên đó là phần đầu tiên
chúng ta sẽ làm. Thư viện chuẩn cung cấp một module `std::net` cho phép chúng ta
làm điều này. Hãy tạo một dự án mới theo cách thông thường:

```console
$ cargo new hello
     Created binary (application) `hello` project
$ cd hello
```

Giờ hãy nhập đoạn code trong Listing 21-1 vào *src/main.rs* để bắt đầu. Đoạn code
này sẽ lắng nghe tại địa chỉ cục bộ `127.0.0.1:7878` để chờ các TCP stream đến.
Khi nhận được một stream đến, nó sẽ in ra `Connection established!`.

Tên file: src/main.rs

```rust
use std::net::TcpListener;

fn main() {
    let listener = TcpListener::bind("127.0.0.1:7878").unwrap();

    for stream in listener.incoming() {
        let stream = stream.unwrap();

        println!("Connection established!");
    }
}
```

[Listing 21-1](#listing-21-1): Lắng nghe các stream đến và in ra một thông báo khi nhận được một stream

Dùng `TcpListener`, chúng ta có thể lắng nghe các kết nối TCP tại địa chỉ
`127.0.0.1:7878`. Trong địa chỉ này, phần trước dấu hai chấm là một địa chỉ IP
đại diện cho máy tính của bạn (địa chỉ này giống nhau trên mọi máy tính và không
đại diện riêng cho máy tính của các tác giả), còn `7878` là cổng (port). Chúng
tôi chọn cổng này vì hai lý do: HTTP thường không được chấp nhận trên cổng này,
nên server của chúng ta khó có khả năng xung đột với bất kỳ web server nào khác
mà bạn có thể đang chạy trên máy, và 7878 là chữ *rust* khi gõ trên bàn phím điện
thoại.

Hàm `bind` trong tình huống này hoạt động giống hàm `new` ở chỗ nó sẽ trả về một
instance `TcpListener` mới. Hàm này được gọi là `bind` vì trong lĩnh vực mạng,
việc kết nối tới một cổng để lắng nghe được gọi là “binding to a port” (gắn vào
một cổng).

Hàm `bind` trả về một `Result<T, E>`, cho biết việc binding có thể thất bại, ví
dụ, nếu chúng ta chạy hai instance của chương trình và do đó có hai chương trình
cùng lắng nghe một cổng. Vì chúng ta đang viết một server cơ bản chỉ với mục đích
học tập, chúng ta sẽ không bận tâm đến việc xử lý những loại lỗi này; thay vào
đó, chúng ta dùng `unwrap` để dừng chương trình nếu có lỗi xảy ra.

Method `incoming` trên `TcpListener` trả về một iterator cho chúng ta một chuỗi
các stream (cụ thể hơn là các stream type `TcpStream`). Một *stream* đơn lẻ đại
diện cho một kết nối đang mở giữa client và server. *Connection* (kết nối) là tên
gọi cho toàn bộ quá trình request và response, trong đó client kết nối tới
server, server tạo ra một response, và server đóng kết nối. Do đó, chúng ta sẽ
đọc từ `TcpStream` để xem client đã gửi gì rồi ghi response của mình vào stream
để gửi dữ liệu trở lại client. Nhìn chung, vòng lặp `for` này sẽ lần lượt xử lý
từng kết nối và tạo ra một loạt stream để chúng ta xử lý.

Hiện tại, việc xử lý stream của chúng ta chỉ gồm gọi `unwrap` để kết thúc chương
trình nếu stream có lỗi; nếu không có lỗi, chương trình in ra một thông báo.
Chúng ta sẽ thêm chức năng cho trường hợp thành công trong listing tiếp theo. Lý
do chúng ta có thể nhận lỗi từ method `incoming` khi một client kết nối tới
server là vì chúng ta thực ra không duyệt qua các kết nối. Thay vào đó, chúng ta
đang duyệt qua các *lần thử kết nối* (connection attempts). Kết nối có thể không
thành công vì nhiều lý do, nhiều trong số đó phụ thuộc vào hệ điều hành. Ví dụ,
nhiều hệ điều hành có giới hạn số lượng kết nối mở đồng thời mà chúng có thể hỗ
trợ; các lần thử kết nối mới vượt quá con số đó sẽ tạo ra lỗi cho đến khi một số
kết nối đang mở được đóng lại.

Hãy thử chạy đoạn code này! Gọi `cargo run` trong terminal rồi tải
*127.0.0.1:7878* trong trình duyệt web. Trình duyệt sẽ hiển thị một thông báo lỗi
kiểu như “Connection reset” vì server hiện chưa gửi lại dữ liệu nào. Nhưng khi
nhìn vào terminal, bạn sẽ thấy vài thông báo được in ra khi trình duyệt kết nối
tới server!

```text
     Running `target/debug/hello`
Connection established!
Connection established!
Connection established!
```

Đôi khi bạn sẽ thấy nhiều thông báo được in ra cho một request của trình duyệt;
lý do có thể là trình duyệt đang gửi request lấy trang cũng như request lấy các
tài nguyên khác, chẳng hạn icon *favicon.ico* xuất hiện trên tab trình duyệt.

Cũng có thể là trình duyệt đang cố kết nối tới server nhiều lần vì server không
phản hồi bất kỳ dữ liệu nào. Khi `stream` ra khỏi scope và bị drop ở cuối vòng
lặp, kết nối được đóng lại như một phần của implementation `drop`. Trình duyệt
đôi khi xử lý các kết nối đã đóng bằng cách thử lại, vì vấn đề có thể chỉ là tạm
thời.

Trình duyệt đôi khi cũng mở nhiều kết nối tới server mà không gửi request nào, để
nếu sau đó chúng *thực sự* gửi request, các request đó có thể diễn ra nhanh hơn.
Khi điều này xảy ra, server của chúng ta sẽ thấy từng kết nối, bất kể có request
nào trên kết nối đó hay không. Ví dụ, nhiều phiên bản trình duyệt dựa trên Chrome
làm điều này; bạn có thể tắt tối ưu hóa đó bằng cách dùng chế độ duyệt web riêng
tư hoặc dùng một trình duyệt khác.

Điều quan trọng là chúng ta đã lấy được thành công một handle tới một kết nối
TCP!

Hãy nhớ dừng chương trình bằng cách nhấn `ctrl`-`C` khi bạn đã chạy xong một phiên
bản code cụ thể. Sau đó, khởi động lại chương trình bằng lệnh `cargo run` sau mỗi
lần thay đổi code để đảm bảo bạn đang chạy code mới nhất.

### Đọc request

Hãy implement chức năng đọc request từ trình duyệt! Để tách biệt hai mối quan tâm
là trước tiên lấy một kết nối rồi sau đó thực hiện hành động nào đó với kết nối,
chúng ta sẽ bắt đầu một hàm mới để xử lý kết nối. Trong hàm `handle_connection`
mới này, chúng ta sẽ đọc dữ liệu từ TCP stream và in ra để có thể thấy dữ liệu
được gửi từ trình duyệt. Hãy sửa code thành như Listing 21-2.

Tên file: src/main.rs

```rust
use std::{
    io::{BufReader, prelude::*},
    net::{TcpListener, TcpStream},
};

fn main() {
    let listener = TcpListener::bind("127.0.0.1:7878").unwrap();

    for stream in listener.incoming() {
        let stream = stream.unwrap();

        handle_connection(stream);
    }
}

fn handle_connection(mut stream: TcpStream) {
    let buf_reader = BufReader::new(&stream);
    let http_request: Vec<_> = buf_reader
        .lines()
        .map(|result| result.unwrap())
        .take_while(|line| !line.is_empty())
        .collect();

    println!("Request: {http_request:#?}");
}
```

[Listing 21-2](#listing-21-2): Đọc từ `TcpStream` và in dữ liệu ra

Chúng ta đưa `std::io::BufReader` và `std::io::prelude` vào scope để truy cập các
trait và type cho phép đọc từ và ghi vào stream. Trong vòng lặp `for` của hàm
`main`, thay vì in ra thông báo rằng đã tạo được kết nối, giờ chúng ta gọi hàm
`handle_connection` mới và truyền `stream` cho nó.

Trong hàm `handle_connection`, chúng ta tạo một instance `BufReader` mới bọc một
reference tới `stream`. `BufReader` thêm bộ đệm (buffering) bằng cách quản lý các
lời gọi tới các method của trait `std::io::Read` cho chúng ta.

Chúng ta tạo một biến tên `http_request` để thu thập các dòng của request mà
trình duyệt gửi tới server. Chúng ta cho biết muốn thu thập các dòng này vào một
vector bằng cách thêm chú thích type `Vec<_>`.

`BufReader` implement trait `std::io::BufRead`, trait này cung cấp method
`lines`. Method `lines` trả về một iterator gồm các
`Result<String, std::io::Error>` bằng cách tách luồng dữ liệu mỗi khi gặp một
byte xuống dòng. Để lấy từng `String`, chúng ta `map` và `unwrap` từng `Result`.
`Result` có thể là lỗi nếu dữ liệu không phải UTF-8 hợp lệ hoặc nếu có vấn đề khi
đọc từ stream. Một lần nữa, một chương trình production nên xử lý các lỗi này một
cách khéo léo hơn, nhưng để đơn giản, chúng ta chọn dừng chương trình trong
trường hợp lỗi.

Trình duyệt báo hiệu kết thúc một HTTP request bằng cách gửi hai ký tự xuống dòng
liên tiếp, nên để lấy một request từ stream, chúng ta lấy các dòng cho đến khi
gặp một dòng là chuỗi rỗng. Sau khi đã thu thập các dòng vào vector, chúng ta in
chúng ra bằng định dạng pretty debug để có thể xem các chỉ dẫn mà trình duyệt web
đang gửi tới server.

Hãy thử đoạn code này! Khởi động chương trình và gửi request từ trình duyệt web
một lần nữa. Lưu ý rằng chúng ta vẫn sẽ nhận một trang lỗi trên trình duyệt,
nhưng output của chương trình trong terminal giờ sẽ trông tương tự như sau:

```console
$ cargo run
   Compiling hello v0.1.0 (file:///projects/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.42s
     Running `target/debug/hello`
Request: [
    "GET / HTTP/1.1",
    "Host: 127.0.0.1:7878",
    "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:99.0) Gecko/20100101 Firefox/99.0",
    "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language: en-US,en;q=0.5",
    "Accept-Encoding: gzip, deflate, br",
    "DNT: 1",
    "Connection: keep-alive",
    "Upgrade-Insecure-Requests: 1",
    "Sec-Fetch-Dest: document",
    "Sec-Fetch-Mode: navigate",
    "Sec-Fetch-Site: none",
    "Sec-Fetch-User: ?1",
    "Cache-Control: max-age=0",
]
```

Tùy vào trình duyệt, bạn có thể nhận output hơi khác. Giờ khi đang in dữ liệu
request, chúng ta có thể thấy lý do nhận được nhiều kết nối từ một request của
trình duyệt bằng cách nhìn vào đường dẫn sau `GET` ở dòng đầu tiên của request.
Nếu các kết nối lặp lại đều yêu cầu */*, chúng ta biết trình duyệt đang cố lấy
*/* nhiều lần vì nó không nhận được response từ chương trình của chúng ta.

Hãy phân tích dữ liệu request này để hiểu trình duyệt đang yêu cầu gì từ chương
trình của chúng ta.

### Xem xét kỹ hơn một HTTP request

HTTP là một giao thức dựa trên văn bản, và một request có định dạng như sau:

```text
Method Request-URI HTTP-Version CRLF
headers CRLF
message-body
```

Dòng đầu tiên là *request line* (dòng request), chứa thông tin về những gì client
đang yêu cầu. Phần đầu tiên của request line cho biết method đang được dùng, chẳng
hạn `GET` hoặc `POST`, mô tả cách client tạo request này. Client của chúng ta đã
dùng một request `GET`, nghĩa là nó đang yêu cầu thông tin.

Phần tiếp theo của request line là */*, cho biết *uniform resource identifier*
*(URI)* mà client đang yêu cầu: Một URI gần như, nhưng không hoàn toàn, giống với
một *uniform resource locator* *(URL)*. Sự khác biệt giữa URI và URL không quan
trọng đối với mục đích của chúng ta trong chương này, nhưng đặc tả HTTP dùng
thuật ngữ *URI*, nên ở đây chúng ta có thể ngầm hiểu *URL* thay cho *URI*.

Phần cuối cùng là phiên bản HTTP mà client dùng, rồi request line kết thúc bằng
một chuỗi CRLF. (*CRLF* là viết tắt của *carriage return* và *line feed*, những
thuật ngữ từ thời máy đánh chữ!) Chuỗi CRLF cũng có thể được viết là `\r\n`, trong
đó `\r` là carriage return và `\n` là line feed. *Chuỗi CRLF* phân tách request
line với phần còn lại của dữ liệu request. Lưu ý rằng khi CRLF được in ra, chúng
ta thấy một dòng mới bắt đầu chứ không phải `\r\n`.

Nhìn vào dữ liệu request line mà chúng ta nhận được khi chạy chương trình đến
giờ, chúng ta thấy `GET` là method, */* là request URI, và `HTTP/1.1` là phiên
bản.

Sau request line, các dòng còn lại bắt đầu từ `Host:` trở đi là các header.
Request `GET` không có body.

Hãy thử gửi request từ một trình duyệt khác hoặc yêu cầu một địa chỉ khác, chẳng
hạn *127.0.0.1:7878/test*, để xem dữ liệu request thay đổi như thế nào.

Giờ khi đã biết trình duyệt đang yêu cầu gì, hãy gửi lại một số dữ liệu!

### Viết response

Chúng ta sẽ implement việc gửi dữ liệu để phản hồi một request của client. Các
response có định dạng như sau:

```text
HTTP-Version Status-Code Reason-Phrase CRLF
headers CRLF
message-body
```

Dòng đầu tiên là *status line* (dòng trạng thái), chứa phiên bản HTTP dùng trong
response, một mã trạng thái (status code) dạng số tóm tắt kết quả của request, và
một reason phrase (cụm lý do) cung cấp mô tả bằng văn bản cho mã trạng thái. Sau
chuỗi CRLF là các header (nếu có), một chuỗi CRLF khác, và body của response.

Đây là một ví dụ response dùng HTTP phiên bản 1.1, có mã trạng thái 200, reason
phrase là OK, không có header và không có body:

```text
HTTP/1.1 200 OK\r\n\r\n
```

Mã trạng thái 200 là response thành công tiêu chuẩn. Đoạn văn bản này là một HTTP
response thành công nhỏ xíu. Hãy ghi nó vào stream làm response cho một request
thành công! Trong hàm `handle_connection`, hãy xóa `println!` đang in dữ liệu
request và thay bằng đoạn code trong Listing 21-3.

Tên file: src/main.rs

```rust
fn handle_connection(mut stream: TcpStream) {
    let buf_reader = BufReader::new(&stream);
    let http_request: Vec<_> = buf_reader
        .lines()
        .map(|result| result.unwrap())
        .take_while(|line| !line.is_empty())
        .collect();

    let response = "HTTP/1.1 200 OK\r\n\r\n";

    stream.write_all(response.as_bytes()).unwrap();
}
```

[Listing 21-3](#listing-21-3): Ghi một HTTP response thành công nhỏ xíu vào stream

Dòng mới đầu tiên định nghĩa biến `response` chứa dữ liệu của thông điệp thành
công. Sau đó, chúng ta gọi `as_bytes` trên `response` để chuyển dữ liệu chuỗi
thành byte. Method `write_all` trên `stream` nhận một `&[u8]` và gửi trực tiếp
các byte đó qua kết nối. Vì thao tác `write_all` có thể thất bại, chúng ta dùng
`unwrap` trên bất kỳ kết quả lỗi nào như trước. Một lần nữa, trong một ứng dụng
thực tế, bạn sẽ thêm xử lý lỗi ở đây.

Với những thay đổi này, hãy chạy code và gửi một request. Chúng ta không còn in
dữ liệu nào ra terminal nữa, nên sẽ không thấy output nào ngoài output từ Cargo.
Khi tải *127.0.0.1:7878* trong trình duyệt web, bạn sẽ nhận được một trang trống
thay vì lỗi. Bạn vừa tự viết tay việc nhận một HTTP request và gửi một response!

### Trả về HTML thật

Hãy implement chức năng trả về nhiều hơn một trang trống. Tạo file mới
*hello.html* ở thư mục gốc của dự án, không phải trong thư mục *src*. Bạn có thể
nhập bất kỳ HTML nào bạn muốn; Listing 21-4 cho thấy một khả năng.

Tên file: hello.html

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Hello!</title>
  </head>
  <body>
    <h1>Hello!</h1>
    <p>Hi from Rust</p>
  </body>
</html>
```

[Listing 21-4](#listing-21-4): Một file HTML mẫu để trả về trong response

Đây là một tài liệu HTML5 tối giản với một tiêu đề và một ít văn bản. Để trả về
tài liệu này từ server khi nhận được request, chúng ta sẽ sửa `handle_connection`
như trong Listing 21-5 để đọc file HTML, thêm nó vào response làm body, rồi gửi
đi.

Tên file: src/main.rs

```rust
use std::{
    fs,
    io::{BufReader, prelude::*},
    net::{TcpListener, TcpStream},
};
// --snip--

fn handle_connection(mut stream: TcpStream) {
    let buf_reader = BufReader::new(&stream);
    let http_request: Vec<_> = buf_reader
        .lines()
        .map(|result| result.unwrap())
        .take_while(|line| !line.is_empty())
        .collect();

    let status_line = "HTTP/1.1 200 OK";
    let contents = fs::read_to_string("hello.html").unwrap();
    let length = contents.len();

    let response =
        format!("{status_line}\r\nContent-Length: {length}\r\n\r\n{contents}");

    stream.write_all(response.as_bytes()).unwrap();
}
```

[Listing 21-5](#listing-21-5): Gửi nội dung của *hello.html* làm body của response

Chúng ta đã thêm `fs` vào câu lệnh `use` để đưa module hệ thống file của thư viện
chuẩn vào scope. Đoạn code đọc nội dung một file thành chuỗi hẳn trông quen
thuộc; chúng ta đã dùng nó khi đọc nội dung file cho dự án I/O trong Listing
12-4.

Tiếp theo, chúng ta dùng `format!` để thêm nội dung file làm body của response
thành công. Để đảm bảo một HTTP response hợp lệ, chúng ta thêm header
`Content-Length`, được đặt bằng kích thước của body response — trong trường hợp
này là kích thước của `hello.html`.

Chạy đoạn code này bằng `cargo run` và tải *127.0.0.1:7878* trong trình duyệt;
bạn sẽ thấy HTML của mình được hiển thị!

Hiện tại, chúng ta đang bỏ qua dữ liệu request trong `http_request` và chỉ gửi
lại nội dung file HTML một cách vô điều kiện. Điều đó có nghĩa là nếu bạn thử
request *127.0.0.1:7878/something-else* trong trình duyệt, bạn vẫn sẽ nhận lại
cùng HTML response này. Lúc này, server của chúng ta còn rất hạn chế và không làm
được những gì hầu hết web server làm. Chúng ta muốn tùy chỉnh response tùy theo
request và chỉ gửi lại file HTML cho một request hợp lệ tới */*.

### Kiểm tra request và phản hồi có chọn lọc

Hiện giờ, web server của chúng ta sẽ trả về HTML trong file bất kể client yêu cầu
gì. Hãy thêm chức năng kiểm tra rằng trình duyệt đang yêu cầu */* trước khi trả
về file HTML và trả về lỗi nếu trình duyệt yêu cầu bất cứ thứ gì khác. Để làm
điều này, chúng ta cần sửa `handle_connection`, như trong Listing 21-6. Đoạn code
mới này kiểm tra nội dung request nhận được so với dạng mà chúng ta biết một
request tới */* trông như thế nào, và thêm các khối `if` và `else` để xử lý các
request khác nhau.

Tên file: src/main.rs

```rust
// --snip--

fn handle_connection(mut stream: TcpStream) {
    let buf_reader = BufReader::new(&stream);
    let request_line = buf_reader.lines().next().unwrap().unwrap();

    if request_line == "GET / HTTP/1.1" {
        let status_line = "HTTP/1.1 200 OK";
        let contents = fs::read_to_string("hello.html").unwrap();
        let length = contents.len();

        let response = format!(
            "{status_line}\r\nContent-Length: {length}\r\n\r\n{contents}"
        );

        stream.write_all(response.as_bytes()).unwrap();
    } else {
        // some other request
    }
}
```

[Listing 21-6](#listing-21-6): Xử lý request tới */* khác với các request khác

Chúng ta sẽ chỉ xem dòng đầu tiên của HTTP request, nên thay vì đọc toàn bộ
request vào một vector, chúng ta gọi `next` để lấy item đầu tiên từ iterator.
`unwrap` đầu tiên xử lý `Option` và dừng chương trình nếu iterator không có item
nào. `unwrap` thứ hai xử lý `Result` và có cùng tác dụng như `unwrap` nằm trong
`map` đã thêm ở Listing 21-2.

Tiếp theo, chúng ta kiểm tra `request_line` xem nó có bằng request line của một
request GET tới đường dẫn */* hay không. Nếu bằng, khối `if` trả về nội dung file
HTML của chúng ta.

Nếu `request_line` *không* bằng request GET tới đường dẫn */*, nghĩa là chúng ta
đã nhận một request khác. Chúng ta sẽ thêm code vào khối `else` ngay sau đây để
phản hồi mọi request khác.

Chạy đoạn code này ngay bây giờ và request *127.0.0.1:7878*; bạn sẽ nhận được
HTML trong *hello.html*. Nếu gửi bất kỳ request nào khác, chẳng hạn
*127.0.0.1:7878/something-else*, bạn sẽ nhận lỗi kết nối giống như những lỗi đã
thấy khi chạy code trong Listing 21-1 và Listing 21-2.

Giờ hãy thêm đoạn code trong Listing 21-7 vào khối `else` để trả về một response
với mã trạng thái 404, báo hiệu rằng không tìm thấy nội dung cho request. Chúng ta
cũng sẽ trả về một ít HTML cho một trang để hiển thị trên trình duyệt, cho người
dùng cuối biết về response.

Tên file: src/main.rs

```rust
    // --snip--
    } else {
        let status_line = "HTTP/1.1 404 NOT FOUND";
        let contents = fs::read_to_string("404.html").unwrap();
        let length = contents.len();

        let response = format!(
            "{status_line}\r\nContent-Length: {length}\r\n\r\n{contents}"
        );

        stream.write_all(response.as_bytes()).unwrap();
    }
```

[Listing 21-7](#listing-21-7): Phản hồi bằng mã trạng thái 404 và một trang lỗi nếu yêu cầu bất cứ thứ gì khác ngoài */*

Ở đây, response của chúng ta có một status line với mã trạng thái 404 và reason
phrase `NOT FOUND`. Body của response sẽ là HTML trong file *404.html*. Bạn sẽ cần
tạo một file *404.html* bên cạnh *hello.html* cho trang lỗi; một lần nữa, cứ thoải
mái dùng bất kỳ HTML nào bạn muốn, hoặc dùng HTML mẫu trong Listing 21-8.

Tên file: 404.html

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Hello!</title>
  </head>
  <body>
    <h1>Oops!</h1>
    <p>Sorry, I don't know what you're asking for.</p>
  </body>
</html>
```

[Listing 21-8](#listing-21-8): Nội dung mẫu cho trang được gửi lại cùng mọi response 404

Với những thay đổi này, hãy chạy lại server. Request *127.0.0.1:7878* sẽ trả về
nội dung của *hello.html*, và bất kỳ request nào khác, như *127.0.0.1:7878/foo*,
sẽ trả về HTML lỗi từ *404.html*.

### Refactor

Lúc này, các khối `if` và `else` có rất nhiều chỗ lặp lại: Cả hai đều đọc file và
ghi nội dung file vào stream. Điểm khác biệt duy nhất là status line và tên file.
Hãy làm code gọn hơn bằng cách tách những điểm khác biệt đó ra thành các dòng
`if` và `else` riêng, gán giá trị của status line và tên file vào các biến; sau
đó chúng ta có thể dùng các biến đó một cách vô điều kiện trong code đọc file và
ghi response. Listing 21-9 cho thấy code kết quả sau khi thay thế các khối `if`
và `else` lớn.

Tên file: src/main.rs

```rust
// --snip--

fn handle_connection(mut stream: TcpStream) {
    // --snip--

    let (status_line, filename) = if request_line == "GET / HTTP/1.1" {
        ("HTTP/1.1 200 OK", "hello.html")
    } else {
        ("HTTP/1.1 404 NOT FOUND", "404.html")
    };

    let contents = fs::read_to_string(filename).unwrap();
    let length = contents.len();

    let response =
        format!("{status_line}\r\nContent-Length: {length}\r\n\r\n{contents}");

    stream.write_all(response.as_bytes()).unwrap();
}
```

[Listing 21-9](#listing-21-9): Refactor các khối `if` và `else` để chỉ chứa phần code khác nhau giữa hai trường hợp

Giờ các khối `if` và `else` chỉ trả về các giá trị phù hợp cho status line và tên
file trong một tuple; sau đó chúng ta dùng destructuring để gán hai giá trị này
cho `status_line` và `filename` bằng một pattern trong câu lệnh `let`, như đã bàn
ở Chương 19.

Đoạn code trước đây bị lặp lại giờ nằm bên ngoài các khối `if` và `else` và dùng
các biến `status_line` và `filename`. Điều này giúp dễ thấy sự khác biệt giữa hai
trường hợp hơn, và có nghĩa là chúng ta chỉ có một chỗ để cập nhật code nếu muốn
thay đổi cách đọc file và ghi response. Hành vi của code trong Listing 21-9 sẽ
giống với code trong Listing 21-7.

Tuyệt vời! Giờ chúng ta đã có một web server đơn giản với khoảng 40 dòng code
Rust, phản hồi một request bằng một trang nội dung và phản hồi mọi request khác
bằng một response 404.

Hiện tại, server của chúng ta chạy trên một thread duy nhất, nghĩa là nó chỉ có
thể phục vụ một request tại một thời điểm. Hãy xem xét vì sao đó có thể là vấn đề
bằng cách mô phỏng một số request chậm. Sau đó, chúng ta sẽ sửa để server có thể
xử lý nhiều request cùng lúc.
