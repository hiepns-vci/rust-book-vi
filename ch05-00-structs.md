<!-- source: https://doc.rust-lang.org/stable/book/ch05-00-structs.html -->

# Dùng Struct để cấu trúc dữ liệu liên quan

Một *struct*, hay *structure* (cấu trúc), là một kiểu dữ liệu tùy chỉnh cho phép bạn gói
chung và đặt tên cho nhiều giá trị có liên quan tạo thành một nhóm có ý nghĩa. Nếu
bạn quen với một ngôn ngữ hướng đối tượng, struct giống như các thuộc tính dữ liệu
của một đối tượng. Trong chương này, chúng ta sẽ so sánh và đối chiếu tuple với
struct để xây dựng tiếp trên những gì bạn đã biết và minh họa khi nào struct là
cách tốt hơn để nhóm dữ liệu.

Chúng ta sẽ minh họa cách định nghĩa và khởi tạo (instantiate) struct. Chúng ta sẽ thảo luận cách
định nghĩa associated function, đặc biệt là loại associated function được gọi là
*method*, để chỉ định hành vi gắn với một kiểu struct. Struct và enum
(được thảo luận trong Chương 6) là những khối xây dựng để tạo ra các kiểu mới trong
miền (domain) chương trình của bạn, nhằm tận dụng tối đa khả năng kiểm tra kiểu ở compile time của Rust.
