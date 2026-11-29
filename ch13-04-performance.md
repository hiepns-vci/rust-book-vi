<!-- source: https://doc.rust-lang.org/stable/book/ch13-04-performance.html -->

## Hiệu năng: vòng lặp so với iterator

Để quyết định nên dùng vòng lặp hay iterator, bạn cần biết implementation nào nhanh hơn: phiên bản của hàm `search` với vòng lặp `for` tường minh hay phiên bản dùng iterator.

Chúng tôi đã chạy một benchmark bằng cách nạp toàn bộ nội dung cuốn *The Adventures of Sherlock Holmes* của Sir Arthur Conan Doyle vào một `String` và tìm từ *the* trong nội dung đó. Dưới đây là kết quả benchmark của phiên bản `search` dùng vòng lặp `for` và phiên bản dùng iterator:

```text
test bench_search_for  ... bench:  19,620,300 ns/iter (+/- 915,700)
test bench_search_iter ... bench:  19,234,900 ns/iter (+/- 657,200)
```

Hai implementation có hiệu năng tương đương nhau! Chúng tôi sẽ không giải thích code benchmark ở đây, vì mục đích không phải là chứng minh hai phiên bản tương đương nhau mà là để có một cảm nhận chung về việc hai implementation này so sánh với nhau ra sao về mặt hiệu năng.

Để có một benchmark toàn diện hơn, bạn nên kiểm tra bằng cách dùng nhiều văn bản với nhiều kích thước khác nhau làm `contents`, các từ khác nhau và các từ có độ dài khác nhau làm `query`, cùng đủ loại biến thể khác. Điểm mấu chốt là thế này: iterator, dù là một abstraction (trừu tượng hóa) cấp cao, vẫn được compile xuống gần như cùng một đoạn code như thể bạn tự viết code cấp thấp. Iterator là một trong những *zero-cost abstraction* (trừu tượng hóa không tốn chi phí) của Rust, nghĩa là việc dùng abstraction đó không gây thêm chi phí nào lúc runtime. Điều này tương tự cách Bjarne Stroustrup, người thiết kế và hiện thực ban đầu của C++, định nghĩa zero-overhead trong bài phát biểu keynote tại ETAPS năm 2012 “Foundations of C++”:

> Nhìn chung, các implementation của C++ tuân theo nguyên tắc zero-overhead: Thứ gì bạn
> không dùng, bạn không phải trả giá cho nó. Và hơn nữa: Thứ gì bạn có dùng, bạn không thể
> tự viết tay tốt hơn được.

Trong nhiều trường hợp, code Rust dùng iterator được compile thành cùng đoạn assembly mà bạn sẽ tự viết tay. Các tối ưu như loop unrolling (trải vòng lặp) và loại bỏ kiểm tra giới hạn (bounds checking) khi truy cập mảng đều được áp dụng và khiến code kết quả cực kỳ hiệu quả. Giờ khi đã biết điều này, bạn có thể dùng iterator và closure mà không phải e ngại! Chúng khiến code trông có vẻ cấp cao hơn nhưng không phải chịu thiệt hại gì về hiệu năng lúc runtime khi làm vậy.

## Tóm tắt

Closure và iterator là các tính năng của Rust được lấy cảm hứng từ ý tưởng của các ngôn ngữ lập trình hàm. Chúng góp phần vào khả năng của Rust trong việc diễn đạt rõ ràng các ý tưởng cấp cao với hiệu năng ở mức cấp thấp. Closure và iterator được implement theo cách để hiệu năng lúc runtime không bị ảnh hưởng. Đây là một phần trong mục tiêu của Rust là nỗ lực cung cấp các zero-cost abstraction.

Giờ khi đã cải thiện tính biểu đạt cho dự án I/O, hãy cùng xem thêm một số tính năng của `cargo` sẽ giúp chúng ta chia sẻ dự án với thế giới.
