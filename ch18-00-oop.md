<!-- source: https://doc.rust-lang.org/stable/book/ch18-00-oop.html -->

# Các tính năng lập trình hướng đối tượng (Object-Oriented Programming)

Lập trình hướng đối tượng (OOP) là một cách mô hình hóa chương trình. Đối tượng
(object) với tư cách là một khái niệm lập trình được giới thiệu lần đầu trong ngôn
ngữ lập trình Simula vào những năm 1960. Những đối tượng đó đã ảnh hưởng tới kiến
trúc lập trình của Alan Kay, trong đó các đối tượng truyền message cho nhau. Để mô tả
kiến trúc này, ông đã đặt ra thuật ngữ *lập trình hướng đối tượng* (object-oriented
programming) vào năm 1967. Có nhiều định nghĩa cạnh tranh nhau mô tả OOP là gì, và
theo một số định nghĩa thì Rust là hướng đối tượng, nhưng theo các định nghĩa khác
thì không. Trong chương này, chúng ta sẽ khám phá một số đặc điểm thường được coi là
hướng đối tượng và cách các đặc điểm đó được chuyển thành Rust idiomatic. Sau đó
chúng ta sẽ cho bạn thấy cách implement một design pattern hướng đối tượng trong Rust
và thảo luận về những đánh đổi khi làm vậy so với việc implement một giải pháp tận
dụng một số thế mạnh của Rust.
