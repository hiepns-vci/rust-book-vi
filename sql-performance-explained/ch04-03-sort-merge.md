## Sort Merge

Sort merge join kết hợp hai danh sách đã sắp xếp giống như kéo khóa kéo. Cả hai phía của join đều phải được sắp xếp theo các join predicate.

Sort merge join cần các index giống như hash join, tức là một index dành cho các điều kiện độc lập để đọc tất cả bản ghi ứng viên trong một lượt. Đánh index các join predicate là vô ích. Cho đến đây, mọi thứ hoàn toàn giống hash join. Tuy nhiên, có một khía cạnh chỉ sort merge join mới có: tính đối xứng tuyệt đối. Thứ tự join không tạo ra bất kỳ khác biệt nào, kể cả về hiệu năng. Đặc tính này rất hữu ích cho outer join. Với các thuật toán khác, hướng của outer join (left hoặc right) quyết định thứ tự join, nhưng với sort merge join thì không. Sort merge join thậm chí có thể thực hiện đồng thời left outer join và right outer join, tạo thành cái gọi là full outer join.

Mặc dù sort merge join hoạt động rất tốt khi các đầu vào đã được sắp xếp, nó hiếm khi được dùng vì việc sắp xếp cả hai phía rất tốn kém. Trong khi đó, hash join chỉ cần tiền xử lý một phía.

Điểm mạnh của sort merge join xuất hiện khi các đầu vào đã được sắp xếp. Có thể đạt được điều này bằng cách tận dụng thứ tự index để tránh hoàn toàn các phép toán sắp xếp. Chương 6, “*Sắp xếp và gom nhóm*”, giải thích chi tiết khái niệm này. Dù vậy, thuật toán hash join vẫn vượt trội trong nhiều trường hợp.

<!-- page 119 -->

<!-- page 120 -->
