<!-- source: https://doc.rust-lang.org/stable/book/ch17-03-more-futures.html -->

### Nhường quyền điều khiển cho Runtime

Hãy nhớ lại từ phần [“Chương trình Async đầu tiên của chúng ta”](ch17-01-futures-and-syntax.md#our-first-async-program) rằng tại mỗi await point, Rust cho runtime một cơ hội để tạm dừng task và chuyển sang một task khác nếu future đang được await chưa sẵn sàng. Điều ngược lại cũng đúng: Rust *chỉ* tạm dừng các async block và trao quyền điều khiển lại cho runtime tại một await point. Mọi thứ giữa các await point đều là đồng bộ.

Điều đó có nghĩa là nếu bạn làm một loạt công việc trong một async block mà không có await point, future đó sẽ chặn, khiến mọi future khác không thể tiến triển. Đôi khi bạn có thể nghe điều này được gọi là một future *bỏ đói* (starving) các future khác. Trong một số trường hợp, điều đó có thể không phải vấn đề lớn. Tuy nhiên, nếu bạn đang thực hiện một kiểu thiết lập tốn kém hoặc công việc chạy lâu, hoặc nếu bạn có một future sẽ tiếp tục làm một tác vụ cụ thể nào đó vô thời hạn, bạn sẽ cần nghĩ xem khi nào và ở đâu nên trao quyền điều khiển lại cho runtime.

Hãy mô phỏng một thao tác chạy lâu để minh họa vấn đề bị bỏ đói, rồi khám phá cách giải quyết nó. Listing 17-14 giới thiệu một hàm `slow`.

Tên file: src/main.rs

```rust
fn slow(name: &str, ms: u64) {
    thread::sleep(Duration::from_millis(ms));
    println!("'{name}' ran for {ms}ms");
}
```

[Listing 17-14](#listing-17-14): Dùng `thread::sleep` để mô phỏng các thao tác chậm

Code này dùng `std::thread::sleep` thay vì `trpl::sleep` để việc gọi `slow` sẽ chặn thread hiện tại trong một số mili giây. Chúng ta có thể dùng `slow` để đại diện cho các thao tác trong thế giới thực vừa chạy lâu vừa chặn.

Trong Listing 17-15, chúng ta dùng `slow` để mô phỏng việc làm loại công việc CPU-bound này trong một cặp future.

Tên file: src/main.rs

```rust
        let a = async {
            println!("'a' started.");
            slow("a", 30);
            slow("a", 10);
            slow("a", 20);
            trpl::sleep(Duration::from_millis(50)).await;
            println!("'a' finished.");
        };

        let b = async {
            println!("'b' started.");
            slow("b", 75);
            slow("b", 10);
            slow("b", 15);
            slow("b", 350);
            trpl::sleep(Duration::from_millis(50)).await;
            println!("'b' finished.");
        };

        trpl::select(a, b).await;
```

[Listing 17-15](#listing-17-15): Gọi hàm `slow` để mô phỏng các thao tác chậm

Mỗi future chỉ trao quyền điều khiển lại cho runtime *sau khi* thực hiện một loạt các thao tác chậm. Nếu chạy code này, bạn sẽ thấy output như sau:

```text
'a' started.
'a' ran for 30ms
'a' ran for 10ms
'a' ran for 20ms
'b' started.
'b' ran for 75ms
'b' ran for 10ms
'b' ran for 15ms
'b' ran for 350ms
'a' finished.
```

Giống như ở Listing 17-5 nơi chúng ta dùng `trpl::select` để cho các future tải hai URL đua nhau, `select` vẫn kết thúc ngay khi `a` xong. Tuy nhiên, không có sự đan xen nào giữa các lời gọi `slow` trong hai future. Future `a` làm toàn bộ công việc của nó cho đến khi lời gọi `trpl::sleep` được await, sau đó future `b` làm toàn bộ công việc của nó cho đến khi lời gọi `trpl::sleep` của chính nó được await, và cuối cùng future `a` hoàn thành. Để cho phép cả hai future tiến triển xen kẽ giữa các tác vụ chậm của chúng, chúng ta cần các await point để có thể trao quyền điều khiển lại cho runtime. Điều đó có nghĩa là chúng ta cần thứ gì đó có thể await!

Chúng ta đã có thể thấy kiểu chuyển giao này diễn ra trong Listing 17-15: nếu bỏ `trpl::sleep` ở cuối future `a`, nó sẽ hoàn thành mà future `b` không hề chạy *chút nào*. Hãy thử dùng hàm `trpl::sleep` làm điểm khởi đầu để cho các thao tác luân phiên tiến triển, như trong Listing 17-16.

Tên file: src/main.rs

```rust
        let one_ms = Duration::from_millis(1);

        let a = async {
            println!("'a' started.");
            slow("a", 30);
            trpl::sleep(one_ms).await;
            slow("a", 10);
            trpl::sleep(one_ms).await;
            slow("a", 20);
            trpl::sleep(one_ms).await;
            println!("'a' finished.");
        };

        let b = async {
            println!("'b' started.");
            slow("b", 75);
            trpl::sleep(one_ms).await;
            slow("b", 10);
            trpl::sleep(one_ms).await;
            slow("b", 15);
            trpl::sleep(one_ms).await;
            slow("b", 350);
            trpl::sleep(one_ms).await;
            println!("'b' finished.");
        };
```

[Listing 17-16](#listing-17-16): Dùng `trpl::sleep` để cho các thao tác luân phiên tiến triển

Chúng ta đã thêm các lời gọi `trpl::sleep` cùng các await point giữa mỗi lời gọi `slow`. Giờ công việc của hai future đã được đan xen:

```text
'a' started.
'a' ran for 30ms
'b' started.
'b' ran for 75ms
'a' ran for 10ms
'b' ran for 10ms
'a' ran for 20ms
'b' ran for 15ms
'a' finished.
```

Future `a` vẫn chạy một lúc trước khi trao quyền điều khiển cho `b`, vì nó gọi `slow` trước khi gọi `trpl::sleep` lần nào, nhưng sau đó các future đổi qua đổi lại mỗi khi một trong số chúng gặp một await point. Trong trường hợp này, chúng ta đã làm điều đó sau mỗi lời gọi `slow`, nhưng chúng ta có thể chia nhỏ công việc theo bất kỳ cách nào hợp lý nhất với mình.

Tuy nhiên, chúng ta không thực sự muốn *sleep* ở đây: chúng ta muốn tiến triển nhanh nhất có thể. Chúng ta chỉ cần trao lại quyền điều khiển cho runtime. Chúng ta có thể làm điều đó trực tiếp, bằng hàm `trpl::yield_now`. Trong Listing 17-17, chúng ta thay tất cả các lời gọi `trpl::sleep` đó bằng `trpl::yield_now`.

Tên file: src/main.rs

```rust
        let a = async {
            println!("'a' started.");
            slow("a", 30);
            trpl::yield_now().await;
            slow("a", 10);
            trpl::yield_now().await;
            slow("a", 20);
            trpl::yield_now().await;
            println!("'a' finished.");
        };

        let b = async {
            println!("'b' started.");
            slow("b", 75);
            trpl::yield_now().await;
            slow("b", 10);
            trpl::yield_now().await;
            slow("b", 15);
            trpl::yield_now().await;
            slow("b", 350);
            trpl::yield_now().await;
            println!("'b' finished.");
        };
```

[Listing 17-17](#listing-17-17): Dùng `yield_now` để cho các thao tác luân phiên tiến triển

Code này vừa rõ ràng hơn về ý định thực sự vừa có thể nhanh hơn đáng kể so với dùng `sleep`, bởi vì các bộ hẹn giờ (timer) như cái mà `sleep` dùng thường có giới hạn về độ chi tiết. Ví dụ, phiên bản `sleep` mà chúng ta đang dùng sẽ luôn sleep ít nhất một mili giây, ngay cả khi chúng ta truyền cho nó một `Duration` là một nano giây. Một lần nữa, máy tính hiện đại rất *nhanh*: chúng có thể làm được rất nhiều việc trong một mili giây!

Điều này có nghĩa là async có thể hữu ích ngay cả với các tác vụ compute-bound, tùy thuộc vào những gì khác mà chương trình của bạn đang làm, vì nó cung cấp một công cụ hữu ích để cấu trúc mối quan hệ giữa các phần khác nhau của chương trình (nhưng phải trả cái giá là chi phí của async state machine). Đây là một dạng *đa nhiệm hợp tác* (cooperative multitasking), trong đó mỗi future có quyền quyết định khi nào nó trao quyền điều khiển thông qua các await point. Do đó, mỗi future cũng có trách nhiệm tránh chặn quá lâu. Trong một số hệ điều hành nhúng dựa trên Rust, đây là kiểu đa nhiệm *duy nhất*!

Tất nhiên, trong code thực tế, bạn thường sẽ không xen kẽ các lời gọi hàm với await point trên từng dòng một. Mặc dù việc nhường quyền điều khiển theo cách này tương đối rẻ, nó không miễn phí. Trong nhiều trường hợp, việc cố chia nhỏ một tác vụ compute-bound có thể khiến nó chậm đi đáng kể, nên đôi khi để một thao tác chặn trong chốc lát lại tốt hơn cho hiệu năng *tổng thể*. Hãy luôn đo đạc để xem điểm nghẽn hiệu năng thực sự trong code của bạn là gì. Tuy nhiên, điều quan trọng là cần ghi nhớ động lực bên dưới này, nếu bạn *đang* thấy nhiều công việc diễn ra tuần tự mà bạn kỳ vọng sẽ diễn ra concurrent!

### Xây dựng các trừu tượng Async của riêng chúng ta

Chúng ta cũng có thể kết hợp các future lại với nhau để tạo ra các pattern mới. Ví dụ, chúng ta có thể xây dựng một hàm `timeout` từ các khối xây dựng async mà ta đã có. Khi hoàn thành, kết quả sẽ là một khối xây dựng khác mà ta có thể dùng để tạo ra thêm nhiều trừu tượng async nữa.

Listing 17-18 cho thấy cách chúng ta kỳ vọng `timeout` này hoạt động với một future chậm.

Tên file: src/main.rs

```rust
        let slow = async {
            trpl::sleep(Duration::from_secs(5)).await;
            "Finally finished"
        };

        match timeout(slow, Duration::from_secs(2)).await {
            Ok(message) => println!("Succeeded with '{message}'"),
            Err(duration) => {
                println!("Failed after {} seconds", duration.as_secs())
            }
        }
```

[Listing 17-18](#listing-17-18): Dùng `timeout` tưởng tượng của chúng ta để chạy một thao tác chậm với giới hạn thời gian

Hãy cùng implement nó! Để bắt đầu, hãy nghĩ về API cho `timeout`:

- Bản thân nó cần là một async function để chúng ta có thể await nó.
- Tham số đầu tiên của nó nên là một future để chạy. Chúng ta có thể làm nó generic để nó hoạt động với bất kỳ future nào.
- Tham số thứ hai của nó sẽ là thời gian chờ tối đa. Nếu dùng một `Duration`, việc truyền tiếp nó cho `trpl::sleep` sẽ dễ dàng.
- Nó nên trả về một `Result`. Nếu future hoàn thành thành công, `Result` sẽ là `Ok` cùng giá trị do future tạo ra. Nếu timeout hết hạn trước, `Result` sẽ là `Err` cùng khoảng thời gian mà timeout đã chờ.

Listing 17-19 cho thấy khai báo này.

Tên file: src/main.rs

```rust
async fn timeout<F: Future>(
    future_to_try: F,
    max_time: Duration,
) -> Result<F::Output, Duration> {
    // Here is where our implementation will go!
}
```

[Listing 17-19](#listing-17-19): Định nghĩa signature của `timeout`

Điều đó thỏa mãn các mục tiêu của chúng ta về type. Giờ hãy nghĩ về *hành vi* mà chúng ta cần: chúng ta muốn cho future được truyền vào đua với khoảng thời gian. Chúng ta có thể dùng `trpl::sleep` để tạo một future hẹn giờ từ khoảng thời gian, và dùng `trpl::select` để chạy bộ hẹn giờ đó cùng với future mà bên gọi truyền vào.

Trong Listing 17-20, chúng ta implement `timeout` bằng cách match trên kết quả của việc await `trpl::select`.

Tên file: src/main.rs

```rust
use trpl::Either;

// --snip--

async fn timeout<F: Future>(
    future_to_try: F,
    max_time: Duration,
) -> Result<F::Output, Duration> {
    match trpl::select(future_to_try, trpl::sleep(max_time)).await {
        Either::Left(output) => Ok(output),
        Either::Right(_) => Err(max_time),
    }
}
```

[Listing 17-20](#listing-17-20): Định nghĩa `timeout` với `select` và `sleep`

Implementation của `trpl::select` không công bằng: nó luôn poll các đối số theo thứ tự mà chúng được truyền vào (các implementation `select` khác sẽ chọn ngẫu nhiên đối số nào được poll trước). Do đó, chúng ta truyền `future_to_try` cho `select` trước để nó có cơ hội hoàn thành ngay cả khi `max_time` là một khoảng thời gian rất ngắn. Nếu `future_to_try` hoàn thành trước, `select` sẽ trả về `Left` cùng output từ `future_to_try`. Nếu `timer` hoàn thành trước, `select` sẽ trả về `Right` cùng output `()` của bộ hẹn giờ.

Nếu `future_to_try` thành công và chúng ta nhận được một `Left(output)`, chúng ta trả về `Ok(output)`. Nếu thay vào đó bộ hẹn giờ sleep hết hạn và chúng ta nhận được một `Right(())`, chúng ta bỏ qua `()` bằng `_` và trả về `Err(max_time)`.

Vậy là chúng ta có một `timeout` chạy được, được xây dựng từ hai helper async khác. Nếu chạy code, nó sẽ in ra trường hợp thất bại sau khi hết thời gian chờ:

```text
Failed after 2 seconds
```

Vì các future có thể kết hợp với các future khác, bạn có thể xây dựng những công cụ thực sự mạnh mẽ bằng các khối xây dựng async nhỏ hơn. Ví dụ, bạn có thể dùng cùng cách tiếp cận này để kết hợp timeout với retry (thử lại), và đến lượt mình dùng chúng với các thao tác như lời gọi mạng (chẳng hạn như những lời gọi trong Listing 17-5).

Trong thực tế, bạn thường sẽ làm việc trực tiếp với `async` và `await`, và thứ yếu là với các hàm như `select` và các macro như macro `join!` để kiểm soát cách các future ngoài cùng được thực thi.

Giờ chúng ta đã thấy một số cách để làm việc với nhiều future cùng lúc. Tiếp theo, chúng ta sẽ xem cách làm việc với nhiều future theo một trình tự theo thời gian với *stream*.
