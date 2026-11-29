<!-- source: https://doc.rust-lang.org/stable/book/ch04-00-understanding-ownership.html -->

# Tìm hiểu về Ownership (Understanding Ownership)

Ownership (quyền sở hữu) là tính năng độc đáo nhất của Rust và có ảnh hưởng sâu rộng đến phần còn lại của ngôn ngữ. Nó cho phép Rust đảm bảo an toàn bộ nhớ (memory safety) mà không cần đến garbage collector (bộ thu gom rác), vì vậy việc hiểu cách ownership hoạt động là rất quan trọng. Trong chương này, chúng ta sẽ nói về ownership cũng như một số tính năng liên quan: borrowing, slice, và cách Rust sắp xếp dữ liệu trong bộ nhớ.
