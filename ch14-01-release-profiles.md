<!-- source: https://doc.rust-lang.org/stable/book/ch14-01-release-profiles.html -->

## Tùy chỉnh build với release profile

Trong Rust, *release profile* là các profile được định nghĩa sẵn, có thể tùy chỉnh, với các cấu hình khác nhau cho phép lập trình viên kiểm soát nhiều hơn các tùy chọn khi compile code. Mỗi profile được cấu hình độc lập với các profile khác.

Cargo có hai profile chính: profile `dev` mà Cargo dùng khi bạn chạy `cargo build`, và profile `release` mà Cargo dùng khi bạn chạy `cargo build --release`. Profile `dev` được định nghĩa với các giá trị mặc định phù hợp cho việc phát triển, còn profile `release` có các giá trị mặc định phù hợp cho các bản build phát hành.

Những tên profile này có thể quen thuộc với bạn từ output của các lần build:

```console
$ cargo build
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.00s
$ cargo build --release
    Finished `release` profile [optimized] target(s) in 0.32s
```

`dev` và `release` chính là những profile khác nhau được compiler sử dụng.

Cargo có các thiết lập mặc định cho mỗi profile, được áp dụng khi bạn chưa thêm tường minh bất kỳ phần `[profile.*]` nào trong file *Cargo.toml* của dự án. Bằng cách thêm các phần `[profile.*]` cho bất kỳ profile nào bạn muốn tùy chỉnh, bạn ghi đè bất kỳ tập con nào của các thiết lập mặc định. Ví dụ, đây là các giá trị mặc định của thiết lập `opt-level` cho profile `dev` và `release`:

Tên file: Cargo.toml

```toml
[profile.dev]
opt-level = 0

[profile.release]
opt-level = 3
```

Thiết lập `opt-level` kiểm soát số lượng tối ưu mà Rust sẽ áp dụng cho code của bạn, trong khoảng từ 0 đến 3. Áp dụng nhiều tối ưu hơn sẽ kéo dài thời gian compile, vì vậy nếu bạn đang trong giai đoạn phát triển và compile code thường xuyên, bạn sẽ muốn ít tối ưu hơn để compile nhanh hơn, dù code kết quả chạy chậm hơn. Do đó, `opt-level` mặc định cho `dev` là `0`. Khi bạn đã sẵn sàng phát hành code, tốt nhất là dành nhiều thời gian hơn cho việc compile. Bạn sẽ chỉ compile ở chế độ release một lần, nhưng bạn sẽ chạy chương trình đã compile nhiều lần, nên chế độ release đánh đổi thời gian compile lâu hơn để có code chạy nhanh hơn. Đó là lý do `opt-level` mặc định cho profile `release` là `3`.

Bạn có thể ghi đè một thiết lập mặc định bằng cách thêm một giá trị khác cho nó trong *Cargo.toml*. Ví dụ, nếu muốn dùng mức tối ưu 1 trong profile phát triển, chúng ta có thể thêm hai dòng sau vào file *Cargo.toml* của dự án:

Tên file: Cargo.toml

```toml
[profile.dev]
opt-level = 1
```

Đoạn code này ghi đè thiết lập mặc định là `0`. Giờ khi chạy `cargo build`, Cargo sẽ dùng các giá trị mặc định cho profile `dev` cộng với tùy chỉnh của chúng ta cho `opt-level`. Vì chúng ta đặt `opt-level` thành `1`, Cargo sẽ áp dụng nhiều tối ưu hơn so với mặc định, nhưng không nhiều bằng trong một bản build release.

Để xem danh sách đầy đủ các tùy chọn cấu hình và giá trị mặc định cho mỗi profile, hãy xem [tài liệu của Cargo](https://doc.rust-lang.org/cargo/reference/profiles.html).
